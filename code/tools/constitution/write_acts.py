#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a standard-library reader that lists every row after the cut of a copy of the record with the act of the write the row belongs to, the one
# decider's answer for that act at the row's own line and at the copy's last line, and the class of that pair of answers; it reads a copy, edits no row of it and is run once over a copy, never inside the chain and never by the row checker).
# NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""write_acts.py - THE ACT OF EACH ROW'S WRITE, FOR EVERY ROW AFTER THE CUT (AWIG-RH2 version 2 part 1; the architect's file on the rows after the cut, part 4 and its addenda).

    python3 -I tools/constitution/write_acts.py DIR --out OUT      DIR holds candidate-founding.lines and candidate-names.tsv (a copy: the final copy of the chain); OUT gets WRITE-ACTS.tsv and WRITE-ACTS-COUNTS.txt

THE LOAD is the checker's: copy_reader.read_copy, copy_reader.copy_table (AWIG-SW6E PART 6, sitting 1: the two moved, unchanged, from scenarios.py, the scenario run, a tool of proof; this file loads no proof tool), loop.Record(lines, table, axis_ids=True); the cut is the Record's own (the birth of the recording office). For every row after the cut: loop.Record.act_of_write
(the one function that tells the act of a row's write; this file keeps no table of its own, and the word lists it passes are the checker's ACT_KINDS and ACT_LISTED), the situation axes of the act's operation added as the checker adds them,
loop.decide for that act at the row's own line (with the write's rows) and at the copy's last line, and ONE class:
  ALLOWED    allowed at its line
  ORDER      refused at its line (by membership), allowed at the last line
  HOLE       refused at its line (by membership) and at the last line: a reading at two lines, named so
  FORM       refused by form at its line
  NO BIRTH   a row whose thing, or whose operation, the table holds no birth of
  LISTED     a row of a listed word (any-action, append_op, refrain): listed, not asked
A row the function cannot tell, or the decider cannot read, is UNCLASSED and the run ends with exit 1 (a row in no class is a stop). Nothing is decided by this file: it writes no cite and moves no row.
"""
import sys

sys.dont_write_bytecode = True

import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))

if not __package__:                    # run by its path: the repository root on the path, the package named and imported
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    __package__ = "tools.constitution"
    __import__(__package__)
from . import loop
from . import copy_reader as scn          # AWIG-SW6E PART 6, sitting 1: the copy's reader (read_copy, copy_table) is a product module; the name scn stays because experiment/shell reads wa.scn.read_copy and wa.scn.copy_table, and it names that reader now, no scenario tool
from . import row_check as rc

line_form = loop.line_form

ALLOWED, ORDER, HOLE, FORM, NO_BIRTH, LISTED, UNCLASSED = "ALLOWED", "ORDER", "HOLE", "FORM", "NO BIRTH", "LISTED", "UNCLASSED"
CLASSES = (ALLOWED, ORDER, HOLE, FORM, NO_BIRTH, LISTED)
COLUMNS = ("line", "actor", "row act", "row object", "row target", "form", "write line", "act actor", "operation", "act object", "act target",
           "verdict at line", "cite at line", "by at line", "verdict at last", "cite at last", "by at last", "class")


def words():
    """-> (store_words, listed_words): the act words the checker reads as not gate acts (ACT_KINDS) and the listed ones (ACT_LISTED), as the checker holds them."""
    return tuple(w for _kind, ws in rc.ACT_KINDS for w in ws), tuple(w for w, _why in rc.ACT_LISTED)


def load(d):
    """-> loop.Record over the copy in the folder d, as the checker loads one (copy_reader.read_copy, copy_table, axis written as an id)."""
    lines, names = scn.read_copy(d)
    return loop.Record(lines, scn.copy_table(names, lines), axis_ids=True)


def ask(rec, told, at):
    """-> the decider's answer for the act of a told write, at the line `at`, with the write's rows, and beside it the key "unread": the checks of the act's operation that no reading valued (AWIG-SW6E BUILD 5C: the list is THE DECIDER'S OWN answer; the ask names no axis and carries no situation).
    THE ASK HANDS THE ACT'S DETAILS to the decider (loop.decide, `details`; AWIG-SW6E BUILD 5A: the details are the act's rows' own, read through the decider's own split of a detail, loop.DETAIL_RE and Record.id_name; the act itself carries no `details` key into loop.decide, so its form path is as it was):
    the decider reads the operation's own checks at its form (loop.read_checks), so an act whose check no reading values is refused by the form's name check-unread and is never written, and the question names each such check (`unread`, in the operation's order)."""
    act = {"actor": told["actor"], "operation": told["operation"], "object": told["object"], "target": told["target"], "at": at}
    details = None
    if rec.term_set("operation", told["operation"], at) is not None:
        rows = told["rows"]          # AWIG-SW6E BUILD 5A: THE ACT'S OWN DETAILS reach the readers: the details of the act's rows (a told write's rows, else the rows of the record that restate the act: the same actor, action, object and target, next to its line), as the written form holds them
        if rows is None and told["line"] is not None:
            at_row = lambda i: line_form.decode_line(rec.lines[i - 1], rec.table)[0]
            who = lambda r: (r.get("actor"), plain(r.get("action")), plain(r.get("object")), plain(r.get("target")))
            lo = hi = told["line"]
            key = who(at_row(lo))
            while lo > 1 and who(at_row(lo - 1)) == key:
                lo -= 1
            while hi < len(rec.lines) and who(at_row(hi + 1)) == key:
                hi += 1
            rows = [at_row(i) for i in range(lo, hi + 1)]
        details = [(f, r[f].extra) for r in (rows or ()) for f in ("action", "object", "target") if isinstance(r.get(f), line_form.Detailed)] or None          # AWIG-SW6E PART 5: a K2 input is the one detail of the ACTION (design/87 ADDENDUM 3)
        if told.get("details"):          # the details that the writer made of the told act's inputs (one_writer.input_details), as its rows will hold them
            details = list(details or ()) + list(told["details"])
    v = loop.decide(act, rec, told["rows"], told["form"] if rec.lists_a_member_at(told["line"]) else None, details=details)          # R1: the told form of a MEMBER ROW is passed (ONE argument): a member row of its own into a set with no value is refused by form; every other row is asked as before
    return dict(v, unread=v.get("unread", []))


def plain(v):
    return v.value if isinstance(v, line_form.Detailed) else v


def classify(rec, n, store_words, listed_words, last=None, memo=None):
    """-> {line, row: (actor, act word, object, target), told, at_line, at_last, class, error} for the row at line n. `memo` ({act and rows: answer}) keeps the answers at the last line: the same act with the same rows at the same line is the same answer."""
    told = rec.act_of_write(n, store_words, listed_words)
    row = line_form.decode_line(rec.lines[n - 1], rec.table)[0]
    out = {"line": n, "row": (row.get("actor"), plain(row.get("action")), plain(row.get("object")), plain(row.get("target"))), "told": told, "at_line": None, "at_last": None, "class": None, "error": None}
    if told is None or told["form"] == loop.FORM_UNTOLD:
        out["class"] = UNCLASSED
    elif told["form"] == loop.FORM_LISTED:
        out["class"] = LISTED
    elif told["form"] == loop.FORM_NO_BIRTH:
        out["class"] = NO_BIRTH
    else:
        last = len(rec.lines) if last is None else last
        try:
            key = (told["actor"], told["operation"], told["object"], told["target"], repr(told["rows"]), last)
            out["at_line"] = ask(rec, told, n)
            if memo is None or key not in memo:
                out["at_last"] = ask(rec, told, last)
                if memo is not None:
                    memo[key] = out["at_last"]
            else:
                out["at_last"] = memo[key]
        except Exception as e:          # a row the decider cannot read: in no class, never a pass
            out["class"], out["error"] = UNCLASSED, "%s: %s" % (type(e).__name__, e)
            return out
        v = out["at_line"]
        out["class"] = ALLOWED if v["verdict"] == loop.ALLOW else (FORM if v["by"] == "form" else (ORDER if out["at_last"]["verdict"] == loop.ALLOW else HOLE))
    return out


def tsv_line(c):
    t, v, w = c["told"] or {}, c["at_line"], c["at_last"]
    cell = lambda x: "-" if x is None else str(x).replace("\t", " ")
    cols = [c["line"], c["row"][0], c["row"][1], c["row"][2], c["row"][3], t.get("form"), t.get("write"), t.get("actor"), t.get("operation"), t.get("object"), t.get("target"),
            v and v["verdict"], v and v["cite"], v and v["by"], w and w["verdict"], w and w["cite"], w and w["by"], c["class"]]
    return "\t".join(cell(x) for x in cols) + "\n"


def run(d, out, log=None):
    """Lists every row after the cut of the copy in d into out/WRITE-ACTS.tsv (one line at a time as it goes) and out/WRITE-ACTS-COUNTS.txt. -> (rows after the cut, {class: count}, [unclassed lines])."""
    rec = load(d)
    cut = rec.cut
    if cut is None:
        raise ValueError("the copy has no cut (no recording office is born): no row stands after it")
    store_words, listed_words = words()
    os.makedirs(out, exist_ok=True)
    by_class, by_form, cross, unclassed, memo = {}, {}, {}, [], {}
    total = len(rec.lines) - cut
    with open(os.path.join(out, "WRITE-ACTS.tsv"), "w", encoding="utf-8", newline="") as fh:
        fh.write("# AWIG-RH2 v2 part 1: the act of the write of each row after the cut. Copy of %d lines; the cut (the recording office's birth) at line %d; rows after the cut %d; the last line %d.\n" % (len(rec.lines), cut, total, len(rec.lines)))
        fh.write("\t".join(COLUMNS) + "\n")
        for n in range(cut + 1, len(rec.lines) + 1):
            c = classify(rec, n, store_words, listed_words, memo=memo)
            form = (c["told"] or {}).get("form")
            by_class[c["class"]] = by_class.get(c["class"], 0) + 1
            by_form[form] = by_form.get(form, 0) + 1
            cross[(form, c["class"])] = cross.get((form, c["class"]), 0) + 1
            if c["class"] == UNCLASSED:
                unclassed.append((n, c["error"]))
            fh.write(tsv_line(c))
            if log is not None and (n - cut) % 2000 == 0:
                log("%d of %d rows done" % (n - cut, total))
    with open(os.path.join(out, "WRITE-ACTS-COUNTS.txt"), "w", encoding="utf-8", newline="") as fh:
        fh.write("# AWIG-RH2 v2 part 1: counts of the rows after the cut by class and by form. Copy of %d lines; the cut at line %d.\n" % (len(rec.lines), cut))
        fh.write("rows after the cut\t%d\n" % total)
        fh.write("\n# by class (every row in exactly one)\n")
        for k in CLASSES + (UNCLASSED,):
            fh.write("%s\t%d\n" % (k, by_class.get(k, 0)))
        fh.write("sum of the classes\t%d\n" % sum(by_class.values()))
        fh.write("\n# by form (the form the write was told by)\n")
        for k, v in sorted(by_form.items(), key=lambda kv: str(kv[0])):
            fh.write("%s\t%d\n" % (k, v))
        fh.write("\n# form by class\nform\tclass\trows\n")
        for (f, k), v in sorted(cross.items(), key=lambda kv: (str(kv[0][0]), str(kv[0][1]))):
            fh.write("%s\t%s\t%d\n" % (f, k, v))
        if unclassed:
            fh.write("\n# UNCLASSED rows (line, why)\n")
            for n, why in unclassed:
                fh.write("%d\t%s\n" % (n, why or "the write cannot be told"))
    return total, by_class, unclassed


def main(argv):
    if len(argv) != 4 or argv[2] != "--out":
        print(__doc__)
        return 3
    total, by_class, unclassed = run(argv[1], argv[3], log=lambda m: print(m, flush=True))
    print("rows after the cut %d; " % total + "; ".join("%s %d" % (k, by_class.get(k, 0)) for k in CLASSES + (UNCLASSED,)))
    return 1 if unclassed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
