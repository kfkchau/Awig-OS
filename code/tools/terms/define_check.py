#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a standard-library tool that checks the returns of a definition pilot against the markdown files they quote: every quoted defining sentence must occur word for word in the named file at or within two lines of the named line, and every written definition must have 25 words or fewer, hold no banned seat word and no stop-list word that ends in -ing, and cite source files that exist; it calls no model and writes check lists only). NON-GOAL: no offensive capability. Validate by running its module. Full declaration: SCOPE-STATEMENT.md.
"""define_check.py - THE DEFINITION CHECK (AWIG-REFOUND-TD3): quotes against their files, definitions against the owner's word rules.

    python3 tools/terms/define_check.py --returns R1.tsv [R2.tsv ...] [--definitions DEFINITIONS.tsv --merge MERGE.tsv] [--root REPO] [--words FILE] [--lexicon FILE] [--out DIR]

THE LAW OF THIS TOOL: it READS the return files, the definitions file, the merge file, the source markdown files they cite, the banned list and the owner's lexicon, and it WRITES at most three files into --out
(CHECK-RETURNS.tsv, CHECK-DEFINITIONS.tsv, CHECK.txt) and nothing else. It calls no model and no network, repairs no row, edits no source file. Standard library only. Two runs on the same input are byte-equal.

THE FILE FORMATS (all TAB separated, first line the header, no quoting):
  return file (written by a reading agent, one per source file)   file  term  line  sentence  aliases          (aliases joined by |, may be empty)
  MERGE.tsv (written by the merge agent)                           file  term  base  concept_id
  DEFINITIONS.tsv (written by the merge agent)                     concept_id  base  kind  definition  quote  file  line  sources  aliases  note
                                                                   kind is CONCEPT, CONFLICT (one concept_id on two or more rows, each row with its own quote) or HOMONYM (concept_id base#1, base#2 ...);
                                                                   sources are file paths joined by ;

THE CHECKS (each row gets pass or the list of its failing reasons; nothing is repaired):
  QUOTE   the sentence, with every run of white space folded to one space on both sides and nothing else changed, occurs in the named file and STARTS at or within two lines of the named line.
          Reasons: FILE-MISSING, FILE-OUTSIDE-ROOT, LINE-NOT-A-NUMBER, QUOTE-EMPTY, QUOTE-SHORT (fewer than three words), QUOTE-NOT-IN-FILE, QUOTE-WRONG-LINE.
  WORDS   the definition has 25 words or fewer and is not empty (EMPTY-DEFINITION, TOO-LONG).
  BANNED  the definition holds none of the banned seat words (column 1 of the banned list; a word written in capitals matches only in capitals, any other matches in any case, whole words only).
  ING     the definition holds no word of the -ing stop list (ING_STOP: the joiners and nouns) and no be-verb followed by a word ending in -ing (the progressive); a word that is one of his words (lexicon
          column 1) is exempt. Other words that end in -ing are listed as a WARNING in the check list and do not fail the row.
  SOURCES the sources column is not empty, every source file exists under the root, and the quote's own file is among them (NO-SOURCE, SOURCE-MISSING, QUOTE-FILE-NOT-IN-SOURCES).
  RETURNS the definition's quote occurs as the sentence of a returned row for the same file (QUOTE-NOT-IN-RETURNS): the merge reads the returns, so it cannot quote what no agent returned.
  KIND    CONCEPT has one row; CONFLICT has two or more rows under one concept_id; HOMONYM has a concept_id with '#' and a sibling that shares its base (BAD-KIND, CONFLICT-ONE-ROW, HOMONYM-NO-SIBLING).
  MERGE   (with --merge; a merge row whose concept_id starts NODEF: has no definition and no concept) every returned row (file, term) is mapped once, and a term returned twice by one file twice; every mapped concept_id has a definition and every definition a mapping; the sources column equals the files the merge maps to the
          concept_id; the distinct base forms of the merge equal those of the definitions; the number of concept ids equals the number of distinct base forms plus the extra ids of the splits.

STOP (b) of the plan: more than 1 returned quote in 10 failing QUOTE prints 'STOP (b)' and the exit status is 3. Exit 0 every row passes; 1 any row fails; 2 usage.
"""
import argparse
import bisect
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
DEFAULT_WORDS = "tools/refound/owner_words.tsv"
DEFAULT_LEXICON = "planning/method/OWNER-LEXICON-2026-10-24.md"
MAX_WORDS = 25
LINE_WINDOW = 2
MIN_QUOTE_WORDS = 3
STOP_B_RATE = 0.1                      # more than 1 in 10 returned quotes failing stops the pilot
RETURN_HEAD = ["file", "term", "line", "sentence", "aliases"]
MERGE_HEAD = ["file", "term", "base", "concept_id"]
DEF_HEAD = ["concept_id", "base", "kind", "definition", "quote", "file", "line", "sources", "aliases", "note"]
KINDS = ("CONCEPT", "CONFLICT", "HOMONYM")
NODEF = "NODEF:"                       # a merge row whose concept_id starts so is a returned term the merge agent found to hold no defining sentence: it has no definition row and counts in no concept
# The -ing words that act as a noun or a joiner (the owner's rule: no -ing as a noun or joiner). A short list on purpose: the plan names a stop list, not a dictionary.
ING_STOP = frozenset((
    "including", "using", "having", "being", "according", "following", "regarding", "concerning", "containing", "consisting", "depending", "resulting", "involving", "providing",
    "building", "naming", "reading", "writing", "logging", "binding", "heading", "setting", "ordering", "mapping", "pairing", "padding", "timing", "meaning", "booting", "loading",
    "counting", "checking", "filing", "keeping", "making", "running", "testing", "tracking", "marking", "matching", "parsing", "signing", "sealing", "linking", "scheduling", "recording",
    "listing", "handling", "reporting", "tagging", "ruling", "opening", "closing", "sending", "serving", "drawing", "viewing", "billing", "wording", "spelling"))
BE_FORMS = frozenset("is are was were be been being am".split())
ING_OK = frozenset("thing nothing something anything everything string ring spring king morning evening during ceiling sibling bring sing swing wing sting cling sling".split())


class CheckError(Exception):
    pass


def fold(s):
    """Fold every run of white space to one space and strip the ends. The one change made to either side of a comparison."""
    return re.sub(r"\s+", " ", s).strip()


def words_of(s):
    return [w for w in s.split() if re.search(r"[A-Za-z0-9]", w)]


def read_tsv(path, head):
    """-> list of dict rows. The header must hold every column of `head` (extra columns are kept). A short row is padded with empty columns."""
    with open(path, encoding="utf-8") as f:
        lines = f.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    if not lines:
        raise CheckError("%s: empty file (no header)" % path)
    cols = lines[0].lstrip("﻿").split("\t")
    missing = [c for c in head if c not in cols]
    if missing:
        raise CheckError("%s: header lacks %s (has %s)" % (path, ",".join(missing), ",".join(cols)))
    rows = []
    for i, ln in enumerate(lines[1:], 2):
        if not ln.strip():
            continue
        parts = ln.split("\t")
        if len(parts) > len(cols):
            parts = parts[:len(cols) - 1] + ["\t".join(parts[len(cols) - 1:])]
        parts += [""] * (len(cols) - len(parts))
        row = dict(zip(cols, parts))
        row["_row"] = i
        rows.append(row)
    return rows


# ---------------------------------------------------------------------------------------------- the quote check
class Source(object):
    """One source file, read once: the folded text and, for every line, the offset where its folded text starts."""

    def __init__(self, text):
        lines = text.split("\n")
        self.starts = []
        parts = []
        pos = 0
        for ln in lines:
            f = fold(ln)
            self.starts.append(pos)
            parts.append(f)
            pos += len(f) + 1                      # the joining space
        self.text = " ".join(parts)

    def start_lines(self, quote):
        """-> sorted list of the 1-based line on which each occurrence of the folded quote STARTS."""
        out = []
        q = fold(quote)
        if not q:
            return out
        i = self.text.find(q)
        while i != -1:
            out.append(bisect.bisect_right(self.starts, i))
            i = self.text.find(q, i + 1)
        return out


def quote_verdict(src, quote, line):
    """-> '' when the quote occurs at or within LINE_WINDOW lines of `line`, else the reason."""
    q = fold(quote)
    if not q:
        return "QUOTE-EMPTY"
    if len(words_of(q)) < MIN_QUOTE_WORDS:
        return "QUOTE-SHORT"
    try:
        n = int(str(line).strip())
    except ValueError:
        return "LINE-NOT-A-NUMBER"
    starts = src.start_lines(q)
    if not starts:
        return "QUOTE-NOT-IN-FILE"
    if any(abs(s - n) <= LINE_WINDOW for s in starts):
        return ""
    return "QUOTE-WRONG-LINE"


class Sources(object):
    """The source files, each read once, by repository-relative path."""

    def __init__(self, root):
        self.root = os.path.realpath(root)
        self.cache = {}

    def rel(self, path):
        p = path.strip()
        full = os.path.realpath(p if os.path.isabs(p) else os.path.join(self.root, p))
        if full != self.root and not full.startswith(self.root + os.sep):
            return None, None
        return os.path.relpath(full, self.root), full

    def get(self, path):
        """-> (Source, '') or (None, reason)."""
        rel, full = self.rel(path)
        if rel is None:
            return None, "FILE-OUTSIDE-ROOT"
        if rel in self.cache:
            return self.cache[rel], ""
        if not os.path.isfile(full):
            return None, "FILE-MISSING"
        with open(full, encoding="utf-8", errors="replace") as f:
            s = Source(f.read())
        self.cache[rel] = s
        return s, ""

    def exists(self, path):
        rel, full = self.rel(path)
        return rel is not None and os.path.isfile(full)


def check_returns(rows, sources):
    """-> list of (row, reasons). A return row passes the QUOTE check or lists why not."""
    out = []
    for r in rows:
        src, why = sources.get(r["file"])
        if src is None:
            out.append((r, [why]))
            continue
        v = quote_verdict(src, r["sentence"], r["line"])
        out.append((r, [v] if v else []))
    return out


# ---------------------------------------------------------------------------------------------- the word rules
def load_banned(path):
    """-> list of banned seat words/phrases (column 1 of the banned list; comment lines skipped)."""
    out = []
    with open(path, encoding="utf-8") as f:
        for ln in f:
            if not ln.strip() or ln.startswith("#"):
                continue
            w = ln.split("\t")[0].strip()
            if w:
                out.append(w)
    return out


def load_his_words(path):
    """-> set of lower-case words that appear in column 1 of any table row of the owner's lexicon (his words, exempt from the -ing stop list)."""
    out = set()
    with open(path, encoding="utf-8") as f:
        for ln in f:
            if not ln.startswith("|"):
                continue
            parts = [c.strip() for c in ln.strip().strip("|").split("|")]
            if len(parts) < 2 or set(parts[0]) <= set("-: "):
                continue
            for w in re.findall(r"[A-Za-z][A-Za-z'-]*", parts[0]):
                out.add(w.lower())
    out.discard("his")
    out.discard("word")
    return out


def banned_hits(definition, banned):
    """-> list of the banned words found as whole words (a capitals-only word matches only in capitals)."""
    hits = []
    for b in banned:
        pat = r"(?<![A-Za-z0-9-])" + re.escape(b) + r"(?![A-Za-z0-9-])"
        flags = 0 if (b.upper() == b and any(c.isalpha() for c in b)) else re.IGNORECASE
        if re.search(pat, definition, flags):
            hits.append(b)
    return hits


def ing_hits(definition, his):
    """-> (fails, warnings): the stop-list -ing words and the be-verb + -ing progressives; and the other -ing words of six letters or more."""
    toks = [t.lower() for t in re.findall(r"[A-Za-z][A-Za-z'-]*", definition)]
    fails, warns = [], []
    for i, t in enumerate(toks):
        if not t.endswith("ing") or t in his:
            continue
        if t in ING_STOP:
            fails.append(t)
        elif i > 0 and toks[i - 1] in BE_FORMS and t not in ING_OK:
            fails.append(toks[i - 1] + " " + t)
        elif len(t) >= 6 and t not in ING_OK:
            warns.append(t)
    return fails, warns


def split_sources(text):
    return [s.strip() for s in text.split(";") if s.strip()]


def check_definitions(rows, returns_rows, sources, banned, his):
    """-> list of (row, reasons, warnings, wordcount)."""
    sentences = {}
    for r in returns_rows:
        rel, _ = sources.rel(r["file"])
        sentences.setdefault(rel, set()).add(fold(r["sentence"]))
    by_id = {}
    for r in rows:
        by_id.setdefault(r["concept_id"], []).append(r)
    bases = {}
    for cid, rs in by_id.items():
        bases.setdefault(rs[0]["base"], set()).add(cid)
    out = []
    for r in rows:
        why, warn = [], []
        d = r["definition"].strip()
        n = len(words_of(d))
        if not d:
            why.append("EMPTY-DEFINITION")
        elif n > MAX_WORDS:
            why.append("TOO-LONG")
        for b in banned_hits(d, banned):
            why.append("BANNED:" + b)
        f, warn = ing_hits(d, his)
        for x in f:
            why.append("ING:" + x)
        srcs = split_sources(r["sources"])
        if not srcs:
            why.append("NO-SOURCE")
        else:
            for s in srcs:
                if not sources.exists(s):
                    why.append("SOURCE-MISSING:" + s)
            qrel, _ = sources.rel(r["file"]) if r["file"].strip() else (None, None)
            if qrel is None or qrel not in [sources.rel(s)[0] for s in srcs]:
                why.append("QUOTE-FILE-NOT-IN-SOURCES")
        src, w = sources.get(r["file"]) if r["file"].strip() else (None, "FILE-MISSING")
        if src is None:
            why.append(w)
        else:
            v = quote_verdict(src, r["quote"], r["line"])
            if v:
                why.append(v)
        qrel, _ = sources.rel(r["file"]) if r["file"].strip() else (None, None)
        if fold(r["quote"]) not in sentences.get(qrel, set()):
            why.append("QUOTE-NOT-IN-RETURNS")
        kind = r["kind"].strip()
        if kind not in KINDS:
            why.append("BAD-KIND")
        elif kind == "CONFLICT" and len(by_id[r["concept_id"]]) < 2:
            why.append("CONFLICT-ONE-ROW")
        elif kind == "HOMONYM" and not ("#" in r["concept_id"] and len(bases.get(r["base"], ())) >= 2):
            why.append("HOMONYM-NO-SIBLING")
        elif kind == "CONCEPT" and len(by_id[r["concept_id"]]) > 1:
            why.append("CONCEPT-SEVERAL-ROWS")
        out.append((r, why, warn, n))
    return out


def check_merge(merge_rows, returns_rows, def_rows, sources):
    """-> (list of problem lines, dict of counts). The NOTHING-INVENTED check of the plan (A2 (iii))."""
    probs = []
    key = lambda r: (sources.rel(r["file"])[0], fold(r["term"]).lower())
    seen = {}
    for m in merge_rows:
        seen.setdefault(key(m), []).append(m)
    ret_count = {}
    for r in returns_rows:
        ret_count[key(r)] = ret_count.get(key(r), 0) + 1
    for k in sorted(ret_count):
        if k not in seen:
            probs.append("MERGE-MISSING: %s | %s" % k)
        elif len(seen[k]) != ret_count[k]:
            probs.append("MERGE-COUNT: %s | %s returned %d times, mapped %d times" % (k[0], k[1], ret_count[k], len(seen[k])))
    ret_keys = set(ret_count)
    for k in seen:
        if k not in ret_keys:
            probs.append("MERGE-NOT-RETURNED: %s | %s" % k)
    ids_def = set(d["concept_id"] for d in def_rows)
    ids_mrg = set(m["concept_id"] for m in merge_rows if not m["concept_id"].startswith(NODEF))
    for cid in sorted(ids_mrg - ids_def):
        probs.append("MERGED-WITHOUT-DEFINITION: " + cid)
    for cid in sorted(ids_def - ids_mrg):
        probs.append("DEFINED-WITHOUT-MERGE: " + cid)
    files_of = {}
    for m in merge_rows:
        if m["concept_id"].startswith(NODEF):
            continue
        files_of.setdefault(m["concept_id"], set()).add(sources.rel(m["file"])[0])
    seen_cid = set()
    for d in def_rows:
        if d["concept_id"] in seen_cid or d["concept_id"] not in files_of:
            continue
        seen_cid.add(d["concept_id"])
        rows = [x for x in def_rows if x["concept_id"] == d["concept_id"]]
        cited = set()
        for x in rows:
            cited |= set(sources.rel(s)[0] for s in split_sources(x["sources"]))
        if cited != files_of[d["concept_id"]]:
            probs.append("SOURCES-MISMATCH: %s cites %s, merge maps %s" % (d["concept_id"], sorted(cited), sorted(files_of[d["concept_id"]])))
    base_m = set(m["base"] for m in merge_rows if not m["concept_id"].startswith(NODEF))
    base_d = set(d["base"] for d in def_rows)
    ids_per_base = {}
    for d in def_rows:
        ids_per_base.setdefault(d["base"], set()).add(d["concept_id"])
    extra = sum(len(v) - 1 for v in ids_per_base.values())
    counts = {"returned rows": len(returns_rows), "distinct base forms in the merge": len(base_m), "distinct base forms in the definitions": len(base_d),
              "concept ids": len(ids_def), "extra ids made by splits": extra}
    if len(base_m) != len(base_d):
        probs.append("BASE-COUNT: merge %d, definitions %d" % (len(base_m), len(base_d)))
    if len(ids_def) != len(base_d) + extra:
        probs.append("ID-COUNT: ids %d, bases %d + splits %d" % (len(ids_def), len(base_d), extra))
    return probs, counts


# ---------------------------------------------------------------------------------------------- the run
def run(returns_paths, root, words_path, lexicon_path, definitions_path=None, merge_path=None):
    """-> dict with the rows, verdicts, merge problems, counts and the summary text."""
    sources = Sources(root)
    returns_rows = []
    for p in returns_paths:
        returns_rows.extend(read_tsv(p, RETURN_HEAD))
    rres = check_returns(returns_rows, sources)
    res = {"returns": rres, "definitions": None, "merge_problems": None, "merge_counts": None}
    fails = [x for x in rres if x[1]]
    rate = (len(fails) / float(len(rres))) if rres else 0.0
    res["return_fail_rate"] = rate
    res["stop_b"] = len(rres) > 0 and len(fails) * 10 > len(rres)
    if definitions_path:
        banned = load_banned(words_path)
        his = load_his_words(lexicon_path)
        def_rows = read_tsv(definitions_path, DEF_HEAD)
        res["definitions"] = check_definitions(def_rows, returns_rows, sources, banned, his)
        if merge_path:
            merge_rows = read_tsv(merge_path, MERGE_HEAD)
            res["merge_problems"], res["merge_counts"] = check_merge(merge_rows, returns_rows, def_rows, sources)
    return res


def failed(res):
    return (any(x[1] for x in res["returns"]) or (res["definitions"] is not None and any(x[1] for x in res["definitions"])) or bool(res["merge_problems"]))


def summary(res):
    L = []
    rres = res["returns"]
    rf = [x for x in rres if x[1]]
    L.append("RETURNS: %d rows, %d fail the quote check (%.1f per 100)" % (len(rres), len(rf), 100.0 * res["return_fail_rate"]))
    why = {}
    for _, w in rf:
        for x in w:
            why[x] = why.get(x, 0) + 1
    for k in sorted(why):
        L.append("  returns failing %s: %d" % (k, why[k]))
    if res["stop_b"]:
        L.append("STOP (b): more than 1 returned quote in 10 fails the quote check; the pilot stops and is raised, nothing is repaired")
    if res["definitions"] is not None:
        d = res["definitions"]
        df = [x for x in d if x[1]]
        L.append("DEFINITIONS: %d rows, %d fail, %d pass" % (len(d), len(df), len(d) - len(df)))
        why = {}
        for _, w, _, _ in df:
            for x in w:
                k = x.split(":")[0]
                why[k] = why.get(k, 0) + 1
        for k in sorted(why):
            L.append("  definitions failing %s: %d" % (k, why[k]))
        L.append("  definitions over %d words: %d ; longest %d words" % (MAX_WORDS, sum(1 for x in d if x[3] > MAX_WORDS), max([x[3] for x in d] or [0])))
        L.append("  rows with an -ing WARNING (not a fail): %d" % sum(1 for x in d if x[2]))
    if res["merge_counts"] is not None:
        for k in sorted(res["merge_counts"]):
            L.append("MERGE %s: %d" % (k, res["merge_counts"][k]))
        L.append("MERGE problems: %d" % len(res["merge_problems"]))
        for p in res["merge_problems"]:
            L.append("  " + p)
    L.append("VERDICT: " + ("FAIL" if failed(res) else "PASS"))
    return "\n".join(L) + "\n"


def write_lists(out, res):
    """The one writer: three files into --out."""
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "CHECK-RETURNS.tsv"), "w", encoding="utf-8", newline="\n") as f:
        f.write("file\tterm\tline\tstatus\treasons\n")
        for r, w in res["returns"]:
            f.write("%s\t%s\t%s\t%s\t%s\n" % (r["file"], r["term"], r["line"], "FAIL" if w else "PASS", ",".join(w)))
    if res["definitions"] is not None:
        with open(os.path.join(out, "CHECK-DEFINITIONS.tsv"), "w", encoding="utf-8", newline="\n") as f:
            f.write("concept_id\tkind\tfile\tline\twords\tstatus\treasons\twarnings\n")
            for r, w, warn, n in res["definitions"]:
                f.write("%s\t%s\t%s\t%s\t%d\t%s\t%s\t%s\n" % (r["concept_id"], r["kind"], r["file"], r["line"], n, "FAIL" if w else "PASS", ",".join(w), ",".join(warn)))
    with open(os.path.join(out, "CHECK.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(summary(res))


def main(argv=None):
    ap = argparse.ArgumentParser(description="check a definition pilot's returns and definitions")
    ap.add_argument("--returns", nargs="+", required=True)
    ap.add_argument("--definitions")
    ap.add_argument("--merge")
    ap.add_argument("--root", default=REPO)
    ap.add_argument("--words")
    ap.add_argument("--lexicon")
    ap.add_argument("--out")
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    if a.merge and not a.definitions:
        sys.stderr.write("--merge needs --definitions\n")
        return 2
    words = a.words or os.path.join(a.root, DEFAULT_WORDS)
    lex = a.lexicon or os.path.join(a.root, DEFAULT_LEXICON)
    try:
        res = run(a.returns, a.root, words, lex, a.definitions, a.merge)
    except (CheckError, OSError) as e:
        sys.stderr.write("define_check: %s\n" % e)
        return 2
    if a.out:
        write_lists(a.out, res)
    sys.stdout.write(summary(res))
    if res["stop_b"]:
        return 3
    return 1 if failed(res) else 0


if __name__ == "__main__":
    sys.exit(main())
