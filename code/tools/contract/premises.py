#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling ·
# Vocabulary is OS-architecture and planning tooling (a read-only script that lists, for a plan, the graded expectation rows
# it cites about the Linux a freestanding body hosts and how firmly each is graded). NON-GOAL: no offensive capability.
# The instrument reads and never gates. Full declaration: SCOPE-STATEMENT.md.
"""C9-IP3 (design/74 section 4) — THE PREMISE READER: which of a plan's counterpart premises are settled and which are guesses.

  python3 tools/contract/premises.py PLAN.md [--store DIR] [--root DIR] [--no-git]
  python3 tools/contract/premises.py --cited-by ROWID [--plans DIR] [--store DIR] [--root DIR] [--no-git]

A plan whose premise leans on a behavior of the counterpart (the hosted Linux) cites a CONTRACT ROW by its family-prefixed id
(LX68-CLK-R14), not a recollection. For each id the plan cites this prints the row's current grade, strength and `unreviewed`
flag as read from the store THAT DAY, the record that graded it, the plan lines that cite it, and ONE verdict:

  SETTLED     CONFIRMED, no strength qualifier, and no grade of the row is an unreviewed model's own
  GUESS       UNTESTED, or CONFIRMED with strength WEAK or INDIRECT, or CONFIRMED with an unreviewed grade: written as a guess,
              with the stop that settles it
  REFUTED     the row is graded REFUTED: the counterpart does NOT do what the premise leans on; a premise that cites it is false
  UNKNOWN ID  the id is family-prefixed but the store holds no row of that id (a play or harvest id prints NOT A ROW)

THE GRAMMAR IS CLOSED AND DECIDED, NEVER INFERRED: a cite is a token `LX<digits>-<FAMILY>-<letters><digits>[<letter>]` with no
letter, digit, underscore or hyphen glued before it. A SHORT form (`USB-R13`) or a BARE form (`R14`) is not a cite: a bare R14
names a row in three families and a scenario-local number in a trial, so resolving it would be a guess. Such tokens are PRINTED
as NOT GRADED so a plan author sees which of their cites did not resolve; they are never graded.

--cited-by ROWID lists the plans under --plans (default planning/exec, *.md) that cite one row: the reach from a row to the plans
that lean on it, which `nosweep.py contract:` gives only in the other direction. A row no plan cites prints `none` (exit 0).

EXIT: 0 whatever the verdicts; 1 only on an UNKNOWN ID (named); 2 when the reader cannot run (a store that fails the contract
store's own validator, an unreadable plan, a plans folder that does not exist). It reads and writes nothing, and no close, sweep
or gate calls it: A GUESS IN A PLAN IS A FLAG THE PLAN'S STOP ANSWERS, NOT A FAILURE (design/74 section 3).

Every verdict is derived from tools/contract/store.py's own load, validate and fold; this file parses no store line.
"""
import argparse
import os
import re
import sys

try:
    from . import store as S
except ImportError:  # run as a script: tools/contract is sys.path[0]
    import store as S

PLANS_DIR = os.path.join(S.REPO, "planning", "exec")

# THE CITE GRAMMAR (the module docstring states it; this is its one regex)
ID_RX = re.compile(r"(?<![A-Za-z0-9_-])LX\d+-[A-Z0-9]+-[A-Z]+[0-9]+[A-Z]?(?![A-Za-z0-9_])")
FAMILY_PREFIX = re.compile(r"^LX\d+-")

SETTLED, GUESS, REFUTED, UNKNOWN, NOT_A_ROW = "SETTLED", "GUESS", "REFUTED", "UNKNOWN ID", "NOT A ROW"
MAX_LINES_SHOWN = 8
MAX_NOT_GRADED = 15


def verdict(f):
    """(verdict, why) for one fold entry: the plan's F1 rule, and REFUTED, the one grade F1 does not enumerate."""
    if f["grade"] == "REFUTED":
        return REFUTED, "the counterpart does NOT do this; a premise that cites the row is false"
    why = []
    if f["grade"] == "UNTESTED":
        why.append("UNTESTED")
    if f["strength"] in ("WEAK", "INDIRECT"):
        why.append(f["strength"])
    if f["unreviewed"]:
        why.append("unreviewed")
    if why:
        return GUESS, ", ".join(why)
    return SETTLED, ""


def short_forms(folds):
    """The family short names the store carries (LX68-USB -> USB): the short form's prefixes."""
    return sorted({FAMILY_PREFIX.sub("", str(f["family"])) for f in folds if f.get("family")})


def scan_cites(lines):
    """{id: [1-based line numbers]} for every family-prefixed token in `lines`, in order of first appearance."""
    out = {}
    for n, text in enumerate(lines, 1):
        for m in ID_RX.finditer(text):
            out.setdefault(m.group(0), []).append(n)
    return out


def scan_not_graded(lines, folds):
    """{token: count} for the short and bare forms of a row name: tokens that are NOT cites and are never resolved."""
    shorts = short_forms(folds)
    short = ("(?:%s)-" % "|".join(re.escape(s) for s in shorts)) if shorts else ""
    rx = re.compile(r"(?<![A-Za-z0-9_-])(?:%s)?[REM][0-9]+[AB]?(?![A-Za-z0-9_])" % short)
    out = {}
    for text in lines:
        blanked = ID_RX.sub(lambda m: " " * len(m.group(0)), text)
        for m in rx.finditer(blanked):
            out[m.group(0)] = out.get(m.group(0), 0) + 1
    return out


def _known(store, folds):
    """(row fold by id, the ids of the store that are not rows: plays and harvests). Read through the store's own load."""
    rows = {f["id"]: f for f in folds}
    other = {}
    for _fn, _ln, ev in store.events:
        if ev.get("ev") in ("PLAY", "HARVEST") and isinstance(ev.get("id"), str):
            other[ev["id"]] = ev["ev"]
    return rows, other


def _rec(f):
    r = f["record"]
    return "%s:%d" % (r["path"].rsplit("/", 1)[-1], r["line"]) if r else "-"


def _where(lines):
    shown = ",".join(str(n) for n in lines[:MAX_LINES_SHOWN])
    return "line%s %s%s" % ("" if len(lines) == 1 else "s", shown, ",..." if len(lines) > MAX_LINES_SHOWN else "")


def read_plan(plan_text_lines, folds, store):
    """([cite dicts], {not graded}) for a plan's lines: one dict per distinct id, in order of first appearance."""
    rows, other = _known(store, folds)
    cites = []
    for rid, at in scan_cites(plan_text_lines).items():
        if rid in rows:
            v, why = verdict(rows[rid])
            cites.append({"id": rid, "verdict": v, "why": why, "lines": at, "fold": rows[rid]})
        elif rid in other:
            cites.append({"id": rid, "verdict": NOT_A_ROW, "why": "a %s id of the store" % other[rid].lower(), "lines": at, "fold": None})
        else:
            cites.append({"id": rid, "verdict": UNKNOWN, "why": "the store holds no row, play or harvest of this id", "lines": at, "fold": None})
    return cites, scan_not_graded(plan_text_lines, folds)


def render_plan(plan_label, store_label, nrows, cites, not_graded):
    out = ["PLAN %s   (store %s, %d rows)" % (plan_label, store_label, nrows)]
    for c in cites:
        f = c["fold"]
        if f is None:
            out.append("%-14s %-10s %s; cited at %s" % (c["id"], c["verdict"], c["why"], _where(c["lines"])))
            continue
        out.append("%-14s %-10s %-9s strength=%-8s unreviewed=%-3s record=%s%s; cited at %s" % (
            c["id"], c["verdict"], f["grade"], f["strength"] or "-", "yes" if f["unreviewed"] else "no", _rec(f),
            ("  [" + c["why"] + "]") if c["why"] else "", _where(c["lines"])))
    graded = [c for c in cites if c["verdict"] in (SETTLED, GUESS, REFUTED)]
    if not cites:
        out.append("no row cited")
    else:
        tally = {k: sum(1 for c in cites if c["verdict"] == k) for k in (SETTLED, GUESS, REFUTED, UNKNOWN, NOT_A_ROW)}
        out.append("PREMISES: %d id(s) cited, %d row(s): %d SETTLED, %d GUESS, %d REFUTED, %d UNKNOWN ID, %d NOT A ROW" % (
            len(cites), len(graded), tally[SETTLED], tally[GUESS], tally[REFUTED], tally[UNKNOWN], tally[NOT_A_ROW]))
    if not_graded:
        items = sorted(not_graded.items(), key=lambda kv: (-kv[1], kv[0]))
        out.append("NOT GRADED (a short or bare form is not a family-prefixed cite and is never resolved): %s%s" % (
            ", ".join("%s x%d" % kv for kv in items[:MAX_NOT_GRADED]), ", ..." if len(items) > MAX_NOT_GRADED else ""))
    return out


def plans_citing(rid, plans_dir, root):
    """[(path relative to root, [line numbers])] for every *.md of plans_dir that cites `rid` as a whole token."""
    out = []
    for fn in sorted(os.listdir(plans_dir)):
        if not fn.endswith(".md"):
            continue
        path = os.path.join(plans_dir, fn)
        if not os.path.isfile(path):
            continue
        at = scan_cites(S.read_lines(path)).get(rid)
        if at:
            rel = os.path.relpath(path, root)
            out.append((path if rel.startswith("..") else rel, at))
    return out


def _load_valid(store_dir, root, git):
    store = S.load(store_dir, root)
    return store, S.fold(store), S.validate(store, git=git)


def main(argv=None):
    ap = argparse.ArgumentParser(description="The premise reader: a plan's cited contract rows, graded.")
    ap.add_argument("plan", nargs="?", help="the plan file (markdown)")
    ap.add_argument("--cited-by", metavar="ROWID", help="list the plans that cite this row")
    ap.add_argument("--plans", default=PLANS_DIR, help="the plans folder --cited-by reads (default planning/exec)")
    ap.add_argument("--store", default=S.DEFAULT_STORE)
    ap.add_argument("--root", default=S.REPO)
    ap.add_argument("--no-git", action="store_true", help="skip the append-only-against-git rule of the store's validator")
    a = ap.parse_args(argv)
    if bool(a.plan) == bool(a.cited_by):
        ap.print_help()
        return 2
    if not os.path.isdir(a.store):
        print("THE PREMISE READER CANNOT RUN: the store folder %s does not exist" % a.store)
        return 2
    store, folds, problems = _load_valid(a.store, a.root, git=not a.no_git)
    if problems:
        for p in problems:
            print(p)
        print("THE PREMISE READER CANNOT RUN: the store %s fails the contract store's own validator (%d violation(s))" % (
            a.store, len(problems)))
        return 2
    rows, other = _known(store, folds)
    if a.cited_by:
        rid = a.cited_by
        if rid not in rows:
            print("UNKNOWN ID %s: the store holds no row of that id" % rid)
            return 1
        if not os.path.isdir(a.plans):
            print("THE PREMISE READER CANNOT RUN: the plans folder %s does not exist" % a.plans)
            return 2
        v, why = verdict(rows[rid])
        f = rows[rid]
        print("%s  %s  %s strength=%s unreviewed=%s record=%s" % (
            rid, v, f["grade"], f["strength"] or "-", "yes" if f["unreviewed"] else "no", _rec(f)))
        hits = plans_citing(rid, a.plans, a.root)
        if not hits:
            print("none: no plan under %s cites %s" % (a.plans, rid))
            return 0
        print("CITED BY %d plan(s)%s:" % (len(hits), "; A REFUTED GRADE SWEEPS THESE" if v == REFUTED else ""))
        for rel, at in hits:
            print("  %s   %s" % (rel, _where(at)))
        return 0
    try:
        lines = S.read_lines(a.plan)
    except OSError as e:
        print("THE PREMISE READER CANNOT RUN: the plan is unreadable: %s" % e)
        return 2
    cites, not_graded = read_plan(lines, folds, store)
    label = os.path.relpath(a.plan, a.root) if os.path.abspath(a.plan).startswith(os.path.abspath(a.root)) else a.plan
    print("\n".join(render_plan(label, os.path.relpath(a.store, a.root) if os.path.abspath(a.store).startswith(os.path.abspath(a.root)) else a.store,
                               len(folds), cites, not_graded)))
    return 1 if any(c["verdict"] == UNKNOWN for c in cites) else 0


if __name__ == "__main__":
    sys.exit(main())
