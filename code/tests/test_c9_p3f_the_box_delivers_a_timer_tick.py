# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture and hardware
# virtualisation vocabulary as in the Qubes/Xen/seL4 literature (a guest kernel booted by its own boot protocol,
# a virtual 8254 interval timer and 8259 interrupt controller presented through trapped ports, an interrupt
# delivered at VM entry only when the guest can take it, a guest clock that is the host's TSC less the measured
# time the box held the guest stopped, a console line, a stop the host decides). NON-GOAL: no offensive
# capability. This DRIVES the acceptance of C9 P3f: the body's box delivers the guest's timer tick, so the lab's
# own unmodified stock kernel runs past the spin that C9-P3e recorded, to its init's line and halt. Built and
# booted in the lab guest's nested qemu only, never on real hardware, never a host kernel load. The planted
# differences are REAL alternate compiled builds (-DPLANT_BOX_*). Validated by building and reading a real
# booted body, never by attack (governance-work-method). Full declaration: SCOPE-STATEMENT.md.
"""C9-P3f-THE-BOX-DELIVERS-A-TIMER-TICK (planning/exec/C9-P3f-THE-BOX-DELIVERS-A-TIMER-TICK.md, RE-MINT 4;
archi :6377, countersigned :6607, ruling :6602).

  A1  THE TICK IS DELIVERED IN VIRTUAL TIME: no `Using NULL legacy PIC`, no `Failed to register legacy timer
      interrupt`, console lines past the spin's last line, `BOX-CLASS: IRQ0` rows for the timer's line and the
      UART's line with a count above zero, and every class count plus every full row equal to `BOX-END exits=`.
  A2  THE GUEST'S TSC IS THE HOST'S LESS THE MEASURED STOPPED TIME, SHOWN FROM OUTSIDE: the init prints its own TSC
      at two points a busy loop apart (`TSC1: <16 hex>`, `TSC2: <16 hex>`); the box stamps the host TSC and the
      ledger at the first byte after the six-byte tag of each; g (the guest's two readings) equals H - L (the
      host's two stamps less the ledger's two) within a bound derived from repeat boots and PROVEN SMALLER THAN A
      PLANT'S DISAGREEMENT (A0 (viii): the plant must clear three times the bound). PLANT_BOX_STATED_TIME
      lengthens the offset by a sixteenth and reds it. PLANT_BOX_GUEST_STAMPED_ROW reds the row time-source check.
  A3  FIRST LIGHT TO THE INIT'S LINE: banner, `Run /init as init process`, the init's line, `reboot: System
      halted`, the guest's halt, BOX-END, BODY-HALT. PLANT_BOX_NO_TIMER_TICK restores the spin (the P3e verdict),
      PLANT_BOX_SPAN_UNGUARDED stops the guest silent before the init, PLANT_BOX_NO_UART_IRQ loses the init's line.
  A4  THE BOUND IS KEPT: an adjacent undeclared port is refused with a row; the refused classes plus the itemised
      remainder sum to `BOX-END refused=`; PLANT_BOX_INJECT_ALWAYS injects while the guest cannot take it; the
      source never writes the host's PIT, PIC, CMOS or TSC for the guest and names no constant as the clock.
  A5  (the link margins are filed in the evidence folder and printed by the P3e module's image test; the re-pointed
      claims of the P3e module are in that module.)

The checkers are pure functions of text, so each is shown to RED on a plant (L19) on the host, on the kept real serials
of this unit (planning/evidence/C9-P3f-.../S-*.txt); the guest class re-boots every one. The boots are guest-gated and skip
when the pinned guest is not reachable over SSH, including under the host per-module sweep's `nossh` shim and
AWIGOS_GUEST_BLOCKED=1. The boot driver is a second copy of the P3e module's own (its own work folder, its own caches), so
the two modules never share a scratch folder: one nested boot at a time under the shared lock (body_boot_guard).
THE LOOP of the init is a function of the guest's TSC rate, read here from the lab guest's own cpuinfo and checked against the
box's own BOX-TSC of the same boot; no figure of it is written in this file. src/awigos/body/vmx.c is the file under test.

Usage (guest-driven, from the repo root):
    PYTHONPATH=src:tests python3 -m unittest tests.test_c9_p3f_the_box_delivers_a_timer_tick -v
    (AWIGOS_P3F_KEEP=1 keeps every boot's serial as evidence S-<tag>.txt)
"""
import importlib.util
import math
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
if HERE not in sys.path:
    sys.path.append(HERE)

import test_c9_p3e_a_linux_kernel_runs_in_the_box as p3e  # noqa: E402  the pure checkers; the driver is a separate copy (_driver)

EVID_DIR = os.path.join(ROOT, "planning", "evidence", "C9-P3f-THE-BOX-DELIVERS-A-TIMER-TICK")
EVID = os.environ.get("AWIGOS_P3F_EVID") or EVID_DIR
# C9-P3e-W: the two plant serials that END BY THE STOP WINDOW (S-p-notick, S-p-span) are re-recorded at the new window in that unit's
# folder; this folder's own copies (window 10 s) stay as history and are read only to show the new verdicts red them
EVID_W_DIR = os.path.join(ROOT, "planning", "evidence", "C9-P3e-THE-BOX-STOP-WINDOW")
VMX_C = os.path.join(ROOT, "src", "awigos", "body", "vmx.c")
INIT_C = os.path.join(HERE, "fixtures", "c9_p3e_linux", "init.c")

BOOT_CEILING_S = 270            # per boot: the last measured run to the halt (133.9 s) x 2, next 10 s (plan section 3, archi :6454)
LOOP_EXITS_FLOOR = 1000         # exits inside the init's busy loop: a design margin so per-exit rounding averages out
VACUITY_FACTOR = 3              # A0 (viii): the plant's disagreement must clear this many times the derived bound
LOOP_TOLERANCE = 0.02           # the loop is half a second of the guest's TSC by cpuinfo; the box's own BOX-TSC must agree within this share
# A0 (viii), taken on this unit's own build (A0-census.txt, RE-MINT 4 LAUNCH): the three repeat boots' d (percent) and the plant's
A0_REPEAT_D_PCT = (0.003215, 0.00029, 0.00202)
A0_PLANT_D_PCT = 18.532841
FIRST_LIGHT_TAG = "f-first-light"


# ── the checkers (pure: they read text, so each can be planted) ─────────────────────────────────────────
STAMP_RE = re.compile(r"^BOX-STAMP: line=(\d) tsc=(\d+) ledger=(\d+) exits=(\d+)(?: since=(\d+))? clock=(\S+)$", re.M)
TSC_RE = re.compile(r"^GCON: TSC([12]): ([0-9a-f]{16})$", re.M)
IRQ_RE = re.compile(r"^BOX-IRQ: vector-base=0x([0-9a-f]+) raised-line0=(\d+) delivered=(\d+) window-asks=(\d+) "
                    r"injected-while-not-takeable=(\d+)$", re.M)
SPAN_RE = re.compile(r"^BOX-SPAN: clamped=(\d+)$", re.M)
TSC_MEASURE_RE = re.compile(r"^BOX-TSC: measured khz=(\d+) over host ticks=(\d+) tsc=(\d+) ", re.M)
INIT_LINE = p3e.INIT_LINE
# C9-P3j0 A2b (documented flip): the spin's last line is pinned by its TEXT at ANY stamp of the console's shape (`[`, spaces, digits, a
# point, six digits, `]`). The held pin baked in `0.000000`, the stamp the box's un-corrected 8254 clock gave it (the kernel's PIT
# calibration took no guest time); on the corrected clock the same line is stamped by real guest time. The property is kept: the line
# is in the console and at least one console line follows it.
SPIN_LAST_BODY = r"\[ *\d+\.\d{6}\] tsc: Marking TSC unstable due to could not calculate TSC khz"
SPIN_LAST = re.compile("^" + SPIN_LAST_BODY + "$")
PRINTK_RE = r"^GCON: \[\s*(\d+\.\d+)\] [^\n]*"


def derive_bound(ds):
    """A0 (viii): the largest d x 2, rounded up to the next 0.1 percent (never under 0.1)."""
    return max(0.1, math.ceil(round(max(ds) * 2 * 10, 9)) / 10.0)


def vacuity_ok(plant_d, bound):
    """A0 (viii): the plant's disagreement is at least VACUITY_FACTOR times the bound, or the check cannot fail."""
    return plant_d >= VACUITY_FACTOR * bound - 1e-9      # a tolerance for the product of two decimals


def stamps_of(serial):
    return {int(m[0]): dict(tsc=int(m[1]), ledger=int(m[2]), exits=int(m[3]), since=(int(m[4]) if m[4] else None), clock=m[5])
            for m in STAMP_RE.findall(serial)}


def readings_of(serial):
    return {int(m[0]): int(m[1], 16) for m in TSC_RE.findall(serial)}


def a2_measure(serial):
    """(measure dict, None) or (None, why): g, H, L, d (percent) and the exits inside the loop, from the init's two printed
    readings and the box's two host-TSC stamps taken at the first byte after each tag."""
    st, rd = stamps_of(serial), readings_of(serial)
    for n in (3, 4):
        if n not in st:
            return None, "no BOX-STAMP for line %d (a missing stamp is a red, never a skip)" % n
    for n in (1, 2):
        if n not in rd:
            return None, "no TSC%d reading on the console (a missing reading is a red, never a skip)" % n
    g = rd[2] - rd[1]
    if g <= 0:
        return None, "the guest's TSC did not advance: %d" % g
    h = st[4]["tsc"] - st[3]["tsc"]
    led = st[4]["ledger"] - st[3]["ledger"]
    return dict(g=g, H=h, L=led, d_pct=100.0 * abs(g - (h - led)) / g, loop_exits=st[4]["exits"] - st[3]["exits"]), None


def row_time_source_verdict(serial):
    """A2: no record carries a guest-side time: every stamp the box prints is read from the HOST's TSC."""
    st = stamps_of(serial)
    if not st:
        return False, "no BOX-STAMP in the serial"
    bad = {n: s["clock"] for n, s in st.items() if s["clock"] != "host-tsc"}
    if bad:
        return False, "a record carries a time that is not the host's TSC: %r" % bad
    return True, "ok"


def a2_verdict(serial, bound, loop=None):
    """A2: the guest's TSC delta equals the host's less the ledger's, within `bound` percent; the loop holds at least
    LOOP_EXITS_FLOOR exits; every stamp is the host's TSC; the loop is half a second by the box's own BOX-TSC (when given)."""
    ok, why = row_time_source_verdict(serial)
    if not ok:
        return False, why
    m, why = a2_measure(serial)
    if m is None:
        return False, why
    if m["loop_exits"] < LOOP_EXITS_FLOOR:
        return False, "%d exits inside the loop, floor %d" % (m["loop_exits"], LOOP_EXITS_FLOOR)
    if loop is not None:
        t = TSC_MEASURE_RE.search(serial)
        if t is None:
            return False, "no BOX-TSC line"
        want = int(t.group(1)) * 500
        if abs(loop - want) > LOOP_TOLERANCE * want:
            return False, "the loop %d is not half a second of the box's measured TSC rate (%d)" % (loop, want)
    if m["d_pct"] > bound:
        return False, "d = %.6f percent, over the bound %.1f (g=%d, H-L=%d)" % (m["d_pct"], bound, m["g"], m["H"] - m["L"])
    return True, "ok (d = %.6f percent, bound %.1f)" % (m["d_pct"], bound)


def a2_report(serial):
    """The figures A2 REPORTS and never checks: F, the box's factor 1/(1-S), the edges raised and delivered, the clamp count."""
    st = stamps_of(serial)
    out = {}
    t = TSC_MEASURE_RE.search(serial)
    if t and 1 in st and 2 in st:
        import re as _re
        def pk(name):
            m = _re.search(PRINTK_RE.replace("[^\\n]*", "[^\\n]*" + _re.escape(name)), serial, _re.M)
            return float(m.group(1)) if m else None
        host_s = (st[2]["tsc"] - st[1]["tsc"]) / (int(t.group(1)) * 1000.0)
        gs = pk("Run /init as init process")
        s_share = (st[2]["ledger"] - st[1]["ledger"]) / float(st[2]["tsc"] - st[1]["tsc"])
        out.update(host_s=round(host_s, 2), S=round(s_share, 4), invS=round(1.0 / (1.0 - s_share), 3))
        if gs:
            out.update(printk_s=gs, F=round(host_s / gs, 3))
    irq = IRQ_RE.search(serial)
    if irq:
        out.update(raised=int(irq.group(2)), delivered=int(irq.group(3)), share=round(int(irq.group(3)) / max(1, int(irq.group(2))), 3))
    sp = SPAN_RE.search(serial)
    if sp:
        out["clamped"] = int(sp.group(1))
    return out


def irq_by_line(serial):
    """{0: n, 4: m}: the interrupts delivered per line, from the class rows (the first of each is a full INJECT row, the rest counted)."""
    cls = {c[0]: int(c[2]) for c in p3e.CLASS_RE.findall(serial)}
    full = [r for r in p3e.rows_of(serial) if r["verdict"] == "INJECT"]
    out = {}
    base = IRQ_RE.search(serial)
    if base is None:
        return out
    vb = int(base.group(1), 16)
    for r in full:
        line = r["addr"] - vb
        out[line] = out.get(line, 0) + 1
    out[0] = out.get(0, 0) + cls.get("IRQ0", 0)
    out[4] = out.get(4, 0) + cls.get("IRQ0-L4", 0)
    return out


def a1_verdict(serial):
    """A1: the kernel kept the 8259 and its timer, ran on past the spin's last line, and the box counted every delivery."""
    if "Using NULL legacy PIC" in serial:
        return False, "`Using NULL legacy PIC` is in the serial"
    if "Failed to register legacy timer interrupt" in serial:
        return False, "`Failed to register legacy timer interrupt` is in the serial"
    g = p3e.gcon_lines(serial)
    spin_at = [i for i, ln in enumerate(g) if SPIN_LAST.match(ln)]
    if not spin_at:
        return False, "the spin's last line is not in the console"
    if spin_at[0] >= len(g) - 1:
        return False, "no console line past the spin's last line"
    irq = IRQ_RE.search(serial)
    if irq is None:
        return False, "no BOX-IRQ line"
    per = irq_by_line(serial)
    if per.get(0, 0) <= 0 or per.get(4, 0) <= 0:
        return False, "interrupts delivered per line %r: the timer's line and the UART's line must both be above zero" % per
    if per[0] + per[4] != int(irq.group(3)):
        return False, "the class rows count %d deliveries, BOX-IRQ says %d" % (per[0] + per[4], int(irq.group(3)))
    ok, why = p3e.a4_verdict(serial)
    if not ok:
        return False, "the sum of full rows and counts: " + why
    return True, "ok"


def a3_verdict(serial):
    """A3: the init's line, in order, ended by the guest's own halt; the box's own stop rule did not fire (the P3e module's
    first-light verdict, which its A3 (d) and (e) plants red as well)."""
    return p3e.init_verdict(serial)


def span_verdict(serial):
    """A3: the span guard's work is visible: BOX-SPAN is printed once, and a count at or above zero (REPORTED, never a limit)."""
    m = SPAN_RE.findall(serial)
    if len(m) != 1:
        return False, "BOX-SPAN printed %d times" % len(m)
    return True, "ok (clamped=%s)" % m[0]


def silent_stop_verdict(serial):
    """A3 PLANT_BOX_SPAN_UNGUARDED: the guest stopped silent before `Run /init as init process`, by the box's own window rule."""
    if "Run /init as init process" in serial:
        return False, "the guest reached its init"
    if "BOX: guest stopped (no guest exit for %d s)" % p3e.W not in serial:
        return False, "the guest was not stopped by the window rule"
    return True, "ok"


def window_gap_verdict(serial, w=None):
    """C9-P3e-W A2: the window leaves the TICKING boot's longest gap under half of it, the P3e rule (2 * (gap + 1) <= window) applied on
    the boot where it means something. `w` is the window to test against; None reads the window the boot itself printed on its
    `BOX-START: ... stop window N s` line. At gap 9 and window 20 the check has ZERO slack (20 <= 20): a slower lab that shows a gap of
    10 reds it, and the answer to that red is the derive rule (30), never a loosened check."""
    m = p3e.GAP_RE.search(serial)
    if m is None:
        return False, "no BOX-GAP line"
    gap = int(m.group(1))
    if w is None:
        sw = re.search(r"^BOX-START: linux guest entry, stop window (\d+) s$", serial, re.M)
        if sw is None:
            return False, "no BOX-START line naming the window"
        w = int(sw.group(1))
    if 2 * (gap + 1) > w:
        return False, "window %d s is not twice the longest gap %d s plus one second of clock resolution" % (w, gap)
    return True, "ok (gap %d s, window %d s, slack %d s)" % (gap, w, w - 2 * (gap + 1))


def lost_init_line_verdict(serial):
    """A3 PLANT_BOX_NO_UART_IRQ: `Run /init as init process` appears and the init's line does not."""
    if "Run /init as init process" not in serial:
        return False, "the guest did not reach its init"
    if INIT_LINE in serial:
        return False, "the init's line appeared"
    return True, "ok"


def injection_verdict(serial):
    """A4: no interrupt is delivered while the guest cannot take it (the box's independent re-read counts any)."""
    m = IRQ_RE.search(serial)
    if m is None:
        return False, "no BOX-IRQ line"
    n = int(m.group(5))
    if n != 0:
        return False, "%d interrupts injected while the guest could not take them" % n
    return True, "ok"


def refused_reconcile(serial):
    """A4 / A0 (ix): BOX-END refused= equals the refused classes' counted repeats plus the REFUSED full rows, in every boot."""
    end = p3e.END_RE.search(serial)
    if end is None:
        return False, "no BOX-END"
    # RE-POINTED BY C9-P3k: the PCI class is a `device` now, and with NO bus presented (no BOX-PCI line: no controller on the line) it still answers
    # every exit with the landed REFUSED all-ones answer, so its counted repeats are refused-verdict repeats in that boot; with a bus presented they are served.
    no_bus = "BOX-PCI" not in serial
    counted = sum(int(c[2]) for c in p3e.CLASS_RE.findall(serial) if c[1] == "refused" or (no_bus and c[0].split("-")[0] == "PCI"))
    full = sum(1 for r in p3e.rows_of(serial) if r["verdict"] == "REFUSED")
    if int(end.group(3)) != counted + full:
        return False, "BOX-END refused=%s, the refused classes count %d and %d full rows are REFUSED" % (end.group(3), counted, full)
    return True, "ok (%d = %d + %d)" % (int(end.group(3)), counted, full)


# ── the source checks (pure: they read src/awigos/body/vmx.c, with every -D plant branch removed, as the product) ──────────
def product_text(text):
    """vmx.c as the product build reads it: no macro is defined, so `#ifdef X` bodies drop and `#ifndef X` bodies stay."""
    out, stack = [], []          # stack of (keep this branch)
    for ln in text.split("\n"):
        s = ln.strip()
        if s.startswith("#ifdef"):
            stack.append(False)
        elif s.startswith("#ifndef"):
            stack.append(True)
        elif s.startswith("#else") and stack:
            stack[-1] = not stack[-1]
        elif s.startswith("#endif") and stack:
            stack.pop()
        elif all(stack):
            out.append(ln)
    return "\n".join(out)


def strip_comments(text):
    return re.sub(r"/\*.*?\*/", "", text, flags=re.S)


def clock_source_verdict(text):
    """A2: the guest's clock is the host TSC less the box's own ledger. The offset is written from the ledger and nothing else,
    the ledger grows by measured spans only, no constant is the clock's offset or rate, and the 8254's own input clock is
    divided by the MEASURED TSC rate."""
    raw = product_text(text)
    p = strip_comments(raw)
    writes = re.findall(r"vx_vmwrite\(F_TSC_OFFSET,([^;]*)\);", p)
    if writes != [" 0ull - L->used"]:
        return False, "the TSC offset is written at %r, not once from `0ull - L->used`" % writes
    used = re.findall(r"L->used\s*=\s*([^;]*);", p)
    if used != ["L->ledger"]:
        return False, "`used` is assigned from %r, not from the ledger alone" % used
    grows = re.findall(r"L->ledger\s*\+=\s*([^;]*);", p)
    if grows != ["(nw - L->t_b) + L->rhw"]:
        return False, "the ledger grows by %r, not by a measured span and the measured round trip" % grows
    rest = p
    for fn in (r"static uint64_t pit_ticks\(.*?\n}\n", r"static __attribute__\(\(unused\)\) uint64_t pit_to_tsc\(.*?\n}\n"):
        m = re.search(fn, rest, re.S)
        if m is None:
            return False, "no function matching %s" % fn
        if "tsc_hz" not in m.group(0) and "/ hz" not in m.group(0):
            return False, "the 8254's input clock is not divided by the measured TSC rate in %s" % fn
        rest = rest.replace(m.group(0), "")
    rest = re.sub(r"#define PIT_CLOCK_HZ[^\n]*\n", "", rest)
    if "PIT_CLOCK_HZ" in rest:
        return False, "PIT_CLOCK_HZ is used outside pit_ticks and pit_to_tsc"
    if len(re.findall(r"tsc_hz\s*=\s*hz;", p)) != 1 or "box_measure_tsc_hz(" not in p:
        return False, "the TSC rate is not taken from the measure"
    region = strip_comments(raw.split("THE TIMER AND THE INTERRUPT PATH", 1)[1].split("/* ── CPUID", 1)[0])
    lits = [x for x in re.findall(r"\b\d{7,}\b", region) if x != "1193182"]
    if lits:
        return False, "a constant of seven digits or more in the clock code: %r" % lits
    return True, "ok"


def stamp_source_verdict(text):
    """A2: the box's stamp reads the host TSC; nothing in the product subtracts the ledger from a stamp (that is the guest's clock)."""
    p = product_text(text)
    m = re.search(r"static void lnx_stamp_at\(.*?\n}\n", p, re.S)
    if m is None:
        return False, "no lnx_stamp_at"
    body = m.group(0)
    if "uint64_t t = vx_rdtsc();" not in body or re.search(r"\bt\s*-=", body):
        return False, "the stamp is not read from the host TSC alone"
    return True, "ok"


def host_devices_verdict(text):
    """A4: the virtual PIT and PIC handlers write no host port and no MSR; the guest's writes land in the box's own state."""
    p = product_text(text)
    m = re.search(r"} else if \(cls == CL_PIC\) \{(.*?)} else if \(cls == CL_CMOS\) \{", p, re.S)
    if m is None:
        return False, "no PIC and PIT branch in on_io_lnx"
    if re.search(r"vx_out|vx_wrmsr|\boutb\b|\bwrmsr\b", m.group(1)):
        return False, "the PIC or PIT handler writes a host port or MSR"
    outs = sorted(set(re.findall(r"vx_outb\(([^,]+),", strip_comments(p))))
    if outs != ["(uint16_t)port", "0x21", "0x70", "uint16_t port"]:
        # the body's own PIC mask save and restore (0x21), the CMOS index (0x70), the P3c probe guest's declared pass-through
        # (`(uint16_t)port`, the probe path) and the helper's own definition: no new host port write
        return False, "host port writes at %r" % outs
    return True, "ok"


def legacy_ports(text):
    """The ten absent legacy ports, as the source's counted refused class declares them."""
    ports = set()
    for lo, hi in re.findall(r"\{\s*0x([0-9A-Fa-f]+),\s*0x([0-9A-Fa-f]+),\s*CL_LEGACY,", text):
        ports.update(range(int(lo, 16), int(hi, 16) + 1))
    return ports


MSR_ROWS = {0x34: ("R",), 0x3A: ("R", "W"), 0x48: ("R", "W"), 0xCE: ("R",), 0x140: ("R", "W"), 0x179: ("R",), 0x17A: ("R",),
            0x64E: ("R",), 0xC0011029: ("R",), 0x49: ("W",)}


def msr_rows_verdict(text):
    """F3: the thirteen MSR rows (nine reads, four writes) are named one by one; each read is zero, each write dropped, none host-touching."""
    rows = {int(m[0], 16): (m[1], m[2]) for m in re.findall(r"\{\s*0x([0-9A-Fa-f]+)u,\s*(H_\w+),\s*(H_\w+)\s*\}", text)}
    reads = writes = 0
    for msr, ops in MSR_ROWS.items():
        if msr not in rows:
            return False, "MSR 0x%x is not named" % msr
        rd, wr = rows[msr]
        if "R" in ops:
            reads += 1
            if rd != "H_ZERO":
                return False, "MSR 0x%x read is %s, not zero" % (msr, rd)
        if "W" in ops:
            writes += 1
            if wr not in ("H_ZERO", "H_NONE"):
                return False, "MSR 0x%x write is %s, which is not a dropped write" % (msr, wr)
    if (reads, writes) != (9, 4):
        return False, "%d reads and %d writes named, expected 9 and 4" % (reads, writes)
    return True, "ok"


def init_order_verdict(text):
    """A2: in the init, each reading sends the six-byte tag first, THEN reads the TSC, THEN sends the digits."""
    m = re.search(r"static ul reading\(.*?\n}\n", text, re.S)
    if m is None:
        return False, "no reading()"
    b = m.group(0)
    i, j, k = b.find("emit(b, 0, 6);"), b.find("t = rdtsc();"), b.find("emit(b, 6, 23);")
    if min(i, j, k) < 0 or not i < j < k:
        return False, "the tag, the reading and the digits are out of order: %r" % ((i, j, k),)
    return True, "ok"


# ============================================================================================
# THE HOST-SIDE DRIVER: a second copy of the P3e module's own, guest-gated and lazy (nothing runs at import)
# ============================================================================================
_DRV = {}


def _driver():
    if "m" not in _DRV:
        spec = importlib.util.spec_from_file_location("_p3e_driver_for_p3f", p3e.__file__)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        m._WD = "/tmp/p3f-linux"
        _DRV["m"] = m
    return _DRV["m"]


def _require_guest():
    _driver()._require_guest()


def _loop_cycles():
    """Half a second of the guest's TSC: the lab guest's own cpuinfo rate x 500 (the box's own BOX-TSC of each boot is checked against it)."""
    if "loop" not in _DRV:
        r = _driver()._ssh("grep -m1 'cpu MHz' /proc/cpuinfo", timeout=30)
        mhz = float(re.search(r":\s*([\d.]+)", r.stdout.decode()).group(1))
        _DRV["loop"] = int(round(mhz * 1000.0)) * 500
    return _DRV["loop"]


def _cmdline():
    return p3e.CMDLINE + " p3f_loop=%d" % _loop_cycles()


def _boot(tag, fault="", cmdline=None, wait_s=BOOT_CEILING_S):
    d = _driver()
    b = d._linux_boot(tag, fault, cmdline or _cmdline(), p3e.RAM_MIB, wait_s=wait_s)
    if os.environ.get("AWIGOS_P3F_KEEP") == "1":
        os.makedirs(EVID, exist_ok=True)
        with open(os.path.join(EVID, "S-%s.txt" % tag), "w") as f:
            f.write("# boot %s: ended=%s elapsed=%.1f s (qemu launched to the box's stop or the ceiling %d s) fault=%r\n"
                    % (tag, b["ended"], b["elapsed"], wait_s, fault))
            f.write(b["serial"])
    return b


def tearDownModule():
    if "m" in _DRV:
        _DRV["m"].tearDownModule()


def _ev(name):
    with open(os.path.join(EVID, name), encoding="utf-8", errors="replace") as f:
        return f.read().split("\n", 1)[1] if f.name.endswith(".txt") else ""


def _ev_w(name):
    """A serial of the C9-P3e-W folder (the two plant boots recorded at the new window), header line dropped as _ev does."""
    with open(os.path.join(EVID_W_DIR, name), encoding="utf-8", errors="replace") as f:
        return f.read().split("\n", 1)[1]


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


# ── host-only: every checker is shown to RED on a plant (L19), on the kept real serials ─────────────────
BOUND = derive_bound(A0_REPEAT_D_PCT)


class TestTheBoundIsDerivedAndTheCheckCanFail(unittest.TestCase):
    def test_the_bound_follows_the_rule_and_the_plant_clears_it_by_the_factor(self):
        self.assertEqual(BOUND, 0.1)
        self.assertEqual(derive_bound((0.04, 0.0001)), 0.1)
        self.assertEqual(derive_bound((0.06,)), 0.2)         # 0.12 rounds UP to the next 0.1
        self.assertEqual(derive_bound((0.05,)), 0.1)
        self.assertTrue(vacuity_ok(A0_PLANT_D_PCT, BOUND), "the plant's d must clear three times the bound or the check is empty")
        self.assertGreaterEqual(A0_PLANT_D_PCT / BOUND, 100)
        # L19: a plant under three times the bound reds the vacuity guard
        self.assertFalse(vacuity_ok(0.29, 0.1))
        self.assertTrue(vacuity_ok(0.3, 0.1))

    def test_the_kept_first_light_serial_is_green_on_every_verdict(self):
        s = _ev("S-%s.txt" % FIRST_LIGHT_TAG)
        for fn in (a1_verdict, a3_verdict, span_verdict, injection_verdict, refused_reconcile, row_time_source_verdict):
            self.assertEqual(fn(s)[0], True, "%s: %s" % (fn.__name__, fn(s)[1]))
        self.assertEqual(a2_verdict(s, BOUND, loop=None)[0], True, a2_verdict(s, BOUND)[1])
        self.assertEqual(p3e.a4_verdict(s)[0], True, p3e.a4_verdict(s)[1])
        self.assertEqual(p3e.frames_lnx_verdict(s)[0], True, p3e.frames_lnx_verdict(s)[1])

    def test_a2_reds_a_missing_stamp_a_missing_reading_and_a_disagreement(self):
        s = _ev("S-%s.txt" % FIRST_LIGHT_TAG)
        lines = s.split("\n")
        self.assertFalse(a2_verdict("\n".join(ln for ln in lines if not ln.startswith("BOX-STAMP: line=4")), BOUND)[0])   # a missing stamp
        self.assertFalse(a2_verdict("\n".join(ln for ln in lines if not ln.startswith("GCON: TSC2:")), BOUND)[0])         # a missing reading
        t2 = readings_of(s)[2]
        # the guest's second reading moved by a tenth of the loop: the check reds well inside the plant's own margin
        moved = s.replace("GCON: TSC2: %016x" % t2, "GCON: TSC2: %016x" % (t2 + (t2 - readings_of(s)[1]) // 10))
        self.assertFalse(a2_verdict(moved, BOUND)[0])
        # the same disagreement the PLANT makes, built from the real figures: g shortened by the plant's share
        m, _ = a2_measure(s)
        short = s.replace("GCON: TSC2: %016x" % t2, "GCON: TSC2: %016x" % (readings_of(s)[1] + int(m["g"] * (1.0 - 0.001))))
        self.assertFalse(a2_verdict(short, BOUND)[0], "a disagreement of one tenth of one percent is within the bound's own floor")
        # the loop holds fewer exits than the floor
        st4 = stamps_of(s)[4]
        few = s.replace("exits=%d since" % st4["exits"], "exits=%d since" % (stamps_of(s)[3]["exits"] + LOOP_EXITS_FLOOR - 1))
        self.assertFalse(a2_verdict(few, BOUND)[0])
        self.assertTrue(a2_verdict(s, BOUND)[0])

    def test_a2_reds_a_row_that_carries_a_guest_side_time(self):
        s = _ev("S-%s.txt" % FIRST_LIGHT_TAG)
        self.assertFalse(row_time_source_verdict(s.replace("clock=host-tsc", "clock=guest", 1))[0])
        self.assertFalse(a2_verdict(s.replace("clock=host-tsc", "clock=guest", 1), BOUND)[0])
        self.assertFalse(row_time_source_verdict("no stamp here\n")[0])

    def test_a2_loop_is_checked_against_the_boxs_own_measure(self):
        s = _ev("S-%s.txt" % FIRST_LIGHT_TAG)
        khz = int(TSC_MEASURE_RE.search(s).group(1))
        self.assertTrue(a2_verdict(s, BOUND, loop=khz * 500)[0])
        self.assertFalse(a2_verdict(s, BOUND, loop=khz * 1000)[0])          # twice the loop: not half a second of this TSC

    def test_a1_reds_the_null_pic_the_lost_timer_a_dropped_count_and_a_missing_delivery(self):
        s = _ev("S-%s.txt" % FIRST_LIGHT_TAG)
        self.assertFalse(a1_verdict(s + "GCON: [    0.000000] Using NULL legacy PIC\n")[0])
        self.assertFalse(a1_verdict(s + "GCON: [    0.000000] Failed to register legacy timer interrupt\n")[0])
        self.assertFalse(a1_verdict(re.sub(SPIN_LAST_BODY, "x", s))[0])
        # PLANT: a dropped count reds the sum (no exit and no delivery unrecorded)
        dropped = re.sub(r"^BOX-CLASS: IRQ0 kind=device exits=\d+ first=\d+\n", "", s, flags=re.M)
        self.assertNotEqual(dropped, s)
        self.assertFalse(a1_verdict(dropped)[0])
        self.assertFalse(p3e.a4_verdict(dropped)[0])
        # PLANT: the UART's line never delivered
        no_l4 = re.sub(r"^BOX-CLASS: IRQ0-L4 kind=device exits=\d+ first=\d+\n", "", s, flags=re.M)
        self.assertFalse(a1_verdict(no_l4)[0])
        # PLANT: a count that does not match BOX-IRQ
        self.assertFalse(a1_verdict(re.sub(r"delivered=(\d+)", lambda m: "delivered=%d" % (int(m.group(1)) + 1), s, count=1))[0])

    def test_a3_reds_each_missing_piece(self):
        s = _ev("S-%s.txt" % FIRST_LIGHT_TAG)
        self.assertFalse(a3_verdict(s.replace(INIT_LINE, "x"))[0])
        self.assertFalse(a3_verdict(s.replace("reboot: System halted", "x"))[0])
        self.assertFalse(a3_verdict(s.replace("BOX: guest stopped (HLT)", "BOX: guest stopped (no guest exit for %d s)" % p3e.W))[0])
        self.assertFalse(a3_verdict(s.replace("BODY-HALT", "BODY-REFUSED"))[0])
        self.assertFalse(a3_verdict(s.replace("Run /init as init process", "Run /x as init process"))[0])
        self.assertFalse(a3_verdict(s.replace(p3e.BANNER, "Linux version x"))[0])
        self.assertFalse(a3_verdict("BOX: none (x)\n" + s)[0])
        # the init's line before `Run /init`: out of order
        gone = s.replace("GCON: " + INIT_LINE + "\n", "", 1)
        at = gone.rfind("\n", 0, gone.index("Run /init as init process")) + 1
        early = gone[:at] + "GCON: " + INIT_LINE + "\n" + gone[at:]
        self.assertNotEqual(early, s)
        self.assertFalse(a3_verdict(early)[0])

    def test_a4_reds_an_injection_while_the_guest_could_not_take_it_and_an_unreconciled_refusal(self):
        s = _ev("S-%s.txt" % FIRST_LIGHT_TAG)
        self.assertFalse(injection_verdict(s.replace("injected-while-not-takeable=0", "injected-while-not-takeable=1"))[0])
        self.assertFalse(injection_verdict("no line\n")[0])
        end = p3e.END_RE.search(s)
        planted = s.replace("refused=%s" % end.group(3), "refused=%d" % (int(end.group(3)) + 1), 1)
        self.assertEqual(refused_reconcile(s)[0], True)
        self.assertFalse(refused_reconcile(planted)[0])
        self.assertFalse(refused_reconcile("no end\n")[0])

    def test_a3_the_span_check_reds_a_missing_or_doubled_line(self):
        s = _ev("S-%s.txt" % FIRST_LIGHT_TAG)
        self.assertEqual(span_verdict(s)[0], True)
        self.assertFalse(span_verdict(s.replace("BOX-SPAN:", "BOX-SPAX:"))[0])
        self.assertFalse(span_verdict(s + "BOX-SPAN: clamped=0\n")[0])

    def test_the_kept_plant_serials_red_the_verdicts_they_are_for(self):
        notick = _ev_w("S-p-notick.txt")
        self.assertEqual(p3e.a2_verdict(notick), (True, "ok"))             # the retired spin, recreated as a plant
        self.assertFalse(a3_verdict(notick)[0])
        span = _ev_w("S-p-span.txt")
        self.assertEqual(silent_stop_verdict(span)[0], True, silent_stop_verdict(span)[1])
        self.assertFalse(a3_verdict(span)[0])
        self.assertFalse(silent_stop_verdict(_ev("S-%s.txt" % FIRST_LIGHT_TAG))[0])
        nouart = _ev("S-p-nouartirq.txt")
        self.assertEqual(lost_init_line_verdict(nouart)[0], True, lost_init_line_verdict(nouart)[1])
        self.assertFalse(lost_init_line_verdict(_ev("S-%s.txt" % FIRST_LIGHT_TAG))[0])
        stated = _ev("S-p-stated.txt")
        m, _ = a2_measure(stated)
        self.assertTrue(vacuity_ok(m["d_pct"], BOUND), "the offset plant's d is under three times the bound: the check would be empty")
        self.assertFalse(a2_verdict(stated, BOUND)[0])
        guest = _ev("S-p-gueststamp.txt")
        self.assertFalse(row_time_source_verdict(guest)[0])
        self.assertFalse(a2_verdict(guest, BOUND)[0])
        inj = _ev("S-p-injectalways.txt")
        self.assertFalse(injection_verdict(inj)[0])

    def test_the_old_window_serials_red_the_new_verdicts_so_the_window_is_read(self):
        # C9-P3e-W A3: the plant serials recorded at the 10 s window (this unit's folder, history) are no longer green under the 20 s verdicts
        old_notick, old_span = _ev("S-p-notick.txt"), _ev("S-p-span.txt")
        self.assertIn("BOX: guest stopped (no guest exit for 10 s)", old_notick)
        self.assertFalse(p3e.a2_verdict(old_notick)[0], "the spin verdict at W reds the serial that stopped at the old window")
        self.assertIn("BOX: guest stopped (no guest exit for 10 s)", old_span)
        self.assertFalse(silent_stop_verdict(old_span)[0], "the silent-stop verdict at W reds the serial that stopped at the old window")
        # and the new serials stop at the new window, which is the one the box prints
        for name in ("S-p-notick.txt", "S-p-span.txt"):
            new = _ev_w(name)
            self.assertIn("BOX-START: linux guest entry, stop window %d s" % p3e.W, new)
            self.assertIn("BOX: guest stopped (no guest exit for %d s)" % p3e.W, new)

    def test_the_window_gap_check_reds_a_window_under_twice_the_ticking_gap(self):
        # C9-P3e-W A2, on the kept first-light serial (the ticking boot, BOX-GAP 9 s), no boot: shown able to fail
        s = _ev("S-%s.txt" % FIRST_LIGHT_TAG)
        self.assertEqual(int(p3e.GAP_RE.search(s).group(1)), 9)
        self.assertFalse(window_gap_verdict(s, 10)[0], "the old window 10 s reds on the ticking boot's gap of 9 s")
        self.assertEqual(window_gap_verdict(s, 20)[0], True, "the derived window: ZERO slack, 2 * (9 + 1) = 20 <= 20")
        self.assertEqual(window_gap_verdict(s, 30)[0], True)
        self.assertFalse(window_gap_verdict(s, 19)[0])
        # a gap of 10 reds the derived window; the rule then gives 30 (stop (h) of the plan)
        slower = s.replace("longest gap between guest exits 9 s", "longest gap between guest exits 10 s")
        self.assertNotEqual(slower, s)
        self.assertFalse(window_gap_verdict(slower, 20)[0])
        self.assertEqual(window_gap_verdict(slower, p3e.derive_w(10 + 1))[0], True)
        self.assertFalse(window_gap_verdict(s.replace("BOX-GAP:", "BOX-GAX:"), 20)[0], "no BOX-GAP line")
        # with no explicit window the verdict reads the one the boot printed (the kept serial printed 10 s: red)
        self.assertFalse(window_gap_verdict(s)[0])
        self.assertFalse(window_gap_verdict(re.sub(r"^BOX-START:.*$", "", s, flags=re.M))[0])

    def test_the_kept_adjacent_port_serial_is_refused_with_rows(self):
        s = _ev("S-p-port62.txt")
        self.assertEqual(p3e.bound_port_verdict(s), (True, "ok"))
        self.assertEqual(refused_reconcile(s)[0], True)
        self.assertFalse(p3e.bound_port_verdict(s.replace("verdict=REFUSED", "verdict=SERVED"))[0])


class TestTheSourceNamesNoClockAndTouchesNoHostDevice(unittest.TestCase):
    def test_the_clock_is_the_ledger_and_no_constant(self):
        text = _read(VMX_C)
        self.assertEqual(clock_source_verdict(text), (True, "ok"))
        # L19: a constant offset, a constant rate, a ledger that grows by a typed number, a typed TSC rate each red it
        self.assertFalse(clock_source_verdict(text.replace("vx_vmwrite(F_TSC_OFFSET, 0ull - L->used)", "vx_vmwrite(F_TSC_OFFSET, 0ull - 1000000ull)"))[0])
        self.assertFalse(clock_source_verdict(text.replace("L->used = L->ledger;", "L->used = L->ledger >> 1;"))[0])
        self.assertFalse(clock_source_verdict(text.replace("(nw - L->t_b) + L->rhw", "(nw - L->t_b) + 1208000ull"))[0])
        self.assertFalse(clock_source_verdict(text.replace("L->tsc_hz = hz;", "L->tsc_hz = 1991259000ull;"))[0])
        self.assertFalse(clock_source_verdict(text.replace("static uint64_t pit_ticks(", "static uint64_t pit_ticks_x(") + "\nuint64_t z = PIT_CLOCK_HZ;\n")[0])
        # the plant's own source is NOT the product: its offset is longer than the ledger by a sixteenth, in a -D branch the product drops
        self.assertIn("PLANT_BOX_STATED_TIME", text)
        self.assertNotIn(">> 4", product_text(text).split("static void lnx_ledger", 1)[1].split("static void lnx_arm", 1)[0])

    def test_the_stamp_reads_the_host_tsc_alone(self):
        text = _read(VMX_C)
        self.assertEqual(stamp_source_verdict(text), (True, "ok"))
        self.assertFalse(stamp_source_verdict(text.replace("uint64_t t = vx_rdtsc();\n    uint64_t led", "uint64_t t = vx_rdtsc() - L->used;\n    uint64_t led"))[0])
        self.assertIn("PLANT_BOX_GUEST_STAMPED_ROW", text)

    def test_the_virtual_pit_and_pic_write_no_host_port_or_msr(self):
        text = _read(VMX_C)
        self.assertEqual(host_devices_verdict(text), (True, "ok"))
        planted = text.replace("(void)pic_io(p, port & 1u, 0, (uint32_t)val); }", "(void)pic_io(p, port & 1u, 0, (uint32_t)val); vx_outb((uint16_t)port, (uint8_t)val); }", 1)
        self.assertNotEqual(planted, text)
        self.assertFalse(host_devices_verdict(planted)[0])

    def test_the_ten_legacy_ports_are_one_counted_refused_class(self):
        text = _read(VMX_C)
        self.assertEqual(sorted(legacy_ports(text)), sorted([0x2E, 0x2F, 0x4E, 0x4F, 0x60, 0x64, 0x87, 0x2E9, 0x2F9, 0x3E9]))
        self.assertEqual(p3e.table_from_source(text)["LEGACY"], "refused")
        self.assertEqual(p3e.table_from_source(text)["IRQ0"], "device")
        self.assertEqual(p3e.table_from_source(text)["PIT"], "device")
        self.assertEqual(p3e.table_from_source(text)["PIC"], "device")
        # the port the P3e undeclared-port boot reads is in no declared or counted class
        self.assertNotIn(0x62, legacy_ports(text))
        declared = set()
        for lo, hi in re.findall(r"\{\s*0x([0-9A-Fa-f]+),\s*0x([0-9A-Fa-f]+),\s*CL_", text):
            declared.update(range(int(lo, 16), int(hi, 16) + 1))
        self.assertNotIn(0x62, declared)
        self.assertIn(0x61, declared)           # the neighbour it is adjacent to is served

    def test_the_thirteen_msr_rows_are_named_and_none_touches_the_host(self):
        text = _read(VMX_C)
        self.assertEqual(msr_rows_verdict(text), (True, "ok"))
        self.assertFalse(msr_rows_verdict(text.replace("{ 0x00000049u, H_NONE, H_ZERO }", "{ 0x0000004Au, H_NONE, H_ZERO }"))[0])      # the thirteenth missing
        self.assertFalse(msr_rows_verdict(text.replace("{ 0x00000049u, H_NONE, H_ZERO }", "{ 0x00000049u, H_NONE, H_HOST }"))[0])      # a write that reaches the host
        self.assertFalse(msr_rows_verdict(text.replace("{ 0x00000034u, H_ZERO, H_NONE }", "{ 0x00000034u, H_HOST, H_NONE }"))[0])      # a read that is not zero

    def test_the_init_sends_its_tag_then_reads_then_sends_the_digits(self):
        text = _read(INIT_C)
        self.assertEqual(init_order_verdict(text), (True, "ok"))
        swapped = text.replace("emit(b, 0, 6);\n    t = rdtsc();", "t = rdtsc();\n    emit(b, 0, 6);")
        self.assertNotEqual(swapped, text)
        self.assertFalse(init_order_verdict(swapped)[0])
        self.assertIn("iopl", text.lower().replace("sys5(172", "iopl"))          # syscall 172 is iopl: the init sends through the UART's port itself

    def test_the_stamp_trigger_is_one_record_in_the_uart_class(self):
        text = _read(VMX_C)
        self.assertEqual(len(re.findall(r"BOX-STAMP: line=", text)), 1, "one stamp record")
        self.assertEqual(len(re.findall(r"lnx_stamp_at\(L, ", strip_comments(text))), 3, "the kernel's two lines at the newline, the init's two at the first byte after the tag")
        self.assertEqual(len(re.findall(r"lnx_stamp_at\(L, [34]u, since\)", text)), 2)


# ── guest-gated: the real boots ──────────────────────────────────────────────────────────────────────────
class TestFirstLight(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _require_guest()
        cls.boot = _boot(FIRST_LIGHT_TAG)
        cls.serial = cls.boot["serial"]

    def test_a1_the_tick_is_delivered_and_every_exit_and_delivery_is_recorded(self):
        ok, why = a1_verdict(self.serial)
        sys.stderr.write("\nA1 verdict: %s; interrupts by line %r; %s\n" % (why, irq_by_line(self.serial), a2_report(self.serial)))
        self.assertTrue(ok, "%s\n%s" % (why, self.serial[-3000:]))

    def test_a2_the_guests_tsc_is_the_hosts_less_the_measured_stopped_time(self):
        ok, why = a2_verdict(self.serial, BOUND, loop=_loop_cycles())
        m, _ = a2_measure(self.serial)
        sys.stderr.write("\nA2 verdict: %s; measure %r; reported %r; stamps %r\n" % (why, m, a2_report(self.serial), stamps_of(self.serial)))
        self.assertTrue(ok, "%s\n%s" % (why, self.serial[-3000:]))

    def test_a3_the_kernel_runs_past_the_spin_to_the_inits_line_and_halts(self):
        ok, why = a3_verdict(self.serial)
        sys.stderr.write("\nA3 verdict: %s; %d GCON lines; elapsed %.1f s (ceiling %d s)\n"
                         % (why, len(p3e.gcon_lines(self.serial)), self.boot["elapsed"], BOOT_CEILING_S))
        self.assertTrue(ok, "%s\n%s" % (why, self.serial[-3000:]))
        self.assertEqual(self.boot["ended"], "marker")
        self.assertLess(self.boot["elapsed"], BOOT_CEILING_S)

    def test_a3_the_span_guards_work_is_visible(self):
        ok, why = span_verdict(self.serial)
        self.assertTrue(ok, why)

    def test_a1_the_window_leaves_the_longest_gap_under_half_of_it(self):
        # C9-P3e-W A2: the ticking boot's own gap against the window the box printed (and the module's W), ZERO slack at a gap of 9 s
        m = p3e.GAP_RE.search(self.serial)
        self.assertIsNotNone(m, "no BOX-GAP line")
        sw = re.search(r"^BOX-START: linux guest entry, stop window (\d+) s$", self.serial, re.M)
        self.assertIsNotNone(sw, "no BOX-START line")
        sys.stderr.write("\nA1 BOX-GAP longest %d s, W %d s\n" % (int(m.group(1)), int(sw.group(1))))
        self.assertEqual(int(sw.group(1)), p3e.W, "the box ran with a window other than the module's W")
        ok, why = window_gap_verdict(self.serial)
        self.assertTrue(ok, "%s (a red here is answered by the derive rule, never by a loosened check)" % why)

    def test_a4_the_rows_the_frames_and_the_refusals_reconcile(self):
        for fn in (p3e.a4_verdict, p3e.frames_lnx_verdict, refused_reconcile, injection_verdict):
            ok, why = fn(self.serial)
            self.assertTrue(ok, "%s: %s\n%s" % (fn.__name__, why, self.serial[-2500:]))

    def test_the_set_the_box_printed_is_the_table_in_the_source(self):
        ok, why = p3e.set_lines_verdict(self.serial, p3e.table_from_source(_read(VMX_C)))
        self.assertTrue(ok, "%s\n%s" % (why, self.serial[:3000]))


class TestThePlantsRedWhatTheyAreFor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _require_guest()

    def test_a3_plant_no_timer_tick_restores_the_spin(self):
        b = _boot("p-notick", "PLANT_BOX_NO_TIMER_TICK")
        s = b["serial"]
        ok, why = a3_verdict(s)
        spin_ok, spin_why = p3e.a2_verdict(s)
        sys.stderr.write("\nA3 PLANT_BOX_NO_TIMER_TICK: first light %s; the spin verdict %s; elapsed %.1f s\n" % (why, spin_why, b["elapsed"]))
        self.assertFalse(ok)
        self.assertTrue(spin_ok, "the retired spin was not recreated: " + spin_why)
        self.assertIn("BOX: guest stopped (no guest exit for %d s)" % p3e.W, s)

    def test_a3_plant_span_unguarded_stops_the_guest_silent_before_the_init(self):
        b = _boot("p-span", "PLANT_BOX_SPAN_UNGUARDED")
        s = b["serial"]
        ok, why = a3_verdict(s)
        sv, swhy = silent_stop_verdict(s)
        sys.stderr.write("\nA3 PLANT_BOX_SPAN_UNGUARDED: first light %s; silent stop %s; elapsed %.1f s\n" % (why, swhy, b["elapsed"]))
        self.assertFalse(ok)
        self.assertTrue(sv, swhy + "\n" + s[-2000:])
        first = _boot(FIRST_LIGHT_TAG)["serial"]
        self.assertTrue(span_verdict(first)[0])

    def test_a3_plant_no_uart_irq_loses_the_inits_line(self):
        b = _boot("p-nouartirq", "PLANT_BOX_NO_UART_IRQ")
        s = b["serial"]
        ok, why = lost_init_line_verdict(s)
        sys.stderr.write("\nA3 PLANT_BOX_NO_UART_IRQ: %s; elapsed %.1f s; ended by %s\n" % (why, b["elapsed"], b["ended"]))
        self.assertTrue(ok, why + "\n" + s[-2000:])
        self.assertFalse(a3_verdict(s)[0])

    def test_a2_plant_stated_time_lengthens_the_offset_and_reds_the_check_past_the_vacuity_margin(self):
        b = _boot("p-stated", "PLANT_BOX_STATED_TIME")
        s = b["serial"]
        m, why = a2_measure(s)
        self.assertIsNotNone(m, "the plant did not reach both stamps: %s\n%s" % (why, s[-2000:]))
        ok, vwhy = a2_verdict(s, BOUND)
        sys.stderr.write("\nA2 PLANT_BOX_STATED_TIME: d = %.6f percent (bound %.1f, x%.0f); %s; elapsed %.1f s\n"
                         % (m["d_pct"], BOUND, m["d_pct"] / BOUND, vwhy, b["elapsed"]))
        self.assertFalse(ok)
        self.assertTrue(vacuity_ok(m["d_pct"], BOUND), "the plant is under %d x the bound: the check would be empty" % VACUITY_FACTOR)
        self.assertLess(b["elapsed"], BOOT_CEILING_S)

    def test_a2_plant_guest_stamped_row_reds_the_time_source_check(self):
        b = _boot("p-gueststamp", "PLANT_BOX_GUEST_STAMPED_ROW")
        s = b["serial"]
        ok, why = row_time_source_verdict(s)
        sys.stderr.write("\nA2 PLANT_BOX_GUEST_STAMPED_ROW: %s; elapsed %.1f s\n" % (why, b["elapsed"]))
        self.assertFalse(ok)
        self.assertFalse(a2_verdict(s, BOUND)[0])

    def test_a4_plant_inject_always_injects_while_the_guest_cannot_take_it(self):
        b = _boot("p-injectalways", "PLANT_BOX_INJECT_ALWAYS")
        s = b["serial"]
        ok, why = injection_verdict(s)
        sys.stderr.write("\nA4 PLANT_BOX_INJECT_ALWAYS: %s; elapsed %.1f s; ended by %s\n" % (why, b["elapsed"], b["ended"]))
        self.assertFalse(ok, "the inject-always plant was not caught:\n" + s[-2000:])

    def test_a4_an_adjacent_undeclared_port_is_refused_with_a_row_and_never_served(self):
        b = _boot("p-port62", cmdline=p3e.CMDLINE_PORT62, wait_s=120)
        s = b["serial"]
        ok, why = p3e.bound_port_verdict(s)
        sys.stderr.write("\nA4 undeclared port 0x62 (beside the served 0x61): %s; elapsed %.1f s\n" % (why, b["elapsed"]))
        self.assertTrue(ok, "%s\n%s" % (why, s[-2500:]))
        self.assertTrue(refused_reconcile(s)[0], refused_reconcile(s)[1])
        self.assertFalse([r for r in p3e.rows_of(s) if r["addr"] == 0x62 and r["verdict"] == "SERVED"])


if __name__ == "__main__":
    unittest.main()
