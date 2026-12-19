#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: operator-tooling ·
# Vocabulary is OS-architecture: a read-only reader over the append-only board log. One mode
# prints a small digest of the whole log, one mode prints one row per physical line from a
# given line to the end. The reader writes nothing, and it reads the log's folded view from
# the existing board tool (tools/board/board.py) rather than folding it a second way.
# NON-GOAL: no offensive capability of any kind. Full declaration: SCOPE-STATEMENT.md.
"""boardread — THE BOARD READER: a digest of the log, and the drain from a line.

    boardread.py digest LOG        a digest of the whole log in under 3 KB
    boardread.py since LOG N       one row per physical line from line N to the end of LOG

EXIT 0 ok   2 the log cannot be read   3 a bad argument (named on stderr)

THIS TOOL IS A VIEW. IT WRITES NOTHING: not to LOG, not to any file. It makes no folder and
leaves no cache. (tests/test_c9_maint22_the_board_reader.py holds the log's sha256 equal
before and after, and holds the cwd and the tool's own folder unchanged.)

THE TRAP THIS EXISTS FOR (driven 2026-10-15, board.py's own file-event.sh printed SELF-HEAL,
"the log's last byte was not a newline", on a filing): the log's last line is sometimes
UNTERMINATED. `wc -l` counts newline bytes, so it prints one short; `grep -c ''` and python's
split count the unterminated last line as a line. This reader counts it as a row, prints both
counts as `LINES grep-count=X wc-count=Y`, and prints a FLAG line when they differ.

THE ROW (`since`): `LINE ITEM VERB SEAT CLAUSE` separated by one space, where ITEM is the
first 40 characters of the item, VERB is the verb's name without its parenthesised argument
(`HELD(on: x)` reads HELD), SEAT is the seat, and CLAUSE is the first 100 characters of the
clause. A line that is not an EVT line is an OTHER row (`LINE - OTHER - TEXT`), never skipped,
blank lines and comment lines included. After the rows, the LAST VERB SEEN for each item in
the rows over the WHOLE log is printed, labelled `last-verb`: it is the last verb written for
the item, NOT the item's state (the state is a fold reading and is board.py's to word).

ONE EVENT PER PHYSICAL LINE. A glued line (two events on one physical line, four in the log
today) is ONE row here and counts once in the digest; board.py names them and reads them as
two. Named, not built: who holds the next move (a fold reading), a glued-line splitter in the
drain, a watch mode.

THE DIGEST CORE IS COPIED. See the MARK below: the source, its sha256, the date, and the
three changes. The copied functions are `digest_file`, `digest_events` and `render_events`.
The fold is NOT copied: the open pendings come from board.py itself, imported by a path from
this file's own location (never from the working directory), so the repo keeps ONE fold and
ONE grammar. Everything below the COPIED REGION END line is new code.
"""
import collections
import hashlib
import importlib.util
import os
import re
import sys

# ======================================================================================
# MARK (read by tests/test_c9_maint22_the_board_reader.py, A5; keep the key names)
#
# MARK-SOURCE: <HOME>/Documents/Cursor/tools/coding-auto/cx/index.py
# MARK-SHA256: c26c83bc0ff3c219bbf89d4c5258ea252c797a826f3330cff46ece20c64fb89e
# MARK-DATE: 2026-10-15
# MARK-COPIED: digest_file, digest_events (the counting part), render_events
# MARK-CHANGE-A: the event count line in render_events says `one event per physical line, so
#     a glued line counts once; board.py names them`.
# MARK-CHANGE-B: the fold section is NOT copied. digest_events keeps its counting part only
#     (no `verbs` argument, no `record` module); the open pendings are read from board.py
#     (`read_events`, `fold`, `open_pendings`), imported by a path from __file__, and
#     render_events prints them in place of the copy's fold section.
# MARK-CHANGE-C: render_events also prints the event count board.py's reader gives, labelled,
#     so the difference from the physical-line count shows by itself.
# NO OTHER CHANGE. The tail's 170-character cut and the LINES line are applied by the driver
# below the COPIED REGION END line, not inside the copied functions.
# ======================================================================================

# --------------------------------------------------------- COPIED REGION BEGIN ----------


def digest_file(path, head=5, tail=5):
    size, lines, h = os.path.getsize(path), 0, hashlib.sha256()
    first, last = [], collections.deque(maxlen=tail)
    with open(path, "rb") as fh:
        for raw in fh:
            h.update(raw)
            lines += 1
            line = raw.decode("utf-8", "replace").rstrip("\n")[:200]
            if len(first) < head:
                first.append(line)
            last.append(line)
    return {"path": os.path.abspath(path), "bytes": size, "lines": lines, "sha256": h.hexdigest(), "head": first, "tail": list(last)}


def digest_events(path, tail=5):
    """Lenient: lines that are not events are counted, never fatal. (CHANGE B: the counting part only; no fold here.)"""
    d = digest_file(path, head=0, tail=tail)
    by_verb, by_seat, by_month, items = collections.Counter(), collections.Counter(), collections.Counter(), set()
    evt = other = 0
    first = last = None
    parts_re = re.compile(r"^EVT \| (\d{4}-\d{2}-\d{2}) \| ([^|]*?) \| ([A-Z][A-Z0-9-]*)(?:\(.*?\))? \| ([^|]*?) \|")
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            m = parts_re.match(line)
            if not m:
                if line.strip() and not line.lstrip().startswith("#"):
                    other += 1
                continue
            evt += 1
            date, item, verb, seat = m.groups()
            by_verb[verb] += 1
            by_seat[seat.strip()] += 1
            by_month[date[:7]] += 1
            items.add(item)
            first = first or date
            last = date
    d.update({"events": evt, "other_lines": other, "items": len(items), "first": first, "last": last,
              "by_verb": by_verb.most_common(), "by_seat": by_seat.most_common(8), "by_month": sorted(by_month.items())})
    return d


def render_events(d):
    out = ["# Digest: %s" % d["path"], "", "- %d bytes, %d lines, sha256 %s" % (d["bytes"], d["lines"], d["sha256"][:16]),
           # CHANGE A: the wording of the event count line.
           "- %d event lines (one event per physical line, so a glued line counts once; board.py names them), %d other, %d items, %s to %s" % (
               d["events"], d["other_lines"], d["items"], d["first"], d["last"]),
           # CHANGE C: the count board.py's reader gives, labelled.
           "- board.py reader (its count, not this digest's): %s" % d["board_reader"], "",
           "## By verb", ", ".join("%s %d" % kv for kv in d["by_verb"]), "", "## By seat", ", ".join("%s %d" % kv for kv in d["by_seat"]), "",
           "## By month", ", ".join("%s %d" % kv for kv in d["by_month"])]
    # CHANGE B: the open pendings come from board.py's fold, not from a fold of this file's own.
    out += ["", "## Open pendings (board.py fold): %s" % d["pendings_count"]] + d["pendings"]
    out += ["", "## Tail"] + ["    " + l for l in d["tail"]]
    return "\n".join(out) + "\n"


# --------------------------------------------------------- COPIED REGION END ------------

TAIL_CUT = 170          # the digest's last-five lines are cut at this many characters
ITEM_CUT = 40           # `since`: the item's first characters
CLAUSE_CUT = 100        # `since`: the clause's first characters
PENDING_CUT = 110       # the digest's open-pending lines
PENDING_MAX = 12        # at most this many pending lines; the rest are counted
EXIT_OK, EXIT_UNREADABLE, EXIT_BAD_ARGUMENT = 0, 2, 3
RE_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def load_board_tool():
    """board.py by a path from THIS FILE's location, never from the cwd (the any-directory form)."""
    here = os.path.dirname(os.path.abspath(__file__))
    name = "_awigos_board_tool_for_boardread"
    spec = importlib.util.spec_from_file_location(name, os.path.join(here, "board.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    keep = sys.dont_write_bytecode
    sys.dont_write_bytecode = True      # a view: not even the interpreter's bytecode cache is written
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = keep
    return mod


def read_log_lines(path):
    """(lines, wc_count): `lines` are the physical lines split on newline bytes ONLY, an unterminated last
    line included, which is how `grep -c ''` counts; `wc_count` is the number of newline bytes, which is what
    `wc -l` prints."""
    with open(path, "rb") as fh:
        data = fh.read()
    pieces = data.split(b"\n")
    if pieces and pieces[-1] == b"":
        pieces.pop()
    return pieces, data.count(b"\n")


def lines_report(grep_count, wc_count):
    """The LINES line, and the FLAG line when the two counts differ."""
    out = ["LINES grep-count=%d wc-count=%d" % (grep_count, wc_count)]
    if grep_count != wc_count:
        out.append("FLAG the last line (line %d) has no final newline: `wc -l` prints %d and `grep -c ''` prints %d; "
                   "this reader counts it as a line" % (grep_count, wc_count, grep_count))
    return out


def parse_row(text):
    """(item, verb, seat, clause) for an EVT line, or None for any other line. Verb is its name only."""
    fields = text.split("|", 5)
    if len(fields) < 5 or fields[0].strip() != "EVT" or not RE_DATE.match(fields[1].strip()):
        return None
    item, verb, seat = fields[2].strip(), fields[3].strip(), fields[4].strip()
    m = re.match(r"[A-Za-z][A-Za-z0-9-]*", verb)
    verb = m.group(0) if m else verb[:20]
    clause = fields[5].strip() if len(fields) == 6 else ""
    return item, verb, seat, clause


def decode(raw):
    return raw.decode("utf-8", "replace").rstrip("\r")


def board_view(path):
    """(reader text, pending count text, pending lines) from board.py's own read and fold. A log board.py
    refuses is REPORTED with the line it names; this reader never folds a second way."""
    try:
        board_tool = load_board_tool()
        events, meta = board_tool.read_events(path)
        board = board_tool.fold(events)
    except Exception as exc:        # the refusal is printed, not hidden: a digest of a log the fold refuses says so
        line = getattr(exc, "lineno", None)
        why = ("REFUSED at line %s: %s" % (line, exc) if line is not None else "REFUSED: %s: %s" % (type(exc).__name__, exc))
        why = " ".join(str(why).split())[:200]
        return ("not available, board.py %s" % why, "not available (board.py refused the log)",
                ["FLAG board.py could not fold this log; the counts above are this digest's own"])
    reader = "%d events over %d lines, %d glue notice(s), %d alarm(s)" % (
        meta["events"], meta["lines"], len(meta["glue_notices"]), len(meta["glue_alarms"]))
    pend = sorted((p for it in board.values() for p in it.open_pendings()), key=lambda p: p.lineno)
    lines = []
    for p in pend[:PENDING_MAX]:
        if p.kind == "OWED":
            detail = "by %s: %s" % (p.owed_by, p.act)
        else:
            detail = "on: %s" % p.trigger
        lines.append(("  :%d %s %s %s" % (p.lineno, p.kind, p.item[:ITEM_CUT], detail))[:PENDING_CUT])
    if len(pend) > PENDING_MAX:
        lines.append("  (+%d more; board.py --board lists every item)" % (len(pend) - PENDING_MAX))
    return reader, str(len(pend)), lines


def cmd_digest(path):
    lines, wc_count = read_log_lines(path)
    d = digest_events(path)
    d["tail"] = [l[:TAIL_CUT] for l in d["tail"]]
    d["board_reader"], d["pendings_count"], d["pendings"] = board_view(path)
    return "\n".join(lines_report(len(lines), wc_count)) + "\n" + render_events(d)


def cmd_since(path, start):
    lines, wc_count = read_log_lines(path)
    out = lines_report(len(lines), wc_count)
    if start > len(lines):
        out.append("none")
        return "\n".join(out) + "\n"
    last_verb, rows = {}, []
    for number, raw in enumerate(lines, start=1):
        text = decode(raw)
        parsed = parse_row(text)
        if parsed is not None:
            last_verb[parsed[0]] = parsed[1]
        if number >= start:
            rows.append((number, text, parsed))
    out.append("ROWS from=%d count=%d" % (start, len(rows)))
    seen = []
    for number, text, parsed in rows:
        if parsed is None:
            out.append("%d - OTHER - %s" % (number, (text.strip() or "(blank)")[:CLAUSE_CUT]))
            continue
        item, verb, seat, clause = parsed
        out.append(("%d %s %s %s %s" % (number, item[:ITEM_CUT], verb, seat, clause[:CLAUSE_CUT])).rstrip())
        if item not in seen:
            seen.append(item)
    if seen:
        out.append("last-verb (the last verb written for the item in the whole log; NOT the item's state):")
        for item in seen:
            out.append("%s %s" % (item[:ITEM_CUT], last_verb[item]))
    return "\n".join(out) + "\n"


USAGE = "usage: boardread.py digest LOG | boardread.py since LOG N"


def parse_start(text):
    """N as an integer of at least 1, or (None, the reason)."""
    if not re.match(r"^-?[0-9]+$", text):
        return None, "argument N: %r is not an integer" % text
    value = int(text)
    if value < 1:
        return None, "argument N: %d is below 1 (lines start at 1)" % value
    return value, None


def main(argv):
    if len(argv) == 2 and argv[0] == "digest":
        mode, path, start = "digest", argv[1], None
    elif len(argv) == 3 and argv[0] == "since":
        start, why = parse_start(argv[2])
        if why:
            sys.stderr.write("boardread: %s\n%s\n" % (why, USAGE))
            return EXIT_BAD_ARGUMENT
        mode, path = "since", argv[1]
    else:
        sys.stderr.write("boardread: argument mode: expected `digest LOG` or `since LOG N`, got %r\n%s\n" % (argv, USAGE))
        return EXIT_BAD_ARGUMENT
    try:
        text = cmd_digest(path) if mode == "digest" else cmd_since(path, start)
    except OSError as exc:
        sys.stdout.write("REFUSED: %s\n" % exc)
        return EXIT_UNREADABLE
    sys.stdout.write(text)
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
