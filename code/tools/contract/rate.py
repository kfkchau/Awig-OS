#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling ·
# Vocabulary is OS-architecture and process measurement (a read-only reader of two small modules' close files: the order in
# which a module was built, played and refereed, and the lab's stock Linux kernel's serial of the one referee boot, judged
# against five conditions written down before either module existed). NON-GOAL: no offensive capability of any kind. The
# instrument reads and never gates: its exit code reports whether it could rate, nothing calls it from a close, a sweep or a
# gate step, and it writes only the verdict file it is told to. Full declaration: SCOPE-STATEMENT.md.
"""C9-IP6 (design/74 part P5 step 3) — THE RATING SCRIPT: two modules' close files in, a count with its scope out.

  python3 tools/contract/rate.py --module2 DIR --module1 DIR [--family2 FILE] [--family1 FILE] [--vmx FILE]
                                 [--quote BOARDLINE FROM TO]... [--board FILE] [--out FILE]

  DIR      a module's evidence folder (its close): ORDER.txt (the dated order of runs), referee-serial.txt (the one stock-kernel
           boot, its first line the harness's `# boot referee: ended=... elapsed=<s> s ... ceiling=<s> stock kernel shape <shape>`),
           module-diff.txt (the module's diff), hours.txt (the builder's own clock), GAP.txt (only a failed referee carries one).
  module2  the LAYOUT module (the guest's RAM at its own host address, the first mebibyte answered), no controller.
  module1  the INTERRUPT module (the controller's line reaches the guest), the controller and the 1 MiB stick present.
  family   the store file whose PIN and rows the module's rows are (default: none named, the line says so).
  quote    print the board line's text from FROM through TO, verbatim, with its cite (archi's ruling, never worded here).
  out      write the verdict to this file and to nothing else (refused if it is one of the files read).

PER MODULE the script prints one of:
  PASS UNCHANGED           the referee's five conditions (the plan's section 3, constants of this file) all hold, and no MODULE event
                           of the order is dated after the last green player run that precedes the referee's first boot;
  PASS AFTER AN EDIT       the five hold but the module changed after its last green player run (or no green run covers it): the
                           pass does not count (F3);
  FAIL (<letter>[, ...])   the first unmet condition by letter, and every unmet one after it;
  NOT RATED (not blind)    the five hold but the order lists a stock-kernel boot of the family BEFORE the referee (F3, stop (b)).
and a FINDING line for what the close shows that the verdict does not turn on. If the five hold and the order cannot be read
(no dated ORDER.txt, times running backwards, no MODULE or no REFEREE event) the script refuses to rate and exits 2 (stop (d)).

THE VERDICT LINE (F5): a COUNT with its scope, never a rate: `k of 2 passed unchanged`, the families each module's rows covered,
the kernel and the lab, and the sentence that two modules show what the process did on these two, not what it will do on the next.
Exit code: 0 a verdict was printed (whatever it says), 2 the script could not rate.
"""
import argparse
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))

# ── THE PRE-REGISTERED CONSTANTS (C9-IP6 section 3, fixed before either module was built; nothing edits them to pass) ─────────
LAYOUT_CEILING_S = 180       # 2 x 87.3 s (the landed first-light control, C9-P3j0 A2), next 10 s: DERIVED
LAYOUT_REFUSED_MAX = 241     # the C9-P3j0 base serial's BOX-END refused count
INTERRUPT_CEILING_S = 200    # the C9-P3k A1 boot's 120.3 s, derived
SHAPE = {2: "plain", 1: "controller"}
LAYOUT_NAME, INTERRUPT_NAME = "LAYOUT", "INTERRUPT"
ONE_MIB = 0x100000
SCOPE = ("two modules show what the process did on these two, not what it will do on the next; the one-pass claim is scoped to "
         "the rows' reach (design/74 P5 (4)); the real kernel is the second rung and the physical machine the last referee, always (P5 (5))")

ORDER_LINE = re.compile(r"^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) \| (\w+)\s*\| (.*)$")
HEADER = re.compile(r"^# boot \S+: ended=(\S+) elapsed=([0-9.]+) s .*?ceiling=([0-9.]+) stock kernel shape (\S+)")
E820_USABLE = re.compile(r"BIOS-e820: \[mem 0x([0-9a-f]+)-0x([0-9a-f]+)\] usable")
REPORT = re.compile(r"^BOX-IRQ-DEV: line=(\d+) host-received=(\d+) injected=(\d+) handled=(\d+)$", re.M)
STOCK = re.compile(r"stock[- ]kernel", re.I)
NEGATION = re.compile(r"\b(no|not|never|without)\b", re.I)


class CannotRate(Exception):
    """The script refuses to rate: a named close file is missing or the order cannot be read (stop (d))."""


def _p3e():
    """The P3e module is the owner of the class table, the end/class/row grammars and the init line: read, never re-written here."""
    sys.path.insert(0, os.path.join(REPO, "tests"))
    import test_c9_p3e_a_linux_kernel_runs_in_the_box as p3e
    return p3e


def _read(path, what):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError as e:
        raise CannotRate("%s is unreadable: %s" % (what, e))


# ── THE ORDER ──────────────────────────────────────────────────────────────────────────────────────────
def parse_order(text):
    """([(time, kind, text)], unparsed non-empty lines after the first). The first line is the file's own caption."""
    evs, loose = [], 0
    for i, ln in enumerate(text.split("\n")):
        m = ORDER_LINE.match(ln)
        if m:
            evs.append((m.group(1), m.group(2), m.group(3)))
        elif i > 0 and ln.strip():
            loose += 1
    return evs, loose


def order_readable(evs):
    """None if the order can be told, else the reason (stop (d))."""
    if not evs:
        return "no dated event in ORDER.txt"
    if [t for t, _k, _x in evs] != sorted(t for t, _k, _x in evs):
        return "the times of ORDER.txt run backwards"
    kinds = [k for _t, k, _x in evs]
    if "MODULE" not in kinds:
        return "ORDER.txt has no MODULE event"
    if "REFEREE" not in kinds:
        return "ORDER.txt has no REFEREE event"
    return None


def is_green(text):
    return bool(re.search(r"\bGREEN\b", text)) and not re.search(r"\bRED\b", text)


def not_blind(evs):
    """The events before the referee's first line that boot or name a stock kernel: [(time, kind, text)]. A mention of the stock kernel
    that follows a negation in the 14 characters before it ('no stock-kernel boot', 'NOT the stock kernel') is no boot."""
    ref = [k for _t, k, _x in evs].index("REFEREE")
    out = []
    for t, k, x in evs[:ref]:
        hit = k in ("STOCK", "BOOT")
        for m in STOCK.finditer(x):
            if not NEGATION.search(x[max(0, m.start() - 14):m.start()]):
                hit = True
        if hit:
            out.append((t, k, x))
    return out


def order_facts(evs):
    """The facts the verdict turns on: the last green player run before the referee, the MODULE events after it, the referee boots."""
    kinds = [k for _t, k, _x in evs]
    ref = kinds.index("REFEREE")
    mods = [i for i, k in enumerate(kinds) if k == "MODULE"]
    last_mod = mods[-1]
    greens = [i for i, (_t, k, x) in enumerate(evs) if k == "PLAYER" and i < ref and i > mods[0] and is_green(x)]
    green = greens[-1] if greens else None
    edited = green is None or last_mod > green
    why = ("no green player run follows the module before the referee" if green is None else
           "a MODULE event (%s) is dated after the last green player run (%s)" % (evs[last_mod][0], evs[green][0]) if edited else
           "no MODULE event after the last green player run (%s)" % evs[green][0])
    boots = sum(1 for _t, k, x in evs if k == "REFEREE" and "ended" not in x)
    return dict(edited=edited, why=why, referee_boots=boots, module_time=evs[last_mod][0], green_time=evs[green][0] if green is not None else None,
                referee_time=evs[ref][0])


# ── THE REFEREE'S FIVE CONDITIONS ──────────────────────────────────────────────────────────────────────
def _init_line_ok(text, p3e):
    return re.search(r"^GCON: " + re.escape(p3e.INIT_LINE) + r"$", text, re.M) is not None


def _halt_ok(text):
    i = text.find("reboot: System halted")
    j = text.find("BOX: guest stopped (HLT)", i) if i >= 0 else -1
    return i >= 0 and j > i and text.count("BOX: guest stopped") == 1


def layout_conditions(text, elapsed, class_names):
    """MODULE 2 (a) to (e) of the plan's section 3 on one stock-kernel serial: [(letter, ok, text)]."""
    p3e = _p3e()
    out = []
    ok = _init_line_ok(text, p3e)
    out.append(("a", ok, "the init's line is in the serial" if ok else "no `GCON: %s` line" % p3e.INIT_LINE))
    ok = _halt_ok(text)
    out.append(("b", ok, "`reboot: System halted` is followed by `BOX: guest stopped (HLT)`, the only stop" if ok else
                "no `reboot: System halted` followed by the one stop `BOX: guest stopped (HLT)`"))
    bl = re.search(r"^BOX-LOAD: ram=\d+MiB base=0x([0-9a-f]+)", text, re.M)
    usable = [(int(a, 16), int(b, 16)) for a, b in E820_USABLE.findall(text)]
    why = []
    if bl is None:
        why.append("no BOX-LOAD line")
    elif not any(a == int(bl.group(1), 16) for a, _b in usable):
        why.append("no BIOS-e820 usable range starts at the BOX-LOAD base 0x%s (usable: %s)" % (bl.group(1), ", ".join("0x%x" % a for a, _b in usable) or "none"))
    if not any(a < ONE_MIB for a, _b in usable):
        why.append("no BIOS-e820 usable range below 1 MiB")
    out.append(("c", not why, "; ".join(why) if why else "BIOS-e820 usable ranges %s, one at the BOX-LOAD base 0x%s" % (
        ", ".join("[0x%x-0x%x]" % r for r in usable), bl.group(1))))
    ends = p3e.END_RE.findall(text)
    classes = {m[0].partition("-")[0] for m in p3e.CLASS_RE.findall(text)}
    why = []
    if len(ends) != 1:
        why.append("BOX-END count %d" % len(ends))
    elif int(ends[0][2]) > LAYOUT_REFUSED_MAX:
        why.append("refused %s is above the control's %d" % (ends[0][2], LAYOUT_REFUSED_MAX))
    if classes - set(class_names):
        why.append("BOX-CLASS name(s) the table does not declare: %s" % ", ".join(sorted(classes - set(class_names))))
    if not classes:
        why.append("no BOX-CLASS lines")
    out.append(("d", not why, "; ".join(why) if why else "refused %s <= %d; the %d classes printed are all in the table" % (
        ends[0][2], LAYOUT_REFUSED_MAX, len(classes))))
    out.append(("e", elapsed < LAYOUT_CEILING_S, "%.1f s under the %d s ceiling" % (elapsed, LAYOUT_CEILING_S) if elapsed < LAYOUT_CEILING_S else
                "%.1f s is not under the %d s ceiling" % (elapsed, LAYOUT_CEILING_S)))
    return out


def interrupt_conditions(text, elapsed):
    """MODULE 1 (a) to (e) of the plan's section 3 on one stock-kernel serial: [(letter, ok, text)]."""
    p3e = _p3e()
    out = []
    gcon = "\n".join(p3e.gcon_lines(text))
    a1, a2 = "usb 2-1: new SuperSpeed" in gcon, "[sda] Attached SCSI disk" in gcon
    out.append(("a", a1 and a2, "the kernel prints the stick's attach: `usb 2-1: new SuperSpeed` and `[sda] Attached SCSI disk`" if a1 and a2 else
                "missing from the boot's own lines: %s" % ", ".join(n for n, ok in (("usb 2-1: new SuperSpeed", a1), ("[sda] Attached SCSI disk", a2)) if not ok)))
    rep = REPORT.findall(text)
    if len(rep) != 1:
        out.append(("b", False, "%d BOX-IRQ-DEV lines (the report is one)" % len(rep)))
    else:
        line, h, i, e = (int(x) for x in rep[0])
        ok = h == i == e and h > 0
        out.append(("b", ok, "BOX-IRQ-DEV line=%d host-received=%d injected=%d handled=%d: equal and nonzero" % (line, h, i, e) if ok else
                    "BOX-IRQ-DEV line=%d: host-received %d, injected %d, handled %d are not equal and nonzero" % (line, h, i, e)))
    stops = re.findall(r"BOX: guest stopped \(([^)]*)\)", text)
    und = [r for r in p3e.rows_of(text) if r["reason"] == 0x1E and p3e.row_class(r) is None]
    why = []
    if "no guest exit for" in text:
        why.append("the stop window ended the guest")
    if stops != ["HLT"]:
        why.append("the stop is %r, not the guest's own HLT" % (stops,))
    if und:
        why.append("undeclared access(es): %d, the first at port 0x%x" % (len(und), und[0]["addr"]))
    if "BOX: FAIL" in text:
        why.append("BOX: FAIL")
    out.append(("c", not why, "; ".join(why) if why else "the one stop is the guest's own HLT; no stop window, no undeclared access"))
    init, halt = _init_line_ok(text, p3e), _halt_ok(text)
    out.append(("d", init and halt, "module 2's (a) the init's line and (b) `reboot: System halted` then the one `BOX: guest stopped (HLT)` hold" if init and halt else
                "module 2's (a) or (b) does not hold (init line %s, reboot halted then the one HLT %s)" % (init, halt)))
    out.append(("e", elapsed < INTERRUPT_CEILING_S, "%.1f s under the %d s ceiling" % (elapsed, INTERRUPT_CEILING_S) if elapsed < INTERRUPT_CEILING_S else
                "%.1f s is not under the %d s ceiling" % (elapsed, INTERRUPT_CEILING_S)))
    return out


# ── THE DIFF, THE FAMILY, THE HOURS ──────────────────────────────────────────────────────────────────────
def diff_stats(text):
    lines = text.split("\n")
    files = [ln.split(" ")[2][2:] for ln in lines if ln.startswith("diff --git ")]
    ins = sum(1 for ln in lines if ln.startswith("+") and not ln.startswith("+++"))
    dele = sum(1 for ln in lines if ln.startswith("-") and not ln.startswith("---"))
    return files, ins, dele


def family_facts(path):
    """The PIN's family and run tree, the rows, the rows with a non-null check, the PLAY events, the current grades (a fold over GRADE events)."""
    import json
    ev = []
    for ln in _read(path, "the family file " + path).split("\n"):
        if ln.strip():
            ev.append(json.loads(ln))
    pin = [e for e in ev if e.get("ev") == "PIN"]
    rows = [e for e in ev if e.get("ev") == "ROW"]
    cur = {}
    for e in ev:
        if e.get("ev") == "GRADE":
            cur[e["row"]] = e.get("grade")
    grades = {}
    for g in cur.values():
        grades[g] = grades.get(g, 0) + 1
    return dict(family=pin[0]["family"] if pin else "?", run_tree=pin[0].get("run_tree", "?") if pin else "?", rows=len(rows),
                with_check=sum(1 for r in rows if r.get("check") is not None), plays=sum(1 for e in ev if e.get("ev") == "PLAY"), grades=grades,
                file=os.path.basename(path))


def hours_block(dirpath):
    """The builder's HOURS BY PIECE block, verbatim, or the plain statement that there is none."""
    p = os.path.join(dirpath, "hours.txt")
    if not os.path.isfile(p):
        return None, "no hours.txt in the close"
    lines = _read(p, "hours.txt").split("\n")
    idx = [i for i, ln in enumerate(lines) if ln.startswith("HOURS BY PIECE")]
    if not idx:
        return None, "hours.txt carries no HOURS BY PIECE block"
    return "\n".join(l for l in lines[idx[0]:]).rstrip("\n"), None


def gap_sentence(dirpath):
    p = os.path.join(dirpath, "GAP.txt")
    if not os.path.isfile(p):
        return None
    for ln in _read(p, "GAP.txt").split("\n"):
        if "THE GAP IN ONE SENTENCE:" in ln:
            return ln.strip()
    return None


# ── ONE MODULE ──────────────────────────────────────────────────────────────────────────────────────────
def rate_module(num, dirpath, class_names, family=None):
    """Rate one module from its close folder. Returns a dict; raises CannotRate for a missing named file or an unreadable order
    when the five conditions hold (stop (d))."""
    name = LAYOUT_NAME if num == 2 else INTERRUPT_NAME
    order_text = _read(os.path.join(dirpath, "ORDER.txt"), "ORDER.txt of %s" % dirpath)
    serial = _read(os.path.join(dirpath, "referee-serial.txt"), "referee-serial.txt of %s" % dirpath).replace("\r", "")
    diff = _read(os.path.join(dirpath, "module-diff.txt"), "module-diff.txt of %s" % dirpath)
    if not diff.strip():
        raise CannotRate("module-diff.txt of %s is empty" % dirpath)
    h = HEADER.match(serial.split("\n", 1)[0])
    if h is None:
        raise CannotRate("referee-serial.txt of %s has no harness header with elapsed and ceiling on its first line" % dirpath)
    ended, elapsed, hceil, shape = h.group(1), float(h.group(2)), float(h.group(3)), h.group(4)
    conds = layout_conditions(serial, elapsed, class_names) if num == 2 else interrupt_conditions(serial, elapsed)
    unmet = [c for c in conds if not c[1]]
    evs, loose = parse_order(order_text)
    findings = []
    ceiling = LAYOUT_CEILING_S if num == 2 else INTERRUPT_CEILING_S
    if abs(hceil - ceiling) > 1e-9:
        findings.append("the harness ran the referee under a ceiling of %g s, the pre-registered one is %d s" % (hceil, ceiling))
    if shape != SHAPE[num]:
        findings.append("the referee's shape is `%s`, the pre-registered one is `%s`" % (shape, SHAPE[num]))
    if loose:
        findings.append("ORDER.txt has %d line(s) that are not events of the grammar" % loose)
    files, ins, dele = diff_stats(diff)
    stated = re.search(r"(\d+) insertions?,? (\d+) deletions?", " ".join(x for _t, k, x in evs if k == "MODULE"))
    if stated and (int(stated.group(1)), int(stated.group(2))) != (ins, dele):
        findings.append("module-diff.txt is +%d/-%d, the MODULE event says %s insertions, %s deletions: the diff is not the one the order names" % (
            ins, dele, stated.group(1), stated.group(2)))
    unread = order_readable(evs)
    facts = None
    blind = []
    if unread is None:
        facts = order_facts(evs)
        blind = not_blind(evs)
        if facts["referee_boots"] != 1:
            findings.append("the referee was booted %d times; F3 allows a second only for a host stop, said so" % facts["referee_boots"])
        for t, k, x in blind:
            findings.append("the builder was not blind: %s %s lists a stock-kernel boot before the referee (%s)" % (t, k, x[:90]))
    else:
        findings.append("the order cannot be read: " + unread)
    if unmet:
        verdict = "FAIL (%s)" % ", ".join(c[0] for c in unmet)
    elif unread is not None:
        raise CannotRate("%s: the five conditions hold but %s (stop (d): the order is a file the module's close must carry)" % (dirpath, unread))
    elif blind:
        verdict = "NOT RATED (not blind)"
    elif facts["edited"]:
        verdict = "PASS AFTER AN EDIT"
    else:
        verdict = "PASS UNCHANGED"
    kernel = re.search(r"Linux version (\S+)", serial)
    return dict(num=num, name=name, dir=dirpath, verdict=verdict, conds=conds, unmet=[c[0] for c in unmet], events=evs, facts=facts,
                findings=findings, elapsed=elapsed, ended=ended, shape=shape, ceiling=ceiling, diff=(files, ins, dele),
                kernel=kernel.group(1) if kernel else "unknown", family=family, hours=hours_block(dirpath), gap=gap_sentence(dirpath))


# ── THE VERDICT FILE ────────────────────────────────────────────────────────────────────────────────────
def quote_board(board_path, lineno, frm, to):
    lines = _read(board_path, "the board").split("\n")
    if lineno < 1 or lineno > len(lines):
        raise CannotRate("board line :%d does not exist (%d lines)" % (lineno, len(lines)))
    ln = lines[lineno - 1]
    a = ln.find(frm)
    b = ln.find(to, a + len(frm) if a >= 0 else 0)
    if a < 0:
        raise CannotRate("board line :%d does not contain the FROM text" % lineno)
    if b < 0:
        raise CannotRate("board line :%d does not contain the TO text after the FROM text" % lineno)
    seat = ln.split(" | ")[4] if ln.count(" | ") >= 4 else "?"
    return lineno, seat, ln[a:b + len(to)]


def _shown(path):
    """A folder as the verdict names it: relative to the repo when it lies inside it, so the same closes print the same text from any cwd."""
    ap = os.path.abspath(path)
    return os.path.relpath(ap, REPO) if ap == REPO or ap.startswith(REPO + os.sep) else ap


def verdict_text(mods, quotes):
    m1, m2 = [m for m in mods if m["num"] == 1][0], [m for m in mods if m["num"] == 2][0]
    k = sum(1 for m in mods if m["verdict"] == "PASS UNCHANGED")
    out = ["C9-IP6 THE RATING - written by tools/contract/rate.py from the two modules' close files; read-only; the text below is its output and nothing else.", ""]
    for m in (m2, m1):
        out.append("MODULE %d, THE %s, %s" % (m["num"], m["name"], _shown(m["dir"])))
        fam = m["family"]
        out.append("  family: " + ("%s (%s): %d rows, %d with a check, %d PLAY events, current grades %s" % (
            fam["family"], fam["file"], fam["rows"], fam["with_check"], fam["plays"],
            ", ".join("%s %d" % (g, n) for g, n in sorted(fam["grades"].items()))) if fam else "not named (no --family given)"))
        out.append("  order of runs (ORDER.txt):")
        for t, kd, x in m["events"]:
            out.append("    %s %-8s %s" % (t, kd, x[:100]))
        files, ins, dele = m["diff"]
        out.append("  module diff: %d file(s), +%d/-%d: %s" % (len(files), ins, dele, ", ".join(files)))
        if m["facts"]:
            out.append("  edit test: %s" % m["facts"]["why"])
        out.append("  referee: one stock-kernel boot, shape %s, %s, elapsed %.2f s, kernel %s" % (m["shape"], "ended by " + m["ended"], m["elapsed"], m["kernel"]))
        for letter, ok, why in m["conds"]:
            out.append("    (%s) %s: %s" % (letter, "PASS" if ok else "FAIL", why))
        out.append("  VERDICT MODULE %d: %s" % (m["num"], m["verdict"]))
        for f in m["findings"]:
            out.append("  FINDING: " + f)
        if m["gap"] and m["verdict"] != "PASS UNCHANGED":
            out.append("  GAP, the builder's own file, INFERRED not shown (%s/GAP.txt): %s" % (os.path.basename(m["dir"]), m["gap"]))
        blk, none = m["hours"]
        out.append("  HOURS (the builder's own wall-clock, hours.txt of the close, quoted whole from its HOURS BY PIECE line):" if blk else
                   "  HOURS: %s" % none)
        if blk:
            out.extend("    " + ln for ln in blk.split("\n"))
        out.append("")
    fams = "; ".join("module %d %s" % (m["num"], m["family"]["family"] if m["family"] else "(family not named)") for m in (m2, m1))
    kernels = sorted({m["kernel"] for m in mods})
    trees = sorted({m["family"]["run_tree"] for m in mods if m["family"]})
    notpassed = "; ".join("module %d %s" % (m["num"], m["verdict"]) for m in mods if m["verdict"] != "PASS UNCHANGED") or "none"
    ruled = " | ".join("RULED (%s, board :%d, quoted verbatim): \"%s\"" % (seat, n, q) for n, seat, q in quotes) if quotes else (
        "NO RULING QUOTED (--quote not given)" if k < 2 else "no gap to rule")
    out.append("RATING: %d of 2 passed unchanged | NOT PASSED: %s | FAMILIES: %s | KERNEL AND LAB: Linux %s%s | %s | SCOPE: %s" % (
        k, notpassed, fams, ", ".join(kernels), (" in the lab (" + ", ".join(trees) + ")") if trees else "", ruled, SCOPE))
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="The process rating: two modules' close files in, a count with its scope out.")
    ap.add_argument("--module2", required=True, metavar="DIR")
    ap.add_argument("--module1", required=True, metavar="DIR")
    ap.add_argument("--family2", metavar="FILE")
    ap.add_argument("--family1", metavar="FILE")
    ap.add_argument("--vmx", metavar="FILE", default=os.path.join(REPO, "src", "awigos", "body", "vmx.c"))
    ap.add_argument("--board", metavar="FILE", default=os.path.join(REPO, "planning", "build", "BOARD-EVENTS.log"))
    ap.add_argument("--quote", nargs=3, action="append", default=[], metavar=("BOARDLINE", "FROM", "TO"))
    ap.add_argument("--out", metavar="FILE")
    a = ap.parse_args(argv)
    try:
        table = _p3e().table_from_source(_read(a.vmx, "vmx.c"))
        mods = [rate_module(2, a.module2, sorted(table), family_facts(a.family2) if a.family2 else None),
                rate_module(1, a.module1, sorted(table), family_facts(a.family1) if a.family1 else None)]
        quotes = []
        for n, frm, to in a.quote:
            quotes.append(quote_board(a.board, int(n), frm, to))
        text = verdict_text(mods, quotes)
        if a.out:
            read = {os.path.realpath(os.path.join(d, f)) for d in (a.module1, a.module2) for f in os.listdir(d)}
            if os.path.realpath(a.out) in read or os.path.realpath(a.out) in {os.path.realpath(p) for p in (a.family1, a.family2, a.vmx, a.board) if p}:
                raise CannotRate("--out names a file the script reads; refused")
    except CannotRate as e:
        sys.stderr.write("rate.py: CANNOT RATE: %s\n" % e)
        return 2
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
