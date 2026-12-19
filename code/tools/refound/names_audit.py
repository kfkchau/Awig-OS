#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a read-only driver that lists every name the rule-table chain founds, splits it into the words the old record already carries and the names the chain made, sets each beside the owner's word, the old record's own word or an authored sentence, and writes the readable table of that list; it opens no live record and runs no row). NON-GOAL: no offensive capability. Validate by running its module. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""names_audit.py - THE NAMES AUDIT (AWIG-REFOUND-LX1): every name the table chain founds, read against the owner's words and the old record's words.

    python3 tools/refound/names_audit.py --run LABEL=DIR[::TABLES[::PACKS]] [--run LABEL=DIR ...] --lexicon OWNER-LEXICON.md --words owner_words.tsv --source PACK-COPY.json [--source HELD-COPY.jsonl]
            [--sentences SENTENCES.tsv] [--renamed OLD=NEW=RULING ...] --out-ledger LEDGER.md [--out-data DATA.json]

THE LAW OF THIS TOOL: it READS. Every path it opens is an argument and it opens each for reading only; it writes only the two output files it is told to (--out-ledger, --out-data), refuses an output
path under src/, and never writes a record, the founding pack or any file of the held world (those are read as COPIES the caller made). Standard library only.

WHAT IT TAKES. Each --run DIR is the folder of one scratch run of the table tool: its table text (COMBINED-TABLE.txt, else EARLIER-TABLE.txt followed by TABLE.txt, else TABLE.txt) and its output pack
(run1/pack-out.json, else pack-out.json); after the folder, TABLES and PACKS may name other files (comma separated, relative to the folder). A founded name is the object of a row the table writes with the
placeholder act found-name; the five placeholder acts are founded names too (the action column of the output). A name is read where it stands in the output: its column (actor, action, object, target,
rule_cited) or the payload key whose value it is. --source names the old record's own text: the founding pack copy and the held world's file copy (JSON lines), read for their keys and their string values.

THE SPLIT (board :8545, :8548): every founded name is in exactly ONE of five groups, taken in this order:
    RULED RENAME        a name a ruling renamed (--renamed): printed with the old name (masked where it holds the retired word) and the ruling.
    HIS WORD            EVERY word of the name (role prefix cut off, the rest split at : _ - . and a space) is inside a phrase of column 1 of the owner's lexicon, the phrases standing in order and side by
                        side (a phrase: an item of a column-1 entry split at / and at a comma, a leading the, a, an, one, and, its, my, of cut off), in rows that hold his own typed quote. A row of the
                        lexicon's gradings section and a row with no verbatim quote are set aside. A name with one word of his and one of ours is a compound noun built from two of our words (a banned
                        shape of the lexicon): it is not his word, and the data shows it as PARTLY HIS. A name that holds the phrases of two rows is marked TWO-WORDS for archi (plan stop (a)).
    CARRIED             its body occurs in the old record: the whole name, or its body (the role prefix cut off), is exactly, as a whole, a key at any depth, a string value, or a string of the actor, action,
                        object, target or rule_cited column of the pack copy or the held world copy; or else EVERY segment of the body is (the body cut at the dots, a nested key path; of a
                        label:<field>:<value> the field first, then the value cut at : and .). The rule is mechanical and printed; the first place a part occurs is printed beside the name (the pack word it
                        comes from). No ruling is asked for a carried name: the owner's law bans new terms and a word his accepted record already carries is not new.
    INVENTED            the chain made it. Each invented name has ONE authored plain sentence, written for him by mtr and archi, in the --sentences file (a name, a tab, a sentence; the sentence holds none of
                        the banned seat words, the first column of the word list the lexicon rules): INVENTED, WITH SENTENCE. A name with none yet is INVENTED, PENDING AUTHORED. This tool writes no sentence.
The birth line's own comment is READ and shown in the data only; it is a birth template (when the name was born, from which operation) and is never a definition.
And the role prefix is cut off in a STRIP column (label:, param:, class:, verdict:, check-key:, out:, cnd:): a role is read from the field and the kind of row, never from a spelling (board :8472 (2)).
The names that become one name when the prefix is cut are printed in a second table (one name, one birth). Each name has a FIELD column: where the rows use it (a column, or payload.<key>).

exit 0 written; exit 2 refused (a path under src/, a run folder with no table or no output pack, a lexicon that does not parse).
"""
import argparse
import collections
import json
import os
import re
import sys

ROLE_PREFIXES = ("label:", "param:", "class:", "verdict:", "check-key:", "check:", "out:", "cnd:")      # the STRIP list (board :8472 (2), :8480 (5), :8517, :8518) and check: (a check kind is spelled check:<kind> in the chain; one prefix beyond the list, raised)
INTERIM_ACTS = ("found-name", "declare-input", "parameter", "declare-check", "found-blob")      # the five placeholder acts of the table chain (table_gen.py N1_INTERIM_ACTS)
FOUND_ACT = "found-name"
COLUMNS = ("actor", "action", "object", "target", "rule_cited")
G_RENAME, G_HIS, G_CARRIED, G_INVENTED, G_PENDING = "RULED RENAME", "HIS WORD", "CARRIED", "INVENTED WITH SENTENCE", "INVENTED PENDING AUTHORED"
GROUPS = (G_RENAME, G_HIS, G_CARRIED, G_INVENTED, G_PENDING)
LEADING = frozenset("the a an one and its my of".split())
STOPWORDS = frozenset("a an and as at be by for from if in is it its my of on or so the to we with you your i me not no do does did x".split())
SEPARATORS = re.compile(r"[:_\-./ ]+")
MASK_WORD = "ce" + "ll"          # the retired word is built from parts; every printed text shows [LX1] in its place


def mask(s):
    return re.sub(MASK_WORD, "[LX1]", s, flags=re.I) if isinstance(s, str) else s


class Refusal(Exception):
    pass


# ----------------------------------------------------------------------------------------------------------------------------------------------------- the owner's words

def read_lexicon(path):
    """-> (entries, set_aside). An entry: {phrase, tokens, content, line, section, quote}. Column 1 of every table whose head entry is `his word`; a row of the gradings section (E) and a row whose second
    entry opens with NO VERBATIM QUOTE are set aside with their reason."""
    entries, aside = [], []
    section, mode = "", None
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    for i, ln in enumerate(text.split("\n"), 1):
        if ln.startswith("#"):
            section = ln.lstrip("# ").strip()
            mode = None
            continue
        if not ln.startswith("|"):
            continue
        cols = [c.strip() for c in ln.strip().strip("|").split("|")]
        if cols and cols[0] == "his word":
            mode = "his"
            continue
        if cols and cols[0] == "seat word":
            mode = "seat"
            continue
        if not cols or set(cols[0]) <= set("-: ") or mode != "his":
            continue
        quote = cols[1] if len(cols) > 1 else ""
        if re.match(r"^E\. ", section):
            aside.append({"phrase": cols[0], "line": i, "reason": "a word he objected to (the gradings section), not a word he uses"})
            continue
        if quote.upper().startswith("NO VERBATIM QUOTE"):
            aside.append({"phrase": cols[0], "line": i, "reason": "no verbatim quote of his"})
            continue
        for ph in re.split(r"\s*/\s*|\s*,\s*", re.sub(r"\([^)]*\)", "", cols[0])):
            toks = [w for w in SEPARATORS.split(ph.strip().lower()) if w]
            while toks and toks[0] in LEADING:
                toks = toks[1:]
            toks = [w for w in toks if re.search(r"[a-z]", w)]
            if toks:
                content = [w for w in toks if w not in STOPWORDS and len(w) >= 3]
                entries.append({"phrase": " ".join(toks), "tokens": toks, "content": content, "line": i, "section": section, "quote": quote, "row": cols[0]})
    if not entries:
        raise Refusal("the lexicon %s holds no row of his words" % path)
    return entries, aside


def read_banned(path):
    """The first column of the word list the lexicon rules (tools/refound/owner_words.tsv): the seat words banned in anything he reads."""
    out = []
    with open(path, encoding="utf-8") as fh:
        for ln in fh:
            if not ln.strip() or ln.startswith("#"):
                continue
            w = ln.split("\t")[0].strip()
            if w:
                out.append(w)
    if not out:
        raise Refusal("the word list %s holds no banned word" % path)
    return out


def banned_hits(text, banned, quoted_ok=True):
    """The banned words found in `text` outside quotes. A quote is a stretch between two backticks, between two double quotes or between two single curly quotes. -> sorted list of (word, count)."""
    t = text
    if quoted_ok:
        t = re.sub(r"`[^`]*`", " ", t)
        t = re.sub(r'"[^"\n]*"', " ", t)
        t = re.sub(r"‘[^’\n]*’", " ", t)
    found = collections.Counter()
    for b in banned:
        pat = re.compile(r"(?<![A-Za-z0-9-])" + re.escape(b) + r"(?![A-Za-z0-9-])", re.I)
        n = len(pat.findall(t))
        if n:
            found[b] = n
    return sorted(found.items())


def read_sentences(path):
    """-> {name: sentence}: one authored sentence per invented name (a name, a tab, a sentence). A missing path is no sentences yet."""
    out = {}
    if not path:
        return out
    with open(path, encoding="utf-8") as fh:
        for ln in fh:
            if not ln.strip() or ln.startswith("#"):
                continue
            k, _t, v = ln.rstrip("\n").partition("\t")
            if k.strip() and v.strip():
                if k.strip() in out:
                    raise Refusal("the sentences file names %s twice" % k.strip())
                out[k.strip()] = v.strip()
    return out


# ----------------------------------------------------------------------------------------------------------------------------------------------------- the old record's words

def read_source(paths):
    """The old record's own words, from the pack copy (a JSON document) and the held world copy (JSON lines). -> {keys: {key: first place}, strings: {string: first place}}. A place is a short text:
    `key k in <file> <row object> <path>` or `value v in ...` or `column c ...`. Read only."""
    keys, strings = {}, {}

    def walk(o, path, where):
        if isinstance(o, dict):
            for k, v in o.items():
                keys.setdefault(k, "key %s in %s %s" % (k, where, path or "(top)"))
                walk(v, (path + "." + str(k)) if path else str(k), where)
        elif isinstance(o, list):
            for v in o:
                walk(v, path + "[]", where)
        elif isinstance(o, str):
            strings.setdefault(o, "value in %s %s" % (where, path or "(top)"))

    for p in paths:
        tag = os.path.basename(p)
        with open(p, encoding="utf-8") as fh:
            txt = fh.read()
        try:
            docs = [json.loads(txt)]
        except ValueError:
            docs = []
            for ln in txt.split("\n"):
                if ln.strip():
                    docs.append(json.loads(ln))
        for d in docs:
            if isinstance(d, dict) and "steps" in d:
                for s in d["steps"]:
                    for r in s["records"]:
                        for c in COLUMNS:
                            if isinstance(r.get(c), str):
                                strings.setdefault(r[c], "column %s of %s row %s" % (c, tag, r.get("object")))
                        walk(r.get("payload"), "payload", "%s row %s" % (tag, r.get("object")))
            else:
                walk(d, "", tag)
    return {"keys": keys, "strings": strings}


def body_segments(name):
    """The body of a name cut into the segments the CARRIED rule reads: the role prefix off; of a label:<field>:<value> the field first, then the value cut at : and . ; of any other name the body cut at . only
    (a nested key path), so that a colon inside a body (class:<letter-pair>, grant:founding-openness) stays part of the one thing."""
    role, rest = split_role(name)
    if role == "label:" and ":" in rest:
        field, value = rest.split(":", 1)
        return [field] + [x for x in re.split(r"[:.]", value) if x]
    return [x for x in rest.split(".") if x]


def carried_by(name, source):
    """-> the places the name's body occurs in the old record: first the whole name, then the whole body (role prefix cut), then EVERY segment of it, each exactly as a whole key or string; a list of
    (text, place); None when some segment occurs nowhere."""
    def find(t):
        return source["strings"].get(t) or source["keys"].get(t)
    role, rest = split_role(name)
    for whole in (name, rest):
        pl = find(whole)
        if pl:
            return [(whole, pl)]
    where = []
    for seg in body_segments(name):
        pl = find(seg)
        if pl is None:
            return None
        where.append((seg, pl))
    return where or None


# ----------------------------------------------------------------------------------------------------------------------------------------------------- the runs

def split_role(name):
    """-> (role prefix or '', the name without it)."""
    for p in ROLE_PREFIXES:
        if name.startswith(p):
            return p, name[len(p):]
    return "", name


def stripped(name):
    """The STRIP column: the role prefix cut off; of a label:<field>:<value> only the value is kept (the field is the field of the row that uses it)."""
    role, rest = split_role(name)
    if role == "label:" and ":" in rest:
        return rest.split(":", 1)[1]
    return rest


def stem_words(name):
    role, rest = split_role(name)
    return [w.lower() for w in SEPARATORS.split(rest) if w and re.search(r"[A-Za-z]", w)]


def read_run(label, folder, tables=None, packs=None):
    """One scratch run: its table text and its output pack(s). tables / packs: paths relative to the folder (lists), else the run's usual files."""
    def rd(rel):
        with open(os.path.join(folder, rel), encoding="utf-8") as fh:
            return fh.read()
    if tables:
        tab = "\n".join(rd(t) for t in tables)
    elif os.path.isfile(os.path.join(folder, "COMBINED-TABLE.txt")):
        tab = rd("COMBINED-TABLE.txt")
    else:
        parts = [rd(rel) for rel in ("EARLIER-TABLE.txt", "TABLE.txt") if os.path.isfile(os.path.join(folder, rel))]
        tab = "\n".join(parts) if parts else None
    docs = []
    for rel in (packs or [os.path.join("run1", "pack-out.json"), "pack-out.json"]):
        p = os.path.join(folder, rel)
        if os.path.isfile(p):
            with open(p, encoding="utf-8") as fh:
                docs.append(json.load(fh))
            if not packs:
                break
    if tab is None or not docs:
        raise Refusal("the run folder %s holds no table text or no output pack" % folder)
    return {"label": label, "table": tab, "packs": docs}


def pack_rows(doc):
    return [r for s in doc["steps"] for r in s["records"]]


BIRTH_COMMENT = re.compile(r"^# (R\d+) \| ids (.*?) \| (.*?) \| place: (.*?) \| treatment: (.*?) \| ruling: (.*?) \| (.*)$")


def births_of(table_text):
    """name -> {lid, comment (the reasoning text), treatment, ruling} for each line that inserts a row of the act found-name."""
    out = {}
    prev = None
    for ln in table_text.split("\n"):
        t = ln.strip()
        if not t:
            continue
        if t.startswith("#"):
            prev = t
            continue
        if '"action":"%s"' % FOUND_ACT in t and "INSERT" in t:
            m = re.search(r'"object":"((?:[^"\\]|\\.)*)"', t)
            if m:
                name = json.loads('"' + m.group(1) + '"')
                c = BIRTH_COMMENT.match(prev or "")
                out.setdefault(name, {"lid": t.split()[0], "comment": c.group(7) if c else "", "treatment": c.group(5) if c else "", "ruling": c.group(6) if c else ""})
        prev = None
    return out


def uses_of(rows, name):
    """-> (count of rows that use the name, the sorted places: a column, or `payload.<key>`), the creating row's own object excluded."""
    places, n = collections.Counter(), 0
    for r in rows:
        hit = False
        for c in COLUMNS:
            if r.get(c) == name:
                if c == "object" and r.get("action") == FOUND_ACT:
                    continue
                places[c] += 1
                hit = True
        pl = r.get("payload")
        if isinstance(pl, dict):
            for k, v in pl.items():
                if v == name:
                    places["payload." + k] += 1
                    hit = True
        n += 1 if hit else 0
    return n, sorted(places)


def family_of(name):
    if name in INTERIM_ACTS:
        return "placeholder act"
    role, _rest = split_role(name)
    if role:
        return role.rstrip(":")
    return "plain"


# ----------------------------------------------------------------------------------------------------------------------------------------------------- the groups

def match_strict(name, entries):
    """-> (the entries used, whether they COVER the name): the entries (distinct phrases of column 1) whose tokens stand, in order and side by side, among the words of the name. A name is HIS WORD only when
    every word of it is inside a phrase of his (a compound with one word of his and one of ours is a compound noun built from two of our words, banned shape of the lexicon); a name that holds a phrase of his and
    more is shown as PARTLY HIS in the data and decides nothing."""
    w = stem_words(name)
    used, cover = [], [False] * len(w)
    for e in entries:
        t = e["tokens"]
        n = len(t)
        for i in range(0, len(w) - n + 1):
            if w[i:i + n] == t:
                if e not in used:
                    used.append(e)
                for j in range(i, i + n):
                    cover[j] = True
    return used, bool(w) and all(cover)


def audit(runs, lexicon_path, words_path, source_paths, sentences_path=None, renamed=()):
    """-> the audit: every founded name of the runs, each in exactly one group. renamed: [(old name, new name, ruling)]."""
    entries, aside = read_lexicon(lexicon_path)
    banned = read_banned(words_path)
    source = read_source(source_paths)
    sentences = read_sentences(sentences_path)
    ren = dict((new, (old, rul)) for old, new, rul in renamed)
    names = collections.OrderedDict()
    for run in runs:
        run["rows"] = [r for d in run["packs"] for r in pack_rows(d)]
        run["births"] = births_of(run["table"])
        for nm, b in run["births"].items():
            names.setdefault(nm, {"name": nm, "run": run["label"], "birth": b})
        present = set(r.get("action") for r in run["rows"])
        for act in INTERIM_ACTS:
            if act in present:
                names.setdefault(act, {"name": act, "run": run["label"], "birth": None})
    out = []
    for nm, e in names.items():
        run = next(r for r in runs if r["label"] == e["run"])
        n, places = uses_of(run["rows"], nm)
        used, full = match_strict(nm, entries)
        strict = used if full else []
        car = carried_by(nm, source) if nm not in INTERIM_ACTS else None
        sent = sentences.get(nm)
        shits = [h[0] for h in banned_hits(sent, banned, quoted_ok=False)] if sent else []
        rec = {"name": nm, "family": family_of(nm), "strip": stripped(nm) if nm not in INTERIM_ACTS else nm, "run": e["run"], "line": (e["birth"] or {}).get("lid", "-"), "uses": n,
               "places": places or ["-"], "birth_comment": (e["birth"] or {}).get("comment", ""), "strict_phrases": sorted(set(x["phrase"] for x in strict)),
               "two_words": len(set(x["phrase"] for x in strict)) > 1, "carried_from": [list(x) for x in car] if car else [], "sentence": sent or "", "sentence_banned": shits,
               "partly_his": sorted(set(x["phrase"] for x in used)) if not full else [], "his_word_also": bool(strict), "carried_also": car is not None}
        if nm in ren:
            rec.update(group=G_RENAME, evidence="renamed from `%s` (%s)" % (mask(ren[nm][0]), ren[nm][1]))
        elif strict:
            e0 = strict[0]
            rec.update(group=G_HIS, evidence="his word %s (lexicon line %d: %s)" % (", ".join('"%s"' % x["phrase"] for x in strict), e0["line"], e0["quote"][:120].replace("|", "/")))
        elif car is not None:
            rec.update(group=G_CARRIED, evidence="the old record's own word: " + "; ".join("`%s` (`%s`)" % (mask(s), mask(p)) for s, p in car[:2]))
        elif sent and not shits:
            rec.update(group=G_INVENTED, evidence=sent)
        else:
            why = "the chain made this name; one plain sentence for it is still to be written"
            if sent and shits:
                why = "the authored sentence holds the banned seat word(s) " + ", ".join('"%s"' % h for h in shits) + "; a new sentence is owed"
            rec.update(group=G_PENDING, evidence=why)
        out.append(rec)
    return {"names": out, "lexicon_rows": len(entries), "lexicon_aside": aside, "banned": banned, "source_keys": len(source["keys"]), "source_strings": len(source["strings"])}


def counts(res):
    fam = collections.OrderedDict()
    for r in res["names"]:
        fam.setdefault(r["family"], collections.Counter())[r["group"]] += 1
    return fam


def invented(res):
    """The INVENTED list: the names the chain made (both groups of it, and the ruled renames, which are invented names given an owner's word)."""
    return [r for r in res["names"] if r["group"] in (G_INVENTED, G_PENDING, G_RENAME)]


def coverage_problems(res):
    """A2 (i): every name in exactly one group, none silent, the groups sum to the names. -> problems."""
    problems = []
    seen = collections.Counter(r["name"] for r in res["names"])
    for nm, n in seen.items():
        if n != 1:
            problems.append("%s appears %d times" % (nm, n))
    for r in res["names"]:
        if r.get("group") not in GROUPS:
            problems.append("%s is in no group" % r["name"])
    if sum(1 for r in res["names"] if r.get("group") in GROUPS) != len(res["names"]):
        problems.append("the groups do not sum to the names")
    return problems


def same_after_strip(res):
    by = collections.OrderedDict()
    for r in res["names"]:
        by.setdefault(r["strip"], []).append(r["name"])
    return dict((k, v) for k, v in by.items() if len(v) > 1)


# ----------------------------------------------------------------------------------------------------------------------------------------------------- the table for him

def render_ledger(res, ruled=(), extra_notes=()):
    """One table in his shape: a name, where the rows use it, and beside it his word, the old record's own word, his sentence, or the mark that the sentence is still to be written."""
    names = res["names"]
    total = len(names)
    c = collections.Counter(r["group"] for r in names)
    out = []
    out.append("<!-- Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-planning · human-facing table, plain words. The names the rule table founds, each beside his word for it, the old record's own word it comes from, or an authored sentence. NON-GOAL: no offensive capability. Validate by reading. Full declaration: SCOPE-STATEMENT.md. -->")
    out.append("<!-- doc: class=METHOD status=LIVE verified=2026-10-27 -->")
    out.append("")
    out.append("# THE NAMES THE NEW RECORD FOUNDS, AGAINST YOUR WORDS")
    out.append("")
    out.append("This is one table. Each line is a name that the new record's rows use and that no row of the old record held as a row of its own. Beside it: where the rows use it, and which of five things settles it. No name was changed on a seat's own reading. The only change made is the one you and the architect ruled (see RENAMES).")
    out.append("")
    out.append("**%d names. Your word: %d. A word your record already carries: %d. Made by the new record, with a sentence: %d. Made by the new record, sentence still to be written: %d. Renamed by a ruling: %d.**" % (
        total, c[G_HIS], c[G_CARRIED], c[G_INVENTED], c[G_PENDING], c[G_RENAME]))
    out.append("")
    out.append("How a line is settled. YOUR WORD: every word of the name is inside a phrase in column 1 of your lexicon, in a row that holds your own typed quote; the lexicon line is printed. A name with one word of yours and one of ours is not your word. CARRIED: the whole name, or the name without its prefix, or every part of it cut at the dots, is exactly a key, a name or a value of the old record or the held world; the first place it occurs is printed. You are asked nothing about these, since your law bans new words and the record you accepted already holds them. MADE BY THE NEW RECORD: the name occurs in neither; it gets one sentence written for you by the architect and mtr. A line whose sentence is not written yet says so.")
    out.append("")
    out.append("The first column keeps the role prefix the scratch table uses (label:, param:, class:, verdict:, check-key:, check:, out:, cnd:). The STRIP column is the same name with that prefix cut off, since a role is read from the field and the kind of row.")
    out.append("")
    out.append("## RENAMES MADE (ruled)")
    out.append("")
    if ruled:
        out.append("| old name | new name | ruled at |")
        out.append("|---|---|---|")
        for o, n, r in ruled:
            out.append("| `%s` | `%s` | %s |" % (mask(o), n, r))
    else:
        out.append("none")
    out.append("")
    out.append("## COUNTS PER FAMILY")
    out.append("")
    out.append("| family | names | your word | carried | made, with sentence | made, sentence to write | renamed |")
    out.append("|---|---|---|---|---|---|---|")
    for fam, cc in counts(res).items():
        out.append("| %s | %d | %d | %d | %d | %d | %d |" % (fam, sum(cc.values()), cc[G_HIS], cc[G_CARRIED], cc[G_INVENTED], cc[G_PENDING], cc[G_RENAME]))
    out.append("")
    out.append("## THE TABLE")
    out.append("")
    out.append("| name | strip | where the rows use it | uses | settled by | your word, the record's word, or the sentence |")
    out.append("|---|---|---|---|---|---|")
    order = {g: i for i, g in enumerate(GROUPS)}
    lab = {G_HIS: "YOUR WORD", G_CARRIED: "CARRIED", G_INVENTED: "MADE, WITH SENTENCE", G_PENDING: "MADE, SENTENCE TO WRITE", G_RENAME: "RENAMED"}
    for r in sorted(names, key=lambda r: (order[r["group"]], r["family"], r["name"])):
        mk = " (TWO WORDS: for the architect)" if r.get("two_words") else ""
        out.append("| `%s` | `%s` | %s | %d | %s%s | %s |" % (mask(r["name"]), mask(r["strip"]), ", ".join(r["places"]), r["uses"], lab[r["group"]], mk, mask(r["evidence"]).replace("|", "/")))
    out.append("")
    sa = same_after_strip(res)
    out.append("## NAMES THAT ARE ONE NAME WHEN THE PREFIX IS CUT")
    out.append("")
    if sa:
        out.append("| name after the strip | the names that cut to it |")
        out.append("|---|---|")
        for k, v in sa.items():
            out.append("| `%s` | %s |" % (mask(k), ", ".join("`%s`" % mask(x) for x in v)))
    else:
        out.append("none")
    out.append("")
    for note in extra_notes:
        out.append(note)
        out.append("")
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="names_audit")
    ap.add_argument("--run", action="append", required=True, help="LABEL=DIR[::table1,table2[::pack1,pack2]] of one scratch run of the table tool (paths after DIR relative to DIR)")
    ap.add_argument("--lexicon", required=True)
    ap.add_argument("--words", required=True)
    ap.add_argument("--source", action="append", required=True, help="a copy of the old record's text: the founding pack (JSON) or the held world (JSON lines)")
    ap.add_argument("--sentences", help="optional: a tab-separated file, an invented name and its one authored sentence")
    ap.add_argument("--renamed", action="append", default=[], help="OLD=NEW=RULING")
    ap.add_argument("--out-ledger", required=True)
    ap.add_argument("--out-data")
    args = ap.parse_args(argv)
    try:
        for p in (args.out_ledger, args.out_data):
            if p and "/src/" in os.path.abspath(p) + "/":
                raise Refusal("%s is under src/: this tool writes only the two files it is told to, and never there" % p)
        runs = []
        for spec in args.run:
            if "=" not in spec:
                raise Refusal("--run wants LABEL=DIR, got %r" % spec)
            lab, rest = spec.split("=", 1)
            bits = rest.split("::")
            runs.append(read_run(lab, bits[0], bits[1].split(",") if len(bits) > 1 and bits[1] else None, bits[2].split(",") if len(bits) > 2 and bits[2] else None))
        ruled = [tuple(x.split("=", 2)) for x in args.renamed]
        res = audit(runs, args.lexicon, args.words, args.source, args.sentences, ruled)
    except (Refusal, OSError, ValueError) as e:
        sys.stdout.write("REFUSED: %s\n" % e)
        return 2
    with open(args.out_ledger, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(render_ledger(res, ruled))
    if args.out_data:
        with open(args.out_data, "w", encoding="utf-8", newline="\n") as fh:
            json.dump({"names": res["names"], "lexicon_rows": res["lexicon_rows"]}, fh, indent=1, sort_keys=True)
    sys.stdout.write("names %d ; %s\n" % (len(res["names"]), ", ".join("%s %d" % kv for kv in sorted(collections.Counter(r["group"] for r in res["names"]).items()))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
