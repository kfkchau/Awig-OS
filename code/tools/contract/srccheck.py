#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling ·
# Vocabulary is OS-architecture and reading tooling (a read-only script that checks that each graded expectation row of the
# contract store cites a line that exists in the filed copy of the public kernel source it names, and that the tokens the row
# quotes are on those lines). NON-GOAL: no offensive capability of any kind. The instrument reads and never gates.
# Full declaration: SCOPE-STATEMENT.md.
"""C9-IP4 A1 (design/74 part P2) — SOURCE CITES RESOLVE: the cite-vacuity guard for the kernel side of the contract store.

  python3 tools/contract/srccheck.py [--store DIR] [--src DIR] [--family PREFIX]... [--drift-table] [--quiet]

For every ROW whose `source.kind` is KERNEL, in file order:

  TREE      the row's `tree` names a filed copy of the kernel at that tag (`linux-v<tag>-upstream` -> `<src>/source-v<tag>/`), or is
            the SEED tree `linux-v6.8-upstream`, which the trial read at v6.8 and is checked against the filed v6.8.12 copy in
            DRIFT MODE (below); any other tree is RED NO-FILED-COPY.
  FILE      the cited file is one of the files filed with that copy (its SHA256SUMS), else RED FILE-NOT-FILED.
  LINES     every cited line is within the file. A NEW row's `lines` is read STRICTLY (`N` or `N-M`, comma separated, within the
            file, N <= M); a SEED row's is read LENIENTLY (it holds free text such as `1158 and mmio_resource_enabled at 754-757`
            and `1169; ec.h:132-138`: the numbers are taken, a `ec.h:` segment names xhci-ext-caps.h), and the leniency is PRINTED
            per row.
  TOKENS    a NEW row's quoted tokens are the backtick-quoted spans of its `act`, and it must carry at least one (a row quoting
            nothing is vacuous); each must occur on the cited lines (white space collapsed). A SEED row's quoted tokens are the
            identifiers of its `path` that carry an underscore.

A NEW row that fails is RED (exit 1). A SEED row whose cited lines or tokens do not hold in the v6.8.12 copy is flagged
`pin-drift` (DRIFT MODE: the seed is frozen history read at v6.8; it is never silently re-read and never edited), printed with
the nearest line each missing token is found on, and does not change the exit code. A seed row with a structural fault (no filed
copy, a file not filed) is RED.

THE CAP OF THE DRIFT TEST (printed with --drift-table): it sees a cite that moved or a token that vanished; it does NOT see a
change that left the tokens in place. The real two-version diff needs v6.8 source, which is on disk nowhere, and is named, not built.

THE INSTRUMENT READS AND NEVER GATES: it writes nothing, it is called from no close, sweep or gate step.
"""
import argparse
import os
import re
import sys

try:
    from . import store as S
except ImportError:  # run as a script: tools/contract is sys.path[0]
    import store as S

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
UNIT = ("C9-IP4-THE-HARVEST-FILLS-THE-STORE-FOR-THE-MINIMAL-SETS-FAMILIES-IN-LARGE-BATCHES-AND-THE-CHEAP-ROWS-ARE-REVIEWED")
DEFAULT_SRC = os.path.join(REPO, "planning", "evidence", UNIT)
SEED_TREE = "linux-v6.8-upstream"
SEED_AGAINST = "6.8.12"              # the filed copy the seed tree is read against, in drift mode
TREE = re.compile(r"^linux-v(\d+\.\d+(?:\.\d+)?)-upstream$")
SEED_SEGMENT_FILES = {"ec.h": "drivers/usb/host/xhci-ext-caps.h"}   # the seed rows' `ec.h:` cites
STRICT_LINES = re.compile(r"^\d+(-\d+)?(, \d+(-\d+)?)*$")
NUM_RANGE = re.compile(r"\d+(?:-\d+)?")
BACKTICK = re.compile(r"`([^`]+)`")
IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
NEARBY = 20                          # a token found within this many lines of the cite is "moved", else "far"

RULES = ("NO-FILED-COPY", "FILE-NOT-FILED", "LINE-PAST-END", "LINES-FORMAT", "NO-QUOTED-TOKEN", "TOKEN-ABSENT")


def norm(s):
    return " ".join(s.split())


class Copy:
    """One filed copy of the kernel source: its directory, the file list of its SHA256SUMS, files read once."""

    def __init__(self, directory):
        self.dir = directory
        self.files = set()
        sums = os.path.join(directory, "SHA256SUMS")
        if os.path.isfile(sums):
            with open(sums) as fh:
                for ln in fh:
                    parts = ln.rstrip("\n").split(None, 1)
                    if len(parts) == 2:
                        self.files.add(parts[1].lstrip("*"))
        self._lines = {}

    def lines(self, rel):
        if rel not in self._lines:
            self._lines[rel] = S.read_lines(os.path.join(self.dir, rel))
        return self._lines[rel]


def copy_for(tag, src_root, cache):
    d = os.path.join(src_root, "source-v%s" % tag)
    if d not in cache:
        cache[d] = Copy(d) if os.path.isdir(d) else None
    return cache[d]


def parse_lines_strict(text):
    """[(lo, hi)] or None when the text is not `N` / `N-M` comma separated."""
    if not isinstance(text, str) or not STRICT_LINES.match(text):
        return None
    out = []
    for part in text.split(", "):
        if "-" in part:
            lo, hi = part.split("-")
            out.append((int(lo), int(hi)))
        else:
            out.append((int(part), int(part)))
    return out


def parse_lines_lenient(text, default_file):
    """[(file, lo, hi)] from free text: `;` separates segments, a segment may start with `<name>.h:`; every `N` or `N-M` in a
    segment is taken. A range with lo > hi is reversed (a seed typo is not our row to fix)."""
    out = []
    for seg in str(text).split(";"):
        seg = seg.strip()
        f = default_file
        m = re.match(r"^([A-Za-z0-9_.\-]+\.h):", seg)
        if m:
            f = SEED_SEGMENT_FILES.get(m.group(1), None) or m.group(1)
            seg = seg[m.end():]
        for tok in NUM_RANGE.findall(seg):
            if "-" in tok:
                lo, hi = (int(x) for x in tok.split("-"))
                if lo > hi:
                    lo, hi = hi, lo
            else:
                lo = hi = int(tok)
            out.append((f, lo, hi))
    return out


def quoted_tokens(row, seed):
    if seed:
        return sorted({t for t in IDENT.findall(row.get("path") or "") if "_" in t and len(t) >= 4})
    return [t.strip() for t in BACKTICK.findall(row.get("act") or "") if t.strip()]


def span_text(cp, ranges):
    """The whitespace-collapsed text of the cited lines, from (file, lo, hi) triples already known to be in range."""
    out = []
    for f, lo, hi in ranges:
        out.extend(norm(x) for x in cp.lines(f)[lo - 1:hi])
    return "\n".join(out)


def nearest_line(cp, f, token, around):
    """(line, offset) of the occurrence of token in file f nearest to line `around`, or None."""
    nt = norm(token)
    best = None
    for i, ln in enumerate(cp.lines(f), 1):
        if nt in norm(ln):
            d = i - around
            if best is None or abs(d) < abs(best[1]):
                best = (i, d)
    return best


def functions(lines):
    """[(name, first line, last line)] of the C functions of a file in kernel style: a signature that starts at column 0
    (one or more lines, none ending in `;`), an opening brace alone at column 0, a closing brace alone at column 0. Reading only;
    a function the style does not fit is simply not listed."""
    out = []
    sig, sig_at = [], 0
    i = 0
    n = len(lines)
    while i < n:
        ln = lines[i]
        if ln.startswith("{") and ln.strip() == "{" and sig:
            j = i + 1
            while j < n and not (lines[j].startswith("}") and lines[j].strip() == "}"):
                j += 1
            head = " ".join(sig)
            m = re.search(r"([A-Za-z_][A-Za-z0-9_]*)\s*\(", head)
            if m and j < n:
                out.append((m.group(1), sig_at, j + 1))
            sig = []
            i = j + 1
            continue
        if ln and not ln[0].isspace() and not ln.startswith(("#", "/", "*", "}", "{")) and not ln.rstrip().endswith(";"):
            if not sig:
                sig_at = i + 1
            sig.append(ln.strip())
        elif sig and ln.strip() and ln[0].isspace() and not ln.rstrip().endswith(";"):
            sig.append(ln.strip())      # an indented continuation of a multi-line signature
        else:
            sig = []
        i += 1
    return out


def _names_enclosing_function(cp, f, token, spans):
    """True if `token` names a function of file f whose extent contains EVERY cited range (seed rows only: a path's first
    identifier is often the function the cited lines sit inside, a place the cite's body lines never name)."""
    for name, lo, hi in functions(cp.lines(f)):
        if name == token and all(lo <= a and b <= hi for a, b in spans):
            return True
    return False


def check_row(row, src_root, cache):
    """One row's result: dict(id, status OK / PIN-DRIFT / RED, rule, mode, notes[], missing[]). Pure reading."""
    src = row["source"]
    rid = row["id"]
    res = {"id": rid, "status": "OK", "rule": None, "mode": "", "notes": [], "missing": [], "file": src.get("file"),
           "ranges": []}
    m = TREE.match(src.get("tree") or "")
    if not m:
        res.update(status="RED", rule="NO-FILED-COPY", notes=["tree %r names no kernel tag" % src.get("tree")])
        return res
    seed = src["tree"] == SEED_TREE
    tag = SEED_AGAINST if seed else m.group(1)
    res["mode"] = "seed-lenient (read at v6.8, checked against filed v%s)" % tag if seed else "new-strict (v%s)" % tag
    cp = copy_for(tag, src_root, cache)
    if cp is None:
        res.update(status="RED", rule="NO-FILED-COPY", notes=["no filed copy of v%s under %s" % (tag, src_root)])
        return res
    f = src["file"]
    if f not in cp.files:
        res.update(status="RED", rule="FILE-NOT-FILED", notes=["%s is not among the %d files filed at v%s" % (f, len(cp.files), tag)])
        return res
    bad = "PIN-DRIFT" if seed else "RED"
    n = len(cp.lines(f))
    if seed:
        triples = parse_lines_lenient(src["lines"], f)
        for t in triples:
            if t[0] not in cp.files:
                res.update(status="RED", rule="FILE-NOT-FILED", notes=["segment file %s is not filed" % t[0]])
                return res
        if not triples:
            res["notes"].append("leniency: no line numbers in the cite (%r); nothing to range-check" % src["lines"])
    else:
        rg = parse_lines_strict(src["lines"])
        if rg is None:
            res.update(status="RED", rule="LINES-FORMAT", notes=["lines %r is not `N` or `N-M`, comma separated" % src["lines"]])
            return res
        triples = [(f, lo, hi) for lo, hi in rg]
        for _f, lo, hi in triples:
            if lo < 1 or lo > hi:
                res.update(status="RED", rule="LINES-FORMAT", notes=["range %d-%d is not 1 <= lo <= hi" % (lo, hi)])
                return res
    in_range = []
    for tf, lo, hi in triples:
        if lo < 1 or hi > len(cp.lines(tf)):
            res["status"] = bad
            res["rule"] = res["rule"] or "LINE-PAST-END"
            res["notes"].append("line %d-%d is past the end of %s (%d lines)" % (lo, hi, tf, len(cp.lines(tf))))
            continue
        in_range.append((tf, lo, hi))
    res["ranges"] = in_range
    toks = quoted_tokens(row, seed)
    if not toks:
        if seed:
            res["notes"].append("no anchor token: the path carries no identifier with an underscore")
        else:
            res.update(status="RED", rule="NO-QUOTED-TOKEN", notes=res["notes"] + ["the act quotes no backtick-quoted source token (a row quoting nothing is vacuous)"])
            return res
    if in_range:
        text = span_text(cp, in_range)
        spans = [(lo, hi) for _tf, lo, hi in in_range]
        for t in toks:
            if norm(t) not in text:
                if seed and _names_enclosing_function(cp, f, t, spans):
                    res["notes"].append("token %r is the enclosing function of the cited lines (anchored by extent)" % t)
                    continue
                res["missing"].append(t)
                where = nearest_line(cp, f, t, in_range[0][1])
                if where:
                    kind = "moved" if abs(where[1]) <= NEARBY else "far"
                    res["notes"].append("token %r not on the cited lines; nearest at %s:%d (%+d, %s)" % (t, f, where[0], where[1], kind))
                else:
                    res["notes"].append("token %r is nowhere in %s" % (t, f))
        if res["missing"]:
            res["status"] = bad
            res["rule"] = res["rule"] or "TOKEN-ABSENT"
    res["tokens"] = toks
    return res


def kernel_rows(store, families=()):
    out = []
    for _f, _l, e in store.events:
        if e.get("ev") == "ROW" and isinstance(e.get("source"), dict) and e["source"].get("kind") == "KERNEL":
            if not families or any(e["family"].startswith(p) for p in families):
                out.append(e)
    return out


def check_store(store, src_root=DEFAULT_SRC, families=()):
    cache = {}
    return [check_row(r, src_root, cache) for r in kernel_rows(store, families)]


def summary(results):
    c = {"OK": 0, "PIN-DRIFT": 0, "RED": 0}
    for r in results:
        c[r["status"]] += 1
    return c


def drift_table(results, store):
    """Lines of the seed drift table: per seed row its status, then the counts and the cap."""
    seed_ids = {e["id"] for _f, _l, e in store.events if e.get("ev") == "ROW" and e.get("source", {}).get("tree") == SEED_TREE}
    seed = [r for r in results if r["id"] in seed_ids]
    out = []
    for r in seed:
        out.append("%-14s %-10s %s%s" % (r["id"], r["status"], r["file"], ("  " + "; ".join(r["notes"])) if r["notes"] else ""))
    c = summary(seed)
    moved = sum(1 for r in seed if r["status"] == "PIN-DRIFT" and any("moved" in n for n in r["notes"]))
    out.append("")
    out.append("SEED DRIFT TABLE: %d seed KERNEL rows: %d anchored OK, %d pin-drift (%d with a missing token found within %d lines), %d RED" % (
        len(seed), c["OK"], c["PIN-DRIFT"], moved, NEARBY, c["RED"]))
    out.append("THE CAP: this is an ANCHOR-TOKEN test, not a two-version diff. It sees a cite that moved or a token that vanished and does "
               "NOT see a change that left the tokens in place; the rows stay graded guesses either way (design/74 P2). The real diff "
               "needs the v6.8 files, on disk nowhere, and is named, not built.")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description="C9-IP4 A1: the kernel cites of the contract store resolve against the filed copy.")
    ap.add_argument("--store", default=S.DEFAULT_STORE)
    ap.add_argument("--src", default=DEFAULT_SRC, help="the folder holding source-v<tag>/ (default: the unit's evidence folder)")
    ap.add_argument("--family", action="append", default=[], help="only rows whose family starts with this prefix")
    ap.add_argument("--drift-table", action="store_true", help="print the seed drift table and its cap")
    ap.add_argument("--quiet", action="store_true", help="print only the failures and the summary")
    a = ap.parse_args(argv)
    st = S.load(a.store)
    results = check_store(st, a.src, a.family)
    if a.drift_table:
        for ln in drift_table(results, st):
            print(ln)
    for r in results:
        if a.quiet and r["status"] == "OK":
            continue
        if a.drift_table and r["status"] != "RED":
            continue
        print("%-14s %-10s %-14s %s%s" % (r["id"], r["status"], r["rule"] or "-", r["mode"], ("  | " + "; ".join(r["notes"])) if r["notes"] else ""))
    c = summary(results)
    print("SRCCHECK: %d KERNEL row(s): %d OK, %d PIN-DRIFT (seed, flagged not failed), %d RED" % (len(results), c["OK"], c["PIN-DRIFT"], c["RED"]))
    return 1 if c["RED"] else 0


if __name__ == "__main__":
    sys.exit(main())
