# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary as in the seL4/Xen/gVisor literature (a box turn, the body's own clock, a halt wait left by its own wake path, a count line, a stick image). NON-GOAL: no
# offensive capability. Built and booted in the lab guest's nested qemu only (never on real hardware, never a host kernel load); the host half compiles the part's own functions with the host's compiler against a made clock and drives them, builds the body's
# objects, and reads the source. Validated by reading, by building, by the family's cut, and by the lab guest's boots. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SH1-K14-THE-SHELLS-READ-GETS-THE-PROCESSOR-BACK-BY-THE-BODYS-CLOCK-V4 (planning/exec/AWIG-SH1-K14-THE-SHELLS-READ-GETS-THE-PROCESSOR-BACK-BY-THE-BODYS-CLOCK-V4.md; archi board :11440, :11445, :11450).

THE ONE CLAIM: THE SHELL'S READ GETS THE PROCESSOR BACK WITHIN THE BODY'S CLOCK, WHATEVER THE WORKER DOES. A box turn is DUE when the body's clock has run one quantum (the measured rate divided by 100, never typed) past the clock noted at the turn's begin; the turn's end
test asks it at the end of each exit and the halt wait asks it at each pass, leaving by its own wake path where it is due; the count line 'BOX-TURN-ENDS: preempt=<n> clock=<n> halt-clock=<n> seconds=<n>' stands at the shell's end in every build that carries the part.

  HOST HALF   the mark and the family's cut over the part's lines; the part's own functions (src/awigos/body/serve.c, between the mark's two lines) compiled with the host's compiler against a made clock and driven (due before the quantum, at it, past it, a clock that
              wrapped, a rate of 0; the quantum derived from the rate; the cause of each turn's end and the counts; the line), each check shown able to fail by a scratch copy of the text; the objects with PLANT_SH1_K14_OFF equal to the start commit's, byte for byte.
  GUEST HALF  (guest-gated; AWIGOS_K14_CLASSES names the windows: idle, nopre_off, nopre_off_usb, nopre_road1, nopre_road2) the stick by the one command, booted with the worker idle and no key for 60 s; with the lab word that takes away the timer's end and the part off, on the machine with no USB keyboard (and a control with one); and with that word
              and the part on, each road's act typed.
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
VMX_C = os.path.join(BODY, "vmx.c")
BODY_H = os.path.join(BODY, "body.h")
K14 = "sh1_k14"
K14_START = "2dca718fc"          # the commit this part started from (the last autosync commit before its first edit)
K14_OFF = "-DPLANT_SH1_K14_OFF"
K15_OFF = "-DPLANT_SH1_K15_OFF"      # SH1-K15 stands nested in SH1-K12's region, which the stick's form compiles: its lines are no part of this unit, so the stick form's compare against this part's start commit takes its word
NO_PRE = "-DPLANT_SH1_K14_NO_PREEMPT_END"
K24_OFF = "-DPLANT_SH1_K24_OFF"      # SH1-K24 stands in vmx.c under the stick's word: its three lines are no part of this unit, so every stick-form compare of vmx against this part's start puts the word on
K25_OFF = "-DPLANT_SH1_K25_OFF"      # SH1-K25 stands in kmain.c and clkcheck.c under the stick's word: its two lines are no part of this unit, so the stick form's compare of those two units against this part's start puts the word on
IDLE_S = 60                      # A2 (5): the seconds of no key, after the handover
MIN_ENDS_PER_S = 50              # A2 (5): the clock's ends of a sitting, at least this many a second
NO_KEY_S = 150                   # A2 (6): the boot's seconds in which no key may reach the shell
SPAN_SLACK_S = 1.0               # A2 (8): the act-to-answer span against the product boot's
FORMS = {"plain": (), "ledger": ("-DPROVER_PRESENT", "-DDYNAMIC_FLOOR", "-DINTERP_FLOOR", "-DGATE_ON_BODY", "-DLEDGER_ON_BODY", '-DSEALED_IMG_SHA256HEX="00"')}
FORMS["stick"] = FORMS["ledger"] + ("-DSHELL_ON_STICK",)
T3_REPORT = os.path.join(ROOT, "planning", "evidence", "AWIG-SW6-T3-THE-STICK-WRITES-A-TYPED-ACT-AND-READS-ITS-WRITE-BACK-FROM-THE-BODY-V4", "owner-image", "REPORT-boot.txt")
COUNT_LINE = re.compile(r"^BOX-TURN-ENDS: preempt=(\d+) clock=(\d+) halt-clock=(\d+) seconds=(\d+)$", re.M)
IDLE_CLASS = re.compile(r"^BOX-CLASS: IDLE kind=cpu exits=(\d+)", re.M)


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def _git_show(rel, commit=K14_START):
    t = pin_family._git_show(ROOT, commit, rel)
    if t is None:
        raise unittest.SkipTest("SKIP NO-GIT: the commit is not in this checkout")
    return t


def _flags():
    """the body's own compile flags, read from build.sh (the one line `CFLAGS="..."`), with the include folder named."""
    line = [ln for ln in _read(os.path.join(BODY, "build.sh")).split("\n") if ln.startswith("CFLAGS=")][0]
    return line[len('CFLAGS="'):-1].replace("-I$SRCDIR", "-I" + BODY).split()


def region_of(text, mark=K14):
    """the part's one region (BEGIN to END), or None."""
    a, b = text.find("/* %s BEGIN" % mark), text.find("/* %s END */" % mark)
    return text[a:b + len("/* %s END */" % mark)] if a >= 0 and b > a else None


def marked_singles(text, mark=K14):
    return [ln for ln in text.split("\n") if ln.rstrip().endswith("/* %s */" % mark) and "/* %s BEGIN" % mark not in ln]


def _function(text, head):
    """the body of the function that starts at `head`, up to its closing brace line, or None."""
    a = text.find(head)
    if a < 0:
        return None
    b = text.find("\n}\n", a)
    return text[a:b + 3] if b > 0 else None


# ═══════════════════ THE TEXT CHECKS (pure: each is shown able to fail below) ═══════════════════
WAIT_LINE = "        if (pic_pick(L) >= 0) { break; }\n        SH1_K14_WAIT   /* sh1_k14 */\n        if (P3M4B_IDLE_MAY_WAKE) { goto p3m4b_may_wake; }"
OVER_LINE = "    struct sh1_p5t_handle *h = sh1_p5t_handle();\n    SH1_K14_OVER(reason, h)   /* sh1_k14 */\n    return reason == R_PREEMPT || h->end_req != 0 || h->stop != 0;\n}"
NOTE_LINE = "    g_in_worker = 0;\n    sh1_k14_note();   /* sh1_k14 */\n    box_p5t_resume(h);\n"
PRINT_LINE = "    sh1_p5k_print();   /* sh1_p5k */\n    sh1_k14_print();   /* sh1_k14 */\n}\n"


def text_problems(serve, vmx, body):
    probs = []
    reg = region_of(serve)
    if reg is None:
        return ["serve.c: no sh1_k14 region"]
    if not re.search(r"\n#ifdef SH1_K14_ON\n", reg) or not reg.rstrip().endswith("#endif\n/* sh1_k14 END */"):
        probs.append("serve.c: the region does not stand whole under SH1_K14_ON")
    if not re.search(r"/\* sh1_k14 END \*/\n\n", serve):
        probs.append("serve.c: the region is not followed by one blank line")
    if len(marked_singles(serve)) != 2:
        probs.append("serve.c: the part has %d marked lines outside its region, not 2" % len(marked_singles(serve)))
    if serve.count(NOTE_LINE) != 1:
        probs.append("serve.c: the note's one line does not stand in sh1_p5t_turn right before box_p5t_resume")
    if serve.count(PRINT_LINE) != 1:
        probs.append("serve.c: the count line's call does not stand right after sh1_p5k's in sh1_p5t_finish")
    if len(re.findall(r"^static struct sh1_k14 g_sh1_k14;$", serve, re.M)) != 1:
        probs.append("serve.c: the part's one static is not g_sh1_k14 once")
    if len(re.findall(r"^static [^\n(]*;$", reg, re.M)) != 1:
        probs.append("serve.c: the region holds a static datum beside g_sh1_k14")
    if "hz / SH1_K14_DIV" not in reg or not re.search(r"#define SH1_K14_DIV +100u\b", reg):
        probs.append("serve.c: the quantum is not the rate divided by the one named 100")
    code = re.sub(r"/\*.*?\*/", "", reg, flags=re.S)
    figures = [x for x in re.findall(r"\b(0x[0-9A-Fa-f]+|[0-9]+)u?\b", code) if x not in ("0", "1", "0xFFFFFFFF")]
    if figures != ["100"]:
        probs.append("serve.c: a figure beside the one 100 is typed in the region's code: %r" % (figures,))
    if "SHELL_ON_STICK" in reg:
        probs.append("serve.c: the region stands under the stick's word (the keys' windows build without it)")
    if vmx.count(WAIT_LINE) != 1:
        probs.append("vmx.c: the wait's one line does not stand between the pick's break and the MAY_WAKE skip")
    if vmx.count(OVER_LINE) != 1:
        probs.append("vmx.c: the turn's end line does not stand right above the base return")
    if len(marked_singles(vmx)) != 2:
        probs.append("vmx.c: the part has %d marked lines, not 2" % len(marked_singles(vmx)))
    if len([ln for ln in vmx.split("\n") if re.search(r"sh1_k14", ln, re.I)]) != 2:
        probs.append("vmx.c: the part's name stands on lines other than its two")
    if re.search(r"^\s*static [^\n(]*sh1_k14", vmx, re.M):
        probs.append("vmx.c: a static of the part")
    br = region_of(body)
    if br is None:
        return probs + ["body.h: no sh1_k14 region"]
    if not re.search(r"/\* sh1_k14 END \*/\n\n", body):
        probs.append("body.h: the region is not followed by one blank line")
    if br.count("#if defined(LEDGER_ON_BODY) && !defined(PLANT_SH1_K14_OFF)\n#define SH1_K14_ON 1\n") != 1:
        probs.append("body.h: the gate is not LEDGER_ON_BODY and not the off word, once")
    if "SHELL_ON_STICK" in br:
        probs.append("body.h: the gate names the stick's word (the keys' windows build without it)")
    if br.count("#ifdef PLANT_SH1_K14_NO_PREEMPT_END\n") != 2:
        probs.append("body.h: the lab word that takes away the timer's end does not stand once under the part's gate and once outside it")
    for need in ("#define SH1_K14_WAIT   if (sh1_k14_wait() != 0) { break; }", "#define sh1_k14_note() ((void)0)", "#define sh1_k14_print() ((void)0)", "#define SH1_K14_WAIT\n"):
        if need not in br:
            probs.append("body.h: %r is missing" % need)
    return probs


# ═══════════════════ THE HOST DRIVER: the part's own text, compiled against a made clock ═══════════════════
HARNESS = r"""
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int g_guest_standing = 1;
uint64_t g_sh1_p5t_hz;
static uint64_t g_now;
static void serial_puts(const char *s) { fputs(s, stdout); }
static void sh1_p5t_put_dec(uint32_t v) { printf("%u", v); }
#define SH1_K14_ON 1
#define SH1_K14_TSC() (g_now)
@REGION@
static uint64_t arg(const char *s) { return strtoull(s, 0, 0); }
int main(int argc, char **argv) {
    const char *sc = argv[1];
    if (!strcmp(sc, "due")) {                          /* argv[2] note, argv[3] now, argv[4] rate: 1 where due */
        printf("%u\n", sh1_k14_due(arg(argv[3]), arg(argv[2]), sh1_k14_quantum(arg(argv[4]))));
    } else if (!strcmp(sc, "quantum")) {               /* argv[2..]: rates: the quantum of each */
        for (int i = 2; i < argc; i++) { printf("%llu ", (unsigned long long)sh1_k14_quantum(arg(argv[i]))); }
        printf("\n");
    } else if (!strcmp(sc, "seq")) {                   /* argv[2] rate; then ops: n@T note, e@T,timer,asked end, w@T wait, p@T print, g@0 not standing */
        g_sh1_p5t_hz = arg(argv[2]);
        for (int i = 3; i < argc; i++) {
            char op = argv[i][0];
            char *p = strchr(argv[i], '@');
            g_now = arg(p + 1);
            if (op == 'n') { sh1_k14_note(); printf("n "); }
            else if (op == 'e') { char *q = strchr(p, ','); char *r = strchr(q + 1, ','); printf("e%u ", sh1_k14_end((uint32_t)arg(q + 1), (uint32_t)arg(r + 1))); }
            else if (op == 'w') { printf("w%u ", sh1_k14_wait()); }
            else if (op == 'p') { printf("\n"); sh1_k14_print(); }
            else if (op == 'g') { g_guest_standing = 0; printf("g "); }
        }
        printf("\ncounts preempt=%u clock=%u halt=%u\n", g_sh1_k14.preempt, g_sh1_k14.clock, g_sh1_k14.halt_clock);
    }
    return 0;
}
"""


class Driver(object):
    """one compiled harness over the part's region (or a scratch edit of it): a name, the region, the compile words."""

    def __init__(self, tmp):
        self.tmp = tmp
        self.region = region_of(_read(SERVE_C))

    def exe(self, name, region=None):
        text = HARNESS.replace("@REGION@", region if region is not None else self.region)
        src = os.path.join(self.tmp, name + ".c")
        with open(src, "w") as f:
            f.write(text)
        out = os.path.join(self.tmp, name)
        r = subprocess.run(["gcc", "-O1", "-Wall", "-Wextra", "-Werror", "-o", out, src], capture_output=True)
        if r.returncode != 0:
            raise AssertionError(r.stderr.decode()[-2500:])
        return out

    @staticmethod
    def run(exe, *args):
        return subprocess.run([exe] + [str(a) for a in args], capture_output=True, timeout=60).stdout.decode()


RATE = 1000000                 # a made rate: the quantum is one hundredth of it
SEQ = ("n@0", "e@9999,0,0", "e@10000,0,0", "e@10001,0,0",       # a turn before the quantum is not due; at it, due, counted clock once
       "n@20000", "w@29999", "w@30000", "w@30001", "e@30002,0,0",   # in the halt wait: due at the quantum, halt-clock once, the exit's end adds none
       "n@40000", "e@40001,1,0",                                   # the timer's exit: preempt
       "n@50000", "e@50001,0,1", "e@50002,0,0",                    # an end asked ends the turn, counts none; nothing asked, not due: no end
       "p@3000000")
SEQ_OUT = ("n e0 e1 e1 n w0 w1 w1 e1 n e1 n e1 e0 \n", "counts preempt=1 clock=1 halt=1")


class TestK14TheMarkAndTheCut(unittest.TestCase):
    """the part's guards in the family pin's form: every line it adds stands under its own mark, in pure additions to the start commit's text."""
    FILES = ("serve.c", "vmx.c", "body.h")

    def test_the_mark_is_in_the_family_after_k13(self):
        self.assertIn(K14, pin_family.FAMILY)
        self.assertEqual(pin_family.FAMILY[pin_family.FAMILY.index(K14) - 1], "sh1_k13")

    def test_each_file_cut_of_the_mark_equals_the_start_text_cut_of_it(self):
        for rel in self.FILES:
            r = "src/awigos/body/" + rel
            self.assertEqual(pin_family.beside(_read(os.path.join(ROOT, r)), K14), pin_family.beside(_git_show(r), K14), r)

    def test_the_control_an_edit_outside_the_mark_reds_the_cut(self):
        text = _read(SERVE_C)
        want = pin_family.beside(_git_show("src/awigos/body/serve.c"), K14)
        self.assertEqual(pin_family.beside(text, K14), want)
        self.assertNotEqual(pin_family.beside(text.replace("static uint64_t serve_send_frame(", "static uint64_t serve_send_framex(", 1), K14), want)
        self.assertNotEqual(pin_family.beside(text.replace("\n", "\n/* a line with no mark */\n", 1), K14), want)

    def test_the_part_adds_lines_only_to_the_three_files(self):
        r = subprocess.run(["git", "-C", ROOT, "diff", "-U0", K14_START, "--", "src/awigos/body/vmx.c", "src/awigos/body/serve.c", "src/awigos/body/body.h"], capture_output=True, timeout=60)
        if r.returncode != 0:
            self.skipTest("SKIP NO-GIT")
        removed = [ln for ln in r.stdout.decode().split("\n") if ln.startswith("-") and not ln.startswith("---")]
        self.assertEqual(removed, [], "the part adds lines only")

    def test_the_texts_stand_where_the_design_puts_them(self):
        self.assertEqual(text_problems(_read(SERVE_C), _read(VMX_C), _read(BODY_H)), [])

    def test_each_text_check_can_fail(self):
        serve, vmx, body = _read(SERVE_C), _read(VMX_C), _read(BODY_H)
        cases = (
            ("serve: the note's line removed", (serve.replace("    sh1_k14_note();   /* sh1_k14 */\n", "", 1), vmx, body)),
            ("serve: the note's line after the resume", (serve.replace(NOTE_LINE, "    g_in_worker = 0;\n    box_p5t_resume(h);\n    sh1_k14_note();   /* sh1_k14 */\n", 1), vmx, body)),
            ("serve: the count line's call before sh1_p5k's", (serve.replace(PRINT_LINE, "    sh1_k14_print();   /* sh1_k14 */\n    sh1_p5k_print();   /* sh1_p5k */\n}\n", 1), vmx, body)),
            ("serve: a second static datum in the region", (serve.replace("static struct sh1_k14 g_sh1_k14;\n", "static struct sh1_k14 g_sh1_k14;\nstatic uint32_t g_sh1_k14_x;\n", 1), vmx, body)),
            ("serve: the quantum typed", (serve.replace("hz / SH1_K14_DIV", "hz / 100u", 1), vmx, body)),
            ("serve: a figure typed in the code", (serve.replace("return (quantum != 0", "return (quantum != 12345", 1), vmx, body)),
            ("vmx: the wait's line moved below the MAY_WAKE skip", (serve, vmx.replace(WAIT_LINE, "        if (pic_pick(L) >= 0) { break; }\n        if (P3M4B_IDLE_MAY_WAKE) { goto p3m4b_may_wake; }\n        SH1_K14_WAIT   /* sh1_k14 */", 1), body)),
            ("vmx: the turn's end line removed", (serve, vmx.replace("    SH1_K14_OVER(reason, h)   /* sh1_k14 */\n", "", 1), body)),
            ("vmx: a static of the part", (serve, vmx.replace("static int lnx_idle(struct lnx *L) {", "static uint32_t g_sh1_k14_v;\nstatic int lnx_idle(struct lnx *L) {", 1), body)),
            ("body: the gate under the stick's word", (serve, vmx, body.replace("#if defined(LEDGER_ON_BODY) && !defined(PLANT_SH1_K14_OFF)", "#if defined(LEDGER_ON_BODY) && defined(SHELL_ON_STICK) && !defined(PLANT_SH1_K14_OFF)", 1))),
            ("body: the lab word taken out under the part's own gate", (serve, vmx, body.replace("#ifdef PLANT_SH1_K14_NO_PREEMPT_END\n#define SH1_K14_OVER(reason, h)   return (h)->end_req", "#if 0\n#define SH1_K14_OVER(reason, h)   return (h)->end_req", 1))),
        )
        for what, (s, v, b) in cases:
            self.assertNotEqual(text_problems(s, v, b), [], what)


class TestK14TheDriver(unittest.TestCase):
    """A2 (1) to (3): the part's own functions, compiled with the host's compiler against a made clock."""

    @classmethod
    def setUpClass(cls):
        if not shutil.which("gcc"):
            raise unittest.SkipTest("SKIP NO-TOOLS")
        cls.tmp = tempfile.mkdtemp(prefix="k14-drv-")
        cls.d = Driver(cls.tmp)
        cls.exe = cls.d.exe("real")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def due(self, note, now, hz, exe=None):
        return int(Driver.run(exe or self.exe, "due", note, now, hz).strip())

    def seq(self, hz, *ops, exe=None):
        return Driver.run(exe or self.exe, "seq", hz, *ops)

    def test_1_due_before_the_quantum_at_it_and_past_it(self):
        q = RATE // 100
        self.assertEqual([self.due(1000, 1000 + q - 1, RATE), self.due(1000, 1000 + q, RATE), self.due(1000, 1000 + q + 1, RATE), self.due(1000, 1000, RATE)], [0, 1, 1, 0])

    def test_1_a_clock_that_wrapped_is_read_right(self):
        top = (1 << 64) - 100
        q = RATE // 100
        self.assertEqual([self.due(top, q - 101, RATE), self.due(top, q - 100, RATE), self.due(top, q, RATE)], [0, 1, 1])

    def test_1_a_rate_of_0_and_a_rate_under_a_hundred_are_never_due(self):
        self.assertEqual([self.due(0, 1 << 40, 0), self.due(0, 1 << 40, 99), self.due(0, 1 << 40, 100)], [0, 0, 1])

    def test_2_the_quantum_is_derived_from_the_rate(self):
        rates = (0, 99, 100, 101, 1999, 2000, 1990818000, 2802771000)
        got = [int(x) for x in Driver.run(self.exe, "quantum", *rates).split()]
        self.assertEqual(got, [r // 100 for r in rates])

    def test_3_the_cause_of_each_turn_s_end_and_the_counts(self):
        out = self.seq(RATE, *SEQ)
        self.assertTrue(out.startswith(SEQ_OUT[0]), out)
        self.assertIn(SEQ_OUT[1], out)

    def test_3_the_count_line(self):
        out = self.seq(RATE, *SEQ)
        m = COUNT_LINE.search(out)
        self.assertIsNotNone(m, out)
        self.assertEqual(tuple(int(x) for x in m.groups()), (1, 1, 1, 3), "the sitting's seconds are the clock from the first note to the line, whole")
        out0 = self.seq(0, "n@0", "e@900000000,0,0", "w@900000000", "p@5")
        self.assertEqual(tuple(int(x) for x in COUNT_LINE.search(out0).groups()), (0, 0, 0, 0), "no rate: never due, no seconds")
        self.assertIn("e0 w0", out0)

    def test_3_no_note_yet_is_never_due_and_an_end_asked_still_ends(self):
        out = self.seq(RATE, "e@900000000,0,0", "w@900000000", "e@5,0,1")
        self.assertTrue(out.startswith("e0 w0 e1"), out)

    def test_3_a_guest_not_standing_is_never_due(self):
        out = self.seq(RATE, "n@0", "g@0", "w@900000000", "e@900000000,0,0", "e@5,0,1")
        self.assertTrue(out.startswith("n g w0 e0 e1"), out)
        self.assertIn("counts preempt=0 clock=0 halt=0", out)

    def test_3_a_new_turn_counts_its_own_end(self):
        out = self.seq(RATE, "n@0", "w@10000", "n@20000", "w@30000", "n@40000", "e@50000,0,0")
        self.assertIn("counts preempt=0 clock=1 halt=2", out)

    def test_4_the_sabotage_never_due_reds_the_driven_cases_and_the_restored_text_is_green(self):
        real = self.d.region
        never = real.replace("return (quantum != 0 && (now - note) >= quantum) ? 1u : 0u;", "return (uint32_t)((now + note + quantum) * 0u);")
        self.assertNotEqual(never, real)
        exe = self.d.exe("never", never)
        self.assertEqual(self.due(1000, 1000 + RATE // 100, RATE, exe), 0, "the scratch copy never answers due")
        self.assertEqual(self.due(1000, 1000 + RATE // 100, RATE), 1, "the real text answers due at the quantum")
        self.assertFalse(self.seq(RATE, *SEQ, exe=exe).startswith(SEQ_OUT[0]), "the sequence reds with the sabotage")

    def test_4_each_check_can_fail_by_a_scratch_copy_of_the_text(self):
        real = self.d.region
        mutations = (
            ("past the quantum only", real.replace(">= quantum", "> quantum"), lambda e: self.due(1000, 1000 + RATE // 100, RATE, e) == 1),
            ("the quantum typed", real.replace("hz / SH1_K14_DIV", "hz / 1000u"), lambda e: Driver.run(e, "quantum", RATE).split() == [str(RATE // 100)]),
            ("the exit's end counts a turn twice", real.replace("if (s->counted == 0) { s->counted = 1u; sh1_k14_inc(&s->clock); }", "sh1_k14_inc(&s->clock);"), lambda e: SEQ_OUT[1] in self.seq(RATE, *SEQ, exe=e)),
            ("the wait does not mark the turn counted", real.replace("if (s->counted == 0) { s->counted = 1u; sh1_k14_inc(&s->halt_clock); }", "sh1_k14_inc(&s->halt_clock);"), lambda e: SEQ_OUT[1] in self.seq(RATE, *SEQ, exe=e)),
            ("the note does not clear the turn's count", real.replace("    s->counted = 0;\n", "", 1), lambda e: SEQ_OUT[1] in self.seq(RATE, *SEQ, exe=e)),
            ("the timer's end not counted", real.replace("sh1_k14_inc(&s->preempt); ", "", 1), lambda e: SEQ_OUT[1] in self.seq(RATE, *SEQ, exe=e)),
            ("a guest not standing is asked", real.replace("if (!g_guest_standing || s->noted == 0 ||", "if (s->noted == 0 ||", 1), lambda e: self.seq(RATE, "n@0", "g@0", "w@900000000", exe=e).startswith("n g w0")),
        )
        for what, text, holds in mutations:
            self.assertNotEqual(text, real, what)
            self.assertTrue(holds(self.exe), what + ": the real text holds")
            self.assertFalse(holds(self.d.exe("mut-" + re.sub(r"\W+", "-", what), text)), what + ": the scratch copy reds the check")


# ═══════════════════ THE OBJECTS ═══════════════════
class TestK14TheObjects(unittest.TestCase):
    """A2 (4) and (9): under PLANT_SH1_K14_OFF every object of the body equals the start commit's, byte for byte, in the plain, the ledger and the stick's forms; without the word the ledger and stick forms of vmx.o and serve.o differ and the plain form is equal."""

    @classmethod
    def setUpClass(cls):
        if not (shutil.which("gcc") and shutil.which("git") and shutil.which("tar")):
            raise unittest.SkipTest("SKIP NO-TOOLS")
        cls.tmp = tempfile.mkdtemp(prefix="k14-obj-")
        cls.then = os.path.join(cls.tmp, "then")
        cls.now = os.path.join(cls.tmp, "now")
        os.makedirs(cls.then)
        r = subprocess.run("git -C %s archive %s src/awigos/body | tar -x -C %s" % (ROOT, K14_START, cls.then), shell=True, capture_output=True)
        if r.returncode != 0:
            shutil.rmtree(cls.tmp, ignore_errors=True)
            raise unittest.SkipTest("SKIP NO-GIT: the start commit is not in this checkout")
        shutil.copytree(BODY, os.path.join(cls.now, "src", "awigos", "body"), ignore=shutil.ignore_patterns("__pycache__"))
        cls.then = os.path.join(cls.then, "src", "awigos", "body")
        cls.now = os.path.join(cls.now, "src", "awigos", "body")
        cls.units = sorted(f[:-2] for f in os.listdir(cls.now) if f.endswith(".c"))
        cls.log = []

    @classmethod
    def tearDownClass(cls):
        evid = os.environ.get("AWIGOS_K14_EVID")
        if evid and cls.log:
            os.makedirs(evid, exist_ok=True)
            with open(os.path.join(evid, "A2-objects-cmp.txt"), "w") as f:
                f.write("# A2 (4) and (9): each object built with the body's flags from inside its folder, the start commit's tree (%s) against this tree, compared byte for byte\n" % K14_START)
                f.write("\n".join(cls.log) + "\n")
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def cc(self, d, unit, form, extra=()):
        flags = [w for w in _flags() if not w.startswith("-I")] + ["-I."]
        out = os.path.join(self.tmp, "%s-%s-%s-%s.o" % (os.path.basename(os.path.dirname(os.path.dirname(os.path.dirname(d)))), unit, form, abs(hash(tuple(extra)))))
        r = subprocess.run(["gcc"] + flags + list(FORMS[form]) + list(extra) + ["-c", unit + ".c", "-o", out], cwd=d, capture_output=True, timeout=300)
        self.assertEqual(r.returncode, 0, r.stderr.decode()[-1500:])
        return open(out, "rb").read()

    def same(self, unit, form, extra, then_extra=()):
        a, b = self.cc(self.then, unit, form, then_extra), self.cc(self.now, unit, form, extra)
        self.__class__.log.append("%s %s %s %s: %s" % (unit, form, " ".join(extra) or "(no word)", "EQUAL to the start commit's" if a == b else "DIFFERS from the start commit's", "%d bytes" % len(b)))
        return a == b

    def test_with_the_lab_word_every_object_of_every_form_equals_the_start_commits(self):
        self.assertIn("serve", self.units)
        self.assertIn("vmx", self.units)
        for unit in self.units:
            for form in ("ledger", "stick"):
                self.assertTrue(self.same(unit, form, (K14_OFF, K15_OFF, K25_OFF, K24_OFF)), "%s %s" % (unit, form))
        for unit in ("vmx", "serve"):
            self.assertTrue(self.same(unit, "plain", (K14_OFF,)), "%s plain" % unit)

    def test_without_the_word_the_plain_form_is_equal_and_the_ledger_and_stick_forms_differ(self):
        for unit in ("vmx", "serve"):
            self.assertTrue(self.same(unit, "plain", ()), "%s plain: the part is not compiled where LEDGER_ON_BODY is not" % unit)
            for form in ("ledger", "stick"):
                self.assertFalse(self.same(unit, form, ()), "%s %s: the part stands where LEDGER_ON_BODY does" % (unit, form))
        for unit in self.units:
            if unit not in ("vmx", "serve"):
                self.assertTrue(self.same(unit, "stick", (K25_OFF,)), unit + ": no other unit takes a line of the part")

    def test_the_lab_word_that_takes_away_the_timer_s_end_is_its_own_and_the_off_word_does_not_remove_it(self):
        base = self.cc(self.then, "vmx", "stick")
        off, off_np = self.cc(self.now, "vmx", "stick", (K14_OFF, K24_OFF)), self.cc(self.now, "vmx", "stick", (K14_OFF, K24_OFF, NO_PRE))
        on_np = self.cc(self.now, "vmx", "stick", (NO_PRE,))
        self.assertEqual(off, base)
        self.assertNotEqual(off_np, off, "the off word does not take the lab word out")
        self.assertNotEqual(on_np, off_np, "with the part on the lab word's end of a turn is the due test's")
        self.__class__.log.append("vmx stick %s: %s the start commit's; with the part off and the lab word %s the start commit's" % (NO_PRE, "DIFFERS from" if on_np != base else "EQUAL to", "DIFFERS from" if off_np != base else "EQUAL to"))
        # the lab word with the part on and off differ from the start commit's in the one function: no timer exit then ends a turn
        self.assertNotEqual(self.cc(self.now, "vmx", "plain", (NO_PRE,)), self.cc(self.then, "vmx", "plain"), "the lab word stands in every build, as the other lab words do")

    def test_the_part_names_its_symbols_only_in_the_builds_it_stands_in_and_vmx_o_gains_no_static_datum(self):
        def nm(code, name):
            p = os.path.join(self.tmp, name + ".o")
            with open(p, "wb") as f:
                f.write(code)
            return subprocess.run(["nm", "-S", p], capture_output=True).stdout.decode()

        def data(text):
            return sorted(ln.split(None, 3)[1:] for ln in text.split("\n") if re.match(r"^\S+ \S+ [bBdD] ", ln))
        self.assertNotIn("sh1_k14", nm(self.cc(self.now, "serve", "stick", (K14_OFF,)), "off-serve"))
        self.assertNotIn("sh1_k14", nm(self.cc(self.now, "vmx", "stick", (K14_OFF,)), "off-vmx"))
        self.assertNotIn("sh1_k14", nm(self.cc(self.now, "serve", "plain"), "plain-serve"))
        serve, vmx = nm(self.cc(self.now, "serve", "stick"), "on-serve"), nm(self.cc(self.now, "vmx", "stick"), "on-vmx")
        self.assertRegex(serve, r" [bB] g_sh1_k14\n")
        for sym in ("sh1_k14_note", "sh1_k14_end", "sh1_k14_wait", "sh1_k14_print"):
            self.assertRegex(serve, r" T %s\n" % sym)
        for sym in ("sh1_k14_end", "sh1_k14_wait"):
            self.assertRegex(vmx, r" U %s\n" % sym)
        self.assertEqual(data(vmx), data(nm(self.cc(self.then, "vmx", "stick"), "then-vmx")), "vmx.o gains no static datum")


# ═══════════════════ THE LAB BOOTS' VERDICTS (pure: each check is shown able to fail below) ═══════════════════
def count_problems(serial, sitting_s=None, rate=True, halts=True, no_timer=False):
    """A2 (5): the count line once, after BOX-TURNS, the clock's ends (clock and halt-clock) at least MIN_ENDS_PER_S a second of the sitting (rate), the halts named by the IDLE class line (halts). A2 (6b), (7), (8): with the lab word that takes away the timer's end, no turn is the timer's (no_timer) and the clock ended some."""
    s = serial.replace("\r", "")
    probs = []
    found = COUNT_LINE.findall(s)
    if len(found) != 1:
        return ["the BOX-TURN-ENDS line stands %d times, not once" % len(found)]
    if "BOX-TURNS:" not in s or s.find("BOX-TURNS:") > s.find("BOX-TURN-ENDS:"):
        probs.append("the BOX-TURN-ENDS line does not follow BOX-TURNS")
    pre, clk, halt, secs = (int(x) for x in found[0])
    if secs <= 0:
        probs.append("seconds=%d: no sitting" % secs)
    elif rate and clk + halt < MIN_ENDS_PER_S * secs:
        probs.append("the clock's ends are %d in %d seconds, fewer than %d a second" % (clk + halt, secs, MIN_ENDS_PER_S))
    if not rate and clk + halt == 0:
        probs.append("no turn ended by the clock")
    if no_timer and pre != 0:
        probs.append("preempt=%d: the lab word did not take away the timer's end" % pre)
    if sitting_s is not None and secs < sitting_s:
        probs.append("seconds=%d is under the %d the sender kept the worker idle" % (secs, sitting_s))
    if halts and not IDLE_CLASS.search(s):
        probs.append("no BOX-CLASS: IDLE line names the halts")
    return probs


def no_key_problems(serial):
    """A2 (6): no key reached the shell: the shell never says it started, never shows a prompt with a typed character, never ended (no end line, no count line)."""
    s = serial.replace("\r", "")
    h = s.find("FLOOR3C-HANDOVER:")
    tail = s[h:] if h >= 0 else ""
    probs = []
    if h < 0:
        probs.append("no FLOOR3C-HANDOVER line: the boot never reached the program")
    for word in ("started in ", "KBD-KEYS:", "BOX-TURN-ENDS:"):
        if word in tail:
            probs.append("%r stands: a key reached the shell" % word)
    if re.search(r"^> \S", tail, re.M):
        probs.append("a typed character is echoed at the prompt")
    return probs


def times_of(sent):
    """the sender's TIMES line as a dict of name to seconds."""
    m = re.search(r"^TIMES (.*)$", sent or "", re.M)
    return {k: float(v) for k, v in (kv.split("=") for kv in m.group(1).split())} if m else {}


def span_of_times(sent):
    t = times_of(sent)
    return t["answer_done"] - t["act_sent"] if "act_sent" in t and "answer_done" in t else None


def product_span():
    """the span from the act sent to the answer done in the product boot of SW6-T3's kept report."""
    m = re.search(r"'act_sent': ([0-9.]+), 'answer_done': ([0-9.]+)", _read(T3_REPORT))
    return float(m.group(2)) - float(m.group(1)) if m else None


def span_problems(sent, product):
    span = span_of_times(sent)
    if span is None:
        return ["the sender's times hold no act_sent and answer_done"]
    if abs(span - product) > SPAN_SLACK_S:
        return ["the span from the act sent to the answer done is %.1f s, more than %.1f s from the product boot's %.1f s" % (span, SPAN_SLACK_S, product)]
    return []


class TestK14TheSender(unittest.TestCase):
    """A2 (5): the idle sender is T3's with one act more: it keeps every key back for IDLE_S seconds at the first sight of the handover, and goes on as T3's does."""

    def test_the_idle_sender_is_t3s_with_one_act_more(self):
        w, t = sender_idle(), _t3().SENDER_PY
        self.assertIn("time.sleep(%d.0)" % IDLE_S, w)
        self.assertIn('mark("idle_end")', w)
        self.assertEqual(len(w.split("\n")) - len(t.split("\n")), 5)
        compile(w, "sender", "exec")
        self.assertEqual(w.replace("idled = [False]\n", "", 1).replace('        if not idled[0]:\n            idled[0] = True\n            time.sleep(%d.0)\n            mark("idle_end")\n' % IDLE_S, "", 1), t)


class TestK14TheVerdictsCanFail(unittest.TestCase):
    OK = ("BOX-CLASS: IDLE kind=cpu exits=424 first=54674\nBOX-TURNS: turns=1481\nBOX-KEYS: keys-handed=95 keys-dropped=0 ready=1\n"
          "BOX-TURN-ENDS: preempt=3 clock=7000 halt-clock=100 seconds=90\nBODY-HALT\n")

    def test_the_count_verdict_can_fail(self):
        self.assertEqual(count_problems(self.OK, IDLE_S), [])
        for what, bad in (("two lines", self.OK + "BOX-TURN-ENDS: preempt=0 clock=1 halt-clock=0 seconds=1\n"),
                          ("no line", self.OK.replace("BOX-TURN-ENDS", "BOX-TURN-ENDX")),
                          ("under the rate", self.OK.replace("clock=7000", "clock=4000")),
                          ("no seconds", self.OK.replace("seconds=90", "seconds=0")),
                          ("before BOX-TURNS", self.OK.replace("BOX-TURNS: turns=1481\n", "").replace("BODY-HALT", "BOX-TURNS: turns=1481\nBODY-HALT")),
                          ("no halts named", self.OK.replace("BOX-CLASS: IDLE", "BOX-CLASS: TICK"))):
            self.assertNotEqual(count_problems(bad, IDLE_S), [], what)
        self.assertNotEqual(count_problems(self.OK, 120), [], "a sitting shorter than the idle seconds asked")
        quiet = self.OK.replace("BOX-CLASS: IDLE", "BOX-CLASS: TICK").replace("preempt=3 clock=7000", "preempt=0 clock=40").replace("seconds=90", "seconds=25")
        self.assertEqual(count_problems(quiet, rate=False, halts=False, no_timer=True), [], "a sitting with the lab word: the clock ended turns, the timer none, no halts named")
        self.assertNotEqual(count_problems(self.OK, rate=False, halts=False, no_timer=True), [], "the timer's end stood: the lab word did not take it away")
        self.assertNotEqual(count_problems(quiet.replace("clock=40", "clock=0").replace("halt-clock=100", "halt-clock=0"), rate=False, halts=False, no_timer=True), [], "no turn ended by the clock")
        self.assertNotEqual(count_problems(quiet, rate=True, halts=False, no_timer=True), [], "the 140 ends in 25 seconds are under the rate asked of the idle boot")

    def test_the_no_key_verdict_can_fail(self):
        quiet = "FLOOR3C-HANDOVER: entry=0x01\nShell first line\n  more:     3\nPress Enter for the next lines, or q to end this answer.\n"
        self.assertEqual(no_key_problems(quiet), [])
        for what, bad in (("no handover", quiet.replace("FLOOR3C-HANDOVER", "FLOOR3C-HANDOVEX")), ("started", quiet + "started in 3.6 s\n"), ("a typed echo", quiet + "> C\n"),
                          ("an end line", quiet + "KBD-KEYS: keys=3 ready=1 pointer-bytes=0\n"), ("a count line", quiet + "BOX-TURN-ENDS: preempt=0 clock=1 halt-clock=0 seconds=1\n")):
            self.assertNotEqual(no_key_problems(bad), [], what)

    def test_the_span_verdict_can_fail(self):
        self.assertEqual(span_problems("KEYS-SENT paged=2\nTIMES act_sent=70.8 answer_done=76.9 end_sent=78.9\n", 6.1), [])
        self.assertNotEqual(span_problems("TIMES act_sent=70.8 answer_done=79.9\n", 6.1), [])
        self.assertNotEqual(span_problems("TIMES act_sent=70.8\n", 6.1), [])
        self.assertIsNotNone(product_span(), "the product boot's kept report holds the two times")


# ═══════════════════ THE GUEST HALF (guest-gated windows) ═══════════════════
def _t3():
    import test_awigos_sw6_t3_the_stick_writes_an_act_and_reads_it_back as m
    return m


def _s3b():
    import test_awigos_sh1_s3b_the_shell_as_the_bodys_one_program_on_the_stick as m
    return m


def _k12():
    import test_awigos_sh1_k12_the_body_reads_the_laptops_own_keyboard as m
    return m


def sender_idle():
    """T3's sender with one more act: at the first sight of the handover it keeps every key back for IDLE_S seconds (the worker idle, no key), then goes on as T3's does; every other line of it is T3's."""
    t = _t3().SENDER_PY
    a = '    a = after_handover(text())\n    if a is not None:\n        mark("handover")\n'
    b = 'stage, err, paged, act_at = "prompt", None, 0, 0\n'
    assert t.count(a) == 1 and t.count(b) == 1, "T3's sender changed: this part's idle no longer finds its place"
    return t.replace(b, "idled = [False]\n" + b).replace(a, a + '        if not idled[0]:\n            idled[0] = True\n            time.sleep(%d.0)\n            mark("idle_end")\n' % IDLE_S)


def _guest_window(name):
    def deco(cls):
        @classmethod
        def setUpClass(c):
            sel = os.environ.get("AWIGOS_K14_CLASSES")
            if sel is not None and name not in [x.strip() for x in sel.split(",")]:
                raise unittest.SkipTest("not in this window (AWIGOS_K14_CLASSES)")
            s3b = _s3b()
            s3b._p2i()._require_guest()
            s3b._mem_wait()
        cls.setUpClass = setUpClass
        return cls
    return deco


def _boot(tag, stick_tag, words, ctrl, sender, wait_s=None):
    """ONE stick over one commit for each set of lab words; the boots differ in the machine and the keys, not in the image."""
    s3b = _s3b()
    res = s3b.make_stick(stick_tag, s3b.NOLINE + (" " + words if words else ""))
    saved = (s3b.CTRL, s3b.SENDER_PY)
    s3b.CTRL, s3b.SENDER_PY = ctrl, sender
    try:
        b = s3b._boot_stick("%s/probe.img" % res["gdir"], tag, wait_s or s3b.BOOT_BASE_S, sender_sock=True, cpu="-cpu host")
    finally:
        s3b.CTRL, s3b.SENDER_PY = saved
    return res, b


def _t3_problems(res, b):
    t3, s3b = _t3(), _s3b()
    return t3.boot_problems(b["serial"], t3._host_sitting(), t3._base_serial(), s3b._worker_sha(res), ended=b["ended"])


def _evid(b, tag):
    evid = os.environ.get("AWIGOS_K14_EVID")
    if evid:
        os.makedirs(evid, exist_ok=True)
        with open(os.path.join(evid, "serial-%s.txt" % tag), "w") as f:
            f.write("# boot %s: ended=%s elapsed=%.1f s sent %s\n" % (tag, b["ended"], b["elapsed"], b["sent"]))
            f.write(b["serial"])


@_guest_window("idle")
class TestTheWorkerIdleAndNoKey(unittest.TestCase):
    """A2 (5): the stick as it is built (the part on), the worker idle and no key for IDLE_S seconds, then SW6-T3's act: the count line, the clock's ends at least MIN_ENDS_PER_S a second of the sitting, the halts named."""

    def test_5_the_clock_ends_the_turns_while_the_worker_idles(self):
        res, b = _boot("k14idle", "k14a", "", _s3b().CTRL, sender_idle())
        _evid(b, "k14idle")
        self.assertEqual(_t3_problems(res, b) + count_problems(b["serial"], IDLE_S), [])
        self.assertGreaterEqual(times_of(b["sent"]).get("idle_end", 0), IDLE_S)


@_guest_window("nopre_off")
class TestWithoutThePartNoKeyReachesTheShell(unittest.TestCase):
    """A2 (6): the lab word that takes away the timer's end and the part off, on the machine of the fast processor's own case (a worker that waits for a USB keyboard that is not there: no USB keyboard, road 1's keys): NO ready form and no key reaches the shell in NO_KEY_S seconds."""

    def test_6_no_key_reaches_the_shell_without_the_mend(self):
        k12 = _k12()
        res, b = _boot("k14nopre-off", "k14off", NO_PRE + " " + K14_OFF, k12.CTRL_NO_KBD, k12.sender_wake(), wait_s=NO_KEY_S)
        _evid(b, "k14nopre-off")
        self.assertEqual(no_key_problems(b["serial"]), [])
        self.assertNotIn("started_in", times_of(b["sent"]))


@_guest_window("nopre_off_usb")
class TestWithoutThePartAUsbKeyboardStillEndsTurnsByItsOwnRequest(unittest.TestCase):
    """A2 (6b), the control of (6): the same lab words with a USB keyboard present: road 2's key forms end a turn by the turn-end request (the worker's key branch sets it), so the lab word alone takes no key of road 2: the act is typed, allowed and stored (the part is off, so the count line does not stand)."""

    def test_6b_the_usb_keyboard_s_keys_end_turns_without_the_timer(self):
        res, b = _boot("k14nopre-off-usb", "k14off", NO_PRE + " " + K14_OFF, _s3b().CTRL, _t3().SENDER_PY)
        _evid(b, "k14nopre-off-usb")
        self.assertEqual(_t3_problems(res, b), [])
        self.assertNotIn("BOX-TURN-ENDS", b["serial"], "the part is off: no count line")


@_guest_window("nopre_road1")
class TestWithThePartRoadOneTypesTheAct(unittest.TestCase):
    """A2 (7): the lab word that takes away the timer's end, the part on, no USB keyboard: SW6-T3's act typed through the computer's own keyboard, allowed, stored and read back."""

    def test_7_the_act_typed_on_road_one_is_stored_and_read_back(self):
        k12, t3 = _k12(), _t3()
        res, b = _boot("k14nopre-r1", "k14np", NO_PRE, k12.CTRL_NO_KBD, k12.sender_wake())
        _evid(b, "k14nopre-r1")
        probs = _t3_problems(res, b) + k12.start_line_problems(b["serial"], True) + k12.end_line_problems(b["serial"], len(t3.keys_of(t3.ACT)) + len(t3.keys_of(t3.END_WORD)), 1)
        self.assertEqual(probs + count_problems(b["serial"], rate=False, halts=False, no_timer=True), [])


@_guest_window("nopre_road2")
class TestWithThePartRoadTwoTypesTheAct(unittest.TestCase):
    """A2 (8): the lab word that takes away the timer's end, the part on, the USB keyboard: SW6-T3's act typed, allowed, stored and read back, its span from the act sent to the answer done within SPAN_SLACK_S of the product boot's."""

    def test_8_the_act_typed_on_road_two_is_stored_and_its_span_stands(self):
        res, b = _boot("k14nopre-r2", "k14np", NO_PRE, _s3b().CTRL, _t3().SENDER_PY)
        _evid(b, "k14nopre-r2")
        self.assertEqual(_t3_problems(res, b) + count_problems(b["serial"], rate=False, halts=False, no_timer=True) + span_problems(b["sent"], product_span()), [])


def tearDownModule():
    s3b = sys.modules.get("test_awigos_sh1_s3b_the_shell_as_the_bodys_one_program_on_the_stick")
    if s3b is not None and (s3b._FACT or s3b._BOOTS):
        s3b.tearDownModule()


if __name__ == "__main__":
    unittest.main()
