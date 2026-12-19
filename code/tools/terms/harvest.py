#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a standard-library tool that reads the markdown of the first scope, finds candidate terms from bold words, headings, backticked words, glossary-like tables, the owner's lexicon, the names table and the banned list, reduces each to one base form by a suffix rule list, a protected list and an irregular table, lists the variants seen, the alias candidates and the homonyms, and counts uses per file; it writes lists only). NON-GOAL: no offensive capability. Validate by running its module. Full declaration: SCOPE-STATEMENT.md.
"""harvest.py - THE TERM HARVEST (AWIG-REFOUND-TD2): candidate terms of the first scope, one base form each, aliases, homonyms and uses per file.

    python3 tools/terms/harvest.py --out DIR [--root REPO] [--scope design --scope planning/method] [--lexicon FILE] [--names FILE] [--words FILE] [--irregular FILE] [--derived FILE]

THE LAW OF THIS TOOL: it READS the markdown of the scope and three source files, and it WRITES six lists into --out (TERMS, ALIASES, UNSURE, HOMONYMS, RESOLVED-UNSURE, STATS) and nothing else. It calls no model and no network, writes no definition, relates no
concept, edits no source file and writes no {term} marker into any old text. Every scope file is read ONCE (READS lists the reads); a path inside a folder named like an archive, or under
planning/evidence, is not in the scope. --out is refused (exit 2) when it lies under src/ or inside a scope folder. Standard library only.

THE OWNER'S RULES (31 Oct): one kept form per term (a noun singular, a verb in the infinitive, a phrase joined by hyphens); a plural, a past tense and an -ing form are reduced by rule and are never
aliases; an alias is a child of ONE parent term; alias kinds ALLOWED, BANNED, HISTORICAL; a word that fits two parents is a HOMONYM, listed and not placed. A form the rules cannot decide goes to
UNSURE.tsv and is never guessed, except that TF1 resolves an undecided word from the scope's own whole-word counts when one candidate base wins by MARGIN (RESOLVED-UNSURE.tsv holds one evidence line per word).

TF1 (a mechanical delta on this tool): the FILTER drops from the term list a bare number, a prose-only candidate that has a digit, a single letter, an underscore or camelCase join, is a code word (written in capitals every time,
or used in inline code and in capitals CODE_RATIO times as often as in ordinary prose) or is a stop word or begins or ends with one; text inside code fences is not read for candidates and not counted; at each place the LONGEST
matching term takes the words, once. PROTECTION BY SOURCE: his words (lexicon column 1), the names of the names table and the banned-list words never reduce by the suffix rules (a protected phrase is kept as written, and a
protected single word in the text matches only itself). The DERIVED table (derived.tsv) keeps an -ed or -ing form that is a noun or an adjective of its own (kind KEEP) and leaves one undecided for a person (kind UNSURE). The ALIASES list
gains a SEAT USE column (yes where the lexicon's ruling says seat-only; the word is banned in owner text either way) and carries the rows that name several of his words as UNPLACED-SET, the set of heads in the parent column.

THE REDUCTION (reduce_token). Order: the table (irregular.tsv kind IRREGULAR) -> the protected list (irregular.tsv kind PROTECTED: words that end like a plural, a past tense or an -ing form and are not) ->
the suffix rules: -ies, -sses, -ses/-xes/-zes/-ches/-shes, a word ending -ss stays, a word ending -ous stays, a plain -s, -ing (six letters or more), -ied, -ed (five letters or more). A suffix rule makes CANDIDATE bases; a candidate
stands only when the scope's own vocabulary holds it as a word (ATTESTED). Exactly one attested candidate decides; none or several -> UNSURE (NO-ATTESTED-BASE or SEVERAL-ATTESTED-BASES). The reduction is
applied again to its own result until nothing changes (a plural of an -ing noun reaches the same base as the noun). In a PHRASE only the LAST word is reduced; inner words stay as written.

CANDIDATE SOURCES: bold spans, headings, backticked words that are not paths or code, the first column of glossary-like tables (GLOSSARY_HEADS), the lexicon's column 1 (his words) and column 3 (seat words), the
names table (strip column), the banned list. Fenced code and the opening comment lines of a file are not read for candidates. A candidate with a digit, of more than four words (eight for the
lexicon, the names and the banned list), or holding sentence marks is REJECTED and counted in STATS under its reason.

ALIASES. Column 3 of a lexicon row of his words is a list of alias candidates of that row's column 1, kind BANNED (the seat words he refused); the ruling entry is carried beside it. A row whose column 1 names
SEVERAL of his words (a slash or a comma) puts its seat words in HOMONYMS (class MULTI-HEAD): the tool does not choose the parent. A seat word under two parents is HOMONYMS (class TWO-PARENTS). A word that heads two of
his rows is HOMONYMS (class TWO-ROWS); his word that is also a seat word of a row without his quote, of the seat table or of the banned list is HOMONYMS (class HIS-AND-SEAT). Each word of the banned list is an alias
(BANNED), its parent the lexicon parent when the same seat word is there, else the base form of its plain-word entry when that is a short phrase, else UNPLACED. The names table's RENAMES rows are HISTORICAL aliases.
"""
import argparse
import collections
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
DEFAULT_SCOPE = ("design", "planning/method")
DEFAULT_LEXICON = "planning/method/OWNER-LEXICON-2026-10-24.md"
DEFAULT_NAMES = "planning/method/AWIG-NAMES-AGAINST-HIS-WORDS.md"
DEFAULT_WORDS = "tools/refound/owner_words.tsv"
DEFAULT_IRREGULAR = os.path.join(HERE, "irregular.tsv")
DEFAULT_DERIVED = os.path.join(HERE, "derived.tsv")
EXCLUDED_UNDER = ("planning/evidence",)                    # machine output: never in the scope
GLOSSARY_HEADS = frozenset(["term", "terms", "word", "name", "his word", "seat word", "canonical name", "candidate notion", "conventional thing", "concept", "entity"])
LEADING = frozenset("the a an one and its my of this that our his their your each every".split())
TRAILING = frozenset("the a an of and or to in for with by as at on is".split())
STOPWORDS = frozenset("a an and as at be by for from if in is it its my of on or so the to we with you your i me not no do does did x this that".split())
SENTENCE_WORDS = frozenset("is are was were be been being has have had does do did can could will would should must may might shall".split())      # a verb inside a short span: a statement, not a term (prose only)
FILTER_STOPWORDS = frozenset((
    "a an the this that these those it its they them their we us our you your he she his her i me my who whom whose what which when where why how if else but yet nor so than then too very also only just even ever never always "
    "here there now still same other such own each every any all some no not one more most less both either neither whether of in on at by for with from to as up down out off into onto upon about above below over under before after between because since until while within without across around against "
    "per via vs versus and or is are was were be been being am do does did has have had can could will would shall should may might must").split())      # function words: a PROSE term that is one, or begins or ends with one, is a fragment (TF1)
# RESOLVING AN UNSURE FORM FROM THE SCOPE'S OWN TEXT (TF1). For an undecided word the whole-word counts of its candidate bases are taken over the scope's text outside code fences. The winner is accepted only when
# its count is at least MARGIN times the next candidate's count (an absent next candidate counts as one). MARGIN is 10, chosen from the data at the build: the ratios 2, 3, 5, 10 and 20 each resolve the SAME forms (STATS prints
# the 'margin table'), so the choice sits in the middle of a flat stretch and does not depend on its exact value; 50 loses a form that is clear by eye (a verb form 28 against 0). Every other form stays UNSURE.
MARGIN = 10
DETERMINERS = frozenset("the a an this that these those each every its their our his her my your".split())
DETERMINER_SHARE = 0.5                                     # an -ed or -ing form whose uses follow a determiner at least this often is read as a noun or an adjective: it is not resolved to a verb
MARGIN_TABLE = (2, 3, 5, 10, 20, 50)
CODE_RATIO, CODE_ORDINARY_MAX, CODE_MIN = 1.5, 20, 3        # a word is code by use when its uses in inline code and in capitals reach CODE_RATIO times its ordinary lower-case uses, and those are fewer than CODE_ORDINARY_MAX
VOWELS = frozenset("aeiou")
KINDS = ("ALLOWED", "BANNED", "HISTORICAL")
STATUS_ORDER = ("HIS", "BANNED", "SEAT", "NAME", "PROSE")
MAX_FORMS = 20
READS = []                                                 # every scope or source file this tool read, in order (the check of one read per file)


class Refusal(Exception):
    pass


def read_text(path):
    """The one read of a file: bytes decoded as UTF-8 (undecodable bytes replaced). Every call lands in READS."""
    READS.append(path)
    with open(path, "rb") as fh:
        return fh.read().decode("utf-8", errors="replace")


# ----------------------------------------------------------------------------------------------------------------------------------------------------- the scope

def is_excluded(rel):
    """True when the path (relative, with /) is under planning/evidence or has a folder component named like an archive."""
    if any(rel == e or rel.startswith(e + "/") for e in EXCLUDED_UNDER):
        return True
    return any("archive" in part.lower() for part in rel.split("/")[:-1])


def list_scope(root, scope=DEFAULT_SCOPE):
    """The markdown files of the scope folders, recursive, as relative paths with /, sorted; archive folders and planning/evidence left out."""
    out = []
    for sub in scope:
        top = os.path.join(root, sub)
        for dirpath, dirnames, filenames in os.walk(top):
            rel_dir = os.path.relpath(dirpath, root).replace(os.sep, "/")
            dirnames[:] = sorted(d for d in dirnames if not is_excluded(rel_dir + "/" + d + "/x"))
            for fn in sorted(filenames):
                rel = rel_dir + "/" + fn
                if fn.lower().endswith(".md") and not is_excluded(rel):
                    out.append(rel)
    return sorted(set(out))


# ----------------------------------------------------------------------------------------------------------------------------------------------------- the reduction

def read_irregular(path):
    """-> (irregular {form: base}, protected set). A data line: form TAB base TAB kind (IRREGULAR or PROTECTED); # lines are comments."""
    irr, prot = {}, set()
    for ln in read_text(path).split("\n"):
        if not ln.strip() or ln.startswith("#"):
            continue
        cols = [c.strip() for c in ln.split("\t")]
        if len(cols) < 3 or not cols[0]:
            raise Refusal("irregular list %s: a data line needs form, base and kind: %r" % (path, ln))
        if cols[2] == "IRREGULAR":
            irr[cols[0].lower()] = cols[1].lower()
        elif cols[2] == "PROTECTED":
            prot.add(cols[0].lower())
        else:
            raise Refusal("irregular list %s: kind %r is neither IRREGULAR nor PROTECTED" % (path, cols[2]))
    return irr, prot


def read_derived(path):
    """-> (keep set, hold set). A data line: form TAB kind TAB note; kind KEEP (an -ed or -ing form that is a noun or an adjective of its own and keeps its form) or UNSURE (the form is left undecided for a person)."""
    keep, hold = set(), set()
    for ln in read_text(path).split("\n"):
        if not ln.strip() or ln.startswith("#"):
            continue
        cols = [c.strip() for c in ln.split("\t")]
        if len(cols) < 2 or not cols[0]:
            raise Refusal("derived list %s: a data line needs form and kind: %r" % (path, ln))
        if cols[1] == "KEEP":
            keep.add(cols[0].lower())
        elif cols[1] == "UNSURE":
            hold.add(cols[0].lower())
        else:
            raise Refusal("derived list %s: kind %r is neither KEEP nor UNSURE" % (path, cols[1]))
    return keep, hold


def nonfence_text(text):
    """The lines of a file that lie outside code (fenced blocks and indented blocks)."""
    return "\n".join(ln for _i, ln, in_fence in md_lines(text) if not in_fence)


def tokens_of(text):
    """The word tokens of a text: lower-case runs of letters and digits (a hyphen, an underscore, a dot or a colon ends a token); a possessive 's is not a word."""
    return re.findall(r"[a-z0-9]+", re.sub(r"['\u2019]s\b", "", text.lower()))


class Rules:
    """What the suffix rules read: the scope's vocabulary, the irregular table, the protected words, the derived table (keep and hold), the resolutions made from the scope's own text and the protected phrases of the sources."""

    def __init__(self, vocab, irr, prot, keep=(), hold=(), resolved=None, protected_phrases=()):
        self.vocab, self.irr, self.prot = vocab, irr, prot
        self.keep, self.hold = frozenset(keep), frozenset(hold)
        self.resolved = dict(resolved or {})
        self.protected_phrases = frozenset(protected_phrases)


def _step(w, rules):
    """One reduction step of a token. -> (base or None, reason, candidates). A base equal to w means nothing to reduce."""
    if w in rules.irr:
        return rules.irr[w], "IRREGULAR", ()
    if w in rules.prot:
        return w, "PROTECTED", ()
    if w in rules.keep:
        return w, "DERIVED-KEPT", ()
    if w in rules.hold:
        return None, "DERIVED-FORM", ()
    if w in rules.resolved:
        return rules.resolved[w], "RESOLVED", ()
    if not w.isalpha() or len(w) < 3:
        return w, "STAYS", ()
    n = len(w)
    minlen = 3
    if w.endswith("ies") and n > 4:
        cands = [w[:-3] + "y", w[:-1]]
    elif w.endswith("sses") and n > 5:
        cands = [w[:-2]]
    elif n > 4 and w.endswith(("ses", "xes", "zes", "ches", "shes")):
        cands = [w[:-2], w[:-1]]
    elif w.endswith("ss"):
        return w, "SHAPE-SS", ()
    elif w.endswith("ous"):
        return w, "SHAPE-OUS", ()
    elif w.endswith("s"):
        cands = [w[:-1]]
        minlen = 2
    elif n >= 6 and w.endswith("ing"):
        stem = w[:-3]
        cands = [stem, stem + "e"]
        if len(stem) >= 3 and stem[-1] == stem[-2] and stem[-1] not in VOWELS:
            cands.append(stem[:-1])
    elif n >= 5 and w.endswith("ied"):
        cands = [w[:-3] + "y", w[:-1]]
    elif n >= 5 and w.endswith("ed"):
        stem = w[:-2]
        cands = [stem, stem + "e"]
        if len(stem) >= 3 and stem[-1] == stem[-2] and stem[-1] not in VOWELS:
            cands.append(stem[:-1])
    else:
        return w, "STAYS", ()
    cands = [c for c in dict.fromkeys(cands) if len(c) >= minlen and c not in FILTER_STOPWORDS]      # a function word is never the base of an inflected form
    attested = [c for c in cands if c in rules.vocab]
    if len(attested) == 1:
        return attested[0], "RULE", tuple(cands)
    return None, ("NO-ATTESTED-BASE" if not attested else "SEVERAL-ATTESTED-BASES"), tuple(attested or cands)


class Reducer:
    """reduce(token) -> (base or None, reason, candidates). Cached; the step is repeated on its own result until nothing changes. When it ends undecided, fail_word[token] is the word the step could not decide."""

    def __init__(self, rules):
        self.rules = rules
        self.cache = {}
        self.fail_word = {}

    def reduce(self, w):
        if w in self.cache:
            return self.cache[w]
        cur, reason, cands, seen = w, "STAYS", (), {w}
        for _ in range(4):
            base, why, cs = _step(cur, self.rules)
            if base is None:
                self.cache[w] = (None, why, cs)
                self.fail_word[w] = cur
                return self.cache[w]
            if base == cur or base in seen:
                break
            reason, cands = why, cs
            seen.add(base)
            cur = base
        self.cache[w] = (cur, reason if cur != w else "STAYS", cands)
        return self.cache[w]

    def stream_token(self, w):
        """The form a word of the text takes when it is matched against a term: a protected single word stays as written, any other reduces (an undecided one stays as written)."""
        if (w,) in self.rules.protected_phrases:
            return w
        b = self.reduce(w)[0]
        return b if b is not None else w

    def base_of(self, toks):
        """The base form of a phrase's tokens: a protected phrase as written; else the inner tokens as written and the last reduced. -> (base text or None, reason, candidates)."""
        if not toks:
            return None, "EMPTY", ()
        if tuple(toks) in self.rules.protected_phrases:
            return "-".join(toks), "PROTECTED-SOURCE", ()
        last, reason, cands = self.reduce(toks[-1])
        if last is None:
            return None, reason, cands
        return "-".join(list(toks[:-1]) + [last]), reason, cands


# ----------------------------------------------------------------------------------------------------------------------------------------------------- cleaning a raw span into phrases

_MD_LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")
_PAREN = re.compile(r"\([^()]*\)|\[[^\[\]]*\]|\{[^{}]*\}")
_SPLIT = re.compile(r"\s*[,/;:]\s*|\s+[—–-]\s+")
_NUMBERING = re.compile(r"^\s*(?:§\s*\d+[\w.]*|[A-Za-z]\.|\d+(?:\.\d+)*\.?)\s+")


def split_parts(raw):
    """Markdown marks and parentheticals taken out; the span cut at a comma, a slash, a semicolon, a colon and a spaced dash. -> list of non-empty part strings."""
    s = _MD_LINK.sub(r"\1", raw.replace("’", "'"))
    s = s.replace("**", "").replace("__", "").replace("`", "")
    for _ in range(3):
        s = _PAREN.sub(" ", s)
    s = _NUMBERING.sub("", s.strip())
    return [p.strip(" .*_\"'“”") for p in _SPLIT.split(s) if p.strip(" .*_\"'“”")]


def part_tokens(part, allow_digits):
    """The tokens of one part, or (None, reason): possessives and apostrophes dropped, the leading and trailing little words cut. A reason names a rejection."""
    if re.search(r"[.?!=<>|\"“”\\~^$@#%&+]", part):
        return None, "PUNCT"
    toks = tokens_of(re.sub(r"(?i)'s\b", "", part).replace("'", ""))
    while toks and toks[0] in LEADING:
        toks = toks[1:]
    while toks and toks[-1] in TRAILING:
        toks = toks[:-1]
    if not toks:
        return None, "EMPTY"
    if not allow_digits and any(any(ch.isdigit() for ch in t) for t in toks):
        return None, "DIGIT"
    if all(t in STOPWORDS for t in toks):
        return None, "STOPWORDS"
    if not allow_digits and any(t in SENTENCE_WORDS for t in toks):
        return None, "SENTENCE"
    if not allow_digits and len(toks) > 1 and any(len(t) == 1 for t in toks):
        return None, "LETTER"
    return toks, None


def phrases_of(raw, prose):
    """-> (list of (token tuple, code flag), list of rejection reasons). prose=True is the strict rule (no digits, four words at most, three letters at least). The code flag is true when the part as written holds an underscore or a camelCase join."""
    good, bad = [], []
    maxtok, allow = (4, False) if prose else (8, True)
    for part in split_parts(raw):
        toks, why = part_tokens(part, allow)
        if toks is None:
            bad.append(why)
        elif len(toks) > maxtok:
            bad.append("LONG")
        elif prose and sum(len(t) for t in toks) < 3:
            bad.append("SHORT")
        else:
            good.append((tuple(toks), bool(re.search(r"_|[a-z][A-Z]", part))))
    return good, bad


# ----------------------------------------------------------------------------------------------------------------------------------------------------- reading the markdown of the scope

_LIST_ITEM = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s")


def md_lines(text, indented=False):
    """Yield (line number, line, in_code) for a file's lines. in_code is "fence" inside a fenced block (the fence lines too), else False. With indented=True it is "indent" inside an indented block: a run of lines indented four spaces or a
    tab that follows a blank line and does not continue a list item (used only to read the CASE of a word: a design file indents prose and code alike, so no count or candidate is taken from this reading)."""
    indented_on = indented
    fence = None
    list_ctx = False                                       # the last unindented non-blank line was a list item: an indented line after it continues the item, it is not code
    in_ind = False
    prev_blank = True
    for i, ln in enumerate(text.split("\n"), 1):
        st = ln.lstrip()
        if st.startswith("```") or st.startswith("~~~"):
            mark = st[:3]
            if fence is None:
                fence = mark
            elif fence == mark:
                fence = None
            yield i, ln, "fence"
            prev_blank = False
            continue
        if fence is not None:
            yield i, ln, "fence"
            continue
        if not ln.strip():
            yield i, ln, False
            prev_blank = True
            continue
        indented = ln.startswith("    ") or ln.startswith("\t")
        if indented_on and indented and (in_ind or (prev_blank and not list_ctx)):
            in_ind = True
            yield i, ln, "indent"
            prev_blank = False
            continue
        in_ind = False
        if not indented:
            list_ctx = bool(_LIST_ITEM.match(ln))
        yield i, ln, False
        prev_blank = False


def split_row(ln):
    return [c.strip() for c in ln.strip().strip("|").split("|")]


def is_sep_row(ln):
    return bool(re.match(r"^\s*\|[\s:|-]+\|?\s*$", ln)) and "-" in ln


_BOLD = re.compile(r"\*\*(.+?)\*\*|__(.+?)__")
_TICK = re.compile(r"`([^`\n]+)`")
_HEAD = re.compile(r"^\s{0,3}#{1,6}\s+(.*?)\s*#*\s*$")
_TICK_WORD = re.compile(r"^[A-Za-z][A-Za-z -]*[A-Za-z]$")


def extract_file(rel, text):
    """The prose candidates of one file. -> list of (source, raw span, line)."""
    out = []
    rows = list(md_lines(text))
    head_of_table = None
    for idx, (i, ln, in_fence) in enumerate(rows):
        if in_fence or ln.lstrip().startswith("<!--"):
            continue
        m = _HEAD.match(ln)
        if m:
            out.append(("heading", m.group(1), i))
        for m in _BOLD.finditer(ln):
            out.append(("bold", m.group(1) or m.group(2), i))
        for m in _TICK.finditer(ln):
            s = m.group(1).strip()
            if re.search(r"[a-z][A-Z]", s):
                continue                                   # a camelCase name is code, not a term
            if _TICK_WORD.match(s) and len(s.split()) <= 4:
                out.append(("backtick", s, i))
        if ln.lstrip().startswith("|"):
            nxt = rows[idx + 1][1] if idx + 1 < len(rows) else ""
            prv = rows[idx - 1][1] if idx > 0 else ""
            if is_sep_row(nxt) and not prv.lstrip().startswith("|"):
                fields = split_row(ln)
                head_of_table = fields[0].lower() if fields else None
            elif is_sep_row(ln):
                pass
            elif head_of_table in GLOSSARY_HEADS:
                fields = split_row(ln)
                if fields and fields[0]:
                    out.append(("glossary", fields[0], i))
        else:
            head_of_table = None
    return out


# ----------------------------------------------------------------------------------------------------------------------------------------------------- the owner's lexicon, the names table, the banned list

def read_lexicon(text):
    """-> list of rows {line, section, mode ('his' or 'seat'), cols, quote_ok}. mode follows the table head: 'his word' or 'seat word'. A his-mode row of the gradings section (E) or with no verbatim quote is quote_ok False."""
    rows, section, mode = [], "", None
    for i, ln in enumerate(text.split("\n"), 1):
        if ln.startswith("#"):
            section, mode = ln.lstrip("# ").strip(), None
            continue
        if not ln.startswith("|"):
            continue
        cols = split_row(ln)
        if cols and cols[0].lower() == "his word":
            mode = "his"
            continue
        if cols and cols[0].lower() == "seat word":
            mode = "seat"
            continue
        if not cols or is_sep_row(ln) or mode is None:
            continue
        quote = cols[1] if len(cols) > 1 else ""
        ok = mode == "his" and not re.match(r"^E\. ", section) and not quote.upper().startswith("NO VERBATIM QUOTE")
        rows.append({"line": i, "section": section, "mode": mode, "cols": cols, "quote_ok": ok, "graded": mode == "his" and bool(re.match(r"^E\. ", section))})
    return rows


def head_phrases(entry):
    """The column-1 phrases of a lexicon row: parentheticals out, cut at a slash and at a comma. -> list of token tuples."""
    s = _MD_LINK.sub(r"\1", entry.replace("’", "'")).replace("**", "")
    for _ in range(3):
        s = _PAREN.sub(" ", s)
    out = []
    for ph in re.split(r"\s*/\s*|\s*,\s*", s):
        toks, _why = part_tokens(ph.strip(" .\"'“”"), True)
        if toks:
            out.append(tuple(toks))
    return out


def seat_items(entry):
    """The seat words of a column-3 entry: parentheticals out, cut at a comma, a semicolon and a spaced slash. -> list of (raw text, token tuple)."""
    s = _MD_LINK.sub(r"\1", entry.replace("’", "'")).replace("**", "")
    for _ in range(3):
        s = _PAREN.sub(" ", s)
    out = []
    for p in re.split(r"\s*[;,]\s*|\s+/\s+", s):
        raw = p.strip(" .\"'“”`")
        low = raw.lower()
        if not raw or low in ("-", "—", "etc", "...") or low.startswith("none"):
            continue
        toks = tokens_of(re.sub(r"(?i)'s\b", "", raw).replace("'", ""))
        while toks and toks[0] in LEADING:
            toks = toks[1:]
        if toks:
            out.append((raw, tuple(toks)))
    return out


def read_names(text):
    """-> (names rows [(strip text, group, line)], renames [(old, new, ruled-at, line)]) from the names table's two tables."""
    names, renames, mode = [], [], None
    for i, ln in enumerate(text.split("\n"), 1):
        if not ln.startswith("|"):
            mode = None if ln.strip() == "" else mode
            continue
        cols = split_row(ln)
        if cols[:2] == ["name", "strip"]:
            mode = "names"
            continue
        if cols[:2] == ["old name", "new name"]:
            mode = "renames"
            continue
        if is_sep_row(ln) or mode is None:
            continue
        if mode == "names" and len(cols) >= 5:
            names.append((cols[1].strip("`"), cols[4], i))
        elif mode == "renames" and len(cols) >= 3:
            renames.append((cols[0].strip("`"), cols[1].strip("`"), cols[2], i))
    return names, renames


def read_banned_rows(text):
    """-> list of (banned word, plain entry, line) from owner_words.tsv (a data line: the banned word TAB the plain word or phrase)."""
    out = []
    for i, ln in enumerate(text.split("\n"), 1):
        if not ln.strip() or ln.startswith("#"):
            continue
        cols = ln.split("\t")
        if cols[0].strip():
            out.append((cols[0].strip(), cols[1].strip() if len(cols) > 1 else "", i))
    return out


# ----------------------------------------------------------------------------------------------------------------------------------------------------- the harvest

def san(s):
    return re.sub(r"[\t\r\n]+", " ", str(s)).strip()


def _rel(root, p):
    return (os.path.relpath(p, root) if os.path.isabs(p) else p).replace(os.sep, "/")


def is_bare_number(toks):
    return bool(toks) and all(t.isdigit() for t in toks)


def seat_use_of(ruling):
    """yes when the lexicon's ruling for the row says seat-only: the seat word may stay in seat-to-seat traffic. It is banned in owner text either way."""
    return "yes" if re.search(r"seat[- ]only", ruling or "", re.I) else "no"


def word_contexts(texts):
    """How each word of the scope is used: -> (code, caps, ordinary) Counters. code: inside inline code or a fenced block; caps: written in capitals (two letters or more) in plain prose; ordinary: any other plain use. The lines of an
    indented block are left out (a design file indents prose and code alike, so they say nothing either way)."""
    code, caps, ordn = collections.Counter(), collections.Counter(), collections.Counter()
    for text in texts:
        for _i, ln, kind in md_lines(text, indented=True):
            if kind == "indent":
                continue
            if kind == "fence":
                code.update(w.lower() for w in re.findall(r"[A-Za-z]+", ln))
                continue
            for part in re.split(r"(`[^`]*`)", ln):
                if len(part) > 1 and part.startswith("`") and part.endswith("`"):
                    code.update(w.lower() for w in re.findall(r"[A-Za-z]+", part))
                else:
                    for w in re.findall(r"[A-Za-z]+", part):
                        if w.isupper() and len(w) >= 2:
                            caps[w.lower()] += 1
                        else:
                            ordn[w.lower()] += 1
    return code, caps, ordn


def is_code_word(w, ctx):
    """A word used as code: written in capitals every time it stands in plain prose, or used in inline code and in capitals at least CODE_RATIO times as often as in ordinary prose (and in ordinary prose fewer than CODE_ORDINARY_MAX times)."""
    code, caps, ordn = ctx
    if caps[w] > 0 and ordn[w] == 0:
        return "CODE-ALL-CAPITALS"
    if code[w] + caps[w] >= CODE_MIN and code[w] + caps[w] >= CODE_RATIO * ordn[w] and ordn[w] < CODE_ORDINARY_MAX:
        return "CODE-BY-USE"
    return None


def filter_reason(toks, sources, code_flag, ctx):
    """Why a candidate is not a term (TF1), or None. A bare number goes whatever its source; the rest bind a candidate that came from prose alone (his words, the names and the banned list are kept)."""
    if is_bare_number(toks):
        return "BARE-NUMBER"
    if not all(s.startswith("prose:") for s in sources):
        return None
    if any(any(ch.isdigit() for ch in t) for t in toks):
        return "DIGIT-TOKEN"
    if any(len(t) == 1 for t in toks):
        return "SINGLE-LETTER"
    if code_flag:
        return "CODE-UNDERSCORE-OR-CAMEL"
    reasons = [is_code_word(t, ctx) for t in toks]
    if all(reasons):
        return reasons[-1]
    if toks[0] in FILTER_STOPWORDS or toks[-1] in FILTER_STOPWORDS:
        return "STOP-WORD"
    return None


def harvest(root, scope=DEFAULT_SCOPE, lexicon=DEFAULT_LEXICON, names=DEFAULT_NAMES, words=DEFAULT_WORDS, irregular=DEFAULT_IRREGULAR, derived=DEFAULT_DERIVED):
    """Read the scope and the sources once each; -> a result dict of the lists (terms, aliases, unsure, homonyms, resolved, stats) as rows of strings."""
    files = list_scope(root, scope)
    texts = {rel: read_text(os.path.join(root, rel)) for rel in files}
    lex_text = texts[_rel(root, lexicon)] if _rel(root, lexicon) in texts else read_text(os.path.join(root, lexicon))
    names_text = texts[_rel(root, names)] if _rel(root, names) in texts else read_text(os.path.join(root, names))
    words_text = read_text(os.path.join(root, words))
    irr, prot = read_irregular(irregular)
    keep, hold = read_derived(derived)
    nf = {rel: nonfence_text(texts[rel]) for rel in files}              # code fences are not counted at all
    toks_of = {rel: tokens_of(nf[rel]) for rel in files}
    ncount = collections.Counter()
    for t in toks_of.values():
        ncount.update(t)
    vocab = set(ncount)
    vocab.update(tokens_of(lex_text))
    vocab.update(tokens_of(names_text))
    vocab.update(tokens_of(words_text))
    ctx = word_contexts(texts[rel] for rel in files)

    lex_rows = read_lexicon(lex_text)
    names_rows, renames = read_names(names_text)
    banned_rows = read_banned_rows(words_text)
    dropped_numbers = set()                                # bare numbers met in the lexicon's heads and seat words (never terms)

    def live(phrases, where):
        out = []
        for ph in phrases:
            if is_bare_number(ph):
                dropped_numbers.add((" ".join(ph), where))
            else:
                out.append(ph)
        return out

    # ---- what is protected by its source: his words, the names of the names table, the banned-list words
    protected = set()
    for r in lex_rows:
        if r["quote_ok"]:
            protected.update(live(head_phrases(r["cols"][0]), "line %d" % r["line"]))
    for strip, _group, _ln in names_rows:
        toks = tuple(tokens_of(strip.replace("_", " ")))
        if toks and not all(t in STOPWORDS for t in toks) and not is_bare_number(toks):
            protected.add(toks)
    for w, _plain, _ln in banned_rows:
        toks, _why = part_tokens(w, True)
        if toks:
            protected.add(tuple(toks))

    cands = {}                                             # token tuple -> set of sources
    code_flag = set()
    rejects = collections.Counter()
    seen_by_source = collections.Counter()

    def add(toks, source):
        cands.setdefault(toks, set()).add(source)
        seen_by_source[source] += 1

    for rel in files:
        for source, raw, _ln in extract_file(rel, texts[rel]):
            good, bad = phrases_of(raw, True)
            for t, code in good:
                add(t, "prose:" + source)
                if code:
                    code_flag.add(t)
            for why in bad:
                rejects[(source, why)] += 1

    head_rows = []                                         # his rows: (line, heads [token tuples], seat items, ruling entry, section, graded)
    seat_row_heads = []                                    # heads of rows that are not his (no quote, the seat table)
    for r in lex_rows:
        cols = r["cols"]
        if r["graded"]:
            head_rows.append((r["line"], live(head_phrases(cols[0]), "line %d" % r["line"]), [], "", r["section"], True))
            continue
        if r["quote_ok"]:
            heads = live(head_phrases(cols[0]), "line %d" % r["line"])
            seats = [(raw, t) for raw, t in (seat_items(cols[2]) if len(cols) > 2 else []) if live([t], "line %d seat word" % r["line"])]
            ruling = cols[3] if len(cols) > 3 else ""
            head_rows.append((r["line"], heads, seats, ruling, r["section"], False))
            for h in heads:
                add(h, "lexicon:his")
            for _raw, t in seats:
                add(t, "lexicon:seat")
        else:
            for h in live(head_phrases(cols[0]), "line %d" % r["line"]):
                seat_row_heads.append((h, r["line"]))
                add(h, "lexicon:seat-row")
    for strip, group, _ln in names_rows:
        toks = tokens_of(strip.replace("_", " "))
        if toks and all(t in STOPWORDS for t in toks):
            rejects[("names", "STOPWORDS")] += 1
        elif toks and not is_bare_number(tuple(toks)):
            add(tuple(toks), "names:" + group)
    for w, _plain, _ln in banned_rows:
        toks, _why = part_tokens(w, True)
        if toks:
            add(tuple(toks), "banned")

    # ---- the filter (TF1)
    n_before_filter = len(cands)
    filtered = collections.Counter()
    filtered_map = {}                                      # token tuple -> the reason it is not a term
    for toks in sorted(cands):
        why = filter_reason(toks, cands[toks], toks in code_flag, ctx)
        if why:
            filtered[why] += 1
            filtered_map[toks] = why
            del cands[toks]

    # ---- reduction, first pass: which words does the suffix rule leave undecided?
    rules0 = Rules(vocab, irr, prot, keep, hold, {}, protected)
    red0 = Reducer(rules0)
    undecided = {}                                         # word -> (reason, candidate bases), the word the rules could not decide
    for toks in sorted(cands):
        base, reason, cs = red0.base_of(toks)
        if base is None:
            fw = red0.fail_word[toks[-1]]
            undecided[fw] = _step(fw, rules0)[1:]
    # ---- resolving them from the scope's own text (TF1): whole-word counts outside code fences. A whole word is a run of letters, digits, hyphens and underscores that is that word exactly: 'mis' is not counted in 'mis-wired'.
    runs = re.findall(r"[a-z0-9_-]*[a-z0-9][a-z0-9_-]*", re.sub(r"['\u2019]s\b", "", "\n".join(nf[rel] for rel in files).lower()))
    run_count = collections.Counter(runs)
    prev = collections.defaultdict(collections.Counter)
    uses_of = collections.Counter()
    for k, w in enumerate(runs):
        if w in undecided:
            uses_of[w] += 1
            if k:
                prev[w][runs[k - 1]] += 1
    wcount = {}
    for fw in undecided:
        for c in undecided[fw][1]:
            wcount[c] = run_count[c]
    resolved, resolved_rows = {}, []
    margin_table = collections.Counter()
    for fw in sorted(undecided):
        why, cs = undecided[fw]
        counts = [(wcount[c], c) for c in cs]
        counts.sort(key=lambda x: (-x[0], x[1]))
        wc = counts[0][0] if counts else 0
        nc = counts[1][0] if len(counts) > 1 else 0
        before = prev[fw]
        n_prev = sum(before.values())
        det = sum(v for k, v in before.items() if k in DETERMINERS)
        share = (float(det) / n_prev) if n_prev else 0.0
        verb_form = fw.endswith("ing") or fw.endswith("ed")
        for m in MARGIN_TABLE:
            if wc >= 1 and wc >= m * max(nc, 1) and why != "DERIVED-FORM":
                margin_table[m] += 1
        if why == "DERIVED-FORM":
            decision = "STAYS UNSURE: the derived table holds it for a person"
        elif not counts or wc < 1:
            decision = "STAYS UNSURE: no candidate base occurs in the scope"
        elif wc < MARGIN * max(nc, 1):
            decision = "STAYS UNSURE: %d against %d is under %d times" % (wc, nc, MARGIN)
        elif verb_form and share >= DETERMINER_SHARE:
            decision = "STAYS UNSURE: %.0f in 100 of its uses follow a determiner (a noun or an adjective)" % (100 * share)
        else:
            decision = "RESOLVED to %s" % counts[0][1]
            resolved[fw] = counts[0][1]
        resolved_rows.append([fw, why, ";".join("%s=%d" % (c, n) for n, c in counts), str(uses_of[fw]),
                              ";".join("%s=%d" % kv for kv in sorted(before.items(), key=lambda kv: (-kv[1], kv[0]))[:5]), "%.2f" % share, decision])

    # ---- reduction, second pass, with the resolutions
    rules1 = Rules(vocab, irr, prot, keep, hold, resolved, protected)
    red = Reducer(rules1)
    decided, unsure = {}, {}                               # base -> {"sources", "surfaces"}; token tuple -> (token, reason, cands, sources)
    for toks in sorted(cands):
        base, reason, cs = red.base_of(toks)
        if base is None:
            unsure[toks] = (red.fail_word[toks[-1]], reason, cs, cands[toks])
        else:
            decided.setdefault(base, {"sources": set(), "surfaces": set()})
            decided[base]["sources"].update(cands[toks])
            decided[base]["surfaces"].add(" ".join(toks))
            if red.reduce(toks[-1])[1] == "RESOLVED" and toks not in protected:
                decided[base]["sources"].add("resolved")

    # ---- uses per file: outside code fences, the longest match at each place, counted once
    protected_bases = {"-".join(p) for p in protected}
    term_tokens = {b: tuple(b.split("-")) for b in decided}
    singles = {b for b, tt in term_tokens.items() if len(tt) == 1}
    prot_multi = collections.defaultdict(list)
    reg_multi = collections.defaultdict(list)
    for b, tt in term_tokens.items():
        if len(tt) > 1:
            if b in protected_bases:
                prot_multi[tt[0]].append(tt)
            reg_multi[tt[0]].append(tt)
    for d in (prot_multi, reg_multi):
        for k in d:
            d[k].sort(key=lambda tt: (-len(tt), tt))
    uses = collections.defaultdict(collections.Counter)    # base -> Counter(file)
    forms = collections.defaultdict(collections.Counter)   # base -> Counter(surface)
    for rel in files:
        toks = toks_of[rel]
        stream = [red.stream_token(t) for t in toks]                 # a protected word as written: it matches itself
        plain = [red.reduce(t)[0] or t for t in toks]                 # every word reduced: the last word of a phrase matches by this
        n = len(toks)
        i = 0
        while i < n:
            best = None                                    # (length, base)
            for tt in prot_multi.get(toks[i], ()):
                if i + len(tt) <= n and tuple(toks[i:i + len(tt)]) == tt:
                    best = (len(tt), "-".join(tt))
                    break
            for tt in reg_multi.get(toks[i], ()):
                L = len(tt)
                if best is not None and L <= best[0]:
                    break
                if i + L <= n and tuple(toks[i:i + L - 1]) == tt[:-1] and plain[i + L - 1] == tt[-1]:
                    best = (L, "-".join(tt))
                    break
            if best is None and stream[i] in singles:
                best = (1, stream[i])
            if best is None:
                i += 1
                continue
            uses[best[1]][rel] += 1
            forms[best[1]][" ".join(toks[i:i + best[0]])] += 1
            i += best[0]

    # ---- aliases and homonyms
    def base_text(toks):
        b, why, cs = red.base_of(toks)
        return b, why

    alias_pairs = collections.OrderedDict()                # (alias, parent) -> info, from rows with ONE head
    alias_form_unsure = []
    same_term = []
    multi_head_words = collections.OrderedDict()           # (alias, heads) -> info, from rows with SEVERAL heads
    head_row_lines = collections.defaultdict(list)         # base head -> [lines]
    for line, heads, seats, ruling, section, graded in head_rows:
        head_bases = []
        for h in heads:
            b, _w = base_text(h)
            head_bases.append(b if b is not None else "-".join(h))
        for b in dict.fromkeys(head_bases):
            head_row_lines[b].append(line)
        if graded:
            continue
        distinct = list(dict.fromkeys(head_bases))
        for raw, st in seats:
            ab, why = base_text(st)
            alias = ab if ab is not None else "-".join(st)
            if ab is None:
                alias_form_unsure.append((alias, why))
            if len(distinct) == 1 and alias == distinct[0]:
                same_term.append((raw, line))              # a seat word that reduces to its parent is the same term, not an alias
            elif len(distinct) == 1:
                info = alias_pairs.setdefault((alias, distinct[0]), {"raw": [], "rows": [], "ruling": []})
                info["raw"].append(raw)
                info["rows"].append(line)
                info["ruling"].append(ruling)
            elif len(distinct) > 1:
                info = multi_head_words.setdefault((alias, tuple(distinct)), {"raw": [], "rows": [], "ruling": []})
                info["raw"].append(raw)
                info["rows"].append(line)
                info["ruling"].append(ruling)

    parents_of_alias = collections.defaultdict(set)        # every parent an alias could have, from single-head and from several-head rows
    for (alias, parent) in alias_pairs:
        parents_of_alias[alias].add(parent)
    for (alias, heads) in multi_head_words:
        parents_of_alias[alias].update(heads)
    single_aliases = {alias for (alias, _p) in alias_pairs}
    homonyms = []                                          # (word, class, parents, where, as written)
    two_parent = {a for a in single_aliases if len(parents_of_alias[a]) > 1}
    for a in sorted(two_parent):
        rows = sorted({ln for (al, _p), info in alias_pairs.items() if al == a for ln in info["rows"]} | {ln for (al, _h), info in multi_head_words.items() if al == a for ln in info["rows"]})
        raws = list(dict.fromkeys([r for (al, _p), info in alias_pairs.items() if al == a for r in info["raw"]] + [r for (al, _h), info in multi_head_words.items() if al == a for r in info["raw"]]))
        homonyms.append((a, "TWO-PARENTS", " | ".join(sorted(parents_of_alias[a])), "lexicon rows " + ",".join(str(x) for x in rows), " | ".join(raws)))
    multi_only = set()
    for (a, heads), info in multi_head_words.items():
        if a in two_parent:
            continue
        multi_only.add(a)
        homonyms.append((a, "MULTI-HEAD", " | ".join(heads), "lexicon rows " + ",".join(str(x) for x in sorted(set(info["rows"]))), " | ".join(dict.fromkeys(info["raw"]))))
    for b, lines in sorted(head_row_lines.items()):
        if len(set(lines)) > 1:
            homonyms.append((b, "TWO-ROWS", b, "lexicon rows " + ",".join(str(x) for x in sorted(set(lines))), ""))
    his_heads = {b for b in head_row_lines}
    seat_heads = collections.defaultdict(list)
    for h, line in seat_row_heads:
        b, _w = base_text(h)
        seat_heads[b if b is not None else "-".join(h)].append(("lexicon row %d" % line))
    for w, _plain, line in banned_rows:
        toks, _why = part_tokens(w, True)
        if toks:
            b, _w = base_text(toks)
            seat_heads[b if b is not None else "-".join(toks)].append("banned list line %d" % line)
    for b in sorted(his_heads & set(seat_heads)):
        homonyms.append((b, "HIS-AND-SEAT", b, "his rows " + ",".join(str(x) for x in sorted(set(head_row_lines[b]))) + "; seat: " + ", ".join(seat_heads[b]), ""))
    homonym_words = two_parent | multi_only

    aliases = []                                           # rows of ALIASES.tsv: alias, parent, kind, placement, seat use, source, as written, ruling or plain word
    for (alias, parent), info in alias_pairs.items():
        if alias in two_parent:
            continue
        ruling = " | ".join(dict.fromkeys(x for x in info["ruling"] if x))
        aliases.append([alias, parent, "BANNED", "PLACED", seat_use_of(ruling), "lexicon rows " + ",".join(str(x) for x in sorted(set(info["rows"]))), " | ".join(dict.fromkeys(info["raw"])), ruling])
    for (alias, heads), info in multi_head_words.items():
        if alias in two_parent:
            continue
        ruling = " | ".join(dict.fromkeys(x for x in info["ruling"] if x))
        aliases.append([alias, " | ".join(heads), "BANNED", "UNPLACED-SET", seat_use_of(ruling), "lexicon rows " + ",".join(str(x) for x in sorted(set(info["rows"]))), " | ".join(dict.fromkeys(info["raw"])), ruling])
    placed = {(a[0], a[1]) for a in aliases if a[3] == "PLACED"}
    for w, plain, line in banned_rows:
        toks, _why = part_tokens(w, True)
        if not toks:
            continue
        ab, _w = base_text(toks)
        alias = ab if ab is not None else "-".join(toks)
        parent, note = "", "UNPLACED"
        lex_parent = sorted({p for (al, p) in alias_pairs if al == alias})
        if alias in homonym_words:
            parent, note = "", "HOMONYM"
        elif len(lex_parent) == 1:
            parent, note = lex_parent[0], "PLACED"
        else:
            ptoks = head_phrases(re.sub(r"\([^)]*\)", " ", plain)) if plain else []
            if len(ptoks) == 1 and len(ptoks[0]) <= 4:
                pb, _w = base_text(ptoks[0])
                if pb is not None:
                    parent, note = pb, "PLACED"
        if note == "PLACED" and (alias, parent) in placed:
            for a in aliases:
                if a[0] == alias and a[1] == parent and a[3] == "PLACED":
                    a[5] += "; banned list line %d" % line
            continue
        if note == "HOMONYM":
            continue
        aliases.append([alias, parent, "BANNED", note, "no", "banned list line %d" % line, w, plain])
    for old, new, ruled, line in renames:
        nb = tokens_of(new.split(":", 1)[-1].replace("_", " ")) if new else []
        pb = base_text(tuple(nb))[0] if nb else None
        aliases.append([old, pb if pb else "", "HISTORICAL", "PLACED" if pb else "UNPLACED", "no", "names table renames line %d" % line, old, "renamed to %s (%s)" % (new, ruled)])
    aliases.sort(key=lambda a: (a[3], a[0], a[1], a[2]))

    # ---- TERMS rows
    terms, no_use = [], 0
    for base in sorted(decided):
        d = decided[base]
        src = sorted(d["sources"])
        status = "PROSE"
        if any(s == "lexicon:his" for s in src):
            status = "HIS"
        elif any(s in ("banned", "lexicon:seat") for s in src):
            status = "BANNED"
        elif any(s == "lexicon:seat-row" for s in src):
            status = "SEAT"
        elif any(s.startswith("names:") for s in src):
            status = "NAME"
        if status == "PROSE" and not uses[base]:
            no_use += 1                                    # found nowhere outside a code fence: not a term
            continue
        fc = forms[base]
        flist = sorted(fc.items(), key=lambda kv: (-kv[1], kv[0]))
        fshown = [k for k, _v in flist[:MAX_FORMS]]
        for s in sorted(d["surfaces"]):
            if s not in fc and len(fshown) < MAX_FORMS:
                fshown.append(s)
        more = max(0, len(set(fc) | d["surfaces"]) - len(fshown))
        per_file = sorted(uses[base].items(), key=lambda kv: (-kv[1], kv[0]))
        terms.append([base, status, "+".join(src), "|".join(fshown) + ("|(+%d more)" % more if more else ""), str(len(per_file)), str(sum(uses[base].values())),
                      ";".join("%s=%d" % (f, c) for f, c in per_file)])
    if no_use:
        filtered["NO-USE-OUTSIDE-CODE-FENCE"] += no_use

    unsure_rows = []
    for toks in sorted(unsure):
        tok, reason, cs, srcs = unsure[toks]
        unsure_rows.append([" ".join(toks), tok, reason, ",".join(cs), "+".join(sorted(srcs))])
    homonym_rows = [list(h) for h in sorted(homonyms, key=lambda h: (h[1], h[0], h[2]))]

    # ---- stats
    n_cand = len(cands)
    stats = collections.OrderedDict()
    stats["scope files"] = len(files)
    stats["scope bytes"] = sum(len(texts[f].encode("utf-8")) for f in files)
    stats["scope words outside code fences"] = sum(len(t) for t in toks_of.values())
    stats["vocabulary (distinct words outside code fences, and the sources)"] = len(vocab)
    stats["candidates before the filter (distinct phrases)"] = n_before_filter
    for k in sorted(filtered):
        stats["filtered out: %s" % k] = filtered[k]
    stats["candidates (distinct phrases)"] = n_cand
    stats["candidates decided"] = n_cand - len(unsure)
    stats["candidates UNSURE"] = len(unsure)
    stats["UNSURE share of candidates (per 100)"] = "%.2f" % (100.0 * len(unsure) / n_cand) if n_cand else "0.00"
    stats["unsure words before resolving"] = len(undecided)
    stats["unsure words resolved from the scope's own text"] = len(resolved)
    stats["unsure words with no candidate base anywhere in the scope (an own-base rule would clear them; none is cleared)"] = sum(1 for r in resolved_rows if r[6].startswith("STAYS UNSURE: no candidate base"))
    stats["MARGIN (times)"] = MARGIN
    stats["margin table (forms each ratio would resolve, derived-table holds left out)"] = ", ".join("%d: %d" % (m, margin_table[m]) for m in MARGIN_TABLE)
    stats["protected phrases (his words, names, banned words)"] = len(protected)
    stats["derived table: forms kept / forms held UNSURE"] = "%d / %d" % (len(keep), len(hold))
    stats["base forms (TERMS rows)"] = len(terms)
    by_kind = collections.Counter((a[2], a[3]) for a in aliases)
    for kind in KINDS:
        stats["aliases %s" % kind] = sum(v for (k, _p), v in by_kind.items() if k == kind)
    stats["aliases PLACED"] = sum(v for (_k, p), v in by_kind.items() if p == "PLACED")
    stats["aliases UNPLACED"] = sum(v for (_k, p), v in by_kind.items() if p == "UNPLACED")
    stats["aliases UNPLACED-SET (a row naming several of his words; the set of heads is in the parent column)"] = sum(v for (_k, p), v in by_kind.items() if p == "UNPLACED-SET")
    stats["aliases with seat use yes (the lexicon's ruling says seat-only)"] = sum(1 for a in aliases if a[4] == "yes")
    stats["homonym rows"] = len(homonym_rows)
    for c in ("TWO-PARENTS", "MULTI-HEAD", "TWO-ROWS", "HIS-AND-SEAT"):
        stats["homonyms %s" % c] = sum(1 for h in homonym_rows if h[1] == c)
    stats["alias forms the reduction could not decide"] = len(alias_form_unsure)
    stats["seat words that reduce to their own parent (same term, not an alias)"] = "%d (%s)" % (len(same_term), ", ".join("%s@%d" % x for x in same_term))
    stats["bare numbers dropped from the lexicon's heads and seat words"] = "%d (%s)" % (len(dropped_numbers), ", ".join("%s %s" % x for x in sorted(dropped_numbers)))
    stats["lexicon rows of his words read"] = sum(1 for r in head_rows if not r[5])
    stats["lexicon seat items read"] = sum(len(r[2]) for r in head_rows)
    stats["names table rows read"] = len(names_rows)
    stats["banned list words read"] = len(banned_rows)
    for k in sorted(seen_by_source):
        stats["candidate spans from %s" % k] = seen_by_source[k]
    for (source, why), v in sorted(rejects.items()):
        stats["rejected %s / %s" % (source, why)] = v
    stats["terms by status"] = ", ".join("%s %d" % (s, sum(1 for t in terms if t[1] == s)) for s in STATUS_ORDER)
    top = sorted(terms, key=lambda t: (-int(t[5]), t[0]))[:15]
    stats["top 15 by uses"] = "; ".join("%s %s" % (t[0], t[5]) for t in top)
    return {"files": files, "terms": terms, "aliases": aliases, "unsure": unsure_rows, "homonyms": homonym_rows, "resolved": resolved_rows, "stats": stats, "decided": decided,
            "reducer": red, "alias_form_unsure": alias_form_unsure, "resolutions": resolved, "protected": protected, "filtered": filtered_map}


# ----------------------------------------------------------------------------------------------------------------------------------------------------- the lists

HEADERS = {
    "TERMS.tsv": ["base", "status", "sources", "forms_seen", "n_files", "n_uses", "uses_by_file"],
    "ALIASES.tsv": ["alias", "parent", "kind", "placement", "seat_use", "source", "as_written", "ruling_or_plain_word"],
    "UNSURE.tsv": ["candidate", "undecided_word", "reason", "candidates_for_base", "sources"],
    "HOMONYMS.tsv": ["word", "class", "parents", "where", "as_written"],
    "RESOLVED-UNSURE.tsv": ["undecided_word", "reason", "candidate_bases_with_counts", "uses", "word_before", "determiner_share", "decision"],
}


def write_lists(result, out):
    """The ONLY writer of this tool: six lists into the folder `out`, one pass each, deterministic."""
    os.makedirs(out, exist_ok=True)
    for name, key in (("TERMS.tsv", "terms"), ("ALIASES.tsv", "aliases"), ("UNSURE.tsv", "unsure"), ("HOMONYMS.tsv", "homonyms"), ("RESOLVED-UNSURE.tsv", "resolved")):
        with open(os.path.join(out, name), "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\t".join(HEADERS[name]) + "\n")
            for row in result[key]:
                fh.write("\t".join(san(c) for c in row) + "\n")
    with open(os.path.join(out, "STATS.txt"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("TERM HARVEST STATS (deterministic: no time, no path of this machine)\n")
        fh.write("how uses are counted: every word of every scope file outside code fences (comment lines included) is matched by its reduced form, a protected word as written; a phrase matches when its inner words stand as written and its last word reduces to the phrase's last word; at each place the LONGEST matching term takes the words, once (hash-match takes 'hash match'; hash does not count them again).\n")
        for k, v in result["stats"].items():
            fh.write("%s: %s\n" % (k, v))


def check_out(root, out, scope):
    o = os.path.abspath(out)
    if o == os.path.join(os.path.abspath(root), "src") or o.startswith(os.path.join(os.path.abspath(root), "src") + os.sep):
        raise Refusal("--out %s lies under src/" % out)
    for s in scope:
        top = os.path.abspath(os.path.join(root, s))
        if o == top or o.startswith(top + os.sep):
            raise Refusal("--out %s lies inside the scope folder %s" % (out, s))


def main(argv=None):
    ap = argparse.ArgumentParser(description="THE TERM HARVEST: candidate terms of the first scope, one base form each; lists only.")
    ap.add_argument("--out", required=True)
    ap.add_argument("--root", default=REPO)
    ap.add_argument("--scope", action="append")
    ap.add_argument("--lexicon", default=DEFAULT_LEXICON)
    ap.add_argument("--names", default=DEFAULT_NAMES)
    ap.add_argument("--words", default=DEFAULT_WORDS)
    ap.add_argument("--irregular", default=DEFAULT_IRREGULAR)
    ap.add_argument("--derived", default=DEFAULT_DERIVED)
    a = ap.parse_args(argv)
    scope = tuple(a.scope) if a.scope else DEFAULT_SCOPE
    try:
        check_out(a.root, a.out, scope)
        res = harvest(a.root, scope, a.lexicon, a.names, a.words, a.irregular, a.derived)
    except Refusal as e:
        sys.stderr.write("REFUSED: %s\n" % e)
        return 2
    write_lists(res, a.out)
    st = res["stats"]
    print("HARVEST: %s files read once; %s candidates, %s UNSURE (%s per 100); %s base forms; %d aliases; %d homonym rows -> %s" % (
        st["scope files"], st["candidates (distinct phrases)"], st["candidates UNSURE"], st["UNSURE share of candidates (per 100)"], st["base forms (TERMS rows)"],
        len(res["aliases"]), len(res["homonyms"]), a.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
