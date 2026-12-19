#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a script that reads a table of condition-and-write lines in the
# owner's own form and applies them over the rows of a founding pack, writing a NEW pack and a separate TRAIL of which line changed which row, and refusing a pack whose
# payload paths are not all in the measured inventory). NON-GOAL: no offensive capability. Validate by running its module. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""translate.py - THE RULE-TABLE TRANSLATOR (AWIG-REFOUND-T1). It never improvises: every change it makes is a line of the table.

    python3 tools/refound/translate.py --pack PACK.json --table TABLE.txt --inventory INVENTORY.tsv [--out DIR]

  reads the pack, REFUSES unless the pack's payload paths are the inventory's (see below), runs the table over the rows, and writes into DIR (by default a fresh
  folder from tests/evidence_out.py's out_dir):
      pack-out.json   the new pack, in the pack's own serialisation (json, indent 2, raw UTF-8, one closing newline). It carries NOTHING of the old record: no old
                      position, no old row hash, no line id (the born-clean law, board :7873).
      trail.jsonl     the TRAIL, OUTSIDE the pack: line 1 the summary (counts, the sha256 of the inputs, dead lines), then one record per (row, line) pair for every
                      row a line changed, cut or folded, with the old row's content hash and the new row's. Rows no line changed are one count, not records.
  exit 0 written; exit 2 refused (nothing written). The tool never writes under src/ and never writes the input pack's own path.

THE RUN. Lines are applied in id order (natural: R2 before R10). A line's condition reads the row AS THE INPUT HAD IT, and so does every @path copy (T1B). A row no
line matches is CARRIED unchanged and counted. An INSERT line puts one new row beside each row it matches (AFTER or BEFORE; several on one row land in line-id order);
no line is ever matched against an inserted row; the trail holds one `insert` record for each, with the new row's hash and the anchor row's old hash. A line that matches no row is DEAD and reported (it does not refuse the run). Two lines that hold on one row and write the same path (or one path inside the
other) with different writes are a CONFLICT and refuse the run, naming both lines and the row. A row that is cut or folded is edited by no other line.

THE INVENTORY CHECK (the safety net for anything the field census missed). The census file is the one the call-and-payload census (AWIG-REFOUND-C1) made: one line per
(row action, payload key path) over the pack AND the held world, a column saying how many pack rows carry it. The PACK-PRESENT lines (that column is not '-') are the
measured inventory of this pack. The run lists every (action, payload path) of the input pack and REFUSES unless that list equals the inventory by sha256 of the list
(each line `action<TAB>path`, sorted, one newline each), naming each path on either side that differs. The whole census file's own sha256 is printed with the run.
"""
import copy
import hashlib
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))

_spec = importlib.util.spec_from_file_location("awigos_refound_rule_table", os.path.join(HERE, "rule_table.py"))
rule_table = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rule_table)
TableError = rule_table.TableError

INVENTORY_HEAD = "action\tpath\tpack_rows/of\tworld_rows/of\ttypes\tdistinct_vals_pack\tdistinct_vals_world\texample"
SHOWN = 20


class Refusal(Exception):
    """The run is refused. Nothing is written."""


# --------------------------------------------------------------------------------------------------------------------------------- reading and writing the pack

def sha256_hex(data):
    return hashlib.sha256(data).hexdigest()


def load_pack_bytes(raw):
    return json.loads(raw.decode("utf-8"))


def dump_pack(doc):
    """The pack's own serialisation (driven against the real file by the unit's A0: byte-identical)."""
    return (json.dumps(doc, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def row_hash(row):
    return sha256_hex(json.dumps(row, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8"))


def all_rows(doc):
    return [r for step in doc["steps"] for r in step["records"]]


# --------------------------------------------------------------------------------------------------------------------------------- the inventory check

def _walk(v, path, out):
    out.add(path)
    if isinstance(v, dict):
        for k, x in v.items():
            _walk(x, path + "." + k, out)
    elif isinstance(v, list):
        for x in v:
            _walk(x, path + "[]", out)


def payload_paths(rows):
    """Every (action, payload path) the rows carry. The grammar is the census's: a.b a key of a dict, a[] the items of a list."""
    found = set()
    for i, r in enumerate(rows, 1):
        p = r.get("payload")
        if p is None:
            p = {}
        if not isinstance(p, dict):
            raise Refusal("row %d: the payload is a %s, not a dict" % (i, type(p).__name__))
        out = set()
        _walk(p, "payload", out)
        out.discard("payload")
        for path in out:
            found.add((r.get("action"), path))
    return found


def path_list_bytes(pairs):
    return "".join("%s\t%s\n" % (a, p) for a, p in sorted(pairs)).encode("utf-8")


def read_inventory(path):
    """-> (sha256 of the whole census file, the set of PACK-PRESENT (action, path) lines)."""
    with open(path, "rb") as fh:
        raw = fh.read()
    lines = raw.decode("utf-8").split("\n")
    try:
        head = lines.index(INVENTORY_HEAD)
    except ValueError:
        raise Refusal("the inventory file is not the census file: its column line is missing")
    present = set()
    for ln in lines[head + 1:]:
        if not ln:
            continue
        cols = ln.split("\t", 3)
        if len(cols) < 3:
            raise Refusal("the inventory file has a line with fewer than three columns: %r" % ln[:80])
        if cols[2] != "-":
            present.add((cols[0], cols[1]))
    if not present:
        raise Refusal("the inventory file lists no pack-present path")
    return sha256_hex(raw), present


def check_inventory(rows, inventory):
    """Refuse unless the pack's payload paths ARE the inventory, by sha256 of the sorted list. -> (the pack list sha, the inventory list sha)."""
    have = payload_paths(rows)
    a, b = sha256_hex(path_list_bytes(have)), sha256_hex(path_list_bytes(inventory))
    if a != b:
        extra, missing = sorted(have - inventory), sorted(inventory - have)
        msg = ["the pack's payload paths are not the measured inventory (pack list sha256 %s, inventory list sha256 %s)" % (a, b)]
        for tag, group, why in (("EXTRA", extra, "in the pack, not in the inventory"), ("MISSING", missing, "in the inventory, not in the pack")):
            if group:
                msg.append("%s %d (%s):" % (tag, len(group), why))
                msg.extend("  %s %s" % (x, y) for x, y in group[:SHOWN])
                if len(group) > SHOWN:
                    msg.append("  ... and %d more" % (len(group) - SHOWN))
        raise Refusal("\n".join(msg))
    return a, b


# --------------------------------------------------------------------------------------------------------------------------------- the run

def _canon(row):
    return json.dumps(row, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def lines_holding(lines):
    """AWIG-DS1 part 1. -> a function: a row -> the lines of LINES whose conditions hold on it, in the order of LINES.
    Each line is filed ONCE, under the path and the wanted key of ONE of its conditions that is not negated and is written 'is' (the first whose path is not
    'action', else the first); a line with none is filed 'always'. A wanted text is a 'text' key; a wanted # value is a 'json' key, written as rule_table's own
    equality writes it. A row reaches a line when a value at the path has that key (a value has a text key and a json key); every line reached, and every 'always'
    line, is decided by rule_table.condition_holds. The index is built here, for the one call, and kept nowhere."""
    always, filed = [], {}
    for pos, ln in enumerate(lines):
        eq = [c for c in ln.conds if not c[0] and c[2] == "is"]
        eq = [c for c in eq if c[1] != ("action",)] or eq
        if not eq:
            always.append(pos)
            continue
        path, want = eq[0][1], eq[0][3]
        if isinstance(want, rule_table.Typed):
            kind, key = "json", json.dumps(want.value, sort_keys=True)
        elif isinstance(want, str):
            kind, key = "text", want
        else:
            always.append(pos)
            continue
        filed.setdefault(path, {"text": {}, "json": {}})[kind].setdefault(key, []).append(pos)

    def at_row(row):
        reached = set(always)
        for path, by_kind in filed.items():
            for v in rule_table.values_at(row, path):
                t = rule_table.leaf_text(v)
                if t is not None:
                    reached.update(by_kind["text"].get(t, ()))
                if by_kind["json"]:
                    reached.update(by_kind["json"].get(json.dumps(v, sort_keys=True), ()))
        return [lines[p] for p in sorted(reached) if rule_table.condition_holds(lines[p], row)]
    return at_row


def translate(doc, lines):
    """Run the lines over the rows of the pack document.
    -> (the new document, the trail records (the summary first), nothing else). Raises Refusal or TableError; the input document is not changed."""
    old_rows = all_rows(doc)
    n = len(old_rows)
    matched_by_row = []
    per_line = dict((ln.id, {"matched": 0, "changed": 0}) for ln in lines)
    holding = lines_holding(lines)
    for row in old_rows:
        m = holding(row)
        matched_by_row.append(m)
        for ln in m:
            per_line[ln.id]["matched"] += 1
    problems = []
    for i, m in enumerate(matched_by_row, 1):
        for msg in rule_table.conflicts(m):
            problems.append("CONFLICT at input row %d: %s" % (i, msg))
    if problems:
        raise Refusal("the table writes one path of one row two ways; nothing was written:\n" + "\n".join(problems[:SHOWN]) +
                      ("\n... and %d more" % (len(problems) - SHOWN) if len(problems) > SHOWN else ""))
    removed = {}                                # old index (0-based) -> the removing line
    for i, m in enumerate(matched_by_row):
        for ln in m:
            if ln.verb in ("CUT", "FOLD") and i not in removed:
                removed[i] = ln
    fold_into = {}
    for i, ln in sorted(removed.items()):
        if ln.verb == "FOLD":
            dest = [j for j, r in enumerate(old_rows) if j not in removed and r.get("object") == ln.with_value]
            if len(dest) != 1:
                raise Refusal("line %s (input row %d): FOLD into object %r needs exactly one surviving row with that object, found %d" %
                              (ln.id, i + 1, ln.with_value, len(dest)))
            fold_into[i] = dest[0]
    new_doc = copy.deepcopy(doc)
    pending = []                                # (old index, line, edited row object) for the trail, in processing order
    inserted = []                               # (old index of the anchor, line, the new row object)
    anchors = {}                                # id(kept row object) -> old index
    idx = 0
    for step in new_doc["steps"]:
        kept = []
        for row in step["records"]:
            i = idx
            idx += 1
            if i in removed:
                continue
            for ln in matched_by_row[i]:
                if ln.verb == "INSERT":
                    continue
                pre = _canon(row)
                rule_table.apply_edit(row, ln, old_rows[i])
                if _canon(row) != pre:
                    per_line[ln.id]["changed"] += 1
                    pending.append((i, ln, row))
            before_rows, after_rows = [], []
            for ln in matched_by_row[i]:
                if ln.verb == "INSERT":
                    new_row = rule_table.make_insert(ln, old_rows[i])
                    (before_rows if ln.place == "BEFORE" else after_rows).append(new_row)
                    inserted.append((i, ln, new_row))
                    per_line[ln.id]["changed"] += 1
            kept.extend(before_rows)
            kept.append(row)
            kept.extend(after_rows)
            anchors[id(row)] = i
        step["records"] = kept
    new_index, insert_index, k = {}, {}, 0      # old index -> new 1-based position ; id(inserted row) -> its position
    for step in new_doc["steps"]:
        for row in step["records"]:
            k += 1
            if id(row) in anchors:
                new_index[anchors[id(row)]] = k
            else:
                insert_index[id(row)] = k
    trail = []
    for i, ln, row in pending:
        trail.append({"kind": "change", "line": ln.id, "verb": ln.verb, "path": rule_table.path_text(ln.path),
                      "old_row": i + 1, "new_row": new_index[i], "old_hash": row_hash(old_rows[i]), "new_hash": row_hash(row)})
    for i, ln, new_row in inserted:
        trail.append({"kind": "insert", "line": ln.id, "verb": "INSERT", "path": "row", "place": ln.place.lower(),
                      "old_row": i + 1, "new_row": insert_index[id(new_row)], "anchor_new_row": new_index[i],
                      "old_hash": row_hash(old_rows[i]), "new_hash": row_hash(new_row)})
    for i, ln in sorted(removed.items()):
        rec = {"kind": "cut" if ln.verb == "CUT" else "fold", "line": ln.id, "verb": ln.verb, "path": "row",
               "old_row": i + 1, "new_row": None, "old_hash": row_hash(old_rows[i]), "new_hash": None}
        if ln.verb == "FOLD":
            rec["fold_into_old_row"] = fold_into[i] + 1
        trail.append(rec)
        for other in matched_by_row[i]:
            if other.verb in ("CUT", "FOLD"):
                per_line[other.id]["changed"] += 1
    trail.sort(key=lambda r: (r["old_row"], rule_table.natural_key(r["line"])))
    touched_rows = len(set(r["old_row"] for r in trail))
    changed_rows = len(set(r["old_row"] for r in trail if r["kind"] == "change"))
    matched_rows = sum(1 for m in matched_by_row if m)
    summary = {
        "kind": "summary", "tool": "awigos-refound-t1",
        "rows_in": n, "rows_out": sum(len(s["records"]) for s in new_doc["steps"]),
        "rows_carried_unmatched": n - matched_rows, "rows_matched": matched_rows,
        "rows_changed": changed_rows, "rows_matched_no_change": matched_rows - touched_rows,
        "rows_inserted": len(inserted),
        "rows_cut": sum(1 for ln in removed.values() if ln.verb == "CUT"), "rows_folded": sum(1 for ln in removed.values() if ln.verb == "FOLD"),
        "steps_left_empty": sum(1 for s in new_doc["steps"] if not s["records"]),
        "trail_records": len(trail), "lines": len(lines),
        "dead_lines": [ln.id for ln in lines if per_line[ln.id]["matched"] == 0],
        "inert_lines": [ln.id for ln in lines if per_line[ln.id]["matched"] > 0 and per_line[ln.id]["changed"] == 0],
    }
    return new_doc, [summary] + trail


def trail_bytes(records):
    return "".join(json.dumps(r, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n" for r in records).encode("utf-8")


# --------------------------------------------------------------------------------------------------------------------------------- the command

def _evidence_out_dir():
    spec = importlib.util.spec_from_file_location("awigos_refound_evidence_out", os.path.join(REPO, "tests", "evidence_out.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.out_dir("AWIGOS-REFOUND-T1-translate")


def _inside(path, folder):
    path, folder = os.path.realpath(path), os.path.realpath(folder)
    return path == folder or path.startswith(folder + os.sep)


def run(pack_path, table_path, inventory_path, out):
    """The whole run, files and all. -> (the report text, the summary record). Raises Refusal / TableError; on a refusal nothing is written."""
    out_pack, out_trail = os.path.join(out, "pack-out.json"), os.path.join(out, "trail.jsonl")
    if _inside(out, os.path.join(REPO, "src")):
        raise Refusal("the output folder %s is inside src/: this tool never writes there" % out)
    if os.path.realpath(out_pack) == os.path.realpath(pack_path) or os.path.realpath(out_trail) == os.path.realpath(pack_path):
        raise Refusal("an output file is the input pack itself: this tool never writes the pack in place")
    with open(table_path, "rb") as fh:
        table_raw = fh.read()
    lines = rule_table.parse_table(table_raw.decode("utf-8"))
    with open(pack_path, "rb") as fh:
        pack_raw = fh.read()
    doc = load_pack_bytes(pack_raw)
    rows = all_rows(doc)
    inv_file_sha, inventory = read_inventory(inventory_path)
    have_sha, inv_sha = check_inventory(rows, inventory)
    new_doc, trail = translate(doc, lines)
    summary = trail[0]
    summary.update({
        "pack_sha256": sha256_hex(pack_raw), "table_sha256": sha256_hex(table_raw), "inventory_file_sha256": inv_file_sha,
        "inventory_paths_sha256": inv_sha, "input_reserialises_identically": dump_pack(doc) == pack_raw,
    })
    pack_out = dump_pack(new_doc)
    os.makedirs(out, exist_ok=True)
    with open(out_pack, "wb") as fh:
        fh.write(pack_out)
    with open(out_trail, "wb") as fh:
        fh.write(trail_bytes(trail))
    report = [
        "inventory: census file sha256 %s ; pack-present path list sha256 %s ; the pack's list is equal (%d paths)" % (inv_file_sha, inv_sha, len(inventory)),
        "input pack sha256 %s ; table sha256 %s ; input reserialises identically: %s" % (summary["pack_sha256"], summary["table_sha256"], summary["input_reserialises_identically"]),
        "rows in %d, out %d ; carried unmatched %d ; matched %d (changed %d, no change %d) ; cut %d, folded %d, inserted %d ; trail records %d" % (
            summary["rows_in"], summary["rows_out"], summary["rows_carried_unmatched"], summary["rows_matched"], summary["rows_changed"],
            summary["rows_matched_no_change"], summary["rows_cut"], summary["rows_folded"], summary["rows_inserted"], summary["trail_records"]),
        "lines %d ; DEAD (matched no row): %s ; inert (matched, changed nothing): %s" % (summary["lines"], ",".join(summary["dead_lines"]) or "none", ",".join(summary["inert_lines"]) or "none"),
        "output pack %s sha256 %s" % (out_pack, sha256_hex(pack_out)),
        "trail %s sha256 %s" % (out_trail, sha256_hex(trail_bytes(trail))),
    ]
    return "\n".join(report), summary


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(prog="translate", description="Run a table of condition-and-write lines over the rows of a founding pack.")
    ap.add_argument("--pack", required=True)
    ap.add_argument("--table", required=True)
    ap.add_argument("--inventory", required=True)
    ap.add_argument("--out")
    args = ap.parse_args(argv)
    try:
        out = args.out or _evidence_out_dir()
        text, _summary = run(args.pack, args.table, args.inventory, out)
    except (Refusal, TableError) as e:
        sys.stdout.write("REFUSED: %s\n" % e)
        return 2
    sys.stdout.write(text + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
