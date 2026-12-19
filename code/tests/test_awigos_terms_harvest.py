# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tests · OS-architecture vocabulary (tests for a read-only tool that finds candidate terms in the markdown of the first scope, reduces each to one base form, lists aliases and homonyms, and counts uses per file; host only, it reads tree files). NON-GOAL: no offensive capability. Validate by running its module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-REFOUND-TD2 - THE TERM HARVEST (tools/terms/harvest.py, tools/terms/irregular.tsv).

Host only; the tool and the data it reads are tree files. The plan is planning/exec/AWIG-REFOUND-TD2-... and its plan paper planning/method/AWIG-TERMS-AND-CONCEPTS-INFRASTRUCTURE-PLAN-2026-10-31.md.
Every probe of the unit lands here as a check that can fail:

  T0  STATIC: the header; the standard library only; no network or model import; the one writer (write_lists) opens a file for writing; the tool and its lists hold none of the banned seat words outside
      quotes and not the retired working name; --out under src/ or inside the scope is refused.
  T1  REDUCTION (A2 (ii)): rule, rules, ruled and ruling reduce to rule; classes to class; status stays; wrote to write by the table; boxes, copies, planned, running; a form with two attested bases is UNSURE.
  T2  THE SCOPE AND THE READS (A2 (i)): archive folders and planning/evidence are out; every file is read once (the reads list); the real scope equals an independent directory walk.
  T3  CANDIDATES AND USES: bold, heading, glossary-table and backtick spans are found; fenced code, comment lines, paths and camelCase are not; uses per file equal an independent count.
  T4  ALIASES AND HOMONYMS (A2 (iii)): every seat word of a crafted lexicon appears, kind BANNED, under its row's word; every banned-list word appears; a word under two parents, a row with two of his words, a word
      heading two rows, and his word that is also a seat word land in HOMONYMS; the names table's renames are HISTORICAL; the real lexicon's seat words and the real banned list all appear.
  T5  TWO RUNS AND NO WRITE (A2 (iv)): two runs byte-equal; every scope file has the same sha256 before and after, on the crafted scope and on the real one.
  T6  THE STOP (plan 7 (b)): on the real scope fewer than 15 in 100 candidates are UNSURE.
  T8  TF1 (AWIG-REFOUND-TF1, a mechanical delta on this tool): the filter (a bare number, a digit, a single letter, a code word, a stop word, the text inside code fences), the longest match counted once, the sources that
      never reduce, the derived table, the seat-use column, the rows naming several of his words left unplaced with their set of heads, and the resolution of an undecided word from the scope's own text by a stated margin.
  T9  TF1 PLANTS, each run once: PLANT A the filter put back (the bare number and the code word reappear) reds the filter pin; PLANT B a forced wrong resolution reds the resolution check; PLANT C a seat-use flag flipped reds a pin.
  T7  PLANTS (A2 (v)), each run once on a scratch copy of the tool and its list: PLANT 1 a protected word removed from irregular.tsv reds T1; PLANT 2 a seat word dropped from the lexicon read reds T4; PLANT 3 a
      scope file written by the tool reds T5.

The binding read of this module in tests/suite_classes.py is the tool's path: tools/terms/harvest.py.
"""
import ast
import collections
import hashlib
import importlib.util
import os
import re
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TOOL_DIR = os.path.join(REPO, "tools", "terms")
TOOL = os.path.join(TOOL_DIR, "harvest.py")                      # tools/terms/harvest.py
IRREGULAR = os.path.join(TOOL_DIR, "irregular.tsv")
WORDS = os.path.join(REPO, "tools", "refound", "owner_words.tsv")
LEXICON = os.path.join(REPO, "planning", "method", "OWNER-LEXICON-2026-10-24.md")
RETIRED = ("ce" + "ll", "gov" + "-" + "os", "gov" + "os", "gov" + "_" + "os")          # the retired working names, built from parts: the rename word gate reads literals

SCRATCH = []


def scratch_dir():
    d = tempfile.mkdtemp(prefix="awigos-terms-test-")
    SCRATCH.append(d)
    return d


def names_table_rows():
    """an independent recount of the names table's data rows (sitting 5-1i): the lines of its first table, under the head row 'name | strip', up to the first line that is no table row; the separator row is no row"""
    with open(os.path.join(REPO, "planning", "method", "AWIG-NAMES-AGAINST-HIS-WORDS.md"), encoding="utf-8") as fh:
        text = fh.read()
    rows, inside = 0, False
    for ln in text.split("\n"):
        if not inside:
            inside = ln.startswith("| name | strip |")
            continue
        if not ln.startswith("|"):
            break
        if re.fullmatch(r"\|[-| ]+\|", ln):
            continue
        rows += 1
    return rows


def tearDownModule():
    for d in SCRATCH:
        shutil.rmtree(d, ignore_errors=True)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def put(root, rel, text):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


# ----------------------------------------------------------------------------------------------------------------------------------------------------- the crafted scope

FILE_A = """<!-- a provenance comment line: **comment-bold** is not read -->
# Rule scope

The **rules** are read; a **ruled** thing and the **ruling** here. Also `status` and `process`.
The **classes** wrote a **boxes** note. **Copies** were **planned** and **running**.
**hoping** is both hop and hope. Words: hop hope write class status process box copy plan run store copying head found.
The code `a/b.py` and `x_y` and `camelCase` are code, not terms.
The AAOT atom, the AAOT slots and the AAOT format are `aaot` things: **aaot**. A **load_act** is code. **under** and **without our work** are fragments.
It is **missing**; it was missing; a missing piece. The **stored** thing, the **headings**, one **heading**, a **founding** and **copying** show derived words. The **hash match** and the hash again, hashes too.

| term | meaning |
|---|---|
| ledger | a seat word |
| stores | the thing |

| other | thing |
|---|---|
| notaterm | x |

```
fenced **notfound** `inside` and rule rule rule
```
"""
FILE_B = """# Rule store
A rule here and the rule again. **rule** structure store store store store store store store store store store store store miss miss miss miss miss miss miss miss miss miss
# MTR'S EXTENSION
**continuous** and **actor is created** and **bindings**, **binding** and **bind** and **through j**
"""
FILE_C = "rules and RULED text, plus ledger. A hash match here; a hash there. boxing boxing boxes. stor once. It is stored. Never stored. So stored. mis-wired mis-wired.\n"
FILE_ARCHIVED = "**archived** rule rule\n"
FILE_EVIDENCE = "**evidence** rule\n"
LEX = """# THE LEXICON

## A. The nouns

| his word | his quote and source | seat words for the same thing | ruling |
|---|---|---|---|
| the record | "q1" (chat) | the ledger, the store, a chain, the box's device | OWNER'S WORD STANDS |
| the count | "q9" (chat) | the 276 | a bare number is not a word |
| hash match | "q10" (chat) | equal hashes | ok |
| the box / boxing | "q11" (chat) | enclosure | ok |
| hash | "q2" (chat) | digest, fingerprint | "hash" to him |
| rule / constitution | "q3" (chat) | settled law, store | his two words |
| test | "q4" (chat) | gate, check | ok |
| sweep | "q5" (chat) | gate, family gate | ok |
| test | "q6" (chat) | acceptance | the second row for test |
| dispatch | "q7" (chat) | dispatched, the dispatch line | seat-only for the line |

## E. His gradings

| his word | his quote and source | seat words for the same thing | ruling |
|---|---|---|---|
| WTF is that | "q8" | graded-seat | graded |

## F. Seat words with no row

| seat word | where it was used | what he said | mtr proposes |
|---|---|---|---|
| spike | board | none | seat-only |
"""
NAMES = """# NAMES

| name | strip | where the rows use it | uses | settled by | note |
|---|---|---|---|---|---|
| `param:rule` | `rule` | target | 2 | YOUR WORD | x |
| `check:bound_field` | `bound_field` | target | 1 | CARRIED | x |
| `in` | `in` | target | 1 | CARRIED | x |
| `class:structured` | `structured` | target | 9 | RENAMED | x |

## RENAMES MADE (ruled)

| old name | new name | ruled at |
|---|---|---|
| `class:old:S` | `class:structured` | board :1 |
"""
BANNED = "# comment line\nfingerprint\thash\nsweep\tpass\nlongword\ta test that does something at length here\n"
SCOPE = ("design", "planning/method")
SEAT_WORDS = ["ledger", "store", "chain", "box's device", "enclosure", "equal hashes", "digest", "fingerprint", "settled law", "gate", "check", "family gate", "acceptance", "dispatched", "dispatch line"]


def build_fixture():
    root = scratch_dir()
    put(root, "design/a.md", FILE_A)
    put(root, "design/sub/b.md", FILE_B)
    put(root, "planning/method/c.md", FILE_C)
    put(root, "planning/method/LEX.md", LEX)
    put(root, "planning/method/NAMES.md", NAMES)
    put(root, "design/archive-old/x.md", FILE_ARCHIVED)
    put(root, "planning/evidence/e.md", FILE_EVIDENCE)
    put(root, "tools/banned.tsv", BANNED)
    return root


def scope_hashes(root):
    out = {}
    for dp, _dn, fns in os.walk(root):
        for fn in fns:
            p = os.path.join(dp, fn)
            out[os.path.relpath(p, root)] = sha(p)
    return out


DERIVED = os.path.join(TOOL_DIR, "derived.tsv")


def strip_fences(text):
    """An independent reading of 'outside code fences': a line that opens with three backticks or three tildes toggles."""
    out, fence = [], None
    for ln in text.split("\n"):
        st = ln.lstrip()
        if st.startswith("```") or st.startswith("~~~"):
            mark = st[:3]
            fence = mark if fence is None else (None if fence == mark else fence)
            continue
        if fence is None:
            out.append(ln)
    return "\n".join(out)


def scope_text(root, files):
    """The scope's text outside code fences, lower case, possessives out; read by the test itself, not through the tool."""
    parts = []
    for f in files:
        with open(os.path.join(root, f), encoding="utf-8") as fh:
            parts.append(strip_fences(fh.read()))
    return re.sub(r"['\u2019]s\b", "", "\n".join(parts).lower())


def whole(word, text):
    return len(re.findall(r"(?<![a-z0-9_-])" + re.escape(word) + r"(?![a-z0-9_-])", text))


def run_fixture(mod, irregular, derived=DERIVED):
    """Run the tool (the module `mod`) on a fresh crafted scope. -> (result, root, hashes before, hashes after, the reads)."""
    root = build_fixture()
    before = scope_hashes(root)
    mod.READS[:] = []
    res = mod.harvest(root, SCOPE, "planning/method/LEX.md", "planning/method/NAMES.md", "tools/banned.tsv", irregular, derived)
    after = scope_hashes(root)
    return res, root, before, after, list(mod.READS)


def table(res, key):
    return res[key]


# ----------------------------------------------------------------------------------------------------------------------------------------------------- the checks (each returns a list of failures)

def check_reduction(res):
    fails = []
    red = res["reducer"]
    for w, want in (("rules", "rule"), ("rule", "rule"), ("ruled", "rule"), ("ruling", "rule"), ("classes", "class"), ("class", "class"), ("status", "status"), ("wrote", "write"),
                    ("boxes", "box"), ("copies", "copy"), ("planned", "plan"), ("copying", "copy"), ("headings", "heading"), ("heading", "heading"), ("binding", "binding"),
                    ("bindings", "binding"), ("structured", "structured"), ("stored", "store")):
        got = red.reduce(w)[0]
        if got != want:
            fails.append("reduce(%s) = %r, wanted %r" % (w, got, want))
    for w in ("running", "founding"):
        got = red.reduce(w)
        if got[0] is not None or got[1] != "DERIVED-FORM":
            fails.append("%s is held by the derived table and should be undecided, got %r" % (w, got))
    got = red.reduce("hoping")
    if got[0] is not None or got[1] != "SEVERAL-ATTESTED-BASES":
        fails.append("hoping should be UNSURE with two attested bases, got %r" % (got,))
    if not any(r[0] == "hoping" for r in res["unsure"]):
        fails.append("hoping is not in the UNSURE list")
    terms = {t[0]: t for t in res["terms"]}
    if "status" not in terms:
        fails.append("status is not a base form in TERMS")
    if "statu" in terms or any(r[0] == "status" for r in res["unsure"]):
        fails.append("status was reduced or sent to UNSURE")
    rule = terms.get("rule")
    if rule is None or not all(f in rule[3].split("|") for f in ("rules", "ruled", "ruling")):
        fails.append("the forms seen of rule do not hold rules, ruled and ruling")
    return fails


def check_aliases(res):
    fails = []
    rows = {(a[0], a[1]): a for a in res["aliases"]}
    for alias, parent in (("ledger", "record"), ("chain", "record"), ("digest", "hash"), ("fingerprint", "hash"), ("check", "test"), ("acceptance", "test"),
                          ("family-gate", "sweep"), ("dispatch-line", "dispatch"), ("box-device", "record"), ("equal-hash", "hash-match")):
        a = rows.get((alias, parent))
        if a is None:
            fails.append("alias %s under %s is missing" % (alias, parent))
        elif a[2] != "BANNED" or a[3] != "PLACED":
            fails.append("alias %s is %s %s, wanted BANNED PLACED" % (alias, a[2], a[3]))
    fp = rows.get(("fingerprint", "hash"))
    if fp is not None and "banned list" not in fp[5]:
        fails.append("fingerprint does not name the banned list as a source")
    if ("sweep", "pass") not in rows:
        fails.append("the banned-list word sweep is not an alias of its plain word")
    lw = [a for a in res["aliases"] if a[0] == "longword"]
    if len(lw) != 1 or lw[0][3] != "UNPLACED":
        fails.append("longword (a long plain-word cell) should be one UNPLACED alias")
    if not any(a[2] == "HISTORICAL" and a[0] == "class:old:S" and a[1] == "structured" for a in res["aliases"]):
        fails.append("the renames row is not a HISTORICAL alias with the parent structured")
    hom = {(h[0], h[1]) for h in res["homonyms"]}
    for w, c in (("store", "TWO-PARENTS"), ("gate", "TWO-PARENTS"), ("settled-law", "MULTI-HEAD"), ("enclosure", "MULTI-HEAD"), ("test", "TWO-ROWS"), ("sweep", "HIS-AND-SEAT")):
        if (w, c) not in hom:
            fails.append("homonym %s (%s) is missing" % (w, c))
    shown = {}
    for a in res["aliases"]:
        shown.setdefault(a[6].lower(), []).append("alias")
    for h in res["homonyms"]:
        for w in h[4].lower().split(" | "):
            shown.setdefault(w, []).append("homonym")
    same = res["stats"]["seat words that reduce to their own parent (same term, not an alias)"]
    for w in SEAT_WORDS:
        if not any(k == w or k == "the " + w or k == "a " + w for k in shown) and (w + "@") not in same:
            fails.append("seat word %r appears nowhere" % w)
    for a in res["aliases"]:
        if a[0] == a[1]:
            fails.append("alias %s equals its parent" % a[0])
    fails += check_seat_use(res)
    return fails


def check_seat_use(res):
    """The seat-use column (TF1): yes where the lexicon's ruling for the row says seat-only, else no; the kinds stay as they were."""
    fails = []
    rows = {(a[0], a[1]): a for a in res["aliases"]}
    if rows.get(("dispatch-line", "dispatch"), [0] * 8)[4] != "yes":
        fails.append("dispatch-line (ruling seat-only) should have seat use yes")
    for key in (("ledger", "record"), ("digest", "hash"), ("check", "test"), ("acceptance", "test")):
        if rows.get(key, [0] * 8)[4] != "no":
            fails.append("%s should have seat use no" % (key,))
    for key in (("enclosure", "box | boxing"), ("settled-law", "rule | constitution")):
        a = rows.get(key)
        if a is None or a[3] != "UNPLACED-SET" or a[2] != "BANNED":
            fails.append("%s should be BANNED and UNPLACED-SET with the set of heads in the parent column" % (key,))
    for a in res["aliases"]:
        if a[2] not in ("ALLOWED", "BANNED", "HISTORICAL") or a[4] not in ("yes", "no"):
            fails.append("alias row with a kind or a seat use outside the closed sets: %r" % (a[:5],))
    return fails


def check_filter(res, bad=("276", "aaot")):
    """The filter (TF1): a bare number, a code word, a fragment and a word with an underscore are not terms; the lexicon's bare number is in no list."""
    fails = []
    terms = {t[0] for t in res["terms"]}
    for b in bad:
        if b in terms:
            fails.append("%s is in TERMS" % b)
    if any(a[0] == "276" or a[0].endswith("-276") for a in res["aliases"]):
        fails.append("the bare number 276 is an alias")
    if "276" not in res["stats"]["bare numbers dropped from the lexicon's heads and seat words"]:
        fails.append("the bare number is not named in STATS")
    for t in res["terms"]:
        if t[1] == "PROSE":
            toks = t[0].split("-")
            if any(any(ch.isdigit() for ch in w) or len(w) == 1 for w in toks):
                fails.append("a PROSE term with a digit or a single letter: %s" % t[0])
            if toks[0] in KNOWN_STOPS or toks[-1] in KNOWN_STOPS:
                fails.append("a PROSE term that begins or ends with a stop word: %s" % t[0])
    return fails


KNOWN_STOPS = frozenset("the a an of in on at by for with from to as and or is are was not no under same".split())


def check_counting(res, text):
    """Longest match, once (TF1); protected words as written; fenced text not counted. Counts are taken again by the test from its own reading of the files."""
    fails = []
    terms = {t[0]: t for t in res["terms"]}
    n_hm = len(re.findall(r"(?<![a-z0-9_-])hash[ -]match(?:es)?(?![a-z0-9_-])", text))
    n_h = len(re.findall(r"(?<![a-z0-9_-])hash(?:es)?(?![a-z0-9_-])", text))
    n_eq = len(re.findall(r"(?<![a-z0-9_-])equal hashes(?![a-z0-9_-])", text))                # the longer term equal-hash takes its word
    got_hm, got_h = int(terms["hash-match"][5]), int(terms["hash"][5])
    if got_hm != n_hm or got_h != n_h - n_hm - n_eq:
        fails.append("hash-match %d (wanted %d), hash %d (wanted %d)" % (got_hm, n_hm, got_h, n_h - n_hm - n_eq))
    if "boxing" in terms["box"][3].split("|") or "boxing" not in terms or terms["boxing"][3].split("|") != ["boxing"]:
        fails.append("boxing is not kept apart from box")
    elif int(terms["boxing"][5]) != whole("boxing", text) or int(terms["box"][5]) != whole("box", text) + whole("boxes", text) - whole("box device", text):
        fails.append("box %s boxing %s against %d and %d" % (terms["box"][5], terms["boxing"][5], whole("box", text) + whole("boxes", text) - whole("box device", text), whole("boxing", text)))
    rule = sum(whole(w, text) for w in ("rule", "rules", "ruled", "ruling")) - whole("rule scope", text) - whole("rule store", text)      # the longer terms rule-scope and rule-store take their words
    if int(terms["rule"][5]) != rule:
        fails.append("rule %s against %d" % (terms["rule"][5], rule))
    return fails


def check_resolution(res, text, margin):
    """Every resolution is the winner of the scope's own whole-word counts by the margin; every refusal is under it (TF1). Counts are taken again here."""
    fails = []
    resolved = {}
    for form, reason, cs, uses, before, share, decision in res["resolved"]:
        counts = {}
        for kv in [x for x in cs.split(";") if x]:
            c, n = kv.rsplit("=", 1)
            counts[c] = int(n)
            if whole(c, text) != int(n):
                fails.append("%s: the count of %s is %s, taken again %d" % (form, c, n, whole(c, text)))
        ranked = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
        win = ranked[0][1] if ranked else 0
        nxt = ranked[1][1] if len(ranked) > 1 else 0
        if decision.startswith("RESOLVED to "):
            base = decision[len("RESOLVED to "):]
            resolved[form] = base
            if not ranked or ranked[0][0] != base:
                fails.append("%s is resolved to %s which is not the winner" % (form, base))
            elif win < margin * max(nxt, 1):
                fails.append("%s is resolved to %s with %d against %d, under the margin" % (form, base, win, nxt))
        elif decision.startswith("STAYS UNSURE: ") and "under %d times" % margin in decision:
            if win >= margin * max(nxt, 1):
                fails.append("%s stays UNSURE though %d against %d is over the margin" % (form, win, nxt))
    if res["resolutions"] != resolved:
        fails.append("the resolutions map and the evidence rows differ")
    for form, base in resolved.items():
        if res["reducer"].reduce(form)[0] != base:
            fails.append("the reducer does not carry %s to %s" % (form, base))
    return fails


def check_unchanged(before, after):
    fails = []
    for k in sorted(set(before) | set(after)):
        if before.get(k) != after.get(k):
            fails.append("%s changed" % k)
    return fails


# ----------------------------------------------------------------------------------------------------------------------------------------------------- T0

class TestStatic(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(TOOL, encoding="utf-8") as fh:
            cls.src = fh.read()
        cls.tree = ast.parse(cls.src)

    def test_the_tool_carries_the_header(self):
        first = self.src.split("\n")[0:2]
        self.assertTrue(first[0].startswith("#!/usr/bin/env python3"))
        self.assertIn("Awig OS provenance", first[1])
        self.assertIn("NON-GOAL: no offensive capability", first[1])
        self.assertIn("Full declaration: SCOPE-STATEMENT.md", first[1])

    def test_the_tool_imports_the_standard_library_only_and_no_network_or_model(self):
        mods = set()
        for n in ast.walk(self.tree):
            if isinstance(n, ast.Import):
                mods.update(a.name.split(".")[0] for a in n.names)
            elif isinstance(n, ast.ImportFrom) and n.module:
                mods.add(n.module.split(".")[0])
        self.assertEqual(sorted(mods), ["argparse", "collections", "os", "re", "sys"])
        for banned in ("socket", "urllib", "http", "requests", "subprocess", "anthropic", "ssl"):
            self.assertNotIn(banned, mods)

    def test_the_only_open_for_writing_is_in_write_lists(self):
        writers = []
        for fn in [n for n in ast.walk(self.tree) if isinstance(n, ast.FunctionDef)]:
            for c in ast.walk(fn):
                if isinstance(c, ast.Call) and isinstance(c.func, ast.Name) and c.func.id == "open":
                    mode = None
                    if len(c.args) > 1 and isinstance(c.args[1], ast.Constant):
                        mode = c.args[1].value
                    for kw in c.keywords:
                        if kw.arg == "mode" and isinstance(kw.value, ast.Constant):
                            mode = kw.value.value
                    if mode and any(ch in str(mode) for ch in "wax+"):
                        writers.append(fn.name)
        self.assertEqual(sorted(set(writers)), ["write_lists"])

    def test_the_tool_and_its_list_hold_no_banned_seat_word_outside_quotes_and_not_the_retired_name(self):
        banned = []
        with open(WORDS, encoding="utf-8") as fh:
            for ln in fh:
                if ln.strip() and not ln.startswith("#"):
                    banned.append(ln.split("\t")[0].strip())
        self.assertTrue(len(banned) > 10)
        with open(IRREGULAR, encoding="utf-8") as fh:
            lst = fh.read()
        with open(DERIVED, encoding="utf-8") as fh:
            dlst = fh.read()
        for name, text in (("harvest.py", self.src), ("irregular.tsv", lst), ("derived.tsv", dlst)):
            t = re.sub(r"`[^`]*`", " ", text)
            t = re.sub(r'"[^"\n]*"', " ", t)
            for b in banned:
                m = re.search(r"(?<![A-Za-z0-9-])" + re.escape(b) + r"(?![A-Za-z0-9-])", t, re.I)
                self.assertIsNone(m, "%s holds the banned seat word %r outside quotes" % (name, b))
            for r in RETIRED:
                self.assertIsNone(re.search(r"(?<![a-z])" + re.escape(r) + r"s?(?![a-z])", text.lower()), "%s holds the retired name %r" % (name, r))

    def test_out_under_src_or_inside_the_scope_is_refused(self):
        mod = load(TOOL, "harvest_static")
        root = build_fixture()
        for out in (os.path.join(root, "src", "x"), os.path.join(root, "design", "o"), os.path.join(root, "planning", "method")):
            with self.assertRaises(mod.Refusal):
                mod.check_out(root, out, SCOPE)
        mod.check_out(root, os.path.join(root, "out"), SCOPE)
        self.assertEqual(mod.main(["--root", root, "--out", os.path.join(root, "design", "o")]), 2)


# ----------------------------------------------------------------------------------------------------------------------------------------------------- the crafted runs

class TestCrafted(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = load(TOOL, "harvest_crafted")
        cls.res, cls.root, cls.before, cls.after, cls.reads = run_fixture(cls.mod, IRREGULAR)

    def test_reduction_check_holds(self):
        self.assertEqual(check_reduction(self.res), [])

    def test_the_scope_leaves_out_archive_folders_and_the_evidence_folder(self):
        self.assertEqual(self.mod.list_scope(self.root, SCOPE), ["design/a.md", "design/sub/b.md", "planning/method/LEX.md", "planning/method/NAMES.md", "planning/method/c.md"])
        wide = self.mod.list_scope(self.root, ("design", "planning"))
        self.assertNotIn("planning/evidence/e.md", wide)
        self.assertNotIn("design/archive-old/x.md", wide)
        terms = {t[0] for t in self.res["terms"]}
        self.assertNotIn("archived", terms)
        self.assertNotIn("evidence", terms)

    def test_every_scope_file_is_read_once_and_nothing_else_twice(self):
        c = collections.Counter(self.reads)
        self.assertEqual(max(c.values()), 1, [k for k, v in c.items() if v > 1])
        scope_reads = [p for p in self.reads if os.path.relpath(p, self.root).startswith(("design", "planning"))]
        self.assertEqual(len(scope_reads), 5)
        self.assertEqual(len(self.reads), 5 + 3)                     # the five files, the banned list, the irregular list and the derived list

    def test_candidates_are_found_in_bold_headings_glossary_tables_and_backticks(self):
        terms = {t[0]: t for t in self.res["terms"]}
        for want in ("rule", "class", "box", "copy", "ledger", "store", "process", "status"):
            self.assertIn(want, terms, want)
        self.assertIn("rule-scope", terms)                            # a heading
        self.assertIn("bound-field", terms)                              # the names table
        for no in ("notfound", "inside", "comment-bold", "notaterm", "camelcase", "a-b-py", "x-y", "comment"):
            self.assertNotIn(no, terms, no)
        self.assertNotIn("in", terms)                                    # a record name that is a little word

    def test_uses_per_file_equal_an_independent_count(self):
        terms = {t[0]: t for t in self.res["terms"]}
        rule = terms["rule"]
        got = dict((kv.rsplit("=", 1)[0], int(kv.rsplit("=", 1)[1])) for kv in rule[6].split(";"))
        want = {}
        for rel in ("design/a.md", "design/sub/b.md", "planning/method/c.md", "planning/method/LEX.md", "planning/method/NAMES.md"):
            with open(os.path.join(self.root, rel), encoding="utf-8") as fh:
                body = strip_fences(fh.read())
                n = len(re.findall(r"\b(?:rule|rules|ruled|ruling)\b", body, re.I)) - len(re.findall(r"\brule[ -](?:scope|store)\b", body, re.I))      # code fences are not counted; the longer terms rule-scope and rule-store take their words
            if n:
                want[rel] = n
        self.assertEqual(got, want)
        self.assertEqual(int(rule[5]), sum(want.values()))
        self.assertEqual(int(rule[4]), len(want))

    def test_probes_of_the_build_land_here(self):
        """Each defect the build met on the real scope is held as a case: an uppercase possessive, a plural of an -ing noun, an -ous adjective, a short statement, a lone letter."""
        terms = {t[0]: t for t in self.res["terms"]}
        self.assertIn("mtr-extension", terms)                           # MTR'S -> mtr (the possessive in capitals)
        self.assertNotIn("mtrs-extension", terms)
        self.assertIn("continuous", terms)                              # an -ous word stays whole
        self.assertNotIn("continuou", terms)
        self.assertFalse([b for b in terms if "actor-is" in b])         # a span with a verb in it is a statement, not a term
        self.assertFalse([b for b in terms if b.startswith("through-")])      # a phrase with a lone letter is not a term
        self.assertEqual(self.res["reducer"].reduce("bindings")[0], self.res["reducer"].reduce("binding")[0])      # a plural of an -ing noun reaches the noun's base
        self.assertEqual(self.res["reducer"].reduce("binding")[0], "binding")      # TF1: a derived noun keeps its form (the derived table)
        self.assertIn("bindings", terms["binding"][3].split("|"))
        self.assertNotIn("binding", terms["bind"][3].split("|"))

    def test_phrase_uses_match_the_last_word_reduced(self):
        terms = {t[0]: t for t in self.res["terms"]}
        self.assertIn("rule-store", terms)                               # the heading of the second file
        self.assertEqual(int(terms["rule-store"][5]), 1)

    def test_aliases_and_homonyms_check_holds(self):
        self.assertEqual(check_aliases(self.res), [])

    def test_the_filter_check_holds(self):
        self.assertEqual(check_filter(self.res, ("276", "aaot", "load-act", "under", "without-our-work", "a-b-py", "camelcase")), [])
        st = self.res["stats"]
        for k in ("filtered out: CODE-ALL-CAPITALS", "filtered out: CODE-UNDERSCORE-OR-CAMEL", "filtered out: STOP-WORD"):
            self.assertGreaterEqual(st.get(k, 0), 1, k)

    def test_the_counting_check_holds_longest_match_protected_words_and_no_fenced_text(self):
        files = self.mod.list_scope(self.root, SCOPE)
        self.assertEqual(check_counting(self.res, scope_text(self.root, files)), [])

    def test_the_resolution_check_holds_and_hoping_stays_undecided(self):
        files = self.mod.list_scope(self.root, SCOPE)
        text = scope_text(self.root, files)
        self.assertEqual(check_resolution(self.res, text, self.mod.MARGIN), [])
        rows = {r[0]: r for r in self.res["resolved"]}
        self.assertTrue(rows["stored"][6].startswith("RESOLVED to store"))
        # a whole word is the word itself: 'mis' inside 'mis-wired' is not a use of mis, so miss wins by 10 against none
        self.assertTrue(rows["missing"][2].endswith("mis=0") and rows["missing"][6].startswith("RESOLVED to miss"), rows["missing"])
        self.assertTrue(rows["hoping"][6].startswith("STAYS UNSURE:"))
        self.assertIn("hoping", {r[1] for r in self.res["unsure"]})
        terms = {t[0]: t for t in self.res["terms"]}
        self.assertIn("stored", terms["store"][3].split("|"))             # the resolved form is a form seen of its base
        self.assertIn("resolved", terms["store"][2].split("+"))

    def test_the_derived_table_keeps_a_derived_form_and_holds_an_undecided_one(self):
        terms = {t[0]: t for t in self.res["terms"]}
        self.assertIn("heading", terms)
        self.assertEqual(sorted(terms["heading"][3].split("|"))[:2], ["heading", "headings"])
        self.assertNotIn("head", {t for t in terms if terms[t][1] == "PROSE" and "heading" in terms[t][3]})
        self.assertIn("founding", {r[1] for r in self.res["unsure"]})     # held for a person, never resolved by a count
        rows = {r[0]: r for r in self.res["resolved"]}
        self.assertIn("derived table", rows["founding"][6])

    def test_the_multi_head_row_is_unplaced_with_its_set_of_heads_and_seat_use_follows_the_ruling(self):
        self.assertEqual(check_seat_use(self.res), [])

    def test_the_graded_and_seat_rows_are_not_his_words(self):
        terms = {t[0]: t for t in self.res["terms"]}
        self.assertEqual(terms["spike"][1], "SEAT")
        self.assertNotIn("graded-seat", {a[0] for a in self.res["aliases"]})
        self.assertNotEqual(terms.get("wtf-is-that", [None, ""])[1], "HIS")

    def test_every_term_has_one_row_a_closed_status_and_no_tab_in_a_cell(self):
        bases = [t[0] for t in self.res["terms"]]
        self.assertEqual(len(bases), len(set(bases)))
        for t in self.res["terms"]:
            self.assertIn(t[1], self.mod.STATUS_ORDER)
            self.assertTrue(all("\t" not in c and "\n" not in c for c in t))

    def test_the_tool_changed_no_scope_file(self):
        self.assertEqual(check_unchanged(self.before, self.after), [])

    def test_two_runs_write_byte_equal_lists(self):
        outs = []
        for _ in range(2):
            out = scratch_dir()
            res = self.mod.harvest(self.root, SCOPE, "planning/method/LEX.md", "planning/method/NAMES.md", "tools/banned.tsv", IRREGULAR, DERIVED)
            self.mod.write_lists(res, out)
            outs.append({fn: sha(os.path.join(out, fn)) for fn in sorted(os.listdir(out))})
        self.assertEqual(outs[0], outs[1])
        self.assertEqual(sorted(outs[0]), ["ALIASES.tsv", "HOMONYMS.tsv", "RESOLVED-UNSURE.tsv", "STATS.txt", "TERMS.tsv", "UNSURE.tsv"])


# ----------------------------------------------------------------------------------------------------------------------------------------------------- the real scope

class TestRealScope(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = load(TOOL, "harvest_real")
        cls.walk = []
        for sub in SCOPE:
            for dp, dn, fns in os.walk(os.path.join(REPO, sub)):
                dn[:] = [d for d in dn if "archive" not in d.lower()]
                cls.walk += [os.path.relpath(os.path.join(dp, f), REPO).replace(os.sep, "/") for f in fns if f.endswith(".md")]
        cls.walk.sort()
        cls.before = {rel: sha(os.path.join(REPO, rel)) for rel in cls.walk}
        cls.mod.READS[:] = []
        cls.res = cls.mod.harvest(REPO)
        cls.reads = list(cls.mod.READS)
        cls.after = {rel: sha(os.path.join(REPO, rel)) for rel in cls.walk}

    def test_the_scope_equals_an_independent_directory_walk(self):
        self.assertEqual(self.res["files"], self.walk)
        self.assertEqual(self.res["stats"]["scope files"], len(self.walk))

    def test_every_file_of_the_scope_is_read_once(self):
        c = collections.Counter(os.path.relpath(p, REPO).replace(os.sep, "/") for p in self.reads)
        self.assertEqual(max(c.values()), 1, [k for k, v in c.items() if v > 1])
        for rel in self.walk:
            self.assertEqual(c[rel], 1, rel)

    def test_no_scope_file_changed_by_the_run(self):
        self.assertEqual(check_unchanged(self.before, self.after), [])

    def test_two_real_runs_are_byte_equal(self):
        again = self.mod.harvest(REPO)
        for key in ("terms", "aliases", "unsure", "homonyms", "resolved"):
            self.assertEqual(self.res[key], again[key], key)
        self.assertEqual(self.res["stats"], again["stats"])

    def test_fewer_than_fifteen_in_a_hundred_candidates_are_unsure(self):
        st = self.res["stats"]
        n, u = st["candidates (distinct phrases)"], st["candidates UNSURE"]
        self.assertGreater(n, 1000)
        self.assertLess(100.0 * u / n, 15.0)

    def test_every_seat_word_of_the_real_lexicon_appears_and_is_banned(self):
        with open(LEXICON, encoding="utf-8") as fh:
            rows = self.mod.read_lexicon(fh.read())
        shown = set()
        for a in self.res["aliases"]:
            shown.add(a[6].lower())
        for h in self.res["homonyms"]:
            shown.update(w.lower() for w in h[4].split(" | "))
        same = self.res["stats"]["seat words that reduce to their own parent (same term, not an alias)"]
        n = bare = 0
        for r in rows:
            if not r["quote_ok"] or len(r["cols"]) < 3:
                continue
            cell = re.sub(r"\([^)]*\)|\[[^\]]*\]", " ", r["cols"][2])                 # an independent split: commas and semicolons
            for item in re.split(r"[,;]", cell):
                w = item.strip(" .\"'`“”")
                if not w or w.lower() in ("-", "—", "etc") or w.lower().startswith("none"):
                    continue
                n += 1
                base = re.sub(r"^(the|a|an) ", "", w.lower())
                if base.isdigit():
                    bare += 1                                                         # a bare number is no seat word (TF1): it is named in STATS and in no list
                    self.assertIn(base, self.res["stats"]["bare numbers dropped from the lexicon's heads and seat words"])
                    continue
                ok = any(k == w.lower() or k == base or re.sub(r"^(the|a|an) ", "", k) == base for k in shown) or (w + "@") in same
                if not ok:
                    # a seat word split across a slash, or reduced to its own parent, is read by the tool's own splitter; look for its parts
                    ok = all(any(part.strip() in k for k in shown) for part in re.split(r"\s+/\s+", base))
                self.assertTrue(ok, "seat word %r of lexicon line %d appears nowhere" % (w, r["line"]))
        self.assertGreater(n, 200)
        self.assertGreaterEqual(bare, 1)
        for a in self.res["aliases"]:
            if a[2] != "HISTORICAL":
                self.assertEqual(a[2], "BANNED")
            self.assertIn(a[2], self.mod.KINDS)
            self.assertNotEqual(a[0], a[1])
            if a[3] == "PLACED":
                self.assertTrue(a[1])

    def test_every_head_of_his_rows_and_every_name_is_a_term_or_unsure(self):
        terms = {t[0] for t in self.res["terms"]}
        unsure = {r[0] for r in self.res["unsure"]}
        with open(LEXICON, encoding="utf-8") as fh:
            rows = self.mod.read_lexicon(fh.read())
        n = 0
        for r in rows:
            if not r["quote_ok"]:
                continue
            for h in self.mod.head_phrases(r["cols"][0]):
                if self.mod.is_bare_number(h):
                    continue
                n += 1
                base = self.mod.Reducer.base_of(self.res["reducer"], h)[0]
                self.assertTrue((base in terms) if base is not None else (" ".join(h) in unsure), h)
        self.assertGreater(n, 90)
        with open(os.path.join(REPO, "planning", "method", "AWIG-NAMES-AGAINST-HIS-WORDS.md"), encoding="utf-8") as fh:
            names, _renames = self.mod.read_names(fh.read())
        # RE-CUT (sitting 5-1i, owner ruling 2026-12-12 'every test step must be justified by quality', board :13573): the pin of the table's row count (587) of an old list is replaced by an independent recount of the first table's data rows (names_table_rows):
        # the property it guarded (the tool reads every row of the table, none lost) stands whatever the count is; the table gained five rows when the lx1 audit found five names that it lacked.
        self.assertEqual(len(names), names_table_rows())
        for strip, _group, _ln in names:
            toks = self.mod.tokens_of(strip.replace("_", " "))
            if all(t in self.mod.STOPWORDS for t in toks) or self.mod.is_bare_number(tuple(toks)):
                continue
            base = self.res["reducer"].base_of(tuple(toks))[0]
            self.assertTrue((base in terms) if base is not None else (" ".join(toks) in unsure), strip)

    def test_every_banned_list_word_appears(self):
        with open(WORDS, encoding="utf-8") as fh:
            words = self.mod.read_banned_rows(fh.read())
        self.assertGreater(len(words), 10)
        alias_text = {a[6] for a in self.res["aliases"]}
        hom = {h[0] for h in self.res["homonyms"]}
        for w, _plain, _ln in words:
            base = self.mod.part_tokens(w, True)[0]
            self.assertTrue(w in alias_text or "-".join(base) in hom or any(a[0] == "-".join(base) for a in self.res["aliases"]), w)

    def test_the_names_table_renames_are_historical_with_the_parent_structured(self):
        hist = [a for a in self.res["aliases"] if a[2] == "HISTORICAL"]
        self.assertTrue(hist)
        self.assertEqual([a[1] for a in hist], ["structured"])                          # TF1: as LX1 wrote it, not structure
        self.assertEqual(self.res["stats"]["names table rows read"], names_table_rows())          # sitting 5-1i: the pin of 587 re-cut as above (an independent recount of the table's rows)

    def test_the_filter_pin_holds_on_the_real_scope(self):
        self.assertEqual(check_filter(self.res), [])
        terms = {t[0] for t in self.res["terms"]}
        self.assertNotIn("276", terms)
        self.assertNotIn("aaot", terms)

    def test_every_resolution_is_the_winner_of_an_independent_recount_by_the_margin(self):
        text = scope_text(REPO, self.walk)
        self.assertEqual(check_resolution(self.res, text, self.mod.MARGIN), [])
        self.assertEqual(self.mod.MARGIN, 10)
        self.assertGreaterEqual(len(self.res["resolved"]), 20)

    def test_seat_use_is_yes_exactly_where_the_ruling_says_seat_only_and_nothing_is_banned_less(self):
        yes = [a for a in self.res["aliases"] if a[4] == "yes"]
        said = [a for a in self.res["aliases"] if re.search(r"seat[- ]only", a[7], re.I)]
        self.assertEqual(sorted(a[:2] for a in yes), sorted(a[:2] for a in said))
        self.assertTrue(yes)
        self.assertTrue(all(a[2] == "BANNED" for a in yes))
        self.assertTrue(all(a[4] == "no" for a in self.res["aliases"] if a[2] == "HISTORICAL"))

    def test_a_row_naming_several_of_his_words_is_unplaced_with_its_set_of_heads(self):
        sets = [a for a in self.res["aliases"] if a[3] == "UNPLACED-SET"]
        self.assertTrue(sets)
        self.assertTrue(all(" | " in a[1] and a[2] == "BANNED" for a in sets))
        self.assertFalse([a for a in self.res["aliases"] if a[3] == "PLACED" and " | " in a[1]])

    def test_a_protected_word_is_kept_as_written_and_a_derived_one_too(self):
        terms = {t[0]: t for t in self.res["terms"]}
        for w in ("boxing", "blocking", "structured"):
            self.assertIn(w, terms, w)
        red = self.res["reducer"]
        self.assertEqual(red.reduce("heading")[0], "heading")
        self.assertEqual(red.reduce("rulings")[0], "rule")
        self.assertIn(("boxing",), self.res["protected"])

    def test_the_lists_hold_the_counts_the_stats_report(self):
        st = self.res["stats"]
        self.assertEqual(st["base forms (TERMS rows)"], len(self.res["terms"]))
        self.assertEqual(st["candidates UNSURE"], len(self.res["unsure"]))
        self.assertEqual(st["homonym rows"], len(self.res["homonyms"]))
        self.assertEqual(sum(st["aliases %s" % k] for k in self.mod.KINDS), len(self.res["aliases"]))


# ----------------------------------------------------------------------------------------------------------------------------------------------------- T7 the plants

def scratch_copy_of_the_tool():
    d = scratch_dir()
    shutil.copy(TOOL, os.path.join(d, "harvest.py"))
    shutil.copy(IRREGULAR, os.path.join(d, "irregular.tsv"))
    shutil.copy(DERIVED, os.path.join(d, "derived.tsv"))
    return d


def patched(d, old, new):
    p = os.path.join(d, "harvest.py")
    with open(p, encoding="utf-8") as fh:
        src = fh.read()
    assert src.count(old) == 1, "the plant's anchor must occur exactly once in the tool: %r" % old
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(src.replace(old, new))


class TestPlants(unittest.TestCase):
    def test_td2_plant_1_a_protected_word_removed_makes_status_fall_and_the_reduction_check_reds(self):
        d = scratch_copy_of_the_tool()
        p = os.path.join(d, "irregular.tsv")
        with open(p, encoding="utf-8") as fh:
            lines = fh.read().split("\n")
        keep = [ln for ln in lines if not ln.startswith("status\t")]
        self.assertEqual(len(keep), len(lines) - 1)
        with open(p, "w", encoding="utf-8") as fh:
            fh.write("\n".join(keep))
        mod = load(os.path.join(d, "harvest.py"), "harvest_plant1")
        res, _root, _b, _a, _r = run_fixture(mod, p, os.path.join(d, "derived.tsv"))
        fails = check_reduction(res)
        self.assertTrue(fails, "the plant left the reduction check green")
        self.assertTrue(any("status" in f for f in fails), fails)

    def test_td2_plant_2_a_seat_word_dropped_from_the_lexicon_read_reds_the_alias_check(self):
        d = scratch_copy_of_the_tool()
        patched(d, "(seat_items(cols[2]) if len(cols) > 2 else [])", "(seat_items(cols[2])[1:] if len(cols) > 2 else [])")
        mod = load(os.path.join(d, "harvest.py"), "harvest_plant2")
        res, _root, _b, _a, _r = run_fixture(mod, os.path.join(d, "irregular.tsv"), os.path.join(d, "derived.tsv"))
        fails = check_aliases(res)
        self.assertTrue(fails, "the plant left the alias check green")

    def test_td2_plant_3_a_scope_file_written_by_the_tool_reds_the_no_write_check(self):
        d = scratch_copy_of_the_tool()
        patched(d, "    toks_of = {rel: tokens_of(nf[rel]) for rel in files}\n", "    toks_of = {rel: tokens_of(nf[rel]) for rel in files}\n    with open(os.path.join(root, files[0]), \"ab\") as fh:\n        fh.write(b\"x\")\n")
        mod = load(os.path.join(d, "harvest.py"), "harvest_plant3")
        _res, _root, before, after, _r = run_fixture(mod, os.path.join(d, "irregular.tsv"), os.path.join(d, "derived.tsv"))
        self.assertTrue(check_unchanged(before, after), "the plant left the no-write check green")

    # ---- TF1 plants, each run once on a scratch copy of the tool and its lists

    def _planted(self, tag, old, new, *more):
        d = scratch_copy_of_the_tool()
        patched(d, old, new)
        for o, n in zip(more[0::2], more[1::2]):
            patched(d, o, n)
        mod = load(os.path.join(d, "harvest.py"), "harvest_" + tag)
        res, root, _b, _a, _r = run_fixture(mod, os.path.join(d, "irregular.tsv"), os.path.join(d, "derived.tsv"))
        return mod, res, root

    def test_tf1_plant_a_the_filter_put_back_lets_the_bare_number_and_the_code_word_reappear_and_the_pin_reds(self):
        clean = load(TOOL, "harvest_tf1_clean")
        cres, _r, _b, _a, _x = run_fixture(clean, IRREGULAR)
        self.assertEqual(check_filter(cres, ("276", "aaot", "load-act", "under", "without-our-work")), [])           # the clean tool: both are absent
        mod, res, _root = self._planted("tf1a", "why = filter_reason(toks, cands[toks], toks in code_flag, ctx)", "why = None",
                                     "return bool(toks) and all(t.isdigit() for t in toks)", "return False")
        terms = {t[0] for t in res["terms"]}
        self.assertIn("aaot", terms)                                                                                 # present again
        self.assertIn("276", terms)
        fails = check_filter(res, ("276", "aaot", "load-act", "under", "without-our-work"))
        self.assertTrue(fails, "the plant left the filter pin green")
        self.assertTrue(any("276" in f for f in fails) and any("aaot" in f for f in fails), fails)

    def test_tf1_plant_b_a_form_forced_to_the_losing_candidate_reds_the_resolution_check(self):
        mod, res, root = self._planted("tf1b", "resolved[fw] = counts[0][1]", "resolved[fw] = counts[-1][1]",
                                       'decision = "RESOLVED to %s" % counts[0][1]', 'decision = "RESOLVED to %s" % counts[-1][1]')
        text = scope_text(root, mod.list_scope(root, SCOPE))
        fails = check_resolution(res, text, mod.MARGIN)
        self.assertTrue(fails, "the plant left the resolution check green")
        self.assertTrue(any("not the winner" in f for f in fails), fails)

    def test_tf1_plant_b2_a_form_resolved_under_the_margin_reds_the_resolution_check(self):
        mod, res, root = self._planted("tf1b2", "elif wc < MARGIN * max(nc, 1):", "elif False:")
        text = scope_text(root, mod.list_scope(root, SCOPE))
        fails = check_resolution(res, text, mod.MARGIN)
        self.assertTrue(any("under the margin" in f for f in fails), fails)
        self.assertIn("hoping", {r[0] for r in res["resolved"] if r[6].startswith("RESOLVED")})

    def test_tf1_plant_c_a_seat_use_flag_flipped_reds_the_seat_use_pin(self):
        mod, res, _root = self._planted("tf1c", 'return "yes" if re.search(r"seat[- ]only", ruling or "", re.I) else "no"', 'return "no" if re.search(r"seat[- ]only", ruling or "", re.I) else "yes"')
        fails = check_seat_use(res)
        self.assertTrue(fails, "the plant left the seat-use pin green")
        self.assertTrue(any("dispatch-line" in f for f in fails) and any("seat use no" in f for f in fails), fails)


if __name__ == "__main__":
    unittest.main()
