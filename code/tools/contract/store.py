#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling ·
# Vocabulary is OS-architecture and regression tooling (an append-only file of graded expectation rows about the Linux a
# freestanding body hosts, folded into a current view by a script). NON-GOAL: no offensive capability of any kind.
# The instrument reads and never gates. Full declaration: SCOPE-STATEMENT.md.
"""C9-IP1 (design/74 part P1) — THE CONTRACT STORE: the counterpart's expectations as graded rows.

A store is a folder of append-only event files (`planning/contracts/<family>.jsonl`), one JSON object a line.
The event kinds are five:

  PIN      the kernel tree READ and the tree the lab RUNS (design/74 O1: the backport hole, named, not hidden)
  ROW      a definition, immutable: id, family, source, path, act, condition, prediction, check, provenance,
           nondeterministic, note
  GRADE    one grade of one row against one record set: CONFIRMED / REFUTED / UNTESTED, the record that graded it
           (a repo path, a line that exists, a quote the line contains), the day, who graded it, `unreviewed`
           where it is a model's own, `strength` WEAK / INDIRECT where the confirmation is weak or indirect
  HARVEST  the cost line of one harvest run: head, effort, self-counted tokens, the platform meter's total, rows
  PLAY     (C9-IP5, design/74 part P4) a family's rows made executable: an ORDERED act list, each act citing the ROW id it
           executes, read by tools/contract/player.py to build the tiny guest and by tools/contract/tune.py to compare its
           recorded acts with the real kernel's. A correction is a NEW PLAY that names the one it supersedes; the old is kept.

A row's current grade is a FOLD over its GRADE events, never a stored status. Old lines are never edited: the file is
APPEND-ONLY against git (the committed bytes of each store file are a prefix of the working bytes).

  python3 tools/contract/store.py --check     exit 0 only if every line parses and every rule holds
  python3 tools/contract/store.py --view      the fold: one line per row, current grade, strength, record
  python3 tools/contract/store.py --cost      the HARVEST lines, both meters, per row
  python3 tools/contract/store.py --append FILE 'JSON'   validate the store WITH the new event, then append one line
  python3 tools/contract/store.py --append-batch EVENTS.jsonl   validate the store WITH a SET of events, then append them all
  python3 tools/contract/store.py --plays     the PLAY events: per family the chain, the head, the act count

  --store DIR   the store folder (default planning/contracts under the repo root)
  --root DIR    where record paths resolve (default the repo root this file lives in)

THE INSTRUMENT READS AND NEVER GATES: nothing here is called from a close, a sweep or a gate step. The writer is ONE
function, `append_events`: it writes only after the whole store WITH every new line passes every rule. `--append` is the batch
of one (one line to the store file the caller names). `--append-batch EVENTS.jsonl` is the SET: each line of EVENTS.jsonl is
`{"file": "<family>.jsonl", "event": {...}}` (a bare store file name, an event object); the lines are appended, in the order
given within each file, to a SCRATCH COPY of the store, the whole copy is validated ONCE, and if any rule fails NOTHING is
written and every problem is printed. It exists because a model-sourced harvest cannot go in one line at a time: a ROW citing
a harvest is refused while no HARVEST line defines it, and a HARVEST is refused while its ROW lines do not number its
rows_stored; the pair is lawful only as a set. The lines are re-serialised as `--append` does (json.dumps, ensure_ascii off).
A last line of EVENTS.jsonl with no newline is read as a whole line; a blank line, an unparseable line, a `file` that is not
a bare `*.jsonl` name, or an `event` that is not an object is refused, naming the line.
THE CAP: a batch spanning several files is validated whole and written file by file, one write per file; a crash between two
file writes leaves a prefix. A batch confined to one file is one write.

THE GRADE CITES THE BOOT'S LINE, NEVER THE HARNESS'S (C9-MAINT-17, for NEW events only): a held serial file carries, between the
boot's own lines, the harness's progress and summary lines, each beginning with a hash and a space (join.py `is_harness_line`, the
ONE definition; this tool imports it). A GRADE event whose `record` or any `also` cites such a line is refused (`RECORD-ON-HARNESS-LINE`),
in `--append`, `--append-batch` and `--check`, IF IT IS NEW. New is a line number past its file's count in HARNESS_RECORD_ERA (a file not
in the table is new throughout); the held events at or before the era stand as frozen history outside the rule's reach (the record is
never rewritten). The era is a constant of this tool, measured from the committed bytes at the landing's base, and its digests make
it unable to move silently. `python3 tools/contract/recordcheck.py` lists what the rule would find over the whole store.
"""
import argparse
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
DEFAULT_STORE = os.path.join(REPO, "planning", "contracts")

EVENT_KINDS = ("PIN", "ROW", "GRADE", "HARVEST", "PLAY")
GRADES = ("CONFIRMED", "REFUTED", "UNTESTED")
STRENGTHS = (None, "WEAK", "INDIRECT")
GRADED_BY = ("MODEL", "SCRIPT", "HAND")
PROVENANCE_CLASSES = ("SCRIPT", "MODEL-READ", "HAND")
SOURCE_KINDS = ("KERNEL", "MEASURED")
# IP2's closed check vocabulary (planning/exec/C9-IP2-...md section 1, F1). The parameters of each kind are IP2's to
# name; this store holds the kind and refuses any other.
CHECK_KINDS = ("line_present", "line_absent", "order", "count_between", "first_adjacent", "stamp_min", "stamp_max")
WHEN_KEYS = ("serial_has", "irq_delivered_min")

PIN_FIELDS = ("ev", "family", "day", "read_tree", "read_detail", "run_tree", "run_detail", "hole")
ROW_FIELDS = ("ev", "id", "family", "source", "path", "act", "condition", "prediction", "check", "provenance",
              "nondeterministic", "note")
GRADE_FIELDS = ("ev", "row", "against", "grade", "record", "also", "day", "graded_by", "head", "unreviewed",
                "strength", "note")
HARVEST_FIELDS = ("ev", "id", "families", "head", "effort", "day", "rows", "rows_stored", "self_counted_tokens",
                  "meter_total", "meter_mapping", "grades", "note")

# C9-IP5 (design/74 P4): the PLAY event. A family has a DECLARED PORT SET (the ports its rows speak through, the box's own table at
# src/awigos/body/vmx.c box_ports); a PLAY act outside it could never be seen by the recorder, so it is refused here. The set is data of the
# store tool, one place; player.py and tune.py read it from here.
PLAY_FIELDS = ("ev", "id", "family", "shape", "day", "acts", "supersedes", "provenance", "note")
ACT_FIELDS = ("row", "op", "size", "port", "value", "named", "n", "until")
PLAY_OPS = ("IN", "OUT")
PLAY_SIZES = (1, 2, 4)
PLAY_PROVENANCE = ("HAND", "SCRIPT")
# the kernel SHAPE a play is tuned to: the stock kernel booted without a USB controller on the line (`plain`) or with the controller of
# C9-P3k and a read-only stick (`controller`). A family's access stream can depend on the shape (the PCI mechanism does, the timer does
# not), so a play is tuned to one shape and the supersedes chain runs per family AND shape.
PLAY_SHAPES = ("plain", "controller")
FAMILY_PORTS = {
    "LX68-CLK": ((0x0040, 0x0043), (0x0061, 0x0061)),     # the 8254 and system control port B (vmx.c CL_PIT)
    "LX68-PCI": ((0x0CF8, 0x0CFF),),                      # configuration mechanism #1 (vmx.c CL_PCI)
}
FAMILY_NAMES = {"timer": "LX68-CLK", "pci": "LX68-PCI"}   # the short names the tools take

DAY = re.compile(r"^\d{4}-\d{2}-\d{2}$")
FAMILY = re.compile(r"^[A-Z0-9]+(-[A-Z0-9]+)*$")

# C9-MAINT-17: THE ERA OF THE HARNESS-LINE RULE. {store file name: the number of lines the committed file had at the landing's base,
# commit 148d506bcb80e273239c4a8c35d7a759f3adc1ea}. A GRADE event at a line number past its file's count is NEW and obeys the rule
# RECORD-ON-HARNESS-LINE; one at or before the count is held history and is not reached. A file not named here is a new family: new
# throughout. HARNESS_RECORD_ERA_SHA256 holds, per file, the sha256 of those first lines' bytes (the whole committed file at the base), so
# a test can show that the held lines have not changed and the era has not moved.
HARNESS_RECORD_ERA = {
    "linux-6.8-clock.jsonl": 45,
    "linux-6.8-mem.jsonl": 11,
    "linux-6.8-pci-direct.jsonl": 118,
    "linux-6.8-pic-i8259.jsonl": 62,
    "linux-6.8-usb-handover.jsonl": 45,
    "linux-6.8.12-dma.jsonl": 32,
    "linux-6.8.12-hid.jsonl": 57,
    "linux-6.8.12-irq.jsonl": 110,
    "linux-6.8.12-mem.jsonl": 111,
    "linux-6.8.12-modules.jsonl": 39,
    "linux-6.8.12-review.jsonl": 26,
    "linux-6.8.12-scsidisk.jsonl": 39,
    "linux-6.8.12-usbcore.jsonl": 57,
    "linux-6.8.12-usbstorage.jsonl": 33,
    "linux-6.8.12-xhci.jsonl": 92,
}
HARNESS_RECORD_ERA_SHA256 = {
    "linux-6.8-clock.jsonl":
        "0479ab702a2b8b3903caec5e6aae604634ef71fe79c75d8b07416ec56ec633ef",
    "linux-6.8-mem.jsonl":
        "804d9830add097a8da5c54085713ec8c73c6874722fe3443bb6fff0fd7828422",
    "linux-6.8-pci-direct.jsonl":
        "22e95ffd6b410a2869bff5bb203e81e39e898e36cd6f916f1b8b4bd4ddb96a96",
    "linux-6.8-pic-i8259.jsonl":
        "714b047e027548e629fa5af39d7ab8e746d3445e2fb704d69c32a00d8b59d888",
    "linux-6.8-usb-handover.jsonl":
        "01b286b2f9e5b0070496e7a3ef48a954c038c9adb4185fb1ab064e4ea126c199",
    "linux-6.8.12-dma.jsonl":
        "1780c7dd500c30e074d3bb00ffb7b132745efe994aaabf77b0ddae01b83ed7e0",
    "linux-6.8.12-hid.jsonl":
        "f0c3a9e888cc17e9516ea4503322ac2721e012d0b3ee3b48d663c87bfcb5b5c0",
    "linux-6.8.12-irq.jsonl":
        "f251f2185611f5845fad2da514fb659945ec98508e1c08027401b9867f929fb9",
    "linux-6.8.12-mem.jsonl":
        "ab4cd42fd699183f70cd94936c58cf01b69cc7b16369d71b9417ae120d12d925",
    "linux-6.8.12-modules.jsonl":
        "6753b87e5f188abf0ac92a75e1ae1ca241bc6a734e37bec85396ff9cde27485f",
    "linux-6.8.12-review.jsonl":
        "94c15daaf029bbfe06a8ff30b483334df6bb168676537105b779a08d31437c47",
    "linux-6.8.12-scsidisk.jsonl":
        "e6a730506ea4cfa2f01df16b0b3a7210ca2421882082eb4a39f8fc9b4493b234",
    "linux-6.8.12-usbcore.jsonl":
        "2775e4dc76d734a2bb035693cc1e2f366162d1e736f9f221b14066ad8473c778",
    "linux-6.8.12-usbstorage.jsonl":
        "c6f2f0237a2e6899307f295edc0df8f87708dfb2691e7674c75beb40235a3d54",
    "linux-6.8.12-xhci.jsonl":
        "33c685d9d6baf28086832484eeb37d7b46982de405244e3c17586305a05f3c1d",
}


class Violation:
    """One failed rule: which rule, where, what."""

    def __init__(self, rule, where, msg):
        self.rule, self.where, self.msg = rule, where, msg

    def __str__(self):
        return "RED %s: %s: %s" % (self.rule, self.where, self.msg)


def _nonempty_str(v):
    return isinstance(v, str) and v.strip() != ""


def _is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def read_lines(path):
    """The lines of a file as `grep -n` numbers them: split on newline only (a form feed is not a line break)."""
    with open(path, "rb") as fh:
        text = fh.read().decode("utf-8", errors="replace")
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return lines


def resolve_record(root, rec):
    """(ok, message) for one record cite {path, line, quote}: the path exists under root, the line is within the
    file, and the line contains the quote. A cite without a quote does not resolve (a bare line number is vacuous)."""
    if not isinstance(rec, dict):
        return False, "the record is not an object {path, line, quote}"
    if set(rec) != {"path", "line", "quote"}:
        return False, "a record has exactly the keys path, line, quote (got %s)" % sorted(rec)
    p, n, q = rec["path"], rec["line"], rec["quote"]
    if not _nonempty_str(p) or os.path.isabs(p) or ".." in p.replace("\\", "/").split("/"):
        return False, "the record path %r is not a relative path inside the repo" % (p,)
    if not _is_int(n) or n < 1:
        return False, "the record line %r is not a positive integer" % (n,)
    if not _nonempty_str(q):
        return False, "the record carries no quote (a bare line number is vacuous)"
    full = os.path.join(root, p)
    if not os.path.isfile(full):
        return False, "the record path does not exist: %s" % p
    lines = read_lines(full)
    if n > len(lines):
        return False, "the record line %d is past the end of %s (%d lines)" % (n, p, len(lines))
    if q not in lines[n - 1]:
        return False, "line %d of %s does not contain the quote %r" % (n, p, q)
    return True, "ok"


def _join_module():
    """tools/contract/join.py, loaded when first needed (join.py imports this module at its top, so the import is lazy here)."""
    try:
        from . import join as _j
    except ImportError:  # run as a script, or loaded by path: tools/contract is on sys.path
        import join as _j
    return _j


def is_harness_line(ln):
    """True for a line the HARNESS wrote into a held serial file (its first two characters are `# `). THE ONE DEFINITION is
    join.py's `is_harness_line` (C9-MAINT-16); this is that function, imported, so the store and the join cannot diverge."""
    return _join_module().is_harness_line(ln)


def event_is_new(fn, lineno):
    """True when the event at line `lineno` of store file `fn` is past that file's era (HARNESS_RECORD_ERA): a file not in the
    table is new throughout. Held history (False) is outside RECORD-ON-HARNESS-LINE's reach."""
    return lineno > HARNESS_RECORD_ERA.get(fn, 0)


def grade_cites(ev):
    """[(label, record)] a GRADE event cites, in order: its `record` (label "record"), then each `also` (label "also[k]").
    Tolerant: only entries that are objects."""
    out = []
    if isinstance(ev.get("record"), dict):
        out.append(("record", ev["record"]))
    if isinstance(ev.get("also"), list):
        for k, x in enumerate(ev["also"]):
            if isinstance(x, dict):
                out.append(("also[%d]" % k, x))
    return out


def harness_cites(root, ev, lines_cache=None):
    """[(label, record, line text)] of the cites of a GRADE event that RESOLVE and whose cited line is a harness line. A cite that
    does not resolve is RECORD-RESOLVES's to report, not this one's. Reads; never validates."""
    cache = {} if lines_cache is None else lines_cache
    out = []
    for lab, rec in grade_cites(ev):
        ok, _msg = resolve_record(root, rec)
        if not ok:
            continue
        if rec["path"] not in cache:
            cache[rec["path"]] = read_lines(os.path.join(root, rec["path"]))
        text = cache[rec["path"]][rec["line"] - 1]
        if is_harness_line(text):
            out.append((lab, rec, text))
    return out


def _git_committed_bytes(path):
    """The bytes of `path` at HEAD of the git repository that holds it, or None when the file is not tracked at HEAD
    (or no repository holds it). Never raises."""
    d = os.path.dirname(os.path.abspath(path))
    try:
        top = subprocess.run(["git", "-C", d, "rev-parse", "--show-toplevel"], capture_output=True, timeout=60)
        if top.returncode != 0:
            return None
        topdir = top.stdout.decode().strip()
        rel = os.path.relpath(os.path.realpath(os.path.abspath(path)), os.path.realpath(topdir))
        shown = subprocess.run(["git", "-C", topdir, "show", "HEAD:" + rel.replace(os.sep, "/")],
                               capture_output=True, timeout=60)
        if shown.returncode != 0:
            return None
        return shown.stdout
    except Exception:
        return None


class Store:
    """The parsed store: the events of every `*.jsonl` file in file-name order, each with its (file, line number)."""

    def __init__(self, store_dir, root):
        self.store_dir = store_dir
        self.root = root
        self.files = sorted(f for f in os.listdir(store_dir) if f.endswith(".jsonl")) if os.path.isdir(store_dir) else []
        self.events = []        # (file, lineno, event dict)
        self.parse_errors = []  # Violation

    def load(self):
        for fn in self.files:
            path = os.path.join(self.store_dir, fn)
            with open(path, "rb") as fh:
                raw = fh.read()
            text = raw.decode("utf-8", errors="strict")
            if text and not text.endswith("\n"):
                self.parse_errors.append(Violation("PARSE", fn, "the file does not end with a newline"))
            for i, ln in enumerate(text.split("\n"), 1):
                if i == len(text.split("\n")) and ln == "":
                    break
                where = "%s:%d" % (fn, i)
                if ln.strip() == "":
                    self.parse_errors.append(Violation("PARSE", where, "a blank line"))
                    continue
                try:
                    ev = json.loads(ln)
                except ValueError as e:
                    self.parse_errors.append(Violation("PARSE", where, "not JSON: %s" % e))
                    continue
                if not isinstance(ev, dict):
                    self.parse_errors.append(Violation("PARSE", where, "a line is not a JSON object"))
                    continue
                self.events.append((fn, i, ev))
        return self


def validate(store, git=True):
    """Every rule over a loaded store; the list of Violations (empty means the store is sound)."""
    v = list(store.parse_errors)
    pins = {}        # family -> PIN event (with its file)
    rows = {}        # id -> (file, lineno, row)
    grade_state = {}  # (row, against) -> current grade
    harvest_ids = {}
    harvest_rows = {}  # harvest id -> count of rows citing it
    cited_harvests = []  # (where, id)
    plays = {}       # id -> (family, shape) (every PLAY defined so far)
    play_head = {}   # (family, shape) -> id of the newest PLAY (the one a correction must name)

    def bad(rule, where, msg):
        v.append(Violation(rule, where, msg))

    def exact_fields(ev, fields, rule, where):
        miss = [k for k in fields if k not in ev]
        extra = [k for k in ev if k not in fields]
        if miss:
            bad(rule, where, "missing field(s) %s" % ", ".join(miss))
        if extra:
            bad(rule, where, "unknown field(s) %s" % ", ".join(extra))
        return not miss and not extra

    for fn, ln, ev in store.events:
        where = "%s:%d" % (fn, ln)
        kind = ev.get("ev")
        if kind not in EVENT_KINDS:
            bad("KIND", where, "unknown event kind %r (known: %s)" % (kind, ", ".join(EVENT_KINDS)))
            continue

        if kind == "PIN":
            if not exact_fields(ev, PIN_FIELDS, "PIN", where):
                continue
            fam = ev["family"]
            if not (_nonempty_str(fam) and FAMILY.match(fam)):
                bad("PIN", where, "family %r is not an upper-case family name" % (fam,))
                continue
            if not DAY.match(str(ev["day"])):
                bad("PIN", where, "day %r is not YYYY-MM-DD" % (ev["day"],))
            for k in ("read_tree", "read_detail", "run_tree", "run_detail", "hole"):
                if not _nonempty_str(ev[k]):
                    bad("PIN", where, "%s is empty" % k)
            if (fn, fam) in pins:
                bad("PIN", where, "a second PIN for family %s in %s" % (fam, fn))
                continue
            pins[(fn, fam)] = ev

        elif kind == "ROW":
            if not exact_fields(ev, ROW_FIELDS, "ROW-SHAPE", where):
                continue
            rid, fam = ev["id"], ev["family"]
            if not _nonempty_str(rid) or not _nonempty_str(fam):
                bad("ROW-SHAPE", where, "id or family is empty")
                continue
            if (fn, fam) not in pins:
                bad("PIN-FIRST", where, "row %s: no PIN for family %s earlier in %s" % (rid, fam, fn))
            if not rid.startswith(fam + "-"):
                bad("ROW-SHAPE", where, "id %s is not prefixed by its family %s-" % (rid, fam))
            if rid in plays:
                bad("DUPLICATE-ID", where, "id %s is already a PLAY id" % rid)
                continue
            if rid in rows:
                bad("DUPLICATE-ID", where, "id %s already defined at %s:%d" % (rid, rows[rid][0], rows[rid][1]))
                continue
            rows[rid] = (fn, ln, ev)
            pin = pins.get((fn, fam))
            src = ev["source"]
            if not isinstance(src, dict) or src.get("kind") not in SOURCE_KINDS:
                bad("ROW-SHAPE", where, "row %s: source is missing or its kind is not %s" % (rid, "/".join(SOURCE_KINDS)))
            else:
                need = ("kind", "tree", "file", "lines") if src["kind"] == "KERNEL" else ("kind", "tree", "serial", "line")
                if set(src) != set(need):
                    bad("ROW-SHAPE", where, "row %s: a %s source has exactly %s (got %s)" % (rid, src["kind"], list(need), sorted(src)))
                else:
                    for k in need:
                        if k == "line":
                            if not _is_int(src[k]) or src[k] < 1:
                                bad("ROW-SHAPE", where, "row %s: source.line is not a positive integer" % rid)
                        elif not _nonempty_str(src[k]):
                            bad("ROW-SHAPE", where, "row %s: source.%s is empty" % (rid, k))
                    if pin and src["tree"] not in (pin["read_tree"], pin["run_tree"]):
                        bad("ROW-SHAPE", where, "row %s: source.tree %r is neither tree the PIN names" % (rid, src["tree"]))
            for k in ("path", "act", "condition", "prediction"):
                if not _nonempty_str(ev[k]):
                    bad("ROW-SHAPE", where, "row %s: %s is empty" % (rid, k))
            if not isinstance(ev["note"], str):
                bad("ROW-SHAPE", where, "row %s: note is not a string" % rid)
            if not isinstance(ev["nondeterministic"], bool):
                bad("ROW-SHAPE", where, "row %s: nondeterministic is not true/false" % rid)
            chk = ev["check"]
            if chk is not None:
                if not isinstance(chk, dict) or chk.get("kind") not in CHECK_KINDS:
                    bad("CHECK-KIND", where, "row %s: check kind %r is not in IP2's closed list (%s)" % (
                        rid, chk.get("kind") if isinstance(chk, dict) else chk, ", ".join(CHECK_KINDS)))
                elif "when" in chk:
                    w = chk["when"]
                    if not isinstance(w, dict) or not w or any(k not in WHEN_KEYS for k in w):
                        bad("CHECK-KIND", where, "row %s: a when-guard has only %s" % (rid, " / ".join(WHEN_KEYS)))
            prov = ev["provenance"]
            if not isinstance(prov, dict) or prov.get("class") not in PROVENANCE_CLASSES:
                bad("ROW-SHAPE", where, "row %s: provenance.class is not one of %s" % (rid, "/".join(PROVENANCE_CLASSES)))
            elif prov["class"] == "MODEL-READ":
                if set(prov) != {"class", "head", "harvest"} or not _nonempty_str(prov.get("head")) \
                        or not _nonempty_str(prov.get("harvest")):
                    bad("ROW-SHAPE", where, "row %s: a MODEL-READ provenance names its head and harvest id" % rid)
                else:
                    cited_harvests.append((where, prov["harvest"]))
                    harvest_rows[prov["harvest"]] = harvest_rows.get(prov["harvest"], 0) + 1
            elif set(prov) != {"class"}:
                bad("ROW-SHAPE", where, "row %s: a %s provenance is {class} only" % (rid, prov["class"]))

        elif kind == "GRADE":
            if not exact_fields(ev, GRADE_FIELDS, "GRADE-SHAPE", where):
                continue
            rid = ev["row"]
            if rid not in rows:
                bad("GRADE-ROW", where, "grade names the row %r, which no earlier line defines" % (rid,))
                continue
            g = ev["grade"]
            if g not in GRADES:
                bad("GRADE-VOCAB", where, "grade %r is outside the three (%s)" % (g, "/".join(GRADES)))
                continue
            if not DAY.match(str(ev["day"])):
                bad("GRADE-SHAPE", where, "day %r is not YYYY-MM-DD" % (ev["day"],))
            if not _nonempty_str(ev["against"]):
                bad("GRADE-SHAPE", where, "against is empty")
            if ev["graded_by"] not in GRADED_BY:
                bad("GRADE-SHAPE", where, "graded_by %r is not %s" % (ev["graded_by"], "/".join(GRADED_BY)))
            if not isinstance(ev["unreviewed"], bool):
                bad("GRADE-SHAPE", where, "unreviewed is not true/false")
            elif ev["graded_by"] == "MODEL":
                if not ev["unreviewed"]:
                    bad("GRADE-UNREVIEWED", where, "a MODEL's own grade is unreviewed until a script or a hand re-derives it")
                if not _nonempty_str(ev["head"]):
                    bad("GRADE-SHAPE", where, "a MODEL grade names its head")
            elif ev["unreviewed"] or ev["head"] is not None:
                bad("GRADE-SHAPE", where, "a %s grade is reviewed and names no head" % ev["graded_by"])
            if ev["strength"] not in STRENGTHS:
                bad("GRADE-SHAPE", where, "strength %r is not WEAK / INDIRECT / null" % (ev["strength"],))
            elif ev["strength"] is not None and g != "CONFIRMED":
                bad("GRADE-SHAPE", where, "strength belongs to a CONFIRMED grade only")
            if not isinstance(ev["note"], str):
                bad("GRADE-SHAPE", where, "note is not a string")
            if g == "UNTESTED":
                if ev["record"] is not None or ev["also"]:
                    bad("GRADE-SHAPE", where, "an UNTESTED grade carries no record (the unresolved shorthand goes in the note)")
            else:
                ok, msg = resolve_record(store.root, ev["record"])
                if not ok:
                    bad("RECORD-RESOLVES", where, "%s of row %s: %s" % (g, rid, msg))
                if not isinstance(ev["also"], list):
                    bad("GRADE-SHAPE", where, "also is not a list")
                else:
                    for k, extra in enumerate(ev["also"]):
                        ok2, msg2 = resolve_record(store.root, extra)
                        if not ok2:
                            bad("RECORD-RESOLVES", where, "%s of row %s, also[%d]: %s" % (g, rid, k, msg2))
                if event_is_new(fn, ln):
                    for lab, rec, _text in harness_cites(store.root, ev):
                        bad("RECORD-ON-HARNESS-LINE", where, "%s of row %s: %s cites %s line %d, a line the harness wrote (it begins "
                            "with a hash and a space), not the boot's own line; cite the boot's line (C9-MAINT-17)" % (
                                g, rid, lab, rec["path"], rec["line"]))
                if g == "REFUTED" and ev["unreviewed"]:
                    bad("REFUTED-REVIEWED", where, "a REFUTED is final in the store: it comes from a resolved record at "
                        "a reviewer's, a script's or a hand's grade, never from an unreviewed model grade")
            key = (rid, ev["against"])
            prev = grade_state.get(key)
            if prev == "REFUTED" and g != "REFUTED":
                bad("NEVER-LOOSENS", where, "row %s against %s is REFUTED and final; only a NEW row corrects it" % (rid, ev["against"]))
            elif prev == "CONFIRMED" and g == "UNTESTED":
                bad("NEVER-LOOSENS", where, "row %s against %s was CONFIRMED; CONFIRMED to UNTESTED is refused" % (rid, ev["against"]))
            else:
                grade_state[key] = g

        elif kind == "PLAY":
            if not exact_fields(ev, PLAY_FIELDS, "PLAY-SHAPE", where):
                continue
            pid, fam = ev["id"], ev["family"]
            if not _nonempty_str(pid) or not _nonempty_str(fam):
                bad("PLAY-SHAPE", where, "id or family is empty")
                continue
            if not pid.startswith(fam + "-P"):
                bad("PLAY-SHAPE", where, "play id %s is not prefixed by its family and P (%s-P...)" % (pid, fam))
            if pid in rows or pid in plays or pid in harvest_ids:
                bad("DUPLICATE-ID", where, "id %s is already defined" % pid)
                continue
            if (fn, fam) not in pins:
                bad("PLAY-FAMILY", where, "play %s: no PIN for family %s earlier in %s" % (pid, fam, fn))
            if fam not in FAMILY_PORTS:
                bad("PLAY-FAMILY", where, "play %s: family %s has no declared port set (known: %s)" % (
                    pid, fam, ", ".join(sorted(FAMILY_PORTS))))
            if not DAY.match(str(ev["day"])):
                bad("PLAY-SHAPE", where, "day %r is not YYYY-MM-DD" % (ev["day"],))
            prov = ev["provenance"]
            if not isinstance(prov, dict) or set(prov) != {"class"} or prov.get("class") not in PLAY_PROVENANCE:
                bad("PLAY-SHAPE", where, "play %s: provenance is {class: %s}" % (pid, "/".join(PLAY_PROVENANCE)))
            if not isinstance(ev["note"], str):
                bad("PLAY-SHAPE", where, "note is not a string")
            shape = ev["shape"]
            if shape not in PLAY_SHAPES:
                bad("PLAY-SHAPE", where, "play %s: shape %r is not %s" % (pid, shape, "/".join(PLAY_SHAPES)))
            sup = ev["supersedes"]
            head = play_head.get((fam, shape))
            if sup is None:
                if head is not None:
                    bad("PLAY-SUPERSEDES", where, "play %s: family %s shape %s already has the play %s; a correction names the play it "
                        "supersedes (the old one is kept, never edited)" % (pid, fam, shape, head))
            elif not _nonempty_str(sup) or sup not in plays:
                bad("PLAY-SUPERSEDES", where, "play %s supersedes %r, which no earlier line defines as a play" % (pid, sup))
            elif plays[sup] != (fam, shape):
                bad("PLAY-SUPERSEDES", where, "play %s supersedes %s, a play of %s shape %s" % (pid, sup, plays[sup][0], plays[sup][1]))
            elif sup != head:
                bad("PLAY-SUPERSEDES", where, "play %s supersedes %s, which is not the newest play of %s shape %s (%s)" % (pid, sup, fam, shape, head))
            acts = ev["acts"]
            if not isinstance(acts, list) or not acts:
                bad("PLAY-SHAPE", where, "play %s: acts is not a non-empty list" % pid)
                acts = []
            ports = FAMILY_PORTS.get(fam, ())
            for k, act in enumerate(acts):
                aw = "%s act[%d]" % (where, k)
                if not isinstance(act, dict):
                    bad("PLAY-ACT", aw, "an act is not an object")
                    continue
                if not exact_fields(act, ACT_FIELDS, "PLAY-ACT", aw):
                    continue
                rid = act["row"]
                if not _nonempty_str(rid):
                    bad("PLAY-ROW", aw, "the act cites no row (every act cites the ROW id it executes)")
                elif rid not in rows:
                    bad("PLAY-ROW", aw, "the act cites row %r, which no earlier line defines" % rid)
                elif rows[rid][2].get("family") != fam:
                    bad("PLAY-ROW", aw, "the act cites row %s of family %s, in a play of family %s" % (rid, rows[rid][2].get("family"), fam))
                if act["op"] not in PLAY_OPS:
                    bad("PLAY-ACT", aw, "op %r is not %s" % (act["op"], "/".join(PLAY_OPS)))
                if not _is_int(act["size"]) or act["size"] not in PLAY_SIZES:
                    bad("PLAY-ACT", aw, "size %r is not 1, 2 or 4" % (act["size"],))
                if not _is_int(act["port"]) or not any(lo <= act["port"] <= hi for lo, hi in ports):
                    bad("PLAY-ACT", aw, "port %r is outside the declared port set of %s (%s)" % (
                        act["port"], fam, ", ".join("0x%X-0x%X" % (lo, hi) for lo, hi in ports) or "none"))
                if act["op"] == "OUT":
                    lim = (1 << (8 * act["size"])) if act["size"] in PLAY_SIZES else 1
                    if not _is_int(act["value"]) or not 0 <= act["value"] < lim:
                        bad("PLAY-ACT", aw, "an OUT act writes a value of its size (got %r)" % (act["value"],))
                elif act["value"] is not None:
                    bad("PLAY-ACT", aw, "an IN act carries value null (the answer is the box's)")
                if not isinstance(act["named"], bool):
                    bad("PLAY-ACT", aw, "named is not true/false")
                elif act["named"] and act["op"] != "OUT":
                    bad("PLAY-ACT", aw, "only an OUT act can name its value (an IN's value is the box's answer)")
                if not _is_int(act["n"]) or not 1 <= act["n"] <= 65535:
                    bad("PLAY-ACT", aw, "n (the run length) is an integer 1..65535 (got %r)" % (act["n"],))
                u = act["until"]
                if u is not None:
                    if act["op"] != "IN":
                        bad("PLAY-ACT", aw, "until belongs to an IN act (a poll)")
                    elif not isinstance(u, dict) or set(u) != {"mask", "want"} or not _is_int(u["mask"]) or not _is_int(u["want"]) \
                            or u["mask"] <= 0 or u["want"] & ~u["mask"]:
                        bad("PLAY-ACT", aw, "until is {mask, want} with want inside mask (got %r)" % (u,))
            plays[pid] = (fam, shape)
            play_head[(fam, shape)] = pid

        elif kind == "HARVEST":
            if not exact_fields(ev, HARVEST_FIELDS, "HARVEST", where):
                continue
            hid = ev["id"]
            if not _nonempty_str(hid):
                bad("HARVEST", where, "id is empty")
                continue
            if hid in harvest_ids:
                bad("HARVEST", where, "harvest id %s already defined at %s" % (hid, harvest_ids[hid]))
                continue
            harvest_ids[hid] = where
            for k in ("rows", "rows_stored", "self_counted_tokens", "meter_total"):
                if not _is_int(ev[k]) or ev[k] < 0:
                    bad("HARVEST", where, "%s is not a non-negative integer" % k)
            for k in ("head", "meter_mapping", "day"):
                if not _nonempty_str(ev[k]):
                    bad("HARVEST", where, "%s is empty" % k)
            if not isinstance(ev["families"], list) or not ev["families"]:
                bad("HARVEST", where, "families is not a non-empty list")
            if not isinstance(ev["grades"], dict) or any(k not in GRADES or not _is_int(x) for k, x in ev["grades"].items()):
                bad("HARVEST", where, "grades is not {CONFIRMED/REFUTED/UNTESTED: count}")
            if ev["effort"] is not None and not isinstance(ev["effort"], str):
                bad("HARVEST", where, "effort is not a string or null")

    for where, hid in cited_harvests:
        if hid not in harvest_ids:
            bad("HARVEST", where, "the row cites harvest %r, which no HARVEST line defines" % hid)
    # (cost-line truth) a HARVEST's rows_stored equals the ROW events that cite it
    for fn, ln, ev in store.events:
        if ev.get("ev") == "HARVEST" and _is_int(ev.get("rows_stored")) and ev.get("id") in harvest_ids:
            n = harvest_rows.get(ev["id"], 0)
            if n != ev["rows_stored"]:
                bad("HARVEST", "%s:%d" % (fn, ln), "rows_stored is %d but %d ROW events cite harvest %s" % (ev["rows_stored"], n, ev["id"]))

    if git:
        for fn in store.files:
            path = os.path.join(store.store_dir, fn)
            committed = _git_committed_bytes(path)
            if committed is None:
                continue
            with open(path, "rb") as fh:
                work = fh.read()
            if not work.startswith(committed):
                k = 0
                lim = min(len(work), len(committed))
                while k < lim and work[k] == committed[k]:
                    k += 1
                line_no = committed[:k].count(b"\n") + 1
                bad("APPEND-ONLY", "%s:%d" % (fn, line_no), "the committed lines of %s are not a prefix of the working lines "
                    "(first difference at committed line %d)" % (fn, line_no))
    return v


def fold(store):
    """The computed view: one dict per ROW in file order. A row's grade is the fold of its GRADE events: per record set
    (`against`) the last grade; the row's current grade is REFUTED if any record set refutes it, else CONFIRMED if any
    confirms it, else UNTESTED. Tolerant: it reads, it does not validate."""
    rows = {}
    order = []
    per = {}
    for fn, ln, ev in store.events:
        if ev.get("ev") == "ROW" and isinstance(ev.get("id"), str) and ev["id"] not in rows:
            rows[ev["id"]] = ev
            order.append(ev["id"])
            per[ev["id"]] = {}
        elif ev.get("ev") == "GRADE" and ev.get("row") in rows and ev.get("grade") in GRADES:
            per[ev["row"]][ev.get("against")] = ev
    out = []
    for rid in order:
        r = rows[rid]
        sel = list(per[rid].values())
        grades = [g["grade"] for g in sel]
        cur = "REFUTED" if "REFUTED" in grades else "CONFIRMED" if "CONFIRMED" in grades else "UNTESTED"
        top = [g for g in sel if g["grade"] == cur]
        strength = None
        if cur == "CONFIRMED" and top:
            strengths = [g.get("strength") for g in top]
            strength = None if None in strengths else ("INDIRECT" if "INDIRECT" in strengths else "WEAK")
        rec = top[0]["record"] if top and top[0].get("record") else None
        src = r.get("source") or {}
        src_s = "%s:%s" % (src.get("file"), src.get("lines")) if src.get("kind") == "KERNEL" else \
            "%s:%s" % (src.get("serial"), src.get("line"))
        out.append({"id": rid, "family": r.get("family"), "source": src_s, "grade": cur, "strength": strength,
                    "record": rec, "per_record": {k: g["grade"] for k, g in per[rid].items()}, "row": r,
                    "unreviewed": any(g.get("unreviewed") for g in sel)})
    return out


def plays(store):
    """The PLAY events in file order, each with its file and line: [(file, lineno, event)]. Tolerant: it reads, it does not validate."""
    return [(fn, ln, ev) for fn, ln, ev in store.events if ev.get("ev") == "PLAY" and isinstance(ev.get("id"), str)]


def current_play(store, family, shape="plain"):
    """The newest PLAY of `family` tuned to `shape` (the head of its supersedes chain), or None. The tuner and the player read ONLY this."""
    heads = [ev for _fn, _ln, ev in plays(store) if ev.get("family") == family and ev.get("shape") == shape]
    return heads[-1] if heads else None


def play_lines(store):
    out = []
    heads = {}
    for _fn, _ln, ev in plays(store):
        heads[(ev.get("family"), ev.get("shape"))] = ev["id"]
    for fn, ln, ev in plays(store):
        out.append("%-16s %-9s %-10s supersedes=%-14s acts=%-3d %s  [%s:%d]" % (
            ev["id"], ev.get("family"), ev.get("shape"), ev.get("supersedes") or "-", len(ev.get("acts") or []),
            "HEAD" if heads.get((ev.get("family"), ev.get("shape"))) == ev["id"] else "old ", fn, ln))
    return out


def view_lines(store):
    lines = []
    for f in fold(store):
        rec = "%s:%d" % (f["record"]["path"].rsplit("/", 1)[-1], f["record"]["line"]) if f["record"] else "-"
        per = " ".join("%s=%s" % (k, g) for k, g in f["per_record"].items())
        lines.append("%-18s %-44s %-9s %-8s %s   [%s]" % (f["id"], f["source"][:44], f["grade"], f["strength"] or "-", rec, per))
    return lines


def cost_lines(store):
    hs = [ev for _fn, _ln, ev in store.events if ev.get("ev") == "HARVEST"]
    out = ["%-9s %-10s %-7s %5s %7s  %9s %9s  %8s %8s  %s" % (
        "HARVEST", "HEAD", "EFFORT", "ROWS", "SELF-TK", "METER-TK", "(mapping)", "SELF/ROW", "METER/ROW", "GRADES AT HARVEST")]
    by_head = {}
    for h in hs:
        n = h["rows_stored"] or 1
        out.append("%-9s %-10s %-7s %5d %7d  %9d %9s  %8d %8d  %s" % (
            h["id"], h["head"], h["effort"] or "-", h["rows_stored"], h["self_counted_tokens"], h["meter_total"],
            "UNVERIFIED" if "UNVERIFIED" in h["meter_mapping"] else "stated", h["self_counted_tokens"] // n,
            h["meter_total"] // n, " ".join("%s=%d" % (k, x) for k, x in h["grades"].items())))
        t = by_head.setdefault(h["head"], [0, 0, 0, 0])
        t[0] += h["rows_stored"]; t[1] += h["self_counted_tokens"]; t[2] += h["meter_total"]; t[3] += 1
    out.append("")
    out.append("BY HEAD (the four meter totals are carried in the order printed at board :6779 and their mapping to "
               "rounds is UNVERIFIED; a head's SUM does not depend on that mapping):")
    for head, (rows, selfk, meter, runs) in by_head.items():
        out.append("  %-10s runs=%d rows=%d self-counted=%d meter=%d   self/row=%d meter/row=%d   meter/self=%.1f" % (
            head, runs, rows, selfk, meter, selfk // max(rows, 1), meter // max(rows, 1), meter / max(selfk, 1)))
    return out


def load(store_dir=None, root=None):
    return Store(store_dir or DEFAULT_STORE, root or REPO).load()


def append_event(store_file, event, store_dir=None, root=None):
    """Append ONE event line to `store_file` (a file inside the store folder) after the whole store WITH that line
    passes every rule. Returns the list of Violations; the file is written only when it is empty. The batch of one."""
    return append_events([(store_file, event)], store_dir, root)


def append_events(pairs, store_dir=None, root=None):
    """Append a SET of events, `pairs` = [(store_file, event), ...], after the whole store WITH every new line passes every
    rule. The lines go in the order given within each file. All are appended to a scratch copy and the copy is validated
    once; the real files are written only when it passes, one write per file, in the order the files first appear.
    Returns the list of Violations; an empty list means every line was written. THE CAP: a set spanning several files is
    written file by file, so a crash between two writes leaves a prefix; a set inside one file is one write."""
    if not pairs:
        return [Violation("BATCH", "append", "the batch holds no events")]
    store_dir = store_dir or os.path.dirname(os.path.abspath(pairs[0][0]))
    root = root or REPO
    order = []      # store files in the order they first appear
    lines = {}      # store file -> [encoded line, ...] in batch order
    for store_file, event in pairs:
        if store_file not in lines:
            order.append(store_file)
            lines[store_file] = []
        lines[store_file].append((json.dumps(event, ensure_ascii=False) + "\n").encode("utf-8"))
    names = {}
    for store_file in order:
        base = os.path.basename(store_file)
        if base in names and os.path.abspath(names[base]) != os.path.abspath(store_file):
            return [Violation("PARSE", base, "two different files of this name in one batch; refusing to append")]
        names[base] = store_file
        if os.path.exists(store_file):
            with open(store_file, "rb") as fh:
                existing = fh.read()
            if existing and not existing.endswith(b"\n"):
                return [Violation("PARSE", base, "the file does not end with a newline; refusing to append")]
    import shutil
    import tempfile
    tmp = tempfile.mkdtemp(prefix="contract-append-")
    try:
        for fn in os.listdir(store_dir):
            if fn.endswith(".jsonl"):
                shutil.copy2(os.path.join(store_dir, fn), os.path.join(tmp, fn))
        for store_file in order:
            with open(os.path.join(tmp, os.path.basename(store_file)), "ab") as fh:
                fh.write(b"".join(lines[store_file]))
        problems = validate(Store(tmp, root).load(), git=False)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if problems:
        return problems
    for store_file in order:
        with open(store_file, "ab") as fh:
            fh.write(b"".join(lines[store_file]))
    return []


def read_batch(path, store_dir):
    """The events file of `--append-batch`: ([(store_file path, event)], [Violation]). One JSON object a line,
    `{"file": "<bare *.jsonl name>", "event": {...}}`. A final line with no newline is a whole line; a blank line, a
    non-object, a wrong key set, a `file` that is not a bare *.jsonl name, an `event` that is not an object is a Violation
    naming the line. Nothing is written here."""
    name = os.path.basename(path)
    with open(path, "rb") as fh:
        raw = fh.read()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as e:
        return [], [Violation("BATCH", name, "the events file is not UTF-8: %s" % e)]
    parts = text.split("\n")
    if parts and parts[-1] == "":
        parts.pop()
    pairs, bad = [], []
    if not parts:
        bad.append(Violation("BATCH", name, "the events file holds no lines"))
    for i, ln in enumerate(parts, 1):
        where = "%s:%d" % (name, i)
        if ln.strip() == "":
            bad.append(Violation("BATCH", where, "a blank line"))
            continue
        try:
            item = json.loads(ln)
        except ValueError as e:
            bad.append(Violation("BATCH", where, "not JSON: %s" % e))
            continue
        if not isinstance(item, dict) or set(item) != {"file", "event"}:
            bad.append(Violation("BATCH", where, "a line is an object with exactly the keys file and event"))
            continue
        fn, ev = item["file"], item["event"]
        if not _nonempty_str(fn) or not fn.endswith(".jsonl") or fn == ".jsonl" or "/" in fn or "\\" in fn or fn.startswith("."):
            bad.append(Violation("BATCH", where, "file %r is not a bare store file name (<family>.jsonl)" % (fn,)))
            continue
        if not isinstance(ev, dict):
            bad.append(Violation("BATCH", where, "event is not a JSON object"))
            continue
        pairs.append((os.path.join(store_dir, fn), ev))
    return pairs, bad


def main(argv=None):
    ap = argparse.ArgumentParser(description="The contract store: check, view, cost, append.")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--view", action="store_true")
    ap.add_argument("--cost", action="store_true")
    ap.add_argument("--plays", action="store_true")
    ap.add_argument("--append", nargs=2, metavar=("FILE", "JSON"))
    ap.add_argument("--append-batch", metavar="EVENTS.jsonl",
                    help="append a SET of events, each line {\"file\": \"<family>.jsonl\", \"event\": {...}}, all or none "
                         "(one write per file; a crash between two files' writes leaves a prefix)")
    ap.add_argument("--store", default=DEFAULT_STORE)
    ap.add_argument("--root", default=REPO)
    ap.add_argument("--no-git", action="store_true", help="skip the append-only-against-git rule")
    a = ap.parse_args(argv)
    if not (a.check or a.view or a.cost or a.plays or a.append or a.append_batch):
        ap.print_help()
        return 2
    if a.append and a.append_batch:
        print("RED USAGE: --append and --append-batch are two writers; give one")
        return 2
    if a.append_batch:
        try:
            pairs, problems = read_batch(a.append_batch, a.store)
        except OSError as e:
            print("RED BATCH: cannot read the events file: %s" % e)
            return 1
        if not problems:
            problems = append_events(pairs, a.store, a.root)
        for p in problems:
            print(p)
        if problems:
            print("NOT APPENDED: %d rule(s) failed" % len(problems))
            return 1
        files = []
        for f, _e in pairs:
            if f not in files:
                files.append(f)
        print("APPENDED %d line(s) to %d file(s): %s" % (len(pairs), len(files), ", ".join(os.path.basename(f) for f in files)))
        return 0
    if a.append:
        try:
            ev = json.loads(a.append[1])
        except ValueError as e:
            print("RED PARSE: the event is not JSON: %s" % e)
            return 1
        target = a.append[0] if os.path.isabs(a.append[0]) else os.path.join(a.store, a.append[0])
        problems = append_event(target, ev, a.store, a.root)
        for p in problems:
            print(p)
        if problems:
            print("NOT APPENDED: %d rule(s) failed" % len(problems))
            return 1
        print("APPENDED one line to %s" % target)
        return 0
    store = load(a.store, a.root)
    rc = 0
    if a.check:
        problems = validate(store, git=not a.no_git)
        for p in problems:
            print(p)
        n_rows = sum(1 for _f, _l, e in store.events if e.get("ev") == "ROW")
        n_grades = sum(1 for _f, _l, e in store.events if e.get("ev") == "GRADE")
        if problems:
            print("CHECK RED: %d rule violation(s) in %d event(s)" % (len(problems), len(store.events)))
            rc = 1
        else:
            print("CHECK GREEN: %d file(s), %d event(s), %d row(s), %d grade(s); every rule holds" % (
                len(store.files), len(store.events), n_rows, n_grades))
    if a.view:
        for ln in view_lines(store):
            print(ln)
    if a.cost:
        for ln in cost_lines(store):
            print(ln)
    if a.plays:
        for ln in play_lines(store):
            print(ln)
    return rc


if __name__ == "__main__":
    sys.exit(main())
