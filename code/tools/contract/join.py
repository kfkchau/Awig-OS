#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling ·
# Vocabulary is OS-architecture and regression tooling (a read-only script that takes one boot's serial output and a
# folder of graded expectation rows about the hosted Linux, and prints where the two disagree, citing the serial line and
# the row's kernel source line). NON-GOAL: no offensive capability of any kind.
# The instrument reads and never gates. Full declaration: SCOPE-STATEMENT.md.
"""C9-IP2 (design/74 part P3) — THE JOIN: one boot's serial read against the contract store's rows.

  python3 tools/contract/join.py SERIAL [--store DIR] [--root DIR] [--family PREFIX]... [--json PATH] [--no-git]
  python3 tools/contract/join.py --selftest [--store DIR] [--root DIR] [--no-git]

Per row of the store one status is printed: OK, MISMATCH, NOT-APPLICABLE or UNJOINED. A MISMATCH cites BOTH sides (the
serial line, and the row with its source, tree, grade, strength and the record that graded it) and carries one kind:

  OUT-OF-BOUND        a count, an order or a stamp outside the row's check (a line_absent whose line is present is a count
                      of one where the row allows none)
  AWAITED-NOT-SERVED  a row's check needs a line or a BOX-CLASS line the serial does not hold
  (SERVED-NOT-AWAITED is not a row status: it is the COVERAGE list, the BOX-CLASS names with exits above zero that no
   row's check names, printed as informational and never counted as a fault.)

A mismatch against a row graded UNTESTED is labelled WEAKER than one against a CONFIRMED row. Every mismatch carries the
standing sentence: A QUESTION, NOT A VERDICT: the row may be the wrong side.

The check vocabulary is closed (F1): line_present, line_absent, order, count_between, first_adjacent, stamp_min, stamp_max,
each with an optional `when` guard ({serial_has: regex} and/or {irq_delivered_min: n}) that makes the row NOT-APPLICABLE
where it does not hold. A row with no check, or whose check is not well formed, is UNJOINED (counted, never guessed at).

THE INSTRUMENT READS AND NEVER GATES. The exit code is 0 whatever the mismatches; it is non-zero only when the join cannot
run (a store that fails the contract store's own validator, an unreadable serial, a --family that matches no row). It is
never called from a close, a sweep or a gate step. It writes nothing, except the JSON-lines file at the one path the
caller gives with --json (the function write_json_lines is the single place a file is opened for writing).

THE BOOT'S LINES, AND THE HARNESS'S (C9-MAINT-16): a held serial file carries, between the boot's own lines, the harness's
progress and summary lines (`# T+..`, `# boot ..`, `# FREE-BEFORE: ..`, `# ENDED=..`, the monitor captures), every one beginning
with a hash and a space. No console line of the boot begins that way (the kernel's begin `GCON:`, the box's `BOX`, `BOX-CLASS`,
`GUEST-MODULE`, `SPK-`). The join MATCHES only the boot's lines: a line whose first two bytes are `# ` (is_harness_line) is
skipped by first_line, count_lines, first_stamped and the stamped-console parse, so a harness line can neither satisfy nor
defeat a check. The file is still read whole and numbered as `grep -n` numbers it, so every `serial_line` the join prints is the
line of the file as held; only the matching skips.

--selftest is the founding check (THE KIND CLAUSE): over the broken-build serials the scenario-1 row R14 must flag the
late timer (OUT-OF-BOUND, serial line 187, tsc.c); over the corrected-build serials R14 must be OK; over the no-tick
spin pair R14 must be NOT-APPLICABLE. A store whose R14 is blinded or absent makes it exit non-zero.
"""
import argparse
import hashlib
import json
import os
import re
import sys
from decimal import Decimal, InvalidOperation

try:
    from . import store as S
except ImportError:  # run as a script: tools/contract is sys.path[0]
    import store as S

STATUSES = ("OK", "MISMATCH", "NOT-APPLICABLE", "UNJOINED")
KIND_OUT = "OUT-OF-BOUND"
KIND_AWAITED = "AWAITED-NOT-SERVED"
SENTENCE = "A QUESTION, NOT A VERDICT: the row may be the wrong side"

CONSOLE = re.compile(r"^GCON: \[\s*(\d+\.\d+)\] (.*)$")
BOX_CLASS = re.compile(r"^BOX-CLASS: (\S+) kind=(\S+) exits=(\d+) first=(\d+)")
BOX_IRQ = re.compile(r"^BOX-IRQ: .*?raised-line0=(\d+) delivered=(\d+)")
BOX_END = re.compile(r"^BOX-END: exits=(\d+) served=(\d+) refused=(\d+)")

# the closed vocabulary: kind -> (required parameters, optional parameters besides `when`)
VOCAB = {
    "line_present": (("regex",), ()),
    "line_absent": (("regex",), ()),
    "order": (("regex_a", "regex_b"), ()),
    "count_between": (("class", "lo", "hi"), ()),
    "first_adjacent": (("class_a", "class_b"), ()),
    "stamp_min": (("regex", "seconds"), ()),
    "stamp_max": (("regex", "seconds"), ()),
}

# the founding selftest's fixtures (held, never touched): the C9-P3j0 evidence folder
J0 = "planning/evidence/C9-P3j0-THE-8254-IS-STAMPED-ON-THE-GUESTS-CLOCK/"
KNOWN_FAULT_ROW = "LX68-CLK-R14"
SELFTEST_ITEMS = (
    ("(i)", "the broken build is flagged", KIND_OUT, ("raw-basefl-serial.txt", "raw-redrive-basefl-serial.txt")),
    ("(ii)", "the corrected build is OK", "OK", ("raw-unitfl-serial.txt", "raw-redrive-unitfl-serial.txt")),
    ("(iii)", "the no-tick spin pair is NOT-APPLICABLE", "NOT-APPLICABLE",
     ("raw-redrive-basep3e-spin-serial.txt", "raw-redrive-unitp3e-spin-serial.txt")),
)


# ----------------------------------------------------------------------------------------------- the serial


def is_harness_line(ln):
    """True for a line the HARNESS wrote into the held serial file, not the boot: its first two characters are `# `.
    The progress line `# T+242 lines=484 ... last=  GCON: [...] sda: ...` is the case that mattered: it quotes the boot's own
    last line, so a regex over every line matched the quotation and not the boot. A boot line that begins `#` without the
    following space is the boot's and is matched."""
    return ln[:2] == "# "


class Serial:
    """One boot's serial, parsed once: every line (numbered as held), and from the BOOT'S lines only (never the harness's, see
    is_harness_line) the stamped console lines, the BOX-CLASS lines, BOX-IRQ and BOX-END."""

    def __init__(self, path, lines, sha=""):
        self.path = path
        self.lines = lines
        self.sha = sha
        self.console = []   # (lineno, stamp in microseconds, text)
        self.classes = {}   # name -> first BOX-CLASS line: dict(lineno, kind, exits, first)
        self.irq = None     # dict(lineno, raised, delivered)
        self.end = None     # dict(lineno, exits, served, refused)
        for i, ln in enumerate(lines, 1):
            if is_harness_line(ln):
                continue
            m = CONSOLE.match(ln)
            if m:
                whole, frac = m.group(1).split(".")
                self.console.append((i, int(whole) * 1000000 + int((frac + "000000")[:6]), m.group(2)))
                continue
            m = BOX_CLASS.match(ln)
            if m:
                self.classes.setdefault(m.group(1), {"lineno": i, "kind": m.group(2), "exits": int(m.group(3)),
                                                     "first": int(m.group(4))})
                continue
            m = BOX_IRQ.match(ln)
            if m and self.irq is None:
                self.irq = {"lineno": i, "raised": int(m.group(1)), "delivered": int(m.group(2))}
                continue
            m = BOX_END.match(ln)
            if m and self.end is None:
                self.end = {"lineno": i, "exits": int(m.group(1)), "served": int(m.group(2)), "refused": int(m.group(3))}

    def first_line(self, rx):
        """(lineno, text) of the first BOOT line of the serial the regex matches anywhere in, else None. The harness's
        lines are numbered but never matched."""
        for i, ln in enumerate(self.lines, 1):
            if not is_harness_line(ln) and rx.search(ln):
                return i, ln
        return None

    def count_lines(self, rx):
        return sum(1 for ln in self.lines if not is_harness_line(ln) and rx.search(ln))

    def first_stamped(self, rx):
        """(lineno, stamp microseconds, whole line) of the first STAMPED console line whose text the regex matches."""
        for i, us, text in self.console:
            if rx.search(text):
                return i, us, self.lines[i - 1]
        return None


def read_serial(path):
    """The serial as a Serial (lines split on newline only, as `grep -n` numbers them). Raises OSError if unreadable."""
    with open(path, "rb") as fh:
        raw = fh.read()
    lines = raw.decode("utf-8", errors="replace").split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return Serial(path, lines, hashlib.sha256(raw).hexdigest())


def _us(seconds):
    """Seconds (a number from a check) as integer microseconds, exactly: the stamps are microsecond-exact decimals."""
    return int((Decimal(str(seconds)) * 1000000).to_integral_value())


def _fmt_us(us):
    return "%d.%06d" % divmod(us, 1000000)


# ----------------------------------------------------------------------------------------------- the checks


def _result(status, kind=None, detail="", serial_line=None, serial_text=None, also=None):
    return {"status": status, "kind": kind, "detail": detail, "serial_line": serial_line, "serial_text": serial_text,
            "also": also or []}


def _unjoined(why):
    return _result("UNJOINED", detail=why)


def _guard(serial, when):
    """None when the guard holds (or there is none); else the reason the row is NOT-APPLICABLE to this boot."""
    if not when:
        return None
    if "serial_has" in when:
        try:
            rx = re.compile(when["serial_has"])
        except re.error as e:
            return ("UNJOINED", "the guard serial_has is not a regex: %s" % e)
        if serial.first_line(rx) is None:
            return ("NOT-APPLICABLE", "guard serial_has %r: no line of this serial matches" % when["serial_has"])
    if "irq_delivered_min" in when:
        n = when["irq_delivered_min"]
        if isinstance(n, bool) or not isinstance(n, int):
            return ("UNJOINED", "the guard irq_delivered_min %r is not an integer" % (n,))
        if serial.irq is None:
            return ("NOT-APPLICABLE", "guard irq_delivered_min %d: this serial holds no BOX-IRQ line, so the guard cannot hold" % n)
        if serial.irq["delivered"] < n:
            return ("NOT-APPLICABLE", "guard irq_delivered_min %d: BOX-IRQ delivered=%d (serial line %d)" % (
                n, serial.irq["delivered"], serial.irq["lineno"]))
    return None


def evaluate(row, serial):
    """The status of ONE row against ONE serial: a dict with status, kind (for a MISMATCH), detail and the serial cite."""
    chk = row.get("check")
    if chk is None:
        return _unjoined("no check: the row's prediction is not expressed in the closed vocabulary (or not written yet)")
    if not isinstance(chk, dict) or chk.get("kind") not in VOCAB:
        return _unjoined("check kind %r is outside the closed vocabulary" % (chk.get("kind") if isinstance(chk, dict) else chk,))
    kind = chk["kind"]
    need, _opt = VOCAB[kind]
    absent = [k for k in need if k not in chk]
    extra = [k for k in chk if k not in need and k not in ("kind", "when")]
    if absent or extra:
        return _unjoined("check %s: missing parameter(s) %s, unknown parameter(s) %s" % (kind, absent or "none", extra or "none"))
    if "when" in chk and not isinstance(chk["when"], dict):
        return _unjoined("check %s: the when-guard is not an object" % kind)
    g = _guard(serial, chk.get("when"))
    if g:
        return _result(g[0], detail=g[1])

    def rx_of(k):
        return re.compile(chk[k])

    try:
        if kind == "line_present":
            rx = rx_of("regex")
            hit = serial.first_line(rx)
            if hit is None:
                return _result("MISMATCH", KIND_AWAITED, "no line of the serial matches /%s/ (%d lines read)" % (
                    chk["regex"], len(serial.lines)))
            return _result("OK", detail="/%s/ present at line %d" % (chk["regex"], hit[0]), serial_line=hit[0], serial_text=hit[1])
        if kind == "line_absent":
            rx = rx_of("regex")
            hit = serial.first_line(rx)
            if hit is None:
                return _result("OK", detail="/%s/ absent (%d lines read)" % (chk["regex"], len(serial.lines)))
            n = serial.count_lines(rx)
            return _result("MISMATCH", KIND_OUT, "the row allows no line matching /%s/; %d line(s) match, the first at line %d" % (
                chk["regex"], n, hit[0]), serial_line=hit[0], serial_text=hit[1])
        if kind == "order":
            ha, hb = serial.first_line(rx_of("regex_a")), serial.first_line(rx_of("regex_b"))
            if ha is None or hb is None:
                miss = [r for r, h in (("regex_a", ha), ("regex_b", hb)) if h is None]
                found = ha or hb
                return _result("MISMATCH", KIND_AWAITED, "the order needs both lines; no line matches %s" % ", ".join(
                    "/%s/" % chk[m] for m in miss), serial_line=found[0] if found else None,
                    serial_text=found[1] if found else None)
            if ha[0] < hb[0]:
                return _result("OK", detail="/%s/ at line %d before /%s/ at line %d" % (chk["regex_a"], ha[0], chk["regex_b"], hb[0]),
                               serial_line=ha[0], serial_text=ha[1], also=[(hb[0], hb[1])])
            return _result("MISMATCH", KIND_OUT, "the row puts /%s/ before /%s/; the serial has it at line %d, after line %d" % (
                chk["regex_a"], chk["regex_b"], ha[0], hb[0]), serial_line=ha[0], serial_text=ha[1], also=[(hb[0], hb[1])])
        if kind == "count_between":
            c = serial.classes.get(chk["class"])
            if c is None:
                return _result("MISMATCH", KIND_AWAITED, "the serial holds no BOX-CLASS line for %s" % chk["class"])
            lo, hi = chk["lo"], chk["hi"]
            if isinstance(lo, bool) or not isinstance(lo, int) or (hi is not None and (isinstance(hi, bool) or not isinstance(hi, int))):
                return _unjoined("count_between: lo and hi are integers (hi may be null)")
            line = serial.lines[c["lineno"] - 1]
            if c["exits"] < lo or (hi is not None and c["exits"] > hi):
                return _result("MISMATCH", KIND_OUT, "%s exits=%d is outside [%s, %s]" % (
                    chk["class"], c["exits"], lo, "no upper bound" if hi is None else hi), serial_line=c["lineno"], serial_text=line)
            return _result("OK", detail="%s exits=%d within [%s, %s]" % (chk["class"], c["exits"], lo, "no upper bound" if hi is None else hi),
                           serial_line=c["lineno"], serial_text=line)
        if kind == "first_adjacent":
            a, b = serial.classes.get(chk["class_a"]), serial.classes.get(chk["class_b"])
            if a is None or b is None:
                miss = [n for n, x in ((chk["class_a"], a), (chk["class_b"], b)) if x is None]
                found = a or b
                return _result("MISMATCH", KIND_AWAITED, "the serial holds no BOX-CLASS line for %s" % ", ".join(miss),
                               serial_line=found["lineno"] if found else None,
                               serial_text=serial.lines[found["lineno"] - 1] if found else None)
            ok = b["first"] == a["first"] + 1
            det = "%s first=%d, %s first=%d" % (chk["class_a"], a["first"], chk["class_b"], b["first"])
            also = [(b["lineno"], serial.lines[b["lineno"] - 1])]
            if ok:
                return _result("OK", detail=det + " (adjacent)", serial_line=a["lineno"], serial_text=serial.lines[a["lineno"] - 1], also=also)
            return _result("MISMATCH", KIND_OUT, det + " (the row needs the second to be one above the first)",
                           serial_line=a["lineno"], serial_text=serial.lines[a["lineno"] - 1], also=also)
        if kind in ("stamp_min", "stamp_max"):
            rx = rx_of("regex")
            try:
                bound = _us(chk["seconds"])
            except (InvalidOperation, TypeError, ValueError):
                return _unjoined("%s: seconds %r is not a number" % (kind, chk["seconds"]))
            hit = serial.first_stamped(rx)
            if hit is None:
                return _result("MISMATCH", KIND_AWAITED, "no stamped console line matches /%s/" % chk["regex"])
            lineno, us, text = hit
            if kind == "stamp_min":
                ok, rel = us >= bound, "at least"
            else:
                ok, rel = us <= bound, "at most"
            det = "stamp %s at line %d; the row needs %s %s" % (_fmt_us(us), lineno, rel, _fmt_us(bound))
            if ok:
                return _result("OK", detail=det, serial_line=lineno, serial_text=text)
            return _result("MISMATCH", KIND_OUT, det, serial_line=lineno, serial_text=text)
    except re.error as e:
        return _unjoined("the check's regex does not compile: %s" % e)
    return _unjoined("unreachable check kind %s" % kind)


# ----------------------------------------------------------------------------------------------- the join


def join(serial, store_folds, families=None):
    """[(fold entry, result)] for every row of the store (or of the named families), in store order."""
    out = []
    for f in store_folds:
        if families and not any(f["id"].startswith(p) or f["family"].startswith(p) for p in families):
            continue
        r = evaluate(f["row"], serial)
        r["weaker"] = bool(r["status"] == "MISMATCH" and f["grade"] == "UNTESTED")
        out.append((f, r))
    return out


def coverage(serial, joined):
    """The BOX-CLASS names with exits above zero that no considered row's check names (SERVED-NOT-AWAITED, informational)."""
    named = set()
    for f, _r in joined:
        chk = f["row"].get("check")
        if isinstance(chk, dict):
            for k in ("class", "class_a", "class_b"):
                if isinstance(chk.get(k), str):
                    named.add(chk[k])
    return sorted((n, c["exits"], c["lineno"]) for n, c in serial.classes.items() if c["exits"] > 0 and n not in named)


def _row_cite(f):
    row = f["row"]
    src = row["source"]
    if src.get("kind") == "KERNEL":
        where = "KERNEL %s %s:%s" % (src["tree"], src["file"], src["lines"])
    else:
        where = "MEASURED %s %s:%s" % (src["tree"], src["serial"], src["line"])
    rec = f["record"]
    return {"row": f["id"], "source": where, "tree": src.get("tree"), "grade": f["grade"], "strength": f["strength"],
            "record": ("%s:%d %r" % (rec["path"], rec["line"], rec["quote"])) if rec else None,
            "prediction": row.get("prediction")}


def render(serial, store_path, nrows, joined, cov, families):
    out = []
    out.append("JOIN serial=%s (%d lines, sha256 %s)  store=%s (%d rows)  scope=%s" % (
        serial.path, len(serial.lines), serial.sha[:12], store_path, nrows, ",".join(families) if families else "every family"))
    out.append("The join reads and never gates. " + SENTENCE + ".")
    if not families:
        out.append("Scope is every family: a row of a family this boot does not exercise reports AWAITED-NOT-SERVED. "
                   "Narrow with --family PREFIX (the per-family tally below shows where the mismatches sit).")
    out.append("")
    tally = {}
    for f, r in joined:
        kind = r["kind"] if r["status"] == "MISMATCH" else "-"
        grade = f["grade"] + ("/" + f["strength"] if f["strength"] else "")
        lead = "%-14s %-14s %-22s" % (r["status"], f["id"], grade)
        if r["status"] == "MISMATCH":
            lead += " %s%s" % (kind, " [WEAKER]" if r["weaker"] else "")
        out.append(lead + "  " + r["detail"])
        fam = tally.setdefault(f["family"], dict.fromkeys(STATUSES, 0))
        fam[r["status"]] += 1
        if r["status"] == "MISMATCH":
            c = _row_cite(f)
            if r["serial_line"] is not None:
                out.append("    serial: %s:%d: %s" % (serial.path, r["serial_line"], r["serial_text"]))
            else:
                out.append("    serial: %s: (no matching line)" % serial.path)
            for ln, txt in r["also"]:
                out.append("    serial: %s:%d: %s" % (serial.path, ln, txt))
            out.append("    row   : %s  source %s" % (c["row"], c["source"]))
            out.append("            tree %s  grade %s%s  record %s" % (
                c["tree"], c["grade"], "/" + c["strength"] if c["strength"] else "", c["record"] or "-"))
            out.append("            prediction: %s" % c["prediction"])
            if r["weaker"]:
                out.append("    WEAKER: the row is UNTESTED, so no held record has confirmed its prediction; "
                           "this mismatch weighs less than one against a CONFIRMED row.")
            out.append("    " + SENTENCE)
    out.append("")
    counts = dict.fromkeys(STATUSES, 0)
    kinds = {KIND_OUT: 0, KIND_AWAITED: 0}
    for f, r in joined:
        counts[r["status"]] += 1
        if r["status"] == "MISMATCH":
            kinds[r["kind"]] += 1
    out.append("SUMMARY  " + "  ".join("%s=%d" % (s, counts[s]) for s in STATUSES) + "   (rows considered: %d)" % len(joined))
    out.append("         MISMATCH by kind: " + "  ".join("%s=%d" % (k, v) for k, v in kinds.items()))
    for fam in sorted(tally):
        out.append("         %-10s " % fam + "  ".join("%s=%d" % (s, tally[fam][s]) for s in STATUSES))
    out.append("")
    out.append("COVERAGE (SERVED-NOT-AWAITED, informational, never counted as a fault): BOX-CLASS names with exits above zero "
               "that no considered row's check names; %d of %d classes" % (len(cov), len(serial.classes)))
    for n, exits, ln in cov:
        out.append("    %-10s exits=%d  (serial line %d)" % (n, exits, ln))
    return "\n".join(out) + "\n"


def json_records(serial, joined, cov):
    recs = []
    for f, r in joined:
        c = _row_cite(f)
        recs.append({"type": "row", "serial": serial.path, "row": f["id"], "family": f["family"], "status": r["status"],
                     "mismatch_kind": r["kind"] if r["status"] == "MISMATCH" else None, "weaker": r["weaker"],
                     "detail": r["detail"],
                     "serial_cite": {"path": serial.path, "line": r["serial_line"], "text": r["serial_text"]}
                     if r["serial_line"] is not None else None,
                     "row_cite": c, "question_not_verdict": SENTENCE if r["status"] == "MISMATCH" else None})
    for n, exits, ln in cov:
        recs.append({"type": "coverage", "serial": serial.path, "class": n, "exits": exits, "line": ln,
                     "kind": "SERVED-NOT-AWAITED", "informational": True})
    return recs


def write_json_lines(path, records):
    """THE ONE WRITE: the JSON-lines file at the path the caller gave with --json. Nothing else is ever written."""
    with open(path, "w", encoding="utf-8") as fh:
        for rec in records:
            fh.write(json.dumps(rec, ensure_ascii=False, sort_keys=True) + "\n")


# ----------------------------------------------------------------------------------------------- the selftest


def selftest(store, folds, root):
    """The founding check. (exit code, output lines). Reads the held serials under root; writes nothing."""
    out = ["SELFTEST (THE KIND CLAUSE): the known timer fault, re-detected from the held serials by row %s alone" % KNOWN_FAULT_ROW]
    row = next((f for f in folds if f["id"] == KNOWN_FAULT_ROW), None)
    failed = []
    for tag, title, want, names in SELFTEST_ITEMS:
        for name in names:
            path = os.path.join(root, J0, name)
            rel = J0 + name
            try:
                serial = read_serial(path)
            except OSError as e:
                failed.append(tag)
                out.append("  FAIL %s %s: the held serial is unreadable: %s" % (tag, rel, e))
                continue
            if row is None:
                failed.append(tag)
                out.append("  FAIL %s %s: the known fault was not re-detected: row %s is absent from the store" % (tag, rel, KNOWN_FAULT_ROW))
                continue
            r = evaluate(row["row"], serial)
            got = r["kind"] if r["status"] == "MISMATCH" else r["status"]
            ok = got == want
            why = ""
            if ok and tag == "(i)":
                src = row["row"]["source"]
                ok = (r["serial_line"] == 187 and "tsc: Unable to calibrate against PIT" in (r["serial_text"] or "")
                      and src.get("kind") == "KERNEL" and src.get("file", "").endswith("tsc.c"))
                if not ok:
                    why = " (the kind is right but the cite is not: the flag must sit on serial line 187, the tsc: Unable to " \
                          "calibrate against PIT line, with a KERNEL source in tsc.c; this one is at line %s of %s)" % (
                              r["serial_line"], src.get("file"))
            cite = "line %s %s" % (r["serial_line"], (r["serial_text"] or "").strip()) if r["serial_line"] else "-"
            if ok:
                out.append("  PASS %s %s: %s %s  (%s; row source %s:%s)" % (
                    tag, title, got, KNOWN_FAULT_ROW, cite, row["row"]["source"].get("file"), row["row"]["source"].get("lines")))
            else:
                failed.append(tag)
                msg = "  FAIL %s %s: %s: row %s says %s, wanted %s; %s%s" % (tag, title, rel, KNOWN_FAULT_ROW, got, want, r["detail"], why)
                if tag == "(i)":
                    msg += "   -- the known fault was not re-detected"
                out.append(msg)
    if failed:
        out.append("SELFTEST RED: failed %s" % ", ".join(sorted(set(failed))))
        return 1, out
    out.append("SELFTEST GREEN: (i) flagged, (ii) OK, (iii) NOT-APPLICABLE, on the real rows over the held serials")
    return 0, out


# ----------------------------------------------------------------------------------------------- the command line


def _load_valid_store(store_dir, root, git):
    """(store, folds, problems): the store loaded and run through the contract store's own validator."""
    store = S.load(store_dir, root)
    problems = S.validate(store, git=git)
    return store, S.fold(store), problems


def main(argv=None):
    ap = argparse.ArgumentParser(description="The join: one boot's serial read against the contract store's rows.")
    ap.add_argument("serial", nargs="?", help="the boot's serial output (a file)")
    ap.add_argument("--store", default=S.DEFAULT_STORE)
    ap.add_argument("--root", default=S.REPO, help="where record paths and the selftest's held serials resolve")
    ap.add_argument("--family", action="append", default=[], metavar="PREFIX",
                    help="only rows whose id or family starts with PREFIX (repeatable); the default is every family")
    ap.add_argument("--json", metavar="PATH", help="also write the result as JSON lines to PATH (the one write)")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--no-git", action="store_true", help="skip the append-only-against-git rule of the store's validator")
    a = ap.parse_args(argv)
    if not a.selftest and not a.serial:
        ap.print_help()
        return 2
    if not os.path.isdir(a.store):
        print("THE JOIN CANNOT RUN: the store folder %s does not exist" % a.store)
        return 1
    store, folds, problems = _load_valid_store(a.store, a.root, git=not a.no_git)
    if problems:
        for p in problems:
            print(p)
        print("THE JOIN CANNOT RUN: the store %s fails the contract store's own validator (%d violation(s))" % (a.store, len(problems)))
        return 1
    if a.selftest:
        rc, lines = selftest(store, folds, a.root)
        print("\n".join(lines))
        return rc
    try:
        serial = read_serial(a.serial)
    except OSError as e:
        print("THE JOIN CANNOT RUN: the serial is unreadable: %s" % e)
        return 1
    joined = join(serial, folds, a.family)
    if not joined:
        print("THE JOIN CANNOT RUN: no row of the store %s is in scope (%s)" % (
            a.store, ("--family " + ",".join(a.family)) if a.family else "the store holds no row"))
        return 1
    cov = coverage(serial, joined)
    sys.stdout.write(render(serial, a.store, len(folds), joined, cov, a.family))
    if a.json:
        write_json_lines(a.json, json_records(serial, joined, cov))
    return 0


if __name__ == "__main__":
    sys.exit(main())
