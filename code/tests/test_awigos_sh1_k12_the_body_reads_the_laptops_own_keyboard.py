# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary as in the seL4/Xen/gVisor literature (a body that reads a keyboard controller's two ports for its one program, a poll paced by its own clock, a queue of
# four-byte key forms, a start line, a stick image). NON-GOAL: no offensive capability. Built and booted in the lab guest's nested qemu only (never on real hardware, never a host kernel load); the host half compiles the part's own functions with the host's
# compiler against a made controller and drives them, builds the body's objects, and reads the source. Validated by reading, by building, by the family's cut, and by the lab guest's boots. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SH1-K12-THE-BODY-READS-THE-LAPTOPS-OWN-KEYBOARD-FOR-THE-SHELL-V3 (planning/exec/AWIG-SH1-K12-THE-BODY-READS-THE-LAPTOPS-OWN-KEYBOARD-FOR-THE-SHELL-V3.md; archi board :11372, :11373, :11387, :11394).

THE ONE CLAIM: THE BODY ITSELF READS THE LAPTOP's OWN KEYBOARD FOR THE SHELL. On the stick's build only, where the keyboard controller answers and the body's clock rate was measured, the shell's read of fd 0 is the body's own: it gives the box its turns and, between turns, once for
each millisecond of its own clock, reads the controller's two ports; a key is queued as the worker's road queues a key; the first press opens the shell's road.

  HOST HALF   the mark and the family's cut over the part's lines; the part's own functions (src/awigos/body/serve.c, between the mark's two lines) compiled with the host's compiler against a made controller and driven (the codes, the road, the start line, the pace,
              the read, K9's line), each check shown able to fail by a scratch copy of the text; the objects with PLANT_SH1_K12_OFF equal to the start commit's, byte for byte.
  GUEST HALF  (guest-gated; AWIGOS_K12_CLASSES names the windows: nokbd, both, closed) the stick by the one command, booted with no USB keyboard (the act typed through this road), with both roads, and where the controller does not answer.
"""
import difflib
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
if HERE not in sys.path:
    sys.path.append(HERE)

import pin_family  # noqa: E402  (the family's one cut)

BODY = os.path.join(ROOT, "src", "awigos", "body")
SERVE_C = os.path.join(BODY, "serve.c")
BODY_H = os.path.join(BODY, "body.h")
K12 = "sh1_k12"
K12_START = "7e266a000"          # the commit this part started from (the last autosync commit before its first edit)
K12_OFF = "-DPLANT_SH1_K12_OFF"
K15_OFF = "-DPLANT_SH1_K15_OFF"      # SH1-K15 stands NESTED in this part's region (it is nowhere else): the host harness compiles the region as this part's own text, so it takes the word and its cases stand as they are (SH1-K15's own module drives the nest on its own made controller)
K14_OFF = "-DPLANT_SH1_K14_OFF"      # SH1-K14's lab word: its lines stand in serve.c under LEDGER_ON_BODY (the ledger and the stick forms), so every compare of serve.c against this part's start commit takes it
DISPATCH_LINE = "        SH1_K12_DISPATCH(a0, a1, a2, &ans)   /* sh1_k12 */\n"
SYS_READ_RE = re.compile(r"    case SYS_read:        cat = CAT_ACT;[^\n]*\n" + re.escape(DISPATCH_LINE) + r"        if \(sh1_p5k_read0\(a0, a1, a2, &ans\)\) \{ break; \}   /\* sh1_p5k \*/\n")
MACHINE_OFF = "-machine pc-i440fx-noble-v2,i8042=off"      # tests/test_c9_p2a_machine_shapes.py: 'no keyboard' (the machine's i8042 property)


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def _git_show(rel, commit=K12_START):
    t = pin_family._git_show(ROOT, commit, rel)
    if t is None:
        raise unittest.SkipTest("SKIP NO-GIT: the commit is not in this checkout")
    return t


def _flags():
    """the body's own compile flags, read from build.sh (the one line `CFLAGS="..."`), with the include folder named."""
    line = [ln for ln in _read(os.path.join(BODY, "build.sh")).split("\n") if ln.startswith("CFLAGS=")][0]
    return line[len('CFLAGS="'):-1].replace("-I$SRCDIR", "-I" + BODY).split()


def region_of(text, mark):
    """the part's one region (BEGIN to END), or None."""
    a, b = text.find("/* %s BEGIN" % mark), text.find("/* %s END */" % mark)
    return text[a:b + len("/* %s END */" % mark)] if a >= 0 and b > a else None


def marked_singles(text, mark=K12):
    return [ln for ln in text.split("\n") if ln.rstrip().endswith("/* %s */" % mark) and "/* %s BEGIN" % mark not in ln]


# ═══════════════════ THE SET 1 TABLE (INFERRED: trained knowledge, uncitable; no table is kept in the repository) ═══════════════════
# The make codes of a PC keyboard in the translated set (the controller's default), by the physical rows; the shell's own codes are the Linux KEY_ numbers by their names (experiment/shell/shell_keys.py). The host cases check that the two agree for every key the shell acts on.
SET1_ROWS = ((0x02, "1234567890-="), (0x10, "qwertyuiop[]"), (0x1E, "asdfghjkl;'`"), (0x2B, "\\zxcvbnm,./"))
SET1_CONTROLS = {"KEY_BACKSPACE": 0x0E, "KEY_ENTER": 0x1C, "KEY_LEFTSHIFT": 0x2A, "KEY_RIGHTSHIFT": 0x36, "KEY_SPACE": 0x39, "KEY_CAPSLOCK": 0x3A}


def set1_of_char():
    out = {" ": SET1_CONTROLS["KEY_SPACE"]}
    for first, row in SET1_ROWS:
        for i, ch in enumerate(row):
            out[ch] = first + i
    return out


def shell_keys():
    """the shell's own table: [(name, code)] for every key it acts on, read from the shell's source."""
    sys.path.insert(0, os.path.join(ROOT, "experiment", "shell"))
    try:
        import shell_keys as sk
    finally:
        sys.path.pop(0)
    return [(n, c, p) for n, c, p, _s in sk.PRINTING] + [(n, c, None) for n, c in sk.CONTROLS]


# ═══════════════════ THE HOST DRIVER: the part's own text, compiled against a made controller ═══════════════════
HARNESS = r"""
#include <stdint.h>
#include <stdio.h>
#include <string.h>
@HANDLE@
static int g_guest_standing = 1;
static struct sh1_p5t_handle g_h;
struct sh1_p5t_handle *sh1_p5t_handle(void) { return &g_h; }
static void serial_puts(const char *s) { fputs(s, stdout); }
static void sh1_p5t_put_dec(uint32_t v) { printf("%u", v); }
static int g_span_ok = 1;
static int span_in_canon(uint64_t a, uint64_t n) { (void)a; (void)n; return g_span_ok; }
static void sh1_s3b_pass(int on) { fputs(on ? "<PASS>" : "</PASS>", stdout); }
uint64_t g_sh1_p5t_hz;
static int g_finished = 0, g_turns = 0, g_halt = 0, g_end_after = 0, g_worker_turn = 0;
static uint32_t g_worker_ev = 0;
/* the made controller: bytes that become available at a made time; the made clock moves by a step at each read of it */
struct fb { uint8_t b; uint8_t aux; uint64_t at; };
static struct fb g_in[64]; static int g_nin = 0, g_inpos = 0;
static int g_fixed = 0; static uint8_t g_fixed_status = 0; static int g_ibf = 0;
static uint64_t g_now = 0, g_step = 7, g_turn_cost = 300;
static uint8_t g_cmd[16]; static int g_ncmd = 0;
static uint64_t g_empty[8192]; static int g_nempty = 0;
static int g_status_reads = 0;
static uint8_t host_inb(uint16_t p) {
    if (p == 0x64) {
        uint8_t st = 0x14;
        g_status_reads++;
        if (g_fixed) { return g_fixed_status; }
        if (g_ibf) { st |= 0x02; }
        if (g_inpos < g_nin && g_in[g_inpos].at <= g_now) { st |= 0x01; if (g_in[g_inpos].aux) { st |= 0x20; } }
        else if (g_nempty < 8192) { g_empty[g_nempty++] = g_now; }
        return st;
    }
    if (p == 0x60) { return g_inpos < g_nin ? g_in[g_inpos++].b : 0; }
    return 0;
}
static void host_outb(uint16_t p, uint8_t v) { if (p == 0x64 && g_ncmd < 16) { g_cmd[g_ncmd++] = v; } }
static uint64_t host_tsc(void) { g_now += g_step; return g_now; }
static void host_pause(void) { g_now += g_step; }
#define SH1_K9_ON 1
#define SH1_K9_HALT() (g_halt++)
#define SH1_K12_ON 1
#define SH1_K12_INB(p) host_inb(p)
#define SH1_K12_OUTB(p, v) host_outb(p, v)
#define SH1_K12_TSC() host_tsc()
#define SH1_K12_PAUSE() host_pause()
uint32_t sh1_k9_dummy_unused;
static void sh1_p5t_finish(struct sh1_p5t_handle *h) { (void)h; g_finished++; }
uint32_t sh1_p5k_hand(uint32_t ev);
static int sh1_p5t_turn(struct sh1_p5t_handle *h) {
    if (!h->alive) { return 0; }
    g_turns++;
    g_now += g_turn_cost;
    if (g_worker_turn != 0 && g_turns == g_worker_turn) { (void)sh1_p5k_hand(g_worker_ev); }
    if (g_end_after != 0 && g_turns >= g_end_after) { h->alive = 0; return 0; }
    return 1;
}
@K9@
#ifndef SH1_K9_ON
#define sh1_k9_keep(c, w) ((void)0)
#endif
@P5K@
@REGION@
static void feed(uint8_t b, uint8_t aux, uint64_t at) { g_in[g_nin].b = b; g_in[g_nin].aux = aux; g_in[g_nin].at = at; g_nin++; }
static void show(uint8_t *buf, uint64_t n) { for (uint64_t i = 0; i + 3 < n; i += 4) { printf(" [%u,%u,%02x]", buf[i] | (buf[i + 1] << 8), buf[i + 2], buf[i + 3]); } printf("\n"); }
static int dispatch(uint64_t a0, uint64_t a1, uint64_t a2, uint64_t *ans) {      /* the two lines of the dispatch, in their order */
    if (sh1_k12_read0(a0, a1, a2, ans)) { return 1; }                              /* SH1_K12_DISPATCH's text, as body.h spells it */
    if (sh1_p5k_read0(a0, a1, a2, ans)) { return 2; }
    return 0;
}
int main(int argc, char **argv) {
    const char *sc = argv[1];
    uint8_t buf[512]; uint64_t ans = 77; int r;
    uint64_t B = (uint64_t)(uintptr_t)buf;
    g_h.alive = 1; g_sh1_p5t_hz = 1000000;
    if (!strcmp(sc, "codes")) {                       /* argv[2..]: codes; each: make, make again, break, in an opened state */
        g_sh1_k12.opened = 1;
        for (int i = 2; i < argc; i++) {
            unsigned c = (unsigned)strtoul(argv[i], 0, 0);
            uint32_t a = sh1_k12_byte(&g_sh1_k12, (uint8_t)c, 0), b = sh1_k12_byte(&g_sh1_k12, (uint8_t)c, 0), d = sh1_k12_byte(&g_sh1_k12, (uint8_t)(c | 0x80u), 0);
            printf("%u %08x %08x %08x\n", c, a, b, d);
        }
    } else if (!strcmp(sc, "bytes")) {                /* argv[2..]: bytes from a fresh state (not opened): the forms each gives */
        for (int i = 2; i < argc; i++) {
            unsigned c = (unsigned)strtoul(argv[i], 0, 0);
            printf("%02x:%08x ", c, sh1_k12_byte(&g_sh1_k12, (uint8_t)c, 0));
        }
        printf("\n");
    } else if (!strcmp(sc, "bytes-usb")) {            /* the same where the worker's ready form stands */
        for (int i = 2; i < argc; i++) {
            unsigned c = (unsigned)strtoul(argv[i], 0, 0);
            printf("%02x:%08x ", c, sh1_k12_byte(&g_sh1_k12, (uint8_t)c, 1));
        }
        printf("\n");
    } else if (!strcmp(sc, "road")) {                 /* argv[2] status, argv[3] hz */
        printf("%u\n", sh1_k12_road((uint8_t)strtoul(argv[2], 0, 0), strtoull(argv[3], 0, 0)));
    } else if (!strcmp(sc, "start")) {                /* argv[2] status (0 = stuck input buffer with status 0x1c), argv[3] hz */
        unsigned st = (unsigned)strtoul(argv[2], 0, 0);
        g_sh1_p5t_hz = strtoull(argv[3], 0, 0);
        if (argc > 4 && !strcmp(argv[4], "ibf")) { g_fixed = 1; g_fixed_status = (uint8_t)(st | 0x02u); }
        else { g_fixed = 1; g_fixed_status = (uint8_t)st; }
        sh1_k12_bringup();
        printf("stands=%u cmds=%d first=%02x gap=%llu\n", g_sh1_k12.stands, g_ncmd, g_ncmd ? g_cmd[0] : 0, (unsigned long long)g_sh1_k12.gap);
    } else if (!strcmp(sc, "press")) {                /* the first press: a release and a stray byte first, then a press, a repeat, the break, the next key */
        g_sh1_k12.stands = 1; g_sh1_k12.gap = 1000;
        feed(0x9E, 0, 0); feed(0xFA, 0, 0); feed(0x1E, 0, 0); feed(0x1E, 0, 10000); feed(0x9E, 0, 20000); feed(0x1F, 0, 30000);
        for (int i = 0; i < 4; i++) {
            r = dispatch(0, B, 64, &ans); printf("read%d r=%d ans=%llu", i, r, (unsigned long long)ans); show(buf, ans);
        }
        printf("keys=%u ready=%u handed=%u pready=%u\n", g_sh1_k12.keys, g_sh1_k12.ready, g_sh1_p5k.handed, g_sh1_p5k.ready);
        sh1_k12_print();
    } else if (!strcmp(sc, "usbfirst")) {             /* the worker's ready form stands: the controller's first press is a letter and no ready form is made */
        g_sh1_k12.stands = 1; g_sh1_k12.gap = 1000;
        g_sh1_p5k.reading = 1; (void)sh1_p5k_hand(0x52000000u); g_sh1_p5k.count = 0; g_sh1_p5k.head = 0; g_sh1_p5k.reading = 0;
        feed(0x1E, 0, 0);
        r = dispatch(0, B, 64, &ans); printf("read r=%d ans=%llu", r, (unsigned long long)ans); show(buf, ans);
        printf("keys=%u ready=%u pready=%u\n", g_sh1_k12.keys, g_sh1_k12.ready, g_sh1_p5k.ready);
    } else if (!strcmp(sc, "workerlate")) {           /* the controller's press opens first; the worker's ready form comes in a turn after: both stand, the worker's counts apart */
        g_sh1_k12.stands = 1; g_sh1_k12.gap = 1000;
        feed(0x1E, 0, 0);
        r = dispatch(0, B, 64, &ans); printf("read1 r=%d", r); show(buf, ans);
        g_worker_turn = 1; g_worker_ev = 0x52000000u; g_turn_cost = 5000;
        feed(0x1F, 0, 20000);
        r = dispatch(0, B, 64, &ans); printf("read2 r=%d", r); show(buf, ans);
        r = dispatch(0, B, 64, &ans); printf("read3 r=%d", r); show(buf, ans);
        printf("keys=%u ready=%u pready=%u handed=%u\n", g_sh1_k12.keys, g_sh1_k12.ready, g_sh1_p5k.ready, g_sh1_p5k.handed);
    } else if (!strcmp(sc, "pace")) {                 /* the poll's pace: no empty read of the status port nearer to the last than the gap; the key comes late */
        g_sh1_k12.stands = 1; g_sh1_k12.gap = 1000; g_sh1_k12.opened = 1;
        feed(0x1E, 0, 50000);
        r = dispatch(0, B, 64, &ans); printf("read r=%d", r); show(buf, ans);
        uint64_t least = ~0ull;
        for (int i = 1; i < g_nempty; i++) { if (g_empty[i] - g_empty[i - 1] < least) { least = g_empty[i] - g_empty[i - 1]; } }
        printf("empty=%d least=%llu gap=%llu turns=%d\n", g_nempty, (unsigned long long)(g_nempty > 1 ? least : 0), (unsigned long long)g_sh1_k12.gap, g_turns);
    } else if (!strcmp(sc, "prefix")) {               /* a pointing device's byte, an E0 pair, an E1 triple, then a key */
        g_sh1_k12.stands = 1; g_sh1_k12.gap = 1; g_sh1_k12.opened = 1;
        feed(0x1E, 1, 0); feed(0xE0, 0, 0); feed(0x48, 0, 0); feed(0xE0, 0, 0); feed(0xC8, 0, 0); feed(0xE1, 0, 0); feed(0x1D, 0, 0); feed(0x45, 0, 0); feed(0x20, 0, 0);
        r = dispatch(0, B, 64, &ans); printf("read r=%d", r); show(buf, ans);
        printf("keys=%u pointer=%u\n", g_sh1_k12.keys, g_sh1_k12.pointer);
    } else if (!strcmp(sc, "guards")) {
        g_sh1_k12.stands = 1; g_sh1_k12.gap = 1000; feed(0x1E, 0, 0);
        r = dispatch(1, B, 64, &ans); printf("fd1 r=%d\n", r);
        g_guest_standing = 0; r = dispatch(0, B, 64, &ans); printf("notstanding r=%d\n", r); g_guest_standing = 1;
        r = dispatch(0, B, 0, &ans); printf("zero r=%d ans=%llu\n", r, (unsigned long long)ans);
        r = dispatch(0, B, 3, &ans); printf("short r=%d ans=%lld\n", r, (long long)ans);
        g_span_ok = 0; r = dispatch(0, B, 64, &ans); printf("span r=%d ans=%lld\n", r, (long long)ans); g_span_ok = 1;
        r = dispatch(0, 0, 64, &ans); printf("null r=%d ans=%lld\n", r, (long long)ans);
        printf("reading=%u\n", g_sh1_p5k.reading);
    } else if (!strcmp(sc, "closed")) {               /* the road does not stand: the read is K9's as built (the box dead: its line and its stop) */
        g_h.alive = 0; sh1_k9_keep(1, "the box did not start");
        r = dispatch(0, B, 64, &ans); printf("\nr=%d halt=%d\n", r, g_halt);
    } else if (!strcmp(sc, "k9case")) {               /* argv[2] case 0..3, argv[3] why; the road stands; the box dead (1), alive (2), or ends in turn 2 (3) */
        int cs = atoi(argv[2]);
        g_sh1_k12.stands = 1; g_sh1_k12.gap = 1000; g_sh1_k12.opened = 1;
        if (cs != 0) { sh1_k9_keep((uint32_t)cs, argv[3]); }
        if (cs == 1) { g_h.alive = 0; }
        if (cs == 3) { g_end_after = 2; }
        feed(0x1E, 0, 40000);
        for (int i = 0; i < 3; i++) {
            r = dispatch(0, B, 64, &ans); printf("\nread%d r=%d", i, r); show(buf, ans);
            feed(0x1F, 0, g_now);
        }
        printf("halt=%d turns=%d alive=%u finished=%d\n", g_halt, g_turns, (unsigned)g_h.alive, g_finished);
    } else if (!strcmp(sc, "fine")) {                 /* the worker's road works, the box lives, no K9 case kept: no line */
        g_sh1_k12.stands = 1; g_sh1_k12.gap = 1000; g_sh1_k12.opened = 1;
        feed(0x1E, 0, 40000);
        r = dispatch(0, B, 64, &ans); printf("\nread r=%d", r); show(buf, ans);
        printf("halt=%d\n", g_halt);
    } else if (!strcmp(sc, "end")) {                  /* the box ended and no key: the read waits on the controller alone and never answers the end of input */
        g_sh1_k12.stands = 1; g_sh1_k12.gap = 1000; g_sh1_k12.opened = 1;
        g_h.alive = 0; sh1_k9_keep(3, "the program ended");
        feed(0x1E, 0, 3000000);
        r = dispatch(0, B, 64, &ans); printf("\nread r=%d ans=%llu", r, (unsigned long long)ans); show(buf, ans);
        printf("finished=%d turns=%d now=%llu\n", g_finished, g_turns, (unsigned long long)g_now);
    } else if (!strcmp(sc, "print")) {
        g_sh1_k12.stands = 1; g_sh1_k12.keys = 5; g_sh1_k12.ready = 1; g_sh1_k12.pointer = 2; sh1_k12_print();
        g_sh1_k12.stands = 0; sh1_k12_print(); printf("(none)\n");
    }
    return 0;
}
"""


def _harness_pieces():
    srv, h = _read(SERVE_C), _read(BODY_H)
    return {"handle": re.search(r"struct sh1_p5t_handle \{.*?\n\};", h, re.S).group(0), "k9": region_of(srv, "sh1_k9"), "p5k": region_of(srv, "sh1_p5k"), "region": region_of(srv, K12)}


class Driver(object):
    """one compiled harness over the part's region (or a scratch edit of it): a name, the pieces, the compile words."""

    def __init__(self, tmp):
        self.tmp = tmp
        self.pieces = _harness_pieces()

    def exe(self, name, region=None, defs=(), k9=True):
        p = dict(self.pieces)
        if region is not None:
            p["region"] = region
        text = HARNESS
        if not k9:
            text = text.replace("#define SH1_K9_ON 1\n", "").replace("@K9@", "")
        for k, v in (("@HANDLE@", p["handle"]), ("@K9@", p["k9"] or ""), ("@P5K@", p["p5k"]), ("@REGION@", p["region"])):
            text = text.replace(k, v)
        src = os.path.join(self.tmp, name + ".c")
        with open(src, "w") as f:
            f.write("#include <stdlib.h>\n" + text)
        out = os.path.join(self.tmp, name)
        r = subprocess.run(["gcc", "-O1", "-Wall", "-Wextra", "-Werror", "-Wno-unused-function", "-Wno-unused-parameter", "-Wno-unused-variable", K15_OFF] + list(defs) + ["-o", out, src], capture_output=True)
        if r.returncode != 0:
            raise AssertionError(r.stderr.decode()[-2500:])
        return out

    @staticmethod
    def run(exe, *args):
        return subprocess.run([exe] + [str(a) for a in args], capture_output=True, timeout=60).stdout.decode()


def _form(word):
    """the four bytes of a form word as (code, value, marker)."""
    return (word & 0xFFFF, (word >> 16) & 0xFF, word >> 24)


# ═══════════════════ THE TEXT CHECKS (pure: each is shown able to fail below) ═══════════════════
def text_problems(serve, body):
    probs = []
    reg = region_of(serve, K12)
    if reg is None:
        return ["serve.c: no sh1_k12 region"]
    if not re.search(r"\n#ifdef SH1_K12_ON\n", reg) or not reg.rstrip().endswith("#endif\n/* sh1_k12 END */"):
        probs.append("serve.c: the region does not stand whole under SH1_K12_ON")
    if not re.search(r"/\* sh1_k12 END \*/\n\n", serve):
        probs.append("serve.c: the region is not followed by one blank line")
    if len(SYS_READ_RE.findall(serve)) != 1:
        probs.append("serve.c: the dispatch's one line does not stand once, right after the case line and before sh1_p5k's")
    if serve.count("SH1_K12_DISPATCH(") != 1:
        probs.append("serve.c: the dispatch macro does not stand once")
    singles = marked_singles(serve)
    wants = (DISPATCH_LINE.strip("\n"), "    sh1_k12_bringup();   /* sh1_k12 */", "    sh1_k12_print();   /* sh1_k12 */")
    if sorted(singles) != sorted(wants):
        probs.append("serve.c: the marked single lines are %r, not %r" % (singles, list(wants)))
    if not re.search(r"    h->cr3 = sh1_p5t_cr3\(\);\n    sh1_k12_bringup\(\);   /\* sh1_k12 \*/\n    box_p5t_start\(", serve):
        probs.append("serve.c: the bring-up's call does not stand after the cr3 line and before box_p5t_start")
    if not re.search(r"    sh1_p5t_finish\(h\);\n    sh1_k12_print\(\);   /\* sh1_k12 \*/\n}\n\nint sh1_p5t_read0", serve):
        probs.append("serve.c: the end line's call does not stand at the end of sh1_p5t_leave")
    for need in ("sh1_s3b_pass(1);", "sh1_s3b_pass(0);", "No USB key can reach the shell: ", "). The computer's own keyboard is read.\\n", "0xAE", "KBD: no keyboard controller answers (its status port reads 0xFF)\\n",
                 "KBD: the body's clock was not measured: the computer's own keyboard is not read\\n", "KBD-KEYS: keys=", " pointer-bytes="):
        if need not in reg:
            probs.append("serve.c: the region does not hold %r" % need)
    if reg.count("SH1_K12_OUTB(") != 2 or reg.count("SH1_K12_OUTB(SH1_K12_PORT_CMD, SH1_K12_ENABLE)") != 1:   # the macro's definition and its ONE use: no other write to the controller
        probs.append("serve.c: the controller is written other than by the one command")
    if "sh1_k9_say(" in reg or "sh1_p5k_put(" in reg or "sh1_p5k_hand(" in reg:
        probs.append("serve.c: the region calls K9's stop or the worker's counters")
    if "static struct sh1_k12 g_sh1_k12;" not in reg:
        probs.append("serve.c: the part's one static is missing")
    if not re.search(r"#if defined\(SHELL_ON_STICK\) && !defined\(PLANT_SH1_K12_OFF\)\n#define SH1_K12_ON 1\n#define SH1_K12_DISPATCH\(a0, a1, a2, ans\) if \(sh1_k12_read0\(a0, a1, a2, ans\)\) \{ break; \}", body):
        probs.append("body.h: SH1_K12_ON does not stand under the stick's word and not under PLANT_SH1_K12_OFF")
    if not re.search(r"#else\n#define SH1_K12_DISPATCH\(a0, a1, a2, ans\)\n#define sh1_k12_bringup\(\) \(\(void\)0\)\n#define sh1_k12_print\(\) \(\(void\)0\)\n#endif\n/\* sh1_k12 END \*/", body):
        probs.append("body.h: the empty forms do not stand under the else")
    return probs


class TestK12TheMarkAndTheCut(unittest.TestCase):
    """the part's guards in the family pin's form: every line it adds stands under its own mark, in pure additions to the start commit's text, and no line of K9's region or of sh1_p5k_read0 changes."""
    FILES = ("serve.c", "body.h")

    def test_the_mark_is_in_the_family_after_k11(self):
        self.assertIn(K12, pin_family.FAMILY)
        self.assertGreater(pin_family.FAMILY.index(K12), pin_family.FAMILY.index("sh1_k9"))

    def test_each_file_cut_of_the_mark_equals_the_start_text_cut_of_it(self):
        for rel in self.FILES:
            r = "src/awigos/body/" + rel
            self.assertEqual(pin_family.beside(_read(os.path.join(ROOT, r)), K12), pin_family.beside(_git_show(r), K12), r)

    def test_no_base_line_of_the_two_files_is_removed_or_changed(self):
        for rel in self.FILES:
            r = "src/awigos/body/" + rel
            old, new = _git_show(r).split("\n"), _read(os.path.join(ROOT, r)).split("\n")
            ops = [op for op in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes() if op[0] != "equal"]
            self.assertTrue(all(op[0] == "insert" for op in ops), "%s: %r" % (rel, [op for op in ops if op[0] != "insert"][:3]))

    def test_k9s_region_and_the_read_of_sh1_p5k_are_the_start_commits_text(self):
        now, then = _read(SERVE_C), _git_show("src/awigos/body/serve.c")
        self.assertEqual(region_of(now, "sh1_k9"), region_of(then, "sh1_k9"))
        pat = r"int sh1_p5k_read0\(.*?\n}\n/\* sh1_p5k END \*/"
        self.assertEqual(re.search(pat, now, re.S).group(0), re.search(pat, then, re.S).group(0))
        self.assertEqual(region_of(now, "sh1_p5k"), region_of(then, "sh1_p5k"))

    def test_the_parts_lines_stand_where_the_design_puts_them(self):
        self.assertEqual(text_problems(_read(SERVE_C), _read(BODY_H)), [])

    def test_the_text_check_can_fail(self):
        serve, body = _read(SERVE_C), _read(BODY_H)
        for what, bad in (("the dispatch line moved after sh1_p5k's", serve.replace(DISPATCH_LINE, "")),
                          ("a second write to the controller", serve.replace("SH1_K12_OUTB(SH1_K12_PORT_CMD, SH1_K12_ENABLE)", "SH1_K12_OUTB(SH1_K12_PORT_CMD, SH1_K12_ENABLE); SH1_K12_OUTB(SH1_K12_PORT_CMD, 0xA7u)")),
                          ("the bring-up's call missing", serve.replace("    sh1_k12_bringup();   /* sh1_k12 */\n", "")),
                          ("the region's end under no word", serve.replace("#endif\n/* sh1_k12 END */", "/* sh1_k12 END */"))):
            self.assertNotEqual(text_problems(bad, body), [], what)
        self.assertNotEqual(text_problems(serve, body.replace("#define SH1_K12_ON 1", "#define SH1_K12_ON 0")), [])


# ═══════════════════ THE HOST CASES: the part's own text driven against a made controller ═══════════════════
class TestK12TheDriver(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        if not shutil.which("gcc"):
            raise unittest.SkipTest("SKIP NO-TOOLS: a host compiler is needed")
        cls.tmp = tempfile.mkdtemp(prefix="k12-drv-")
        cls.d = Driver(cls.tmp)
        cls.good = cls.d.exe("good")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def run_sc(self, *args, exe=None):
        return Driver.run(exe or self.good, *args)

    # (1) THE CODES
    def test_1_each_code_of_the_shell_gives_the_worker_roads_form_for_a_make_a_repeat_and_a_break(self):
        keys = shell_keys()
        table = set1_of_char()
        for name, code, plain in keys:                       # the shell's own code by its name equals the make code of the same physical key
            want = SET1_CONTROLS[name] if plain is None or name in SET1_CONTROLS else table[plain]
            self.assertEqual(code, want, name)
        out = self.run_sc("codes", *[c for _n, c, _p in keys]).strip().split("\n")
        self.assertEqual(len(out), len(keys))
        for (name, code, _p), line in zip(keys, out):
            c, a, b, d = line.split()
            self.assertEqual(int(c), code)
            self.assertEqual((_form(int(a, 16)), _form(int(b, 16)), _form(int(d, 16))), ((code, 1, 0x4B), (code, 2, 0x4B), (code, 0, 0x4B)), name)

    def test_1_a_prefixed_code_a_pointing_devices_byte_and_a_stray_byte_make_no_form(self):
        out = self.run_sc("prefix").split("\n")
        self.assertEqual(out[0], "read r=1 [32,1,4b]", "only the key after the dropped bytes is a form (0x20 is the code 32)")
        self.assertEqual(out[1], "keys=1 pointer=1")
        stray = self.run_sc("bytes", "0x00", "0xFA", "0xFF", "0x59", "0xD9", "0xAB").split()
        self.assertEqual(len(stray), 6)
        self.assertEqual([w.split(":")[1] for w in stray], ["00000000"] * 6, "a stray byte, a code above 0x58 and a release before any press make no form")
        first = self.run_sc("bytes", "0x9E", "0x2A", "0x1E").split()
        self.assertEqual([w.split(":")[1] for w in first[:2]], ["00000000", "52000000"], "a release opens nothing; the first make code gives the ready form")
        self.assertEqual(_form(int(first[2].split(":")[1], 16)), (30, 1, 0x4B), "after the opening press a key is a key")

    # (2) THE ROAD
    def test_2_the_road_stands_only_where_the_status_answers_and_the_clock_rate_was_measured(self):
        for st, hz, want in ((0xFF, 1000000, "0"), (0x1C, 0, "0"), (0xFF, 0, "0"), (0x1C, 1000000, "1"), (0x00, 5, "1"), (0xFE, 5, "1")):
            self.assertEqual(self.run_sc("road", st, hz).strip(), want, (st, hz))

    def test_2_the_bring_up_writes_the_one_command_only_where_the_road_stands_and_says_which_in_one_line(self):
        o = self.run_sc("start", 0x1C, 2000000000).split("\n")
        self.assertEqual(o[0], "KBD: the keyboard controller answers (status 0x1c; its keyboard interface turned on): a key on the computer's own keyboard opens the shell's road")
        self.assertEqual(o[1], "stands=1 cmds=1 first=ae gap=2000000")
        o = self.run_sc("start", 0xFF, 2000000000).split("\n")
        self.assertEqual(o[0], "KBD: no keyboard controller answers (its status port reads 0xFF)")
        self.assertEqual(o[1], "stands=0 cmds=0 first=00 gap=0")
        o = self.run_sc("start", 0x1C, 0).split("\n")
        self.assertEqual(o[0], "KBD: the body's clock was not measured: the computer's own keyboard is not read")
        self.assertEqual(o[1], "stands=0 cmds=0 first=00 gap=0")
        o = self.run_sc("start", 0x1C, 2000000000, "ibf").split("\n")
        self.assertIn("its input buffer stayed full, so its keyboard interface was left as found", o[0])
        self.assertEqual(o[1], "stands=1 cmds=0 first=00 gap=2000000", "the command is not written into a full input buffer; the road stands")

    def test_2_the_ready_form_is_handed_at_the_first_make_code_only_once_and_a_release_or_a_stray_byte_opens_nothing(self):
        o = self.run_sc("press").split("\n")
        self.assertEqual(o[0], "read0 r=1 ans=4 [0,0,52]", "the release and the stray byte open nothing; the press gives the ready form and no letter")
        self.assertEqual(o[1], "read1 r=1 ans=4 [30,2,4b]", "the opening key seen again before its break is a repeat")
        self.assertEqual(o[2], "read2 r=1 ans=4 [30,0,4b]")
        self.assertEqual(o[3], "read3 r=1 ans=4 [31,1,4b]")
        self.assertEqual(o[4], "keys=3 ready=1 handed=0 pready=0", "the worker's counts stay the worker's alone")
        self.assertEqual(o[5], "KBD-KEYS: keys=3 ready=1 pointer-bytes=0")

    def test_2_where_the_workers_ready_form_stands_already_the_first_press_is_a_letter(self):
        o = self.run_sc("usbfirst").split("\n")
        self.assertEqual(o[0], "read r=1 ans=4 [30,1,4b]")
        self.assertEqual(o[1], "keys=1 ready=0 pready=1")

    def test_2_a_second_ready_form_is_made_nothing_of_and_a_key_from_either_road_is_a_key(self):
        o = self.run_sc("workerlate").split("\n")
        self.assertEqual(o[0], "read1 r=1 [0,0,52]")
        self.assertEqual(o[1], "read2 r=1 [0,0,52]", "the worker's ready form stands in the queue beside this part's; the shell makes nothing of a second")
        self.assertEqual(o[2], "read3 r=1 [31,1,4b]", "a key from the controller after the worker's ready form is a key")
        self.assertEqual(o[3], "keys=1 ready=1 pready=1 handed=0")

    def test_2_the_guards_of_the_workers_read_are_kept(self):
        o = self.run_sc("guards").split("\n")
        self.assertEqual(o, ["fd1 r=0", "notstanding r=0", "zero r=1 ans=0", "short r=1 ans=-22", "span r=1 ans=-14", "null r=1 ans=-14", "reading=0", ""])

    def test_2_where_the_road_does_not_stand_the_read_is_k9s_as_built_its_line_and_its_stop(self):
        o = self.run_sc("closed")
        self.assertIn("<PASS>No key can reach the shell: the box did not start (the box did not start).\n</PASS>", o)
        self.assertTrue(o.rstrip().endswith("r=0 halt=1"), o)

    # (3) K9 RE-READ
    def test_3_where_the_usb_road_fails_the_line_stands_once_in_archis_words_and_the_shell_goes_on(self):
        words = {1: "the box did not start", 2: "no USB controller answers", 3: "the worker ended"}
        for cs, why in ((1, "VMX is not offered by this CPU"), (2, "no USB controller on bus 0"), (3, "no guest exit for the stop window")):
            o = self.run_sc("k9case", cs, why)
            line = "<PASS>No USB key can reach the shell: %s (%s). The computer's own keyboard is read.\n</PASS>" % (words[cs], why)
            self.assertEqual(o.count(line), 1, (cs, o))
            self.assertEqual(o.count("No USB key"), 1, "once, over three reads")
            self.assertNotIn("No key can reach the shell", o, "K9's stop never runs where this road stands")
            self.assertIn("halt=0 ", o, "no stop")
            self.assertEqual(o.count("[30,1,4b]"), 1, "the shell goes on: the key after the line is taken")
            self.assertEqual((o.count("[31,1,4b]"), o.count("[31,2,4b]")), (1, 1), "and the keys after it (the second of one key is a repeat)")

    def test_3_where_no_case_was_kept_the_place_gives_it_as_k9s_say_does(self):
        o = self.run_sc("k9case", 0, "")
        self.assertEqual(o.count("No USB key can reach the shell: "), 0, "the box lives, the worker's road is as it was: no line")
        self.assertEqual(self.run_sc("fine").count("No USB key"), 0)

    def test_3_the_line_is_not_written_where_k9_is_not_built(self):
        exe = self.d.exe("nok9", k9=False)
        o = self.run_sc("fine", exe=exe)
        self.assertNotIn("No USB key", o)
        self.assertIn("[30,1,4b]", o)

    # (4) THE PACE AND THE END OF INPUT
    def test_4_the_status_port_is_not_read_nearer_than_one_milliseconds_count_apart(self):
        o = self.run_sc("pace").split("\n")
        self.assertTrue(o[0].startswith("read r=1 [30,1,4b]"), o[0])
        e, least, gap = re.search(r"empty=(\d+) least=(\d+) gap=(\d+) turns=(\d+)", o[1]).groups()[:3]
        self.assertGreater(int(e), 3, "the poll ran more than a few times before the key")
        self.assertGreaterEqual(int(least), int(gap))

    def test_4_the_read_never_answers_the_end_of_input_where_the_box_has_ended(self):
        o = self.run_sc("end")
        self.assertIn("read r=1 ans=4 [30,1,4b]", o)
        self.assertIn("finished=0 turns=0", o)
        self.assertNotIn("No key can reach", o)

    def test_4_the_end_line_counts_and_prints_only_where_the_road_stands(self):
        self.assertEqual(self.run_sc("print"), "KBD-KEYS: keys=5 ready=1 pointer-bytes=2\n(none)\n")

    # (5) THE PLANTS: a scratch copy of the part's text, each shown red, then the real text green again
    def plant(self, old, new, scenario, *args):
        reg = self.d.pieces["region"]
        self.assertEqual(reg.count(old), 1, old)
        exe = self.d.exe("plant", region=reg.replace(old, new))
        return self.run_sc(*((scenario,) + args), exe=exe)

    def test_the_plant_repeat_rule_left_out_reds_the_codes_case(self):
        keys = shell_keys()
        out = self.plant("(again != 0 ? 2u : 1u)", "1u", "codes", *[c for _n, c, _p in keys[:3]]).strip().split("\n")
        c, a, b, d = out[0].split()
        self.assertEqual(_form(int(b, 16)), (int(c), 1, 0x4B), "a held key gives a letter per repeat")
        good = self.run_sc("codes", *[c for _n, c, _p in keys[:3]]).strip().split("\n")[0].split()
        self.assertEqual(_form(int(good[2], 16))[1], 2)

    def test_the_plant_the_ff_rule_left_out_reds_the_road_case(self):
        self.assertEqual(self.plant("(status != 0xFFu && hz != 0)", "(hz != 0)", "road", 0xFF, 1000000).strip(), "1", "a road opened on no controller")
        self.assertEqual(self.run_sc("road", 0xFF, 1000000).strip(), "0")

    def test_the_plant_the_pace_left_out_reds_the_pace_case(self):
        o = self.plant("if (now >= s->next) {", "if (1) {", "pace").split("\n")
        least, gap = [int(x) for x in re.search(r"least=(\d+) gap=(\d+)", o[1]).groups()]
        self.assertLess(least, gap, "a poll at the loop's own speed")

    def test_the_plant_the_end_of_input_answered_reds_the_end_case(self):
        o = self.plant("        } else { SH1_K12_PAUSE(); }", "        } else { break; }", "end")
        self.assertNotIn("[30,1,4b]", o)

    def test_the_plant_the_first_press_a_letter_reds_the_press_case(self):
        o = self.plant("if (usb_open == 0) { return (uint32_t)SH1_P5K_READY_MARK << 24; }", "", "press").split("\n")
        self.assertNotEqual(o[0], "read0 r=1 ans=4 [0,0,52]")


# ═══════════════════ THE OBJECTS ═══════════════════
class TestK12TheObjects(unittest.TestCase):
    """A2 (5): under PLANT_SH1_K12_OFF every object of the body equals the start commit's, byte for byte; without the word the stick's serve.o differs and every other build's equals."""
    FORMS = {"plain": (), "ledger": ("-DPROVER_PRESENT", "-DDYNAMIC_FLOOR", "-DINTERP_FLOOR", "-DGATE_ON_BODY", "-DLEDGER_ON_BODY", '-DSEALED_IMG_SHA256HEX="00"'), "stick": ("-DSHELL_ON_STICK",)}

    @classmethod
    def setUpClass(cls):
        if not (shutil.which("gcc") and shutil.which("git") and shutil.which("tar")):
            raise unittest.SkipTest("SKIP NO-TOOLS")
        cls.tmp = tempfile.mkdtemp(prefix="k12-obj-")
        cls.then = os.path.join(cls.tmp, "then")
        cls.now = os.path.join(cls.tmp, "now")
        os.makedirs(cls.then)
        r = subprocess.run("git -C %s archive %s src/awigos/body | tar -x -C %s" % (ROOT, K12_START, cls.then), shell=True, capture_output=True)
        if r.returncode != 0:
            shutil.rmtree(cls.tmp, ignore_errors=True)
            raise unittest.SkipTest("SKIP NO-GIT: the start commit is not in this checkout")
        shutil.copytree(BODY, os.path.join(cls.now, "src", "awigos", "body"), ignore=shutil.ignore_patterns("__pycache__"))
        cls.then = os.path.join(cls.then, "src", "awigos", "body")
        cls.now = os.path.join(cls.now, "src", "awigos", "body")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def cc(self, d, unit, form, extra=()):
        flags = [w for w in _flags() if not w.startswith("-I")] + ["-I."]
        out = os.path.join(self.tmp, "%s-%s-%s-%s.o" % (os.path.basename(os.path.dirname(os.path.dirname(os.path.dirname(d)))), unit, form, abs(hash(extra))))
        r = subprocess.run(["gcc"] + flags + list(self.FORMS[form]) + list(extra) + ["-c", unit + ".c", "-o", out], cwd=d, capture_output=True, timeout=300)
        self.assertEqual(r.returncode, 0, r.stderr.decode()[-1500:])
        return open(out, "rb").read()

    def test_with_the_lab_word_every_object_of_every_form_equals_the_start_commits(self):
        # every unit of the body whose own text is the start commit's (a unit another part has edited since is that part's to compare; serve.c is this part's and always stands); body.h is the part's, so every unit includes it
        units = [f[:-2] for f in sorted(os.listdir(self.now)) if f.endswith(".c") and (f == "serve.c" or _read(os.path.join(self.now, f)) == _read(os.path.join(self.then, f)))]
        self.assertIn("serve", units)
        self.assertGreaterEqual(len(units), 5)
        for unit in units:
            for form in self.FORMS:
                self.assertEqual(self.cc(self.then, unit, form), self.cc(self.now, unit, form, (K12_OFF, K14_OFF)), "%s %s" % (unit, form))

    def test_the_stick_object_differs_without_the_word_and_every_other_form_is_equal_to_the_start_commits(self):
        self.assertNotEqual(self.cc(self.then, "serve", "stick"), self.cc(self.now, "serve", "stick"))
        for form in ("plain", "ledger"):
            self.assertEqual(self.cc(self.then, "serve", form), self.cc(self.now, "serve", form, (K14_OFF,)), form)


# ═══════════════════ THE LAB BOOTS' VERDICT (pure: each check is shown able to fail below) ═══════════════════
KBD_START = re.compile(r"^KBD: the keyboard controller answers \(status 0x[0-9a-f]{2}; command byte 0x[0-9a-f]{2}; translation (on|off, turned on, read back 0x[0-9a-f]{2}); its keyboard interface turned on; the keyboard's scan turned on, answer 0xfa; emptied \d+\): a key on the computer's own keyboard opens the shell's road$")      # SH1-K15: the found parts stand inside the brackets
KBD_NONE = "KBD: no keyboard controller answers (its status port reads 0xFF)"
KBD_KEYS = re.compile(r"^KBD-KEYS: keys=(\d+) ready=([01]) pointer-bytes=(\d+)$")
K12_LINE = re.compile(r"^No USB key can reach the shell: (.*) \((.*)\)\. The computer's own keyboard is read\.$")
CTRL_NO_KBD = "-device nec-usb-xhci,msix=off"      # the stick's own controller, and no USB keyboard on it


def lines_of(serial):
    return serial.replace("\r", "").split("\n")


def start_line_problems(serial, want_answers):
    """the body's one start line: exactly one 'KBD: ' line before the handover, naming whether the controller answers."""
    ls = lines_of(serial)
    h = [i for i, ln in enumerate(ls) if ln.startswith("FLOOR3C-HANDOVER:")]
    k = [i for i, ln in enumerate(ls) if ln.startswith("KBD: ")]
    if len(k) != 1 or len(h) != 1 or k[0] > h[0]:
        return ["the 'KBD: ' line does not stand once before the handover: %r" % [ls[i][:100] for i in k]]
    ok = bool(KBD_START.match(ls[k[0]])) if want_answers else ls[k[0]] == KBD_NONE
    return [] if ok else ["the start line is %r, not the one for a controller that %s" % (ls[k[0]], "answers" if want_answers else "does not answer")]


def end_line_problems(serial, want_keys_at_least, want_ready):
    """the part's end line: once, its counts read (keys at least the typed count; ready as wanted), where the road stands."""
    m = [KBD_KEYS.match(ln) for ln in lines_of(serial) if ln.startswith("KBD-KEYS:")]
    if len(m) != 1 or m[0] is None:
        return ["the 'KBD-KEYS: ' line does not stand once, whole"]
    keys, ready = int(m[0].group(1)), int(m[0].group(2))
    probs = []
    if keys < want_keys_at_least:
        probs.append("KBD-KEYS holds %d keys, fewer than the %d the controller must have given" % (keys, want_keys_at_least))
    if want_ready is not None and ready != want_ready:
        probs.append("KBD-KEYS ready=%d, not %d" % (ready, want_ready))
    return probs


def no_road_problems(serial):
    """a boot where the road is closed prints no end line and no line of this part's failure words."""
    s = serial.replace("\r", "")
    return [w for w in ("KBD-KEYS:", "No USB key can reach the shell") if w in s]


def _t3():
    import test_awigos_sw6_t3_the_stick_writes_an_act_and_reads_it_back as m
    return m


def _s3b():
    import test_awigos_sh1_s3b_the_shell_as_the_bodys_one_program_on_the_stick as m
    return m


def sender_wake():
    """T3's sender with one more act: at the first sight of the handover it presses the left shift once (the press that opens the road: no USB keyboard gives the shell's ready form); every other line of it is T3's."""
    t = _t3().SENDER_PY
    a = '    a = after_handover(text())\n    if a is not None:\n        mark("handover")\n'
    b = 'stage, err, paged, act_at = "prompt", None, 0, 0\n'
    assert t.count(a) == 1 and t.count(b) == 1, "T3's sender changed: this part's wake no longer finds its place"
    return t.replace(b, "woke = [False]\n" + b).replace(a, a + '        if not woke[0]:\n            woke[0] = True\n            time.sleep(2.0)\n            press("shift")\n            mark("woke")\n')


def _boot(tag, cpu, ctrl, sender, until=None, settle=0):
    s3b, t3 = _s3b(), _t3()
    res = s3b.make_stick("k12")      # ONE stick over one commit for every boot of the part: the boots differ in the machine and the keys, not in the image
    saved = (s3b.CTRL, s3b.SENDER_PY)
    s3b.CTRL, s3b.SENDER_PY = ctrl, sender
    try:
        b = s3b._boot_stick("%s/probe.img" % res["gdir"], tag, s3b.BOOT_BASE_S, sender_sock=until is None, cpu=cpu, until=until, settle=settle)
    finally:
        s3b.CTRL, s3b.SENDER_PY = saved
    return res, b


def _t3_problems(res, b):
    t3, s3b = _t3(), _s3b()
    return t3.boot_problems(b["serial"], t3._host_sitting(), t3._base_serial(), s3b._worker_sha(res), ended=b["ended"])


def _guest_window(name):
    def deco(cls):
        @classmethod
        def setUpClass(c):
            sel = os.environ.get("AWIGOS_K12_CLASSES")
            if sel is not None and name not in [x.strip() for x in sel.split(",")]:
                raise unittest.SkipTest("not in this window (AWIGOS_K12_CLASSES)")
            s3b = _s3b()
            s3b._p2i()._require_guest()
            s3b._mem_wait()
        cls.setUpClass = setUpClass
        return cls
    return deco


def _evid(b, tag):
    evid = os.environ.get("AWIGOS_K12_EVID")
    if evid:
        os.makedirs(evid, exist_ok=True)
        with open(os.path.join(evid, "serial-%s.txt" % tag), "w") as f:
            f.write("# boot %s: ended=%s elapsed=%.1f s sent %s\n" % (tag, b["ended"], b["elapsed"], b["sent"]))
            f.write(b["serial"])


class TestK12TheVerdictsCanFail(unittest.TestCase):
    SER = "BODY\nFLOOR3C-BESIDE: OK\n%s\nBOX-LOAD: x\nFLOOR3C-HANDOVER: entry=0x1 ld_base=0x2\nshell\nSITTING-HELD: lines=0x1 bytes=0x1\nBOX-TURNS: turns=4\nBOX-KEYS: keys-handed=0 keys-dropped=0 ready=1\n%s"
    ANS = "KBD: the keyboard controller answers (status 0x1c; command byte 0x45; translation on; its keyboard interface turned on; the keyboard's scan turned on, answer 0xfa; emptied 0): a key on the computer's own keyboard opens the shell's road"

    def test_the_start_line_verdict(self):
        self.assertEqual(start_line_problems(self.SER % (self.ANS, ""), True), [])
        self.assertEqual(start_line_problems(self.SER % (KBD_NONE, ""), False), [])
        self.assertNotEqual(start_line_problems(self.SER % (self.ANS, ""), False), [], "says answers where the controller is off")
        self.assertNotEqual(start_line_problems(self.SER % (KBD_NONE, ""), True), [])
        self.assertNotEqual(start_line_problems(self.SER % (self.ANS + "\n" + self.ANS, ""), True), [], "twice")
        self.assertNotEqual(start_line_problems((self.SER % (self.ANS, "")).replace("KBD: the", "KBD:  the"), True), [])
        self.assertNotEqual(start_line_problems((self.SER % ("x", "")), True), [], "no line")

    def test_the_end_line_verdict(self):
        end = "KBD-KEYS: keys=30 ready=1 pointer-bytes=0\n"
        self.assertEqual(end_line_problems(self.SER % (self.ANS, end), 25, 1), [])
        self.assertNotEqual(end_line_problems(self.SER % (self.ANS, end), 31, 1), [], "fewer keys than typed")
        self.assertNotEqual(end_line_problems(self.SER % (self.ANS, end), 25, 0), [], "the ready form")
        self.assertNotEqual(end_line_problems(self.SER % (self.ANS, ""), 0, 1), [], "no line")
        self.assertNotEqual(end_line_problems(self.SER % (self.ANS, end + end), 0, 1), [], "twice")

    def test_the_closed_road_verdict(self):
        self.assertEqual(no_road_problems(self.SER % (KBD_NONE, "")), [])
        self.assertNotEqual(no_road_problems(self.SER % (KBD_NONE, "KBD-KEYS: keys=0 ready=0 pointer-bytes=0\n")), [])

    def test_the_wake_sender_is_t3s_with_one_act_more(self):
        w, t = sender_wake(), _t3().SENDER_PY
        self.assertIn('press("shift")', w)
        self.assertEqual(len(w.split("\n")) - len(t.split("\n")), 6)
        compile(w, "sender", "exec")


@_guest_window("nokbd")
class TestTheStickBootsWithNoUsbKeyboard(unittest.TestCase):
    """A2 (6): a stick boot with NO USB keyboard (the stick's own controller alone): the shell's road opens at the first press on the controller's keyboard; SW6-T3's act typed through this road, allowed, written, stored and read back equal."""

    def test_6_the_act_typed_through_the_computers_own_keyboard_is_stored_and_read_back_equal(self):
        t3 = _t3()
        res, b = _boot("k12a", "-cpu host", CTRL_NO_KBD, sender_wake())
        _evid(b, "k12a")
        probs = _t3_problems(res, b) + start_line_problems(b["serial"], True) + end_line_problems(b["serial"], len(t3.keys_of(t3.ACT)) + len(t3.keys_of(t3.END_WORD)), 1)
        self.assertEqual(probs, [])


@_guest_window("both")
class TestTheStickBootsWithBothRoads(unittest.TestCase):
    """A2 (7): the default machine and a USB keyboard: every key taken, none twice (the span equals the host sitting line for line), the start line, the end line where the road stands."""

    def test_7_every_key_is_taken_and_none_twice(self):
        res, b = _boot("k12b", "-cpu host", _s3b().CTRL, _t3().SENDER_PY)
        _evid(b, "k12b")
        self.assertEqual(_t3_problems(res, b) + start_line_problems(b["serial"], True) + end_line_problems(b["serial"], 0, None), [])


@_guest_window("closed")
class TestTheStickBootsWhereTheControllerDoesNotAnswer(unittest.TestCase):
    """A2 (8): the machine's own controller off ('i8042=off'): the start line says so, the road stays closed (no end line, no line of this part), and K9's line stands where its case holds."""

    def test_8_the_road_stays_closed_and_the_boot_is_the_green_boots(self):
        res, b = _boot("k12c", MACHINE_OFF + " -cpu host", _s3b().CTRL, _t3().SENDER_PY)
        _evid(b, "k12c")
        self.assertEqual(_t3_problems(res, b) + start_line_problems(b["serial"], False) + no_road_problems(b["serial"]), [])

    def test_8_k9s_line_and_stop_stand_where_its_case_holds(self):
        s3b = _s3b()
        res, b = _boot("k12d", MACHINE_OFF + " -cpu host,-vmx", s3b.CTRL, s3b.SENDER_PY, until=s3b.K9_HEAD, settle=60)
        _evid(b, "k12d")
        self.assertEqual(b["ended"], "marker", "K9's line did not come")
        self.assertEqual(s3b.k9_boot_problems(b["serial"], s3b._host_sitting(), s3b.K9_CASE[1], "VMX is not offered by this CPU") + start_line_problems(b["serial"], False) + no_road_problems(b["serial"]), [])


@_guest_window("reread")
class TestTheStickBootsWhereTheUsbRoadFailsAndTheKeyboardIsRead(unittest.TestCase):
    """SH1-K9 re-read (archi (e)), in the lab: no VMX (the box does not start) and no USB keyboard: ONE line in archi's words under the shell's first lines, no stop, and the shell goes on to read the act typed on the controller's keyboard."""

    def test_the_line_stands_once_and_the_shell_goes_on(self):
        t3 = _t3()
        res, b = _boot("k12e", "-cpu host,-vmx", CTRL_NO_KBD, sender_wake())
        _evid(b, "k12e")
        ls = lines_of(b["serial"])
        at = [i for i, ln in enumerate(ls) if K12_LINE.match(ln)]
        self.assertEqual(len(at), 1, "the line stands once")
        m = K12_LINE.match(ls[at[0]])
        self.assertEqual((m.group(1), m.group(2)), ("the box did not start", "VMX is not offered by this CPU"))
        self.assertNotIn("No key can reach the shell", b["serial"], "K9's stop never ran")
        self.assertEqual(start_line_problems(b["serial"], True), [])
        self.assertEqual(t3.stored_problems(b["serial"]), [], "the shell went on and the act was stored")


def tearDownModule():
    s3b = sys.modules.get("test_awigos_sh1_s3b_the_shell_as_the_bodys_one_program_on_the_stick")
    if s3b is not None and (s3b._FACT or s3b._BOOTS):
        s3b.tearDownModule()


if __name__ == "__main__":
    unittest.main()

