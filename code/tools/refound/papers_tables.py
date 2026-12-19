#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a script that reads the measured payload-field census and the
# measured call census and writes three plain tables: each old payload field and each raw key path with its place in the new row form or its named reason for dropping,
# and each real operation ranked by measured weight with its one- or two-character token; it reads census files only and runs no translation over any row).
# NON-GOAL: no offensive capability. Validate by running its module. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""papers_tables.py - THE GENERATOR OF THE TWO REVIEW PAPERS' EXHAUSTIVE TABLES (AWIG-REFOUND-W1).

    python3 tools/refound/papers_tables.py --q4 Q4.txt --paths q4-paths.tsv --q3 q3-table.tsv --out DIR
            [--overrides papers_overrides.tsv] [--expect-a 359] [--expect-f 737] [--require-ruled]
            [--q3-without3 q3-table-without3.tsv --q3-without6 q3-table-without6.tsv]

THE LAW OF THIS TOOL (the owner's review law): it reads CENSUS FILES ONLY. It opens no founding pack and no world file, imports nothing from src/, and runs no rule
table, no translator and no rewrite over any real row. Every value it prints is a line of the census, or a count of such lines.

WRITES into DIR (and nothing else, and never under src/):
    AWIG-REFOUND-PAPER-ONE-APPENDIX-A.md       one entry per Q4 section A line (the sub-fields), each with its treatment, place, probe fraction and C1's own example
    AWIG-REFOUND-PAPER-ONE-APPENDIX-B.md       one entry per raw key path (Q4 section F = the paths tsv), each mapped to its section A line and that line's treatment
    AWIG-REFOUND-PAPER-TWO-TOKEN-APPENDIX.md   the real operations ranked by combined weight, one- or two-character tokens, cumulative share, THIN marks
    COVERAGE.txt                               the counts per treatment, the OPEN list (every UNRULED line with its Q4 line and example), the token checks
exit 0 written; exit 2 refused (nothing written); exit 3 written but UNRULED is not zero under --require-ruled.

THE TOKEN APPENDIX THREE WAYS (AWIG-REFOUND-W2). Given the two further weight tables of the same operations (the census with the three largest full-sweep logs left out, and with all six
test-run logs left out), the token appendix prints each operation's rank under all three tables, ranked by the same rule each time (combined weight, then static calls, then name), and marks
each operation: CLASS-FLIP when its class (rank 20 or better = a one-character mark, rank 21 or worse = a two-character mark) is not the same under all three, RANK-FLIP when its rank is not the
same under all three. A header block names the operations that enter or leave the first twenty under either table, counts the flips and gives the ratio at the cut under each table. The mark
column stays the filed table's; a CLASS-FLIP is a warning beside it, never another mark. An operation whose name is absent from one table refuses the run by name. An operation of zero weight
under a table is never dropped: it takes a rank after every weighed operation under that table. With no further table the appendix is byte-for-byte the one-table appendix.

THE TREATMENT RULES (a fixed table; each names the class and condition it acts on; a line no rule matches prints UNRULED - never a guessed place):
    R-A       class A                                                     KEEP-PAYLOAD      stays in the payload under the same name
    R-B       class B                                                     KEEP-FINGERPRINT  stays as a fingerprint marker
    R-C-SLOT  class C, reason names an existing slot (SLOT_STEMS)         SLOT-CARRIED      leaves the payload, the slot carries it - ONLY where C1's probe shows
                                                                                            100 percent of the rows; under 100 percent KEEP-EXCEPTIONS; no probe
                                                                                            in the reason KEEP-UNPROBED (kept; nothing shows the slot carries it)
    R-C-REL   class C, reason names a relation end                        RELATION-ROW      becomes a relation row, object and target filled, order token attached
    R-D-CONST class D, constant in every row of the population that founds  DROP-CONSTANT     dropped, its one value declared once in the founding (the reason must
              the action (census columns) and C1's reason states the constancy                state the constancy: a status that is only COMPUTED is not dropped on
                                                                                            a coincidence of one row)
    R-D-PROBE class D, C1's probe fraction in the reason                  DROP-RECOMPUTED   dropped and recomputed by the rule the reason names - ONLY at 100 percent
                                                                                            AND the field present in every row of the population; under 100 percent
                                                                                            KEEP-EXCEPTIONS (dropped where the rule holds, kept on the exception rows)
    UNRULED   everything else, with the reason it was left (no rule names the reason, 100 percent probe but the field is present in only some rows, more than one fraction)
THE OVERRIDES FILE (papers_overrides.tsv) rules UNRULED lines and may name a GROUP LABEL printed as a heading in Appendix A (see read_overrides).
A line of the overrides file may also carry a tenth field, a CORRECTED CHECK RESULT n/m for ONE line the check-result rule treats (C9-MAINT-71): the rule then decides the line again on n/m, the line
keeps a built-in treatment, and the ruling's place sentence is printed after the rule's own (see read_overrides). It is applied ONLY when the switch is on (build's check_rulings,
the command's --apply-check-rulings); the default ignores it.
A line of the overrides file may also carry an eleventh field, a SUPERSEDES clause <built-in rule>@<board line> (AWIG-REFOUND-T2C, archi's ruling of board :8312 (1)): a named ruling that replaces the
treatment a built-in rule gives ONE line. It is applied ONLY when the second switch is on (build's supersede, the command's --apply-superseding-rulings); the default ignores it, so with both
switches off the tables are what they were. The clause is REQUIRED for a ruling to replace a built-in treatment: a ruling with no clause over a line a built-in rule treats refuses, switch on or off.
A clause must name the rule that really treats the line and must apply to exactly one line. The printed line shows BOTH: the ruled treatment and, in its place cell and its decided-by cell, the
built-in rule it replaces with the board line, so the conflict stays on the page.
"""
import argparse
import csv
import hashlib
import os
import re
import string
import sys
from fractions import Fraction

VERIFIED = "2026-10-24"

THE_LIMIT = "counts are at least these (the counting script's lower bounds) and the class letters are the counting script's reading, not a ruling"

PROV_A = ("<!-- Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: owner-review-appendix · machine register, generated. Vocabulary is governed records "
          "(a table that names, for each old payload field or raw key path, its place in the new row form or its named reason for dropping, generated from the measured "
          "counts with no translation run over any row). LIMIT: " + THE_LIMIT + ". NON-GOAL: no offensive capability. Validate by reading. "
          "Full declaration: SCOPE-STATEMENT.md. -->")
PROV_T = ("<!-- Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: owner-review-appendix · machine register, generated. Vocabulary is governed records "
          "(the short marks the record writes for operations, ranked by the measured weight of each operation's calls and filed rows, generated from the call count with "
          "no translation run over any row). LIMIT: " + THE_LIMIT + ". NON-GOAL: no offensive capability. Validate by reading. "
          "Full declaration: SCOPE-STATEMENT.md. -->")
DOCLINE = "<!-- doc: class=REVIEW-PAPER-APPENDIX status=GENERATED verified=" + VERIFIED + " -->"

OUT_A = "AWIG-REFOUND-PAPER-ONE-APPENDIX-A.md"
OUT_B = "AWIG-REFOUND-PAPER-ONE-APPENDIX-B.md"
OUT_T = "AWIG-REFOUND-PAPER-TWO-TOKEN-APPENDIX.md"
OUT_C = "COVERAGE.txt"

PATHS_HEADER = "action\tpath\tpack_rows/of\tworld_rows/of\ttypes\tdistinct_vals_pack\tdistinct_vals_world\texample"
Q3_COLUMNS = ("op", "class", "pack_row", "law_cited", "namespace", "static_calls", "src", "tools", "tests", "test_files", "run_rows_acts",
              "run_rows_founding_replay", "dispatch_reachable", "static_share", "run_share", "combined_share", "parent_head", "grandparent_head")

# C1's own normalisation of data-keyed levels into placeholders (the same table, line for line, as C1's field-census script); it is how a raw key path finds its section A line
NZ_RULES = (
    (r'^(payload\.definition\.params)\.[^.\[]+', r'\1.<param>'),
    (r'^(payload\.definition\.param_defaults)\.[^.\[]+', r'\1.<param>'),
    (r'^(payload\.definition\.param_kinds)\.[^.\[]+', r'\1.<param>'),
    (r'^(payload\.definition\.payload_derive)\.[^.\[]+', r'\1.<field>'),
    (r'^(payload\.definition\.object_derive)\.[^.\[]+', r'\1.<field>'),
    (r'^(payload\.definition\.content_params)\.[^.\[]+', r'\1.<param>'),
    (r'^(payload\.definition\.secret_params)\.[^.\[]+', r'\1.<param>'),
    (r'^(payload\.definitions)\.[^.\[]+', r'\1.<term>'),
    (r'^(payload\.capabilities)\.[^.\[]+', r'\1.<class>'),
    (r'^(payload\.composed_from)\.[^.\[]+', r'\1.<pack>'),
    (r'^(payload\.geometry_cells)\.[^.\[]+', r'\1.<cell>'),
    (r'^(payload\.regions)\.[^.\[]+\.axes\.[^.\[]+', r'\1.<region>.axes.<axis>'),
    (r'^(payload\.regions)\.[^.\[]+\.relations', r'\1.<region>.relations'),
    (r'^(payload\.members)\.[^\[]+', r'\1.<file>'),
    (r'^(payload\.excluded)\.[^\[]+', r'\1.<file>'),
)

# reason stems that name an EXISTING row slot (class C); the text after each is the slot named
SLOT_STEMS = (
    (r'^equals the object slot', 'the object field of the row'),
    (r'^equals the object (?:after|tail)\b', 'the object field of the row'),
    (r'^row-kind tag; the object prefix and action carry it', 'the object prefix together with the action field of the row'),
)
REL_STEM = r'relation end'
CONST_WORDS = r'\b(?:constant|single value|single constant)\b'
FRACTION = re.compile(r'(?<![\d.:-])(\d+)(?:/| of )(\d+)(?![\d.])')

# the marks a one- or two-character token is made of: digits, lower, upper, minus the marks reserved as separators or markers (paper two section 3; quote and backslash are the escape class)
RESERVED = " ;-_!:\"\\"
BASE = string.digits + string.ascii_lowercase + string.ascii_uppercase
ALPHABET = [c for c in BASE if c not in RESERVED]
ONE_CHAR = 20
THIN_RATIO = Fraction(9, 10)

DROPPING = ("SLOT-CARRIED", "DROP-RECOMPUTED", "DROP-CONSTANT")
RULED_KINDS = ("RULED-KEEP", "RULED-DROP", "RULED-SLOT", "RULED-RELATION", "RULED-OTHER")
TREATMENT_ORDER = ("KEEP-PAYLOAD", "KEEP-FINGERPRINT", "SLOT-CARRIED", "KEEP-UNPROBED", "KEEP-EXCEPTIONS", "RELATION-ROW", "DROP-CONSTANT", "DROP-RECOMPUTED") \
    + RULED_KINDS + ("UNRULED",)

# THE PLAIN LABELS (AWIG-C9-MAINT-70): the treatment tokens above are this script's internal names; the three tables print only the label, in the owner's words (OWNER-LEXICON-2026-10-24).
TREATMENT_LABEL = {
    "KEEP-PAYLOAD": "stays in the payload",
    "KEEP-FINGERPRINT": "stays as a hash",
    "SLOT-CARRIED": "carried by another field of the row",
    "KEEP-UNPROBED": "stays, nothing shows another field carries it",
    "KEEP-EXCEPTIONS": "dropped where its rule holds, kept on the rows that break the rule",
    "RELATION-ROW": "becomes a row linking two things",
    "DROP-CONSTANT": "dropped, its one value written once in the founding pack",
    "DROP-RECOMPUTED": "dropped and worked out again",
    "RULED-KEEP": "my ruling: stays",
    "RULED-DROP": "my ruling: dropped",
    "RULED-SLOT": "my ruling: carried by another field of the row",
    "RULED-RELATION": "my ruling: becomes a row linking two things",
    "RULED-OTHER": "my ruling: another way (the place sentence says how)",
    "UNRULED": "no ruling yet",
}
RULE_LABEL = {
    "R-A": "built-in: class A stays",
    "R-B": "built-in: class B stays as a hash",
    "R-C-SLOT": "built-in: carried by another field",
    "R-C-REL": "built-in: row linking two things",
    "R-D-CONST": "built-in: the same in every row",
    "R-D-PROBE": "built-in: worked out again",
    "-": "-",
}


def treatment_label(token):
    return TREATMENT_LABEL[token]


def rule_label(rule):
    if rule.startswith("OVERRIDE "):
        return "my ruling " + rule[len("OVERRIDE "):]
    return RULE_LABEL[rule]


# the seat words the counting script's own reasons still use, and what each means; a sentence is printed in an appendix only when its word occurs in that appendix's reason cells
REASON_WORDS = (
    (r"\bslots?\b", "A slot is a field of the row: the actor, the action, the object or the target."),
    (r"\bpatterns?\b", "A pattern is a condition of a rule, and a pattern row is the row that holds one condition."),
    (r"\bfingerprints?\b", "A fingerprint is a hash of the content."),
    (r"\baaot\b", "AAOT means actor, action, object, target."),
    (r"\bINFERRED\b", "INFERRED means the counting script read it and no code confirms it."),
    (r"\bprobes?\b", "A probe is a test that the field matches the value the reason names."),
    (r"\brelation ends?\b", "A relation end is the object or the target of a row that links two things."),
    (r"\bcontainers?\b", "A container is a field that holds only other fields."),
    (r"\bfounded\b", "A founded row is a row of the founding pack."),
    (r"\bparams?\b", "A param is a parameter of an operation."),
    (r"\bop\b", "An op is an operation."),
)
REASON_MARK = "WORDS THE COUNTING SCRIPT'S OWN REASONS STILL USE, AND WHAT EACH MEANS."
CLASS_MARK = "THE CLASS LETTERS (the counting script's reading, not a ruling)."
CLASS_TEXT = ("Class A is content. Class B is a hash of content. Class C is carried by another field of the row. Class D is worked out from something else, or the same in every row.")


class Refusal(Exception):
    """a census file or an overrides file the tool cannot read as stated: nothing is written."""


def sha256_of(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def read_text(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return fh.read()


def esc(s):
    return str(s).replace("|", "\\|").replace("\n", " ")


def frac_pair(text):
    a, b = text.split("/")
    return int(a), int(b)


# ----------------------------------------------------------------------------------------------------------------------------------------------------------- the census readers

class Raw(object):
    def __init__(self, bid, order, row):
        self.bid = bid
        self.order = order
        (self.action, self.path, self.pack, self.world, self.types, self.dp, self.dw, self.example) = row
        self.line = None


class Line(object):
    """one section A line: a sub-field (an action x a normalised path)."""
    def __init__(self, aid, q4line, parts):
        self.aid = aid
        self.q4line = q4line
        (self.action, self.field, self.pack, self.world, self.types, self.distinct, self.bytes_, self.cls, self.writers, self.readers, self.tests, self.reason) = parts
        self.pack_n, self.pack_of = frac_pair(self.pack)
        self.world_n, self.world_of = frac_pair(self.world)
        self.dp, self.dw = frac_pair(self.distinct)
        self.raws = []
        self.treatment = None
        self.rule = None
        self.place = None
        self.probe = "-"
        self.note = ""
        self.group = None
        self.basis = ""
        self.override = None
        self.supersedes = None              # (built-in rule, board line, the built-in treatment it replaced) when a named ruling replaced a built-in treatment (AWIG-REFOUND-T2C)


def parse_q4(text, expect_a=None, expect_f=None):
    """Q4.txt -> (section A lines, section F lines). The section headers declare their own counts; a line count that disagrees with its header refuses."""
    lines = text.split("\n")

    def find(prefix):
        hits = [i for i, ln in enumerate(lines) if ln.startswith(prefix)]
        if len(hits) != 1:
            raise Refusal("Q4: expected exactly one line starting %r, found %d" % (prefix, len(hits)))
        return hits[0]
    i_a, i_b, i_f = find("SECTION A."), find("SECTION B."), find("SECTION F.")
    ma = re.search(r"\((\d+) lines; (\d+) raw key paths", lines[i_a])
    mf = re.search(r"\((\d+) lines\)", lines[i_f])
    if not ma or not mf:
        raise Refusal("Q4: section A or F header does not declare its line count")
    a_lines = []
    for off, ln in enumerate(lines[i_a + 2:i_b]):
        if not ln.strip():
            continue
        parts = ln.split(" | ")
        if len(parts) != 12:
            raise Refusal("Q4 line %d: %d columns, expected 12" % (i_a + 3 + off, len(parts)))
        a_lines.append((i_a + 3 + off, parts))
    f_lines = [ln for ln in lines[i_f + 1:] if ln.strip()]
    if len(a_lines) != int(ma.group(1)):
        raise Refusal("Q4 section A: header declares %s lines, %d read" % (ma.group(1), len(a_lines)))
    if len(f_lines) != int(mf.group(1)):
        raise Refusal("Q4 section F: header declares %s lines, %d read" % (mf.group(1), len(f_lines)))
    if expect_a is not None and len(a_lines) != expect_a:
        raise Refusal("Q4 section A: %d lines, the plan counts %d" % (len(a_lines), expect_a))
    if expect_f is not None and len(f_lines) != expect_f:
        raise Refusal("Q4 section F: %d lines, the plan counts %d" % (len(f_lines), expect_f))
    return a_lines, f_lines


def parse_paths(text):
    rows = [ln for ln in text.split("\n") if ln.strip()]
    if len(rows) < 2 or rows[1] != PATHS_HEADER:
        raise Refusal("paths tsv: the second line is not the expected column header")
    out = []
    for ln in rows[2:]:
        f = ln.split("\t")
        if len(f) != 8:
            raise Refusal("paths tsv: a line has %d tab fields, expected 8: %r" % (len(f), ln[:80]))
        out.append(tuple(f))
    return out


def normalise(path):
    for rx, rep in NZ_RULES:
        q = re.sub(rx, rep, path)
        if q != path:
            return q
    return path


def parse_q3(text):
    rows = list(csv.DictReader(text.split("\n"), delimiter="\t"))
    if not rows or tuple(rows[0].keys()) != Q3_COLUMNS:
        raise Refusal("q3 table: the column header is not the expected one")
    return rows


# ----------------------------------------------------------------------------------------------------------------------------------------------------------- the treatment rules

def probe_of(reason):
    """None (no fraction), (n, m), or 'AMBIGUOUS' (more than one fraction in the reason)."""
    hits = FRACTION.findall(reason)
    if not hits:
        return None
    if len(hits) > 1:
        return "AMBIGUOUS"
    return int(hits[0][0]), int(hits[0][1])


def is_full(n, m):
    return n == m


def population(L):
    """the population that founds this action: the pack if it carries the action, else the held world; returns (name, rows with the field, rows of the action, distinct values here, distinct values in the other population)."""
    if L.pack_of > 0:
        return "pack", L.pack_n, L.pack_of, L.dp, L.dw
    return "world", L.world_n, L.world_of, L.dw, L.dp


def treat(L, fix=None):
    """set L.treatment, L.rule, L.place, L.probe, L.note by the fixed rules; UNRULED when none holds. FIX is the corrected check result (n, m) a named ruling gives this line
    (see Override.probe_fix); it is used only where the check-result rule treats the line, and replaces the fraction the counting script's reason holds."""
    cls, reason, f = L.cls, L.reason, L.field
    popname, pn, pof, dprim, dsec = population(L)
    present_all = pof > 0 and pn == pof
    pr = probe_of(reason)
    if fix is not None:
        if not isinstance(pr, tuple):
            raise Refusal("the ruling %s corrects a check result, and the counting script's reason for %s %s holds none or more than one" % (fix[2], L.action, L.field))
        if (pr[0], pr[1]) == (fix[0], fix[1]):
            raise Refusal("the ruling %s corrects nothing: %s %s already reads %d/%d" % (fix[2], L.action, L.field, pr[0], pr[1]))
        pr = (fix[0], fix[1])
    if cls == "A":
        return L.set("KEEP-PAYLOAD", "R-A", "stays in the payload under the same name (%s)" % f)
    if cls == "B":
        return L.set("KEEP-FINGERPRINT", "R-B", "stays in the payload as a hash (%s)" % f)
    if cls == "C":
        for rx, slot in SLOT_STEMS:
            if re.search(rx, reason):
                return decide_probe(L, pr, present_all, popname, pn, pof, "SLOT-CARRIED", "R-C-SLOT",
                                    "leaves the payload; %s carries it" % slot,
                                    "kept in the payload; the counting script shows no test that %s carries it" % slot)
        if re.search(REL_STEM, reason):
            return L.set("RELATION-ROW", "R-C-REL", "becomes a row linking two things: the object and target fields both filled, the order mark attached (design/76 7.4)")
        return L.unruled("no rule names this reason (class C, no existing field of the row and no row linking two things)")
    if cls == "D":
        if present_all and dprim == 1 and dsec <= 1 and re.search(CONST_WORDS, reason):
            L.probe = "%d/%d" % (pn, pof)
            return L.set("DROP-CONSTANT", "R-D-CONST", "dropped from the payload; its one value (%s) is written once in the founding pack (the same in %d of %d %s rows)" % (example_of(L), pn, pof, popname))
        if pr is None:
            return L.unruled("class D with no check result and no stated constancy in the reason")
        return decide_probe(L, pr, present_all, popname, pn, pof, "DROP-RECOMPUTED", "R-D-PROBE",
                            "dropped and worked out again by the rule the counting script's reason names", None)
    return L.unruled("class letter %r is not A, B, C or D" % cls)


def decide_probe(L, pr, present_all, popname, pn, pof, drop_treatment, rule, drop_place, noprobe_place):
    if pr is None:
        return L.set("KEEP-UNPROBED", rule, noprobe_place)
    if pr == "AMBIGUOUS":
        return L.unruled("the reason holds more than one fraction, so the check result cannot be read mechanically")
    n, m = pr
    L.probe = "%d/%d" % (n, m)
    if is_full(n, m):
        if not present_all:
            return L.unruled("the check result %d/%d is 100 percent of the rows that carry the field, but the field is present in only %d of %d %s rows: presence is information a drop would lose" % (n, m, pn, pof, popname))
        return L.set(drop_treatment, rule, drop_place)
    return L.set("KEEP-EXCEPTIONS", rule, "dropped where the rule holds (%d rows), kept on the %d rows that break it (the check result %d/%d is under 100 percent)" % (n, m - n, n, m))


def _set(self, treatment, rule, place):
    self.treatment, self.rule, self.place = treatment, rule, place


def _unruled(self, why):
    self.treatment, self.rule, self.place, self.note = "UNRULED", "-", "no ruling yet: " + why, why


Line.set = _set
Line.unruled = _unruled


# ----------------------------------------------------------------------------------------------------------------------------------------------------------- the overrides file

class Override(object):
    def __init__(self, n, fields):
        (self.oid, self.action, self.field, self.cls, self.reason, self.treatment, self.place, self.group, self.basis) = fields[:9]
        self.probe_fix = fields[9] if len(fields) > 9 else "-"
        self.supersedes = fields[10] if len(fields) > 10 else "-"
        self.sup_rule, self.sup_board = (self.supersedes.split("@") if self.supersedes != "-" else (None, None))
        self.n = n
        self.applied = 0
        self.field_rx = None if self.field == "*" else re.compile(self.field)

    def matches(self, L):
        return ((self.action == "*" or self.action == L.action) and (self.field_rx is None or self.field_rx.fullmatch(L.field))
                and (self.cls == "*" or self.cls == L.cls) and (self.reason == "*" or self.reason in L.reason))


def read_overrides(text):
    """one data line = nine TAB-separated fields (lines starting # and blank lines are ignored):
         id  action  field-regex  class  reason-contains  treatment  place  group  basis
       action, field-regex (fullmatch), class and reason-contains take * for any. treatment is one of RULED-KEEP RULED-DROP RULED-SLOT RULED-RELATION RULED-OTHER (rules an UNRULED line;
       place and basis then must be given) or - (no ruling: the line keeps whatever treatment it has and takes the group label). group is a heading label for Appendix A, or -.
       The FIRST override that matches a line applies to it. An override that applies to no line refuses; a ruling that would apply to a line a built-in rule already treats refuses.
       A line may carry a tenth field, the CORRECTED CHECK RESULT n/m (default -): a named ruling that the counting script's check result for ONE line is n/m, not the fraction its reason holds
       (the check matched the shape of the reason's sentence and not its bytes). The check-result rule then decides the line again on n/m, so the line keeps a built-in treatment and the
       ruling's place sentence is printed after the rule's own. Such a line has treatment - and group -, a place and a basis, and applies to exactly one line that the check-result rule treats.
       A line may carry an eleventh field, the SUPERSEDES clause (default -), only after a tenth field of -: <built-in rule>@<board line>, for example R-A@8155. It is a named ruling that replaces the
       treatment the named built-in rule gives ONE line, so it has a ruling treatment (not -) and a place and a basis; with a corrected check result it refuses (that keeps the built-in treatment). Its rule must be a built-in rule of RULE_LABEL and
       the board line digits. Whether it applies is the second switch's (see build); a ruling over a built-in treatment WITHOUT the clause refuses in every case."""
    out, seen = [], set()
    for n, ln in enumerate(text.split("\n"), 1):
        if not ln.strip() or ln.startswith("#"):
            continue
        f = ln.split("\t")
        if len(f) not in (9, 10, 11):
            raise Refusal("overrides line %d: %d tab fields, expected 9, 10 or 11" % (n, len(f)))
        if f[0] in seen:
            raise Refusal("overrides line %d: id %r used twice" % (n, f[0]))
        seen.add(f[0])
        if f[5] != "-" and f[5] not in RULED_KINDS:
            raise Refusal("overrides line %d: treatment %r is not one of %s or -" % (n, f[5], ", ".join(RULED_KINDS)))
        if f[5] != "-" and (f[6] in ("", "-") or f[8] in ("", "-")):
            raise Refusal("overrides line %d: a ruling needs a place and a basis" % n)
        fix = f[9] if len(f) > 9 else "-"
        if fix != "-":
            m = re.fullmatch(r"(\d+)/(\d+)", fix)
            if not m or int(m.group(1)) > int(m.group(2)) or int(m.group(2)) == 0:
                raise Refusal("overrides line %d: the corrected check result %r is not n/m with n at most m" % (n, fix))
            if f[5] != "-" or f[7] != "-":
                raise Refusal("overrides line %d: a corrected check result keeps the built-in treatment, so its treatment and group are - " % n)
            if f[6] in ("", "-") or f[8] in ("", "-"):
                raise Refusal("overrides line %d: a corrected check result needs a place and a basis" % n)
        elif f[5] == "-" and f[7] in ("", "-"):
            raise Refusal("overrides line %d: a '-' treatment with no group label does nothing" % n)
        sup = f[10] if len(f) > 10 else "-"
        if sup != "-":
            m = re.fullmatch(r"(R-[A-Z](?:-[A-Z]+)?)@(\d+)", sup)
            if not m or m.group(1) not in RULE_LABEL or m.group(1) == "-":
                raise Refusal("overrides line %d: the supersedes clause %r is not <built-in rule>@<board line>, for example R-A@8155" % (n, sup))
            if f[5] == "-":
                raise Refusal("overrides line %d: a supersedes clause needs a ruling treatment (a corrected check result keeps the built-in treatment and takes no clause)" % n)
        try:
            out.append(Override(n, f))
        except re.error as e:
            raise Refusal("overrides line %d: field regex does not compile: %s" % (n, e))
    return out


def probe_fixes(lines, overrides):
    """{line id: (n, m, override id)} for the corrected check results; each names exactly one line, and no line takes two."""
    out = {}
    for o in overrides:
        if o.probe_fix == "-":
            continue
        hit = [L for L in lines if o.matches(L)]
        if len(hit) != 1:
            raise Refusal("override %s (line %d) corrects a check result and applies to %d lines, not one" % (o.oid, o.n, len(hit)))
        if hit[0].aid in out:
            raise Refusal("override %s corrects %s, which override %s already corrects" % (o.oid, hit[0].aid, out[hit[0].aid][2]))
        n, m = frac_pair(o.probe_fix)
        out[hit[0].aid] = (n, m, o.oid)
        o.applied += 1
    return out


def supersession_check(lines, overrides):
    """the rows that carry a SUPERSEDES clause, checked against the lines before anything is applied: each applies to exactly one line, and the rule it names is the rule that treats that line.
    -> {line id: the override}."""
    out = {}
    for o in overrides:
        if o.supersedes == "-":
            continue
        hit = [L for L in lines if o.matches(L)]
        if len(hit) != 1:
            raise Refusal("override %s (line %d) supersedes a built-in treatment and applies to %d lines, not one" % (o.oid, o.n, len(hit)))
        L = hit[0]
        if L.rule != o.sup_rule:
            raise Refusal("override %s names the built-in rule %s for %s %s, which %s treats" % (o.oid, o.sup_rule, L.action, L.field,
                                                                                        "the rule " + L.rule if L.treatment != "UNRULED" else "no built-in rule (the line is not treated by one, so a plain ruling without the clause rules it)"))
        if L.aid in out:
            raise Refusal("override %s supersedes %s, which override %s already supersedes" % (o.oid, L.aid, out[L.aid].oid))
        out[L.aid] = o
    return out


def apply_overrides(lines, overrides, supersede=False):
    """SUPERSEDE is the second switch (AWIG-REFOUND-T2C): OFF (the default) reads the rows that carry a SUPERSEDES clause, checks them for form and ignores them; ON applies them and checks each
    against the line it names. Either way a ruling with no clause over a line a built-in rule treats refuses."""
    sups = supersession_check(lines, overrides) if supersede else {}
    for o in overrides:
        if o.supersedes != "-" and not supersede:
            o.applied += 1                          # read, checked for form, and ignored: a ruling that is switched off is not a stale ruling
    for L in lines:
        for o in overrides:
            if o.probe_fix != "-" or not o.matches(L):
                continue
            if o.supersedes != "-":
                if not supersede:
                    continue                        # switched off: the row does not exist for this line, so the next matching row (or none) decides it
                o.applied += 1
                L.override = o.oid
                old = (L.treatment, L.rule, L.place)
                L.supersedes = (o.sup_rule, o.sup_board, old[0])
                L.treatment, L.rule, L.basis = o.treatment, "OVERRIDE " + o.oid, o.basis
                L.place = o.place + ". My ruling at board :" + o.sup_board + " replaces the built-in treatment (" + RULE_LABEL[old[1]] + "), which was: " + old[2]
                L.note = ""
                if o.group != "-":
                    L.group = o.group
                break
            o.applied += 1
            L.override = o.oid
            if o.treatment != "-":
                if L.treatment != "UNRULED":
                    raise Refusal("override %s rules %s %s, which the built-in rule %s already treats (%s)" % (o.oid, L.action, L.field, L.rule, L.treatment))
                L.treatment, L.rule, L.place, L.basis = o.treatment, "OVERRIDE " + o.oid, o.place, o.basis
                L.note = ""
            if o.group != "-":
                L.group = o.group
            break
    for o in overrides:
        if o.applied == 0:
            raise Refusal("override %s (line %d) applies to no line: a stale ruling" % (o.oid, o.n))


# ----------------------------------------------------------------------------------------------------------------------------------------------------------- the build

class Result(object):
    pass


def build(q4_path, paths_path, q3_path, overrides_path=None, expect_a=None, expect_f=None, q3_without3_path=None, q3_without6_path=None, check_rulings=False, supersede=False):
    """CHECK_RULINGS is the switch for the corrected check results (the tenth overrides field): OFF (the default) ignores them, so every caller but the regeneration command sees the classification it saw before C9-MAINT-71; ON applies them.
    SUPERSEDE is the second switch (AWIG-REFOUND-T2C), for the SUPERSEDES clause (the eleventh overrides field): OFF (the default) ignores the rows that carry one, so every caller but the regeneration command sees the classification it saw before this unit; ON lets a named ruling replace the treatment a built-in rule gives ONE line, and the printed line shows both."""
    q4_text, paths_text, q3_text = read_text(q4_path), read_text(paths_path), read_text(q3_path)
    a_lines, f_lines = parse_q4(q4_text, expect_a, expect_f)
    raws = parse_paths(paths_text)
    if len(raws) != len(f_lines):
        raise Refusal("the paths tsv holds %d data rows and Q4 section F %d lines" % (len(raws), len(f_lines)))
    for i, (r, fl) in enumerate(zip(raws, f_lines)):
        if " | ".join(r) != fl:
            raise Refusal("the paths tsv row %d is not Q4 section F line %d" % (i + 1, i + 1))
    lines = []
    index = {}
    for i, (q4line, parts) in enumerate(a_lines):
        L = Line("A%03d" % (i + 1), q4line, parts)
        if (L.action, L.field) in index:
            raise Refusal("Q4 section A: %s %s appears twice" % (L.action, L.field))
        index[(L.action, L.field)] = L
        lines.append(L)
    raw_objs = []
    for i, row in enumerate(raws):
        R = Raw("B%03d" % (i + 1), i + 1, row)
        path = R.path
        field = normalise(path)
        field = field[len("payload."):] if field.startswith("payload.") else field
        L = index.get((R.action, field))
        if L is None:
            raise Refusal("raw path %s %s maps to no section A line (normalised %s)" % (R.action, R.path, field))
        R.line = L
        L.raws.append(R)
        raw_objs.append(R)
    for L in lines:
        if not L.raws:
            raise Refusal("section A line %s %s has no raw key path behind it" % (L.action, L.field))
    overrides = read_overrides(read_text(overrides_path)) if overrides_path else []
    if check_rulings:
        fixes = probe_fixes(lines, overrides)
    else:
        fixes = {}
        for o in overrides:
            if o.probe_fix != "-":
                o.applied += 1                      # read, checked for form, and ignored: a ruling that is switched off is not a stale ruling
    for L in lines:
        treat(L, fixes.get(L.aid))
        if L.aid in fixes:
            o = [x for x in overrides if x.oid == fixes[L.aid][2]][0]
            if L.rule != "R-D-PROBE":
                raise Refusal("override %s corrects a check result for %s %s, which the check-result rule does not treat (it is treated by %s)" % (o.oid, L.action, L.field, L.rule))
            L.override, L.basis = o.oid, o.basis
            L.place = L.place + ". My ruling " + o.oid + " on the check result: " + o.place
    apply_overrides(lines, overrides, supersede)
    res = Result()
    res.lines, res.raws, res.overrides = lines, raw_objs, overrides
    res.inputs = [("Q4.txt", sha256_of(q4_path)), ("q4-paths.tsv", sha256_of(paths_path)), ("q3-table.tsv", sha256_of(q3_path))]
    res.overrides_sha = sha256_of(overrides_path) if overrides_path else None
    if (q3_without3_path is None) != (q3_without6_path is None):
        raise Refusal("the two further weight tables are given together or not at all")
    q3_rows = parse_q3(q3_text)
    res.variant_inputs = None
    if q3_without3_path is not None:
        other_rows = []
        for label, path in (("without 3", q3_without3_path), ("without 6", q3_without6_path)):
            try:
                other_rows.append(parse_q3(read_text(path)))
            except Refusal as e:
                raise Refusal("the %s table: %s" % (label, e))
        check_names([q3_rows] + other_rows)
    res.tokens = build_tokens(q3_rows)
    if q3_without3_path is not None:
        variants = []
        for label, rows in (("without 3", other_rows[0]), ("without 6", other_rows[1])):
            try:
                variants.append(build_tokens(rows))
            except Refusal as e:
                raise Refusal("the %s table: %s" % (label, e))
        add_variants(res.tokens, variants)
        res.variant_inputs = [("q3-table-without3.tsv", sha256_of(q3_without3_path)), ("q3-table-without6.tsv", sha256_of(q3_without6_path))]
    return res


def example_of(L):
    for R in L.raws:
        if R.example != "":
            return R.example
    return "(a container: no leaf value)"


# ----------------------------------------------------------------------------------------------------------------------------------------------------------- the token appendix data

class Op(object):
    pass


def build_tokens(q3rows):
    tot_s = sum(int(r["static_calls"]) for r in q3rows)
    tot_r = sum(int(r["run_rows_acts"]) for r in q3rows)
    if tot_s == 0 or tot_r == 0:
        raise Refusal("q3 table: a column total is zero")
    ops = []
    for r in q3rows:
        o = Op()
        o.name, o.cls = r["op"], r["class"]
        o.static, o.run, o.replay = int(r["static_calls"]), int(r["run_rows_acts"]), int(r["run_rows_founding_replay"])
        o.file_combined = Fraction(r["combined_share"])
        o.w = (Fraction(o.static, tot_s) + Fraction(o.run, tot_r)) / 2
        if abs(float(o.w - o.file_combined)) > 0.00016:
            raise Refusal("q3 table: %s combined_share %s is not the mean of its two shares recomputed from the column totals (%s)" % (o.name, r["combined_share"], float(o.w)))
        o.law = r["law_cited"] if r["class"] == "PACK" else None
        ops.append(o)
    names = [o.name for o in ops]
    if len(set(names)) != len(names):
        raise Refusal("q3 table: an operation name appears twice")
    ranked = [o for o in ops if o.cls in ("PACK", "NATIVE")]
    other = [o for o in ops if o.cls not in ("PACK", "NATIVE")]
    ranked.sort(key=lambda o: (-o.w, -o.static, o.name))
    total_w = sum((o.w for o in ranked), Fraction(0))
    cum = Fraction(0)
    k = 0
    for i, o in enumerate(ranked):
        o.rank = i + 1
        cum += o.w
        o.share = o.w / total_w
        o.cum = cum / total_w
        if o.rank <= ONE_CHAR:
            o.token = ALPHABET[i]
        else:
            o.token = ALPHABET[k // len(ALPHABET)] + ALPHABET[k % len(ALPHABET)]
            k += 1
    for i, o in enumerate(ranked):
        nxt = ranked[i + 1] if i + 1 < len(ranked) else None
        o.nxt = nxt
        if nxt is None:
            o.ratio, o.thin = None, False
        elif o.w == 0:
            o.ratio, o.thin = None, False
        else:
            o.ratio = nxt.w / o.w
            o.thin = (o.w - nxt.w) / o.w < Fraction(1, 10)
    # rules: ranked by the pack's citation count (how many pack operations cite the rule as their law), then by the summed weight of those operations, then name
    cites = {}
    for o in ranked:
        if o.law and o.law != "None":
            e = cites.setdefault(o.law, [0, Fraction(0)])
            e[0] += 1
            e[1] += o.w
    rules = sorted(cites.items(), key=lambda kv: (-kv[1][0], -kv[1][1], kv[0]))
    rule_rows = []
    for j, (name, (n, w)) in enumerate(rules):
        token = ALPHABET[k // len(ALPHABET)] + ALPHABET[k % len(ALPHABET)]
        k += 1
        rule_rows.append((j + 1, name, n, w, token))
    t = Result()
    t.ops, t.other, t.rules, t.total_w = ranked, other, rule_rows, total_w
    t.totals = {"static": tot_s, "run": tot_r, "replay": sum(o.replay for o in ops)}
    by = {}
    for o in ops:
        e = by.setdefault(o.cls, [0, 0, 0, 0])
        e[0] += 1
        e[1] += o.static
        e[2] += o.run
        e[3] += o.replay
    t.by_class = by
    t.other_weight = sum((o.w for o in other), Fraction(0))
    return t


TABLE_LABELS = ("filed", "without 3", "without 6")


def check_names(row_sets):
    """before any weight is read: every table holds the same operation names, or the run refuses by the name that is absent (a row missing would also upset that table's own totals, and that
    refusal would name another operation)."""
    names = [set(r["op"] for r in rows) for rows in row_sets]
    union = set().union(*names)
    for i, have in enumerate(names):
        gone = sorted(union - have)
        if gone:
            raise Refusal("operation %s is absent from the %s table" % (", ".join(gone), TABLE_LABELS[i]))


def add_variants(T, variants):
    """Rank the same operations under the two further tables and mark every operation whose class or rank is not the same under all three. Reads the three weight tables only."""
    tabs = [T] + list(variants)
    for i, t in enumerate(tabs):
        t.label = TABLE_LABELS[i]
        t.by_name = dict((o.name, o) for o in t.ops)
    ranked_names = [set(t.by_name) for t in tabs]
    for i, names in enumerate(ranked_names):
        gone = sorted(set().union(*ranked_names) - names)
        if gone:
            raise Refusal("operation %s is not a ranked operation (class PACK or NATIVE) in the %s table" % (", ".join(gone), TABLE_LABELS[i]))
    for o in T.ops:
        o.ranks = tuple(t.by_name[o.name].rank for t in tabs)
        o.class_flip = len(set(r <= ONE_CHAR for r in o.ranks)) > 1
        o.rank_flip = len(set(o.ranks)) > 1
    flips = Result()
    flips.tabs = tabs
    flips.n_class = sum(1 for o in T.ops if o.class_flip)
    flips.n_rank = sum(1 for o in T.ops if o.rank_flip)
    flips.moves = []
    for t in tabs[1:]:
        leave = [(o.name, o.rank, t.by_name[o.name].rank) for o in T.ops if o.rank <= ONE_CHAR < t.by_name[o.name].rank]
        enter = [(o.name, o.rank, t.by_name[o.name].rank) for o in T.ops if t.by_name[o.name].rank <= ONE_CHAR < o.rank]
        zero = [o.name for o in T.ops if t.by_name[o.name].w == 0 and o.w != 0]
        flips.moves.append((t, leave, enter, zero))
    flips.cuts = []
    for t in tabs:
        a, b = t.ops[ONE_CHAR - 1], t.ops[ONE_CHAR]
        flips.cuts.append((t, a, b, b.w / a.w))
    T.three = flips


# ----------------------------------------------------------------------------------------------------------------------------------------------------------- the renderers

def counts_of(entries):
    c = {}
    for e in entries:
        c[e.treatment] = c.get(e.treatment, 0) + 1
    return c


def count_lines(counts, total):
    out = ["| what happens to the field | count |", "|---|---|"]
    keys = [t for t in TREATMENT_ORDER if t in counts]
    for t in keys:
        out.append("| %s | %d |" % (treatment_label(t), counts[t]))
    out.append("| (total) | %d |" % total)
    if sum(counts.values()) != total:
        raise Refusal("the counts per treatment sum to %d, not %d" % (sum(counts.values()), total))
    return out


def header_inputs(res):
    out = ["INPUTS (the counting script's files, by hash): " + "; ".join("%s %s" % (n, h) for n, h in res.inputs)
           + ("; papers_overrides.tsv %s" % res.overrides_sha if res.overrides_sha else "; no overrides file")]
    return out


def decided_by(L):
    """the decided-by cell: the rule that decided the line, and where a named ruling replaced a built-in treatment, the built-in rule it replaced with the board line (AWIG-REFOUND-T2C)."""
    if L.supersedes:
        return "%s, over %s (board :%s)" % (rule_label(L.rule), rule_label(L.supersedes[0]), L.supersedes[1])
    return rule_label(L.rule)


def entry_a(L):
    return "| %s | q4:%d | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
        L.aid, L.q4line, esc(L.action), esc(L.field), L.cls, L.pack, L.world, treatment_label(L.treatment), L.probe, esc(L.place), esc(example_of(L)), esc(L.reason), decided_by(L))


A_HEAD = ["| id | line of the counting script's table | action | field | class | founding pack rows | held record rows | what happens to the field | the counting script's check (rows matched / rows tried) | where it goes in the new row form, or why it is dropped | the counting script's own example | the counting script's own reason, in its words | decided by |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]


def reason_words(lines):
    """the sentences that define the seat words the reason cells of these lines still use (only those that occur), in the table's order."""
    text = "\n".join(x.reason for x in lines)
    return [sent for rx, sent in REASON_WORDS if re.search(rx, text)]


def render_a(res):
    L = res.lines
    out = [PROV_A, DOCLINE, "", "# PAPER ONE APPENDIX A - EVERY OLD PAYLOAD FIELD AND ITS PLACE IN THE NEW ROW FORM", "",
           "LIMIT: " + THE_LIMIT + ". Nothing here was run over a real row; every value is a line of the call and field count.", ""]
    out += header_inputs(res)
    out += ["", "Each entry is one line of the counting script's field table (section A of its table q4), printed exactly once; q4:73 is line 73 of that table. The example is the counting script's own value "
            "for the first raw key path behind the line. A line no rule covers prints as no ruling yet and is never given a guessed place. Founding pack rows are rows of the founding pack; held record "
            "rows are rows of the held record the counting script also counted; each of the two cells reads rows that carry the field over all rows of that action.", "",
            CLASS_MARK + " " + CLASS_TEXT, ""]
    defs = reason_words(L)
    if defs:
        out += [REASON_MARK + " " + " ".join(defs), ""]
    out += ["## COUNT BY WHAT HAPPENS TO THE FIELD", ""]
    out += count_lines(counts_of(L), len(L))
    out += [""]
    unr = [x for x in L if x.treatment == "UNRULED"]
    out += ["No ruling yet: %d%s" % (len(unr), "" if unr else " (none: every line is ruled)"), ""]
    groups = []
    for o in res.overrides:
        if o.group != "-" and o.group not in groups:
            groups.append(o.group)
    placed = set()
    open_lines = [x for x in L if x.treatment == "UNRULED" and x.group is None]
    out += ["## OPEN - THE LINES NO RULE COVERS YET (no ruling yet)", ""]
    if open_lines:
        out += A_HEAD + [entry_a(x) for x in open_lines]
    else:
        out += ["none"]
    out += [""]
    placed.update(x.aid for x in open_lines)
    for g in groups:
        members = [x for x in L if x.group == g]
        out += ["## GROUP - " + g, ""] + A_HEAD + [entry_a(x) for x in members] + [""]
        placed.update(x.aid for x in members)
    actions = []
    for x in L:
        if x.action not in actions:
            actions.append(x.action)
    for a in actions:
        members = [x for x in L if x.action == a and x.aid not in placed]
        if not members:
            continue
        out += ["## ACTION - " + a, ""] + A_HEAD + [entry_a(x) for x in members] + [""]
        placed.update(x.aid for x in members)
    if len(placed) != len(L):
        raise Refusal("appendix A placed %d of %d lines" % (len(placed), len(L)))
    return "\n".join(out) + "\n"


def render_b(res):
    R = res.raws
    out = [PROV_A, DOCLINE, "", "# PAPER ONE APPENDIX B - EVERY RAW KEY PATH AND ITS PLACE IN THE NEW ROW FORM", "",
           "LIMIT: " + THE_LIMIT + ". Nothing here was run over a real row; every value is a line of the call and field count.", ""]
    out += header_inputs(res)
    out += ["", "Each entry is one raw key path (section F of the counting script's table q4, one line each, nothing summarised), mapped to the Appendix A line it falls under and what happens to that line. "
            "The example is the counting script's own value for the path. The counting script's own reason for each line is in Appendix A, under the line named in the second column. Founding pack rows "
            "are rows of the founding pack; held record rows are rows of the held record the counting script also counted.", "", "## COUNT BY WHAT HAPPENS TO THE FIELD", ""]
    out += count_lines(counts_of([r.line for r in R]), len(R))
    out += [""]
    head = ["| id | Appendix A line | action | raw key path | founding pack rows | held record rows | types | distinct values in the founding pack | distinct values in the held record | what happens to the field | where it goes in the new row form, or why it is dropped | the counting script's own example |",
            "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    cur = None
    for r in R:
        if r.action != cur:
            out += ["", "## ACTION - " + r.action, ""] + head
            cur = r.action
        out.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
            r.bid, r.line.aid, esc(r.action), esc(r.path), r.pack, r.world, esc(r.types), r.dp, r.dw, treatment_label(r.line.treatment), esc(r.line.place), esc(r.example if r.example != "" else "(a container: no leaf value)")))
    return "\n".join(out) + "\n"


def fmt(fr, places=5):
    return ("%." + str(places) + "f") % float(fr)


def header_three(res, three):
    """the block printed before the table when the ranking is read three ways: what the three tables are, the marks, and what the choice of logs moves."""
    tabs = three.tabs
    n_ops = len(tabs[0].ops)
    out = ["INPUTS (the two further weight tables, by hash): " + "; ".join("%s %s" % (n, h) for n, h in res.variant_inputs), "",
           "## 0. THE RANKING THREE WAYS", "",
           "THREE TABLES. The weight is read from three tables of the same %d names with the same columns: FILED (the count as filed), WITHOUT 3 (the same count with the three largest "
           "full-sweep logs left out) and WITHOUT 6 (with all six test-run logs left out). Each is ranked by the same rule: descending combined weight, ties by static calls, then by name. "
           "Which logs repeat one printing test is not decided here; the two further tables are the counting script's own, ranked as the filed one is." % (
               len(tabs[0].ops) + len(tabs[0].other)),
           "WHAT IS PRINTED. Every column below is the filed table's, as before, and the mark is the filed table's. Four columns are added at the right: the rank under WITHOUT 3, the rank under WITHOUT 6, "
           "the token length changes and the rank changes. A token is the one or two characters written for an operation (the mark). The token length changes: the operation holds a one-character mark "
           "(rank %d or better) under some of the three tables and a two-character mark (rank %d or worse) under the others; it is a warning beside the mark, and the mark stays the filed one. "
           "The rank changes: the operation's rank is not the same under all three tables (every operation whose token length changes is also one whose rank changes)." % (
               ONE_CHAR, ONE_CHAR + 1),
           "An operation of zero weight under a table is not dropped: it takes a rank after every weighed operation under that table, ties by the same rule.", "",
           "COUNTS. The token length changes: %d of %d operations. The rank changes: %d of %d operations." % (three.n_class, n_ops, three.n_rank, n_ops), ""]
    for (t, leave, enter, zero) in three.moves:
        def fm(items):
            return "; ".join("%s (rank %d to %d)" % (n, a, b) for (n, a, b) in items) if items else "none"
        out += ["FIRST %d, %s: leave the first %d: %s. Enter the first %d: %s." % (ONE_CHAR, t.label.upper(), ONE_CHAR, fm(leave), ONE_CHAR, fm(enter)),
                "ZERO WEIGHT, %s, that is not zero in the filed table: %s." % (t.label.upper(), ", ".join(zero) if zero else "none")]
    out += ["", "THE CUT AT RANK %d TO %d UNDER EACH TABLE (ratio next/this; too close to call above 0.9):" % (ONE_CHAR, ONE_CHAR + 1), "",
            "| table | rank %d | rank %d | ratio next/this | too close to call |" % (ONE_CHAR, ONE_CHAR + 1), "|---|---|---|---|---|"]
    for (t, a, b, ratio) in three.cuts:
        out.append("| %s | %s | %s | %s | %s |" % (t.label.upper(), esc(a.name), esc(b.name), fmt(ratio, 4), "too close to call" if ratio > Fraction(9, 10) else "not too close to call"))
    out += [""]
    return out


def render_t(res):
    T = res.tokens
    out = [PROV_T, DOCLINE, "", "# PAPER TWO TOKEN APPENDIX - THE REAL OPERATIONS RANKED BY MEASURED WEIGHT, WITH THEIR MARKS", "",
           "LIMIT: " + THE_LIMIT + ". Nothing here was run over a real row; every figure is a column of the call count.", ""]
    out += header_inputs(res)
    out += ["",
            "WHAT IS RANKED. The %d real operations: the %d the founding pack declares (class PACK) and the %d native ones the code writes (class NATIVE). The %d other names in the count "
            "(class OTHER: names defined by a test, such as SPEND and FROB) are not operations and are not ranked; their combined weight is %s of the count total." % (
                len(T.ops), T.by_class.get("PACK", [0])[0], T.by_class.get("NATIVE", [0])[0], len(T.other), fmt(T.other_weight, 4)),
            "WEIGHT. The count's combined weight: the mean of an operation's share of all static calls (total %d) and its share of all filed act rows (total %d), recomputed here from the "
            "columns as an exact fraction and checked against the count's own four-place figure. Position in the founding is not a weight." % (T.totals["static"], T.totals["run"]),
            "ORDER. Descending weight; ties by static calls, then by name. Share and cumulative share are over the ranked set, so the last cumulative value is 1.",
            "MARKS. The first %d ranks take one character each, the rest two, from this alphabet in this order (digits, lower, upper, minus the reserved marks %s): %s. "
            "A mark is arbitrary, bound by its founding row; no mark is repeated." % (ONE_CHAR, repr(RESERVED), "".join(ALPHABET)),
            "TOO CLOSE TO CALL. A rank is too close to call against the next lower rank when the two weights differ by under ten percent of the higher (ratio next/this above 0.9). Where a rank is too close to call, the order "
            "of the two is not a finding.", "",
            ]
    three = getattr(T, "three", None)
    if three is not None:
        out += header_three(res, three)
    head = ["| rank | mark | operation | class | static calls | filed act rows | founding-replay rows | combined (the count's own) | combined (recomputed) | share of ranked set | cumulative share | ratio next/this | too close to call |",
            "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    if three is not None:
        head = [head[0] + " rank without 3 | rank without 6 | the token length changes | the rank changes |", head[1] + "---|---|---|---|"]
    out += ["## 1. OPERATIONS", ""] + head
    for o in T.ops:
        ratio = "-" if o.ratio is None else fmt(o.ratio, 4)
        thin = "too close to call" if o.thin else ("NO CALL MEASURED" if o.w == 0 else "")
        row = "| %d | %s | %s | %s | %d | %d | %d | %s | %s | %s | %s | %s | %s |" % (
            o.rank, o.token, esc(o.name), o.cls, o.static, o.run, o.replay, fmt(o.file_combined, 4), fmt(o.w, 6), fmt(o.share, 6), fmt(o.cum, 6), ratio, thin)
        if three is not None:
            row += " %d | %d | %s | %s |" % (o.ranks[1], o.ranks[2], "the token length changes" if o.class_flip else "", "the rank changes" if o.rank_flip else "")
        out.append(row)
    last = T.ops[ONE_CHAR - 1]
    edge = "too close to call" if last.thin else "not too close to call"
    out += ["",
            "BOUNDARY. Rank %d (%s, mark %s) to rank %d (%s, mark %s): ratio %s, %s. The boundary between the one-character marks and the two-character marks %s." % (
                ONE_CHAR, last.name, last.token, ONE_CHAR + 1, last.nxt.name, last.nxt.token, fmt(last.ratio, 4), edge,
                "falls inside a pair too close to call, so which operation holds the last one-character mark is not a finding" if last.thin else "does not fall inside a pair too close to call"),
            "Pairs too close to call: %d of %d adjacent pairs." % (sum(1 for o in T.ops if o.thin), len(T.ops) - 1), "",
            "## 2. RULES (marks from the pack's citation counts)", "",
            "A rule is ranked by the number of operations in the founding pack that cite it as their law (the pack's citation count), then by the summed weight of those operations, then by name. "
            "These marks continue the sequence after the operations' marks and are two characters: the %d one-character marks are the operations'. Whether rules compete for "
            "one-character marks is not decided here." % ONE_CHAR, "",
            "| rank | rule | pack operations citing it | summed weight of those operations | mark |", "|---|---|---|---|---|"]
    for (rk, name, n, w, token) in T.rules:
        out.append("| %d | %s | %d | %s | %s |" % (rk, esc(name), n, fmt(w, 6), token))
    out += ["", "## 3. STREAM AND CALL TOTALS (the count's own, by class)", "",
            "| class | names | static calls | filed act rows | founding-replay rows |", "|---|---|---|---|---|"]
    for c in sorted(T.by_class):
        e = T.by_class[c]
        out.append("| %s | %d | %d | %d | %d |" % (c, e[0], e[1], e[2], e[3]))
    out += ["| (all) | %d | %d | %d | %d |" % (sum(e[0] for e in T.by_class.values()), T.totals["static"], T.totals["run"], T.totals["replay"]),
            "", "Stream marks: UNKNOWN. The count files this generator reads hold the stream totals above and no per-stream count, so no stream is ranked.", "",
            "## 4. ONTOLOGICAL TERMS (the kinds of thing the record knows)", "",
            "Marks: UNKNOWN. The ontological terms are not in the old record, so they have no count; none is ranked and none takes a mark here.", ""]
    return "\n".join(out) + "\n"


def render_coverage(res):
    L, T = res.lines, res.tokens
    out = ["COVERAGE (generated; the counts of the three tables)", THE_LIMIT, ""]
    out += header_inputs(res)
    out += ["", "APPENDIX A: %d lines" % len(L)]
    cA = counts_of(L)
    for t in TREATMENT_ORDER:
        if t in cA:
            out.append("  %-18s %d" % (t, cA[t]))
    out += ["", "APPENDIX B: %d raw key paths" % len(res.raws)]
    cB = counts_of([r.line for r in res.raws])
    for t in TREATMENT_ORDER:
        if t in cB:
            out.append("  %-18s %d" % (t, cB[t]))
    unr = [x for x in L if x.treatment == "UNRULED"]
    out += ["", "UNRULED = %d%s" % (len(unr), "" if not unr else "   (NOT ZERO: the lines below are the OPEN list)"), ""]
    for x in unr:
        out.append("%s | Q4 line %d | %s | %s | class %s | pack %s world %s | C1 reason: %s | why unruled: %s | raw paths behind it: %d | example: %s" % (
            x.aid, x.q4line, x.action, x.field, x.cls, x.pack, x.world, x.reason, x.note, len(x.raws), example_of(x)))
    sup = [x for x in L if x.supersedes]
    if sup:
        out += ["", "SUPERSEDED BUILT-IN TREATMENTS: %d" % len(sup)]
        for x in sup:
            out.append("  %s | %s %s | %s -> %s | over %s, board :%s" % (x.aid, x.action, x.field, x.supersedes[2], x.treatment, x.supersedes[0], x.supersedes[1]))
    out += ["", "GROUPS: " + (", ".join(sorted(set(x.group for x in L if x.group))) or "none"), "",
            "TOKENS: %d operations ranked, %d with a one-character mark, %d THIN pairs, boundary %d|%d %s" % (
                len(T.ops), sum(1 for o in T.ops if len(o.token) == 1), sum(1 for o in T.ops if o.thin), ONE_CHAR, ONE_CHAR + 1,
                "THIN" if T.ops[ONE_CHAR - 1].thin else "not thin"),
            "RULES RANKED: %d" % len(T.rules)]
    three = getattr(T, "three", None)
    if three is not None:
        out.append("TOKENS THREE WAYS: CLASS-FLIP %d, RANK-FLIP %d of %d operations" % (three.n_class, three.n_rank, len(T.ops)))
    return "\n".join(out) + "\n"


def write_all(res, out_dir):
    files = {OUT_A: render_a(res), OUT_B: render_b(res), OUT_T: render_t(res), OUT_C: render_coverage(res)}
    os.makedirs(out_dir, exist_ok=True)
    for name in sorted(files):
        with open(os.path.join(out_dir, name), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(files[name])
    return files


def main(argv=None):
    ap = argparse.ArgumentParser(description="the two review papers' exhaustive tables, generated from the census files only")
    ap.add_argument("--q4", required=True)
    ap.add_argument("--paths", required=True)
    ap.add_argument("--q3", required=True)
    ap.add_argument("--overrides")
    ap.add_argument("--q3-without3")
    ap.add_argument("--q3-without6")
    ap.add_argument("--out", required=True)
    ap.add_argument("--expect-a", type=int)
    ap.add_argument("--expect-f", type=int)
    ap.add_argument("--require-ruled", action="store_true")
    ap.add_argument("--apply-check-rulings", action="store_true", help="apply the corrected check results of the overrides file (default: ignore them)")
    ap.add_argument("--apply-superseding-rulings", action="store_true", help="AWIG-REFOUND-T2C: apply the rows of the overrides file that replace a built-in treatment by a named ruling and show both (default: ignore them)")
    args = ap.parse_args(argv)
    try:
        res = build(args.q4, args.paths, args.q3, args.overrides, args.expect_a, args.expect_f, args.q3_without3, args.q3_without6, args.apply_check_rulings, args.apply_superseding_rulings)
        files = write_all(res, args.out)
    except Refusal as e:
        sys.stderr.write("REFUSED: %s\n" % e)
        return 2
    sys.stdout.write(files[OUT_C])
    unr = sum(1 for x in res.lines if x.treatment == "UNRULED")
    if args.require_ruled and unr:
        sys.stderr.write("UNRULED = %d, not zero\n" % unr)
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
