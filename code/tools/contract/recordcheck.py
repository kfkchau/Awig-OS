#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling ·
# Vocabulary is OS-architecture and regression tooling (a read-only script that reads the graded expectation rows of the hosted Linux
# and lists which grades cite the harness's own line of a held serial instead of the boot's). NON-GOAL: no offensive capability of any
# kind. The instrument reads and never gates. Full declaration: SCOPE-STATEMENT.md.
"""C9-MAINT-17 — THE RECORD CHECK: which grades cite the harness's line and not the boot's.

  python3 tools/contract/recordcheck.py [--store DIR] [--root DIR]

A held serial file carries, between the boot's own lines, the harness's progress and summary lines, each beginning with a hash and a
space (join.py `is_harness_line`, the one definition). A grade that cites such a line cites a snapshot, not the boot. This prints
every record (`record` and each `also`) of every GRADE event whose cited line is a harness line, in three groups:

  HELD          the event is at or before its file's era (store.py HARNESS_RECORD_ERA): frozen history, printed and NEVER a failure.
  NEW           the event is past its file's era: the store refuses these at the append, so one here means the store was written
                around its own tool. A failure.
  CURRENT FOLD  the newest GRADE event of each record set (`against`) of each row, the grades the fold computes a row from: the rows
                whose newest grades still cite a harness line. A failure.

The exit code is 1 only if the current fold carries one or a NEW event does; 0 otherwise; 2 if the store does not load or the reader
disagrees with the store's own fold. It reads through store.py's load and fold and parses no store line itself. The instrument reads
and never gates: nothing calls it from a close, a sweep or a gate step.
"""
import argparse
import sys

try:
    from . import store as S
except ImportError:  # run as a script: tools/contract is sys.path[0]
    import store as S


def scan(store_dir=None, root=None):
    """The reader as data: {"held": [...], "new": [...], "current": [...], "rows": [row id, ...], "problems": [str]}. Each item is a
    dict(file, line, row, grade, against, label, path, rline, quote, new). `current` has one item per (row, against) whose newest
    grade cites a harness line, with every such cite listed under it."""
    store = S.load(store_dir, root)
    out = {"held": [], "new": [], "current": [], "rows": [], "problems": [], "events": 0, "records": 0}
    if store.parse_errors:
        out["problems"] = [str(p) for p in store.parse_errors]
        return out
    cache = {}
    newest = {}   # (row, against) -> (file, line, event), the fold's own selection
    folded = S.fold(store)
    known = {f["id"] for f in folded}
    for fn, ln, ev in store.events:
        if ev.get("ev") != "GRADE":
            continue
        out["events"] += 1
        out["records"] += len(S.grade_cites(ev))
        if ev.get("row") in known and ev.get("grade") in S.GRADES:
            newest[(ev["row"], ev.get("against"))] = (fn, ln, ev)
        for lab, rec, _text in S.harness_cites(store.root, ev, cache):
            item = {"file": fn, "line": ln, "row": ev.get("row"), "grade": ev.get("grade"), "against": ev.get("against"),
                    "label": lab, "path": rec["path"], "rline": rec["line"], "quote": rec["quote"], "new": S.event_is_new(fn, ln)}
            out["new" if item["new"] else "held"].append(item)
    # the reader must agree with the fold on which grade each (row, against) ends on
    for f in folded:
        mine = {a: newest[(f["id"], a)][2]["grade"] for (r, a) in newest if r == f["id"]}
        if mine != f["per_record"]:
            out["problems"].append("the reader's newest grades of %s (%s) differ from the store's fold (%s)" % (f["id"], mine, f["per_record"]))
    rows = []
    for (rid, against), (fn, ln, ev) in newest.items():
        for lab, rec, _text in S.harness_cites(store.root, ev, cache):
            out["current"].append({"file": fn, "line": ln, "row": rid, "grade": ev["grade"], "against": against, "label": lab,
                                   "path": rec["path"], "rline": rec["line"], "quote": rec["quote"], "new": S.event_is_new(fn, ln)})
            if rid not in rows:
                rows.append(rid)
    out["rows"] = rows
    return out


def _fmt(it):
    return "  %s:%d %s %s against=%s %s -> %s line %d  quote=%r" % (
        it["file"], it["line"], it["row"], it["grade"], it["against"], it["label"], it["path"].rsplit("/", 1)[-1], it["rline"], it["quote"])


def report(res):
    """The printed report (list of lines) and the exit code."""
    lines = []
    if res["problems"]:
        lines += ["RECORDCHECK: cannot read the store as the fold does:"] + ["  " + p for p in res["problems"]]
        return lines, 2
    held_events = {(i["file"], i["line"]) for i in res["held"]}
    new_events = {(i["file"], i["line"]) for i in res["new"]}
    lines.append("RECORDCHECK: %d GRADE event(s) carrying %d record(s); a record on a harness line (a line beginning `# `) is listed" % (
        res["events"], res["records"]))
    lines.append("HELD (frozen history at or before the era; never a failure): %d record(s) on %d event(s), %d row(s)" % (
        len(res["held"]), len(held_events), len({i["row"] for i in res["held"]})))
    for it in res["held"]:
        lines.append(_fmt(it))
    lines.append("NEW (past the era; the store refuses these at the append): %d record(s) on %d event(s)" % (len(res["new"]), len(new_events)))
    for it in res["new"]:
        lines.append(_fmt(it))
    lines.append("CURRENT FOLD (the newest grade of each record set of each row): %d row(s) carry a record on a harness line "
                 "(%d record(s))" % (len(res["rows"]), len(res["current"])))
    for it in res["current"]:
        lines.append(_fmt(it))
    red = bool(res["new"] or res["current"])
    lines.append("RECORDCHECK %s: held=%d new=%d current-fold-rows=%d" % ("RED" if red else "GREEN", len(res["held"]), len(res["new"]),
                                                                         len(res["rows"])))
    return lines, 1 if red else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="List the grades that cite the harness's line of a held serial and not the boot's.")
    ap.add_argument("--store", default=S.DEFAULT_STORE)
    ap.add_argument("--root", default=S.REPO)
    a = ap.parse_args(argv)
    lines, rc = report(scan(a.store, a.root))
    for ln in lines:
        print(ln)
    return rc


if __name__ == "__main__":
    sys.exit(main())
