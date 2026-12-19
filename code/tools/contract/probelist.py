#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling ·
# Vocabulary is OS-architecture and planning tooling (a read-only script that lists, for a named machine, the graded expectation
# rows about the hosted Linux that no boot has yet settled, and what that machine's boot must print to settle each). NON-GOAL:
# no offensive capability. The instrument reads and never gates. Full declaration: SCOPE-STATEMENT.md.
"""C9-IP3 (design/74 section 4) — THE PROBE-LIST EMITTER: what a machine's first boot has still to settle.

  python3 tools/contract/probelist.py --machine NAME [--machines-dir DIR] [--store DIR] [--root DIR] [--no-git]

Reads a MACHINE PROFILE, `planning/contract-machines/NAME.json` (data, not code; a SIBLING of the store folder, never inside it: the IP1 and IP5 tests hash every entry of planning/contracts as a file), and prints, in the profile's order, every row
of the profile's families whose CURRENT grade is UNTESTED: the row id, its source, the act, WHAT THE MACHINE'S BOOT MUST PRINT TO
SETTLE IT (the row's `check` rendered as a sentence if it has one, else `NEEDS A CHECK`) and whether the lab can produce the
shape. A row graded CONFIRMED or REFUTED is KNOWN and is not listed: the list is what is NOT known.

THE PROFILE (a closed schema; any other key is refused):

  machine           the machine's name; must equal NAME
  about             (optional) a sentence
  families          the store families the machine will exercise, in the order they are listed after `order`
  order             the priority list: row ids, listed first in this order, each in one of the families
  lab_can_produce   per row id {"value": "yes" | "no" | "unknown", "reason": "why"}, set by hand; EVERY id of `order` must have one
  named_caps        (optional) [{"name", "source", "row": null | a row id}]: a thing the machine must settle that the store does
                    not yet hold as a row; printed after the list as NOT A ROW

A profile is REFUSED (exit 1, the refusal named) when it is not a JSON object, has a missing or unknown key, names a family with
no row in the store, names a row the store lacks or a row outside its families, lists a row twice, or omits `lab_can_produce` (or
its reason) for a row it lists in `order`. A row emitted by the family sweep with no `lab_can_produce` entry prints `UNSET`, never
a guess.

EXIT: 0 (an empty list is a list); 1 a refused profile; 2 the emitter cannot run (a store that fails the contract store's own
validator, a machines folder that does not exist). It reads and writes nothing. THE LIST IS A READING, NOT A GATE.

Every grade is read from tools/contract/store.py's own load, validate and fold; a check is rendered with the closed vocabulary of
tools/contract/join.py (read only). This file parses no store line; it parses the profile, which is its own data.
"""
import argparse
import json
import os
import re
import sys

try:
    from . import store as S
    from . import join as J
except ImportError:  # run as a script: tools/contract is sys.path[0]
    import store as S
    import join as J

MACHINES_DIR = os.path.join(os.path.dirname(S.DEFAULT_STORE), "contract-machines")


def default_machines_dir(store_dir):
    """The profiles folder beside a store folder: <parent of the store>/contract-machines (planning/contract-machines for the real store)."""
    return os.path.join(os.path.dirname(os.path.abspath(store_dir)), "contract-machines")
NAME_RX = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
PROFILE_REQUIRED = ("machine", "families", "order", "lab_can_produce")
PROFILE_OPTIONAL = ("about", "named_caps")
LAB_VALUES = ("yes", "no", "unknown")
CLIP = 220


def _clip(s):
    s = " ".join(str(s).split())
    return s if len(s) <= CLIP else s[:CLIP - 3] + "..."


def check_sentence(chk):
    """(sentence, None) for a well-formed check of the closed vocabulary, or (None, why) when it is not well formed."""
    if not isinstance(chk, dict) or chk.get("kind") not in J.VOCAB:
        return None, "the stored check is outside the closed vocabulary"
    kind = chk["kind"]
    need = J.VOCAB[kind][0]
    absent = [k for k in need if k not in chk]
    extra = [k for k in chk if k not in need and k not in ("kind", "when")]
    if absent or extra:
        return None, "the stored check %s is missing %s / has unknown %s" % (kind, absent or "none", extra or "none")
    if kind == "line_present":
        s = "a line matching /%s/ is printed" % chk["regex"]
    elif kind == "line_absent":
        s = "no line matching /%s/ is printed" % chk["regex"]
    elif kind == "order":
        s = "the first line matching /%s/ is printed before the first line matching /%s/" % (chk["regex_a"], chk["regex_b"])
    elif kind == "count_between":
        hi = chk["hi"]
        s = "the BOX-CLASS line of class %s reports an exits= count %s" % (
            chk["class"], ("of at least %s" % chk["lo"]) if hi is None else ("between %s and %s" % (chk["lo"], hi)))
    elif kind == "first_adjacent":
        s = "the BOX-CLASS lines of %s and %s report first= values one apart (the second is the first plus one)" % (
            chk["class_a"], chk["class_b"])
    else:
        rel = "at least" if kind == "stamp_min" else "at most"
        s = "the first stamped console line matching /%s/ carries a printk stamp of %s %s seconds" % (chk["regex"], rel, chk["seconds"])
    when = chk.get("when")
    if when:
        if not isinstance(when, dict):
            return None, "the stored check's when-guard is not an object"
        parts = []
        if "serial_has" in when:
            parts.append("a line matching /%s/ is in the serial" % when["serial_has"])
        if "irq_delivered_min" in when:
            parts.append("BOX-IRQ reports delivered= at least %s" % when["irq_delivered_min"])
        if parts:
            s += " (judged only where " + " and ".join(parts) + ")"
    return s, None


def load_profile(path, name, folds):
    """(profile, [refusal strings]). The profile is this tool's own data; the rows it names are checked against the store's fold."""
    try:
        with open(path, "rb") as fh:
            prof = json.loads(fh.read().decode("utf-8"))
    except OSError as e:
        return None, ["the profile %s cannot be read: %s" % (path, e)]
    except ValueError as e:
        return None, ["the profile %s is not JSON: %s" % (path, e)]
    if not isinstance(prof, dict):
        return None, ["the profile %s is not a JSON object" % path]
    bad = []
    for k in PROFILE_REQUIRED:
        if k not in prof:
            bad.append("the profile has no key %r" % k)
    for k in prof:
        if k not in PROFILE_REQUIRED and k not in PROFILE_OPTIONAL:
            bad.append("the profile has the unknown key %r (the schema is closed)" % k)
    if bad:
        return prof, bad
    if prof["machine"] != name:
        bad.append("the profile names the machine %r but was asked for as %r" % (prof["machine"], name))
    rows = {f["id"]: f for f in folds}
    fams = prof["families"]
    if not isinstance(fams, list) or not fams or any(not isinstance(x, str) or not x for x in fams) or len(set(fams)) != len(fams):
        bad.append("families is not a non-empty list of distinct family names")
        fams = []
    in_store = {f["family"] for f in folds}
    for fam in fams:
        if fam not in in_store:
            bad.append("the profile names the family %s, which has no row in the store" % fam)
    order = prof["order"]
    if not isinstance(order, list) or any(not isinstance(x, str) for x in order):
        bad.append("order is not a list of row ids")
        order = []
    if len(set(order)) != len(order):
        bad.append("order lists a row twice: %s" % sorted({x for x in order if order.count(x) > 1}))
    lab = prof["lab_can_produce"]
    if not isinstance(lab, dict):
        bad.append("lab_can_produce is not an object")
        lab = {}
    for rid in order:
        if rid not in rows:
            bad.append("order names %s, which is not a row of the store" % rid)
        elif fams and rows[rid]["family"] not in fams:
            bad.append("order names %s, a row of the family %s, which the profile does not list" % (rid, rows[rid]["family"]))
        if rid not in lab:
            bad.append("the profile omits lab_can_produce for the row it lists, %s" % rid)
    for rid, ent in lab.items():
        if rid not in rows:
            bad.append("lab_can_produce names %s, which is not a row of the store" % rid)
        if not isinstance(ent, dict) or set(ent) != {"value", "reason"}:
            bad.append("lab_can_produce[%s] is not {value, reason}" % rid)
        elif ent["value"] not in LAB_VALUES:
            bad.append("lab_can_produce[%s].value %r is not yes, no or unknown" % (rid, ent["value"]))
        elif not isinstance(ent["reason"], str) or not ent["reason"].strip():
            bad.append("lab_can_produce[%s] carries no reason" % rid)
    caps = prof.get("named_caps", [])
    if not isinstance(caps, list):
        bad.append("named_caps is not a list")
    else:
        for i, c in enumerate(caps):
            if not isinstance(c, dict) or set(c) != {"name", "source", "row"}:
                bad.append("named_caps[%d] is not {name, source, row}" % i)
            elif c["row"] is not None and c["row"] not in rows:
                bad.append("named_caps[%d] names the row %r, which the store lacks" % (i, c["row"]))
    return prof, bad


def probe_rows(prof, folds):
    """The UNTESTED rows of the profile's families, in the profile's order: `order` first, then each family's rest in store order."""
    untested = [f for f in folds if f["family"] in prof["families"] and f["grade"] == "UNTESTED"]
    by_id = {f["id"]: f for f in untested}
    out = [by_id[rid] for rid in prof["order"] if rid in by_id]
    seen = {f["id"] for f in out}
    for fam in prof["families"]:
        out.extend(f for f in untested if f["family"] == fam and f["id"] not in seen)
    return out


def render(prof, store_label, nrows, folds, listed):
    lab = prof["lab_can_produce"]
    n_first = sum(1 for f in listed if f["id"] in prof["order"])
    out = ["PROBE LIST for %s   (store %s, %d rows; families %s)" % (prof["machine"], store_label, nrows, ", ".join(prof["families"]))]
    if "about" in prof:
        out.append("  %s" % prof["about"])
    known = sum(1 for f in folds if f["family"] in prof["families"] and f["grade"] != "UNTESTED")
    out.append("%d row(s) UNTESTED in those families, %d of them named first by the profile's order; %d row(s) of those families are "
               "CONFIRMED or REFUTED and are not listed (the list is what is NOT known)" % (len(listed), n_first, known))
    for i, f in enumerate(listed, 1):
        r = f["row"]
        sent, why = check_sentence(r.get("check")) if r.get("check") is not None else (None, None)
        out.append("")
        out.append("%2d. %-14s %-10s %s   [%s%s]" % (
            i, f["id"], "UNTESTED", f["source"], r["source"].get("kind"), ", a model's own grade, unreviewed" if f["unreviewed"] else ""))
        out.append("      act:             %s" % _clip(r.get("act", "")))
        if sent:
            out.append("      boot must print: %s" % sent)
        elif why:
            out.append("      boot must print: NEEDS A CHECK (%s)" % why)
        else:
            out.append("      boot must print: NEEDS A CHECK")
            out.append("                       (the row's prediction, in words and no check: %s)" % _clip(r.get("prediction", "")))
        ent = lab.get(f["id"])
        out.append("      lab can produce: %s" % ("%s (%s)" % (ent["value"], ent["reason"]) if ent else "UNSET (the profile holds no entry for this row)"))
    caps = prof.get("named_caps") or []
    if caps:
        out.append("")
        out.append("NOT A ROW (named by the profile; no row of the store carries it yet):")
        for c in caps:
            out.append("  - %s   [source: %s%s]" % (c["name"], c["source"], "" if c["row"] is None else "; row " + c["row"]))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description="The probe-list emitter: what a machine's first boot has still to settle.")
    ap.add_argument("--machine", metavar="NAME", help="the machine profile NAME.json under --machines-dir")
    ap.add_argument("--machines-dir", default=None, help="the profiles folder (default: contract-machines beside the store folder, planning/contract-machines)")
    ap.add_argument("--store", default=S.DEFAULT_STORE)
    ap.add_argument("--root", default=S.REPO)
    ap.add_argument("--no-git", action="store_true", help="skip the append-only-against-git rule of the store's validator")
    a = ap.parse_args(argv)
    if not a.machine:
        ap.print_help()
        return 2
    if not NAME_RX.match(a.machine):
        print("PROFILE REFUSED: the machine name %r is not a plain name (letters, digits, dot, dash, underscore)" % a.machine)
        return 1
    mdir = a.machines_dir or default_machines_dir(a.store)
    if not os.path.isdir(a.store):
        print("THE PROBE LIST CANNOT RUN: the store folder %s does not exist" % a.store)
        return 2
    store = S.load(a.store, a.root)
    problems = S.validate(store, git=not a.no_git)
    if problems:
        for p in problems:
            print(p)
        print("THE PROBE LIST CANNOT RUN: the store %s fails the contract store's own validator (%d violation(s))" % (a.store, len(problems)))
        return 2
    folds = S.fold(store)
    if not os.path.isdir(mdir):
        print("THE PROBE LIST CANNOT RUN: the machines folder %s does not exist" % mdir)
        return 2
    path = os.path.join(mdir, a.machine + ".json")
    prof, bad = load_profile(path, a.machine, folds)
    if bad:
        for b in bad:
            print("PROFILE REFUSED: %s" % b)
        print("PROFILE REFUSED: %d reason(s) in %s" % (len(bad), path))
        return 1
    label = os.path.relpath(a.store, a.root) if os.path.abspath(a.store).startswith(os.path.abspath(a.root)) else a.store
    print("\n".join(render(prof, label, len(folds), folds, probe_rows(prof, folds))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
