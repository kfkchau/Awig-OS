# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a script that reads the measured payload-field census and the measured
# call census and writes three plain tables: each old payload field and raw key path with its place in the new row form or its named reason for dropping, and each real operation
# ranked by measured weight with its one- or two-character mark). HOST ONLY: census files are read, scratch folders are written and removed; no pack, no world, no guest, no boot,
# no lock. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-REFOUND-W1 - THE GENERATOR BUILDS THE TWO PAPERS' EXHAUSTIVE TABLES FROM THE CENSUS WITH NO TRANSLATION RUN OVER A REAL ROW: tools/refound/papers_tables.py
(planning/exec/AWIG-REFOUND-W1-THE-GENERATOR-BUILDS-THE-TWO-PAPERS-EXHAUSTIVE-TABLES-FROM-THE-CENSUS-WITH-NO-TRANSLATION-RUN-OVER-A-REAL-ROW.md, plan sha256
41d45e143da9b4c18139dd71140421bfdf4f732e871977a2a9a296c8bc360b3b. The binding read for tests/suite_classes.py is the tool's path: tools/refound/papers_tables.py.)

HOST ONLY. The three census files of the call and field census (AWIG-REFOUND-C1) are only READ; every file a run writes goes to a scratch folder this module makes and removes by its
explicit path. Every expected value is written by hand from the plan or taken once by command and typed here (rule 16); the checks parse the GENERATED TEXT, not the tool's own objects.

  T0  static: the tool source holds no planning/ path, carries the provenance header and none of the working words the rename gate searches; each plant term occurs exactly once.
  T1  A2 (v) THE LAW: the tool imports only the standard library (read from its imports, not from src/), holds no pack or world file name, and the census inputs are byte-equal after a run.
  T2  A2 (i) COVERAGE: Appendix A holds exactly 359 entries and Appendix B exactly 737, each source line mapped exactly once; the count per treatment sums to the total and equals the typed counts.
  T3  A2 (ii) NO LOSS BY CONSTRUCTION: every entry treated as dropped or slot-carried names its probe fraction and none is dropped on a fraction under 100 percent.
  T4  A2 (iii) THE TOKEN APPENDIX: ranks 1 to 116 without a gap, exactly twenty one-character marks, none repeated, none holding a reserved mark, the cumulative share monotone and ending at one,
      every THIN mark recomputed here from the printed integers.
  T5  A2 (iv) DETERMINISM: two runs give equal bytes in every output.
  T6  THE OVERRIDES FILE and the GROUP LABEL: a ruling gives an UNRULED line its place, a group label prints a heading with its members once, a stale ruling or a ruling over a built-in
      treatment refuses, the first match wins.
  T7  THE COMMAND: exit 0 on a run, 2 on a refusal (nothing written), 3 when --require-ruled finds UNRULED above zero.
  T8  A2 (vi) PLANTS, each the live tool's source with ONE term changed (asserted to occur once), each run once on the real check before it was believed
      (planning/evidence/AWIG-REFOUND-W1-*/A2-vi-plants-first-run.txt): 1 a treatment rule removed, 2 a 99 percent derivation treated as dropped, 3 the rank sort reversed, 4 a mark drawn from
      a reserved separator, 5 an input line skipped.
"""
import ast
import csv
import hashlib
import importlib.util
import itertools
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TOOL_DIR = os.path.join(REPO, "tools", "refound")
TOOL = os.path.join(TOOL_DIR, "papers_tables.py")
OVERRIDES_SHIPPED = os.path.join(TOOL_DIR, "papers_overrides.tsv")
# C9-MAINT-71: the cases written before it (T0 to T16) are about the files the owner holds, so they run against the shipped overrides MINUS the one ruling this unit adds (O23). setUpModule
# replaces this name with a scratch copy of the shipped file cut before the marker comment of that ruling; the copy is pinned by hash below, so the cut removes nothing else.
OVERRIDES = OVERRIDES_SHIPPED
C1 = os.path.join(REPO, "planning", "evidence", "AWIG-REFOUND-C1-THE-CALL-CENSUS-THE-PAYLOAD-FIELD-CENSUS-AND-THE-PILOT-FIT-SPIKE")
Q4 = os.path.join(C1, "Q4.txt")
PATHS = os.path.join(C1, "commands", "q4-paths.tsv")
Q3 = os.path.join(C1, "commands", "q3-table.tsv")

# typed by hand from the unit's A0 census (taken by command before any edit)
Q4_SHA = "d00bf5e3befa75f32ed731b99dd9f2a2963069ac5558f4f7743534f11a693c37"
PATHS_SHA = "933aa28f6273da12f97e089c14caf75d35908d4d660767c20f7fdec118f16fcf"
Q3_SHA = "4fe2231c6dad71317dda34e5f8ba8aa413652e481dda08228f08263d46b14eff"
N_A, N_F, N_OPS = 359, 737, 116
TOTAL_STATIC, TOTAL_RUN = 3069, 3721
# the counts per treatment of the real census with NO overrides (taken once by command from the first run, typed)
COUNT_A = {"KEEP-PAYLOAD": 176, "KEEP-FINGERPRINT": 6, "SLOT-CARRIED": 8, "KEEP-UNPROBED": 1, "KEEP-EXCEPTIONS": 4, "RELATION-ROW": 7, "DROP-CONSTANT": 7, "DROP-RECOMPUTED": 6, "UNRULED": 144}
COUNT_B = {"KEEP-PAYLOAD": 478, "KEEP-FINGERPRINT": 59, "SLOT-CARRIED": 8, "KEEP-UNPROBED": 1, "KEEP-EXCEPTIONS": 4, "RELATION-ROW": 8, "DROP-CONSTANT": 7, "DROP-RECOMPUTED": 6, "UNRULED": 166}
# the counts with mtr's rulings applied (the shipped tools/refound/papers_overrides.tsv, board :8034), taken once by command and typed: UNRULED is ZERO
RULED_A = {"KEEP-PAYLOAD": 176, "KEEP-FINGERPRINT": 6, "SLOT-CARRIED": 8, "KEEP-UNPROBED": 1, "KEEP-EXCEPTIONS": 4, "RELATION-ROW": 7, "DROP-CONSTANT": 7, "DROP-RECOMPUTED": 6,
           "RULED-KEEP": 117, "RULED-DROP": 5, "RULED-SLOT": 10, "RULED-OTHER": 12}
RULED_B = {"KEEP-PAYLOAD": 478, "KEEP-FINGERPRINT": 59, "SLOT-CARRIED": 8, "KEEP-UNPROBED": 1, "KEEP-EXCEPTIONS": 4, "RELATION-ROW": 8, "DROP-CONSTANT": 7, "DROP-RECOMPUTED": 6,
           "RULED-KEEP": 139, "RULED-DROP": 5, "RULED-SLOT": 10, "RULED-OTHER": 12}
# the group headings mtr's rulings print in Appendix A, with the number of lines under each (the other 20 ruled lines sit in their action sections)
RULED_GROUPS = {
    "OPERATION DECLARATIONS KEPT IN THE OPERATION'S OWN ROW: the checks": 59,
    "OPERATION DECLARATIONS KEPT IN THE OPERATION'S OWN ROW: which parameter goes to which field of the row": 24,
    "OPERATION DECLARATIONS KEPT IN THE OPERATION'S OWN ROW: blob-homed and sealed parameters": 11,
    "RULE PAYLOADS THAT DECLARE A ROW'S SHAPE, KEPT AS THE RULE'S OWN PARAMETERS": 11,
    "RULE STRUCTURE THAT MOVES TO CONDITION ROWS": 8,
    "OPERATION DECLARATIONS KEPT IN THE OPERATION'S OWN ROW: derivation templates and the list of parameters that land in the payload": 6,
    "KEPT BECAUSE PRESENCE DIFFERS FROM ROW TO ROW": 3,
    "STATUS FIELDS: YOUR WORD": 2,
}
THIN_PAIRS = 90
TOP5 = ["WRITE-ACTIVITY", "OBSERVE-DEVICE", "GRANT-READ", "CONSUME", "CREATE-ACTOR"]
RESERVED_TYPED = [" ", ";", "-", "_", "!", ":", '"', "\\"]
OUT_A = "AWIG-REFOUND-PAPER-ONE-APPENDIX-A.md"
OUT_B = "AWIG-REFOUND-PAPER-ONE-APPENDIX-B.md"
OUT_T = "AWIG-REFOUND-PAPER-TWO-TOKEN-APPENDIX.md"
OUT_C = "COVERAGE.txt"

# AWIG C9-MAINT-70: the tables print a plain label where they used to print the tool's internal treatment token and rule name. The pairs are typed here by hand (not read from the tool), so a
# label that moves is a red case; table_rows maps a printed label back to the token the older cases were written against.
LABEL_TO_TOKEN = {
    "stays in the payload": "KEEP-PAYLOAD",
    "stays as a hash": "KEEP-FINGERPRINT",
    "carried by another field of the row": "SLOT-CARRIED",
    "stays, nothing shows another field carries it": "KEEP-UNPROBED",
    "dropped where its rule holds, kept on the rows that break the rule": "KEEP-EXCEPTIONS",
    "becomes a row linking two things": "RELATION-ROW",
    "dropped, its one value written once in the founding pack": "DROP-CONSTANT",
    "dropped and worked out again": "DROP-RECOMPUTED",
    "my ruling: stays": "RULED-KEEP",
    "my ruling: dropped": "RULED-DROP",
    "my ruling: carried by another field of the row": "RULED-SLOT",
    "my ruling: becomes a row linking two things": "RULED-RELATION",
    "my ruling: another way (the place sentence says how)": "RULED-OTHER",
    "no ruling yet": "UNRULED",
}
# C9-MAINT-70 follow-up: the token appendix's printed words for what used to print THIN, CLASS-FLIP and RANK-FLIP (typed by hand)
TOO_CLOSE = "too close to call"
LEN_CHANGES = "the token length changes"
RANK_CHANGES = "the rank changes"
RULE_LABEL_TO_TOKEN = {
    "built-in: class A stays": "R-A",
    "built-in: class B stays as a hash": "R-B",
    "built-in: carried by another field": "R-C-SLOT",
    "built-in: row linking two things": "R-C-REL",
    "built-in: the same in every row": "R-D-CONST",
    "built-in: worked out again": "R-D-PROBE",
    "-": "-",
}

SCRATCH = []                 # every scratch folder this module makes; removed by explicit path in tearDownModule
_N = itertools.count(1)


def scratch_dir():
    d = tempfile.mkdtemp(prefix="awigos-w1-test-")
    SCRATCH.append(d)
    return d


def tearDownModule():
    for d in SCRATCH:
        shutil.rmtree(d, ignore_errors=True)


def read(path):
    with open(path, "rb") as fh:
        return fh.read()


M71_MARK = "# C9-MAINT-71:"
# sha256 of the shipped overrides file as it stood before C9-MAINT-71 (taken by command at that unit's A0, typed): the file cut before M71_MARK must equal it byte for byte
OVERRIDES_BEFORE_M71_SHA = "ce072baf4d9451cbfb87e73673b0bce3730b544d678cd6acbb4bba4aa26f4c82"


def baseline_overrides():
    """a scratch copy of the shipped overrides cut before the C9-MAINT-71 marker comment: the 25 rulings the owner's appendices were generated from."""
    txt = read(OVERRIDES_SHIPPED)
    assert txt.count(M71_MARK.encode("utf-8")) == 1, "the marker comment of the C9-MAINT-71 ruling must occur once"
    cut = txt[:txt.index(M71_MARK.encode("utf-8"))]
    d = tempfile.mkdtemp(prefix="awigos-w1-test-")
    SCRATCH.append(d)
    p = os.path.join(d, "papers_overrides.tsv")
    with open(p, "wb") as fh:
        fh.write(cut)
    return p


T2C_MARK = "# AWIG-REFOUND-T2C:"
# sha256 of the shipped overrides file as it stood before AWIG-REFOUND-T2C added its seven rows (taken by command at that unit's A0, typed): it is the file the version 2 appendices were generated from
OVERRIDES_BEFORE_T2C_SHA = "6db02f6df653a2a4b24b7714490bae3d4e991e3f8a4b00d616cbe62b1d4fecf6"
_V2_OVERRIDES = []


def overrides_v2():
    """a scratch copy of the shipped overrides cut before the AWIG-REFOUND-T2C marker comment: the 26 rulings version 2 was generated from, pinned by hash."""
    if not _V2_OVERRIDES:
        txt = read(OVERRIDES_SHIPPED)
        assert txt.count(T2C_MARK.encode("utf-8")) == 1, "the marker comment of the AWIG-REFOUND-T2C rows must occur once"
        cut = txt[:txt.index(T2C_MARK.encode("utf-8"))]
        assert hashlib.sha256(cut).hexdigest() == OVERRIDES_BEFORE_T2C_SHA, "the file before the T2C marker is not the file version 2 was made from"
        d = tempfile.mkdtemp(prefix="awigos-w1-test-")
        SCRATCH.append(d)
        p = os.path.join(d, "papers_overrides.tsv")
        with open(p, "wb") as fh:
            fh.write(cut)
        _V2_OVERRIDES.append(p)
    return _V2_OVERRIDES[0]


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(data if isinstance(data, bytes) else data.encode("utf-8"))


def sha(path):
    return hashlib.sha256(read(path)).hexdigest()


def load_tool(folder):
    """Load papers_tables.py from FOLDER under a fresh module name, writing no bytecode."""
    spec = importlib.util.spec_from_file_location("w1_papers_tables_under_test_%d" % next(_N), os.path.join(folder, "papers_tables.py"))
    mod = importlib.util.module_from_spec(spec)
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = keep
    return mod


def gen(tool_dir, q4=Q4, paths=PATHS, q3=Q3, overrides=None, expect=(N_A, N_F)):
    """Run the tool from TOOL_DIR over the given census files; returns {output name: text} or None when the tool refuses or fails."""
    T = load_tool(tool_dir)
    out = scratch_dir()
    try:
        res = T.build(q4, paths, q3, overrides, expect[0] if expect else None, expect[1] if expect else None)
        T.write_all(res, out)
    except Exception:                   # a refusal, or a plant that makes the tool fail: either way there is no table
        return None
    return {n: read(os.path.join(out, n)).decode("utf-8") for n in (OUT_A, OUT_B, OUT_T, OUT_C)}


# ------------------------------------------------------------------------------------------------------------------------------ the checks (they read the GENERATED TEXT)

def cells(line):
    return [c.strip() for c in re.split(r"(?<!\\)\|", line)[1:-1]]


def unlabel(c, kind):
    """a row of Appendix A (kind "A") or B (kind "B") with its printed treatment label (and rule label) mapped back to the internal token; the position of every cell is unchanged."""
    c = list(c)
    i = 7 if kind == "A" else 9
    c[i] = LABEL_TO_TOKEN[c[i]]
    if kind == "A":
        c[12] = "OVERRIDE " + c[12][len("my ruling "):] if c[12].startswith("my ruling ") else RULE_LABEL_TO_TOKEN[c[12]]
    return c


def table_rows(text, first_cell_rx):
    rx = re.compile(first_cell_rx)
    rows = [cells(ln) for ln in text.split("\n") if ln.startswith("| ") and rx.fullmatch(cells(ln)[0] if cells(ln) else "")]
    if first_cell_rx in (r"A\d{3}", r"B\d{3}"):
        rows = [unlabel(c, first_cell_rx[0]) for c in rows]
    return rows


def q4_source(path=Q4):
    """the section A lines of Q4 by the test's own parse: (1-based line number, action, field)."""
    lines = read(path).decode("utf-8").split("\n")
    i_a = [i for i, ln in enumerate(lines) if ln.startswith("SECTION A.")][0]
    i_b = [i for i, ln in enumerate(lines) if ln.startswith("SECTION B.")][0]
    out = []
    for off, ln in enumerate(lines[i_a + 2:i_b]):
        if ln.strip():
            p = ln.split(" | ")
            out.append((i_a + 3 + off, p[0], p[1]))
    return out


def tsv_source(path=PATHS):
    rows = [ln for ln in read(path).decode("utf-8").split("\n") if ln.strip()][2:]
    return [tuple(r.split("\t")[:2]) for r in rows]


def field_rx(field):
    return re.compile("".join(".+" if m.startswith("<") else re.escape(m) for m in re.split(r"(<[^>]+>)", field)))


def check_i(files, src_a, src_b, count_a=None, count_b=None):
    """COVERAGE: every source line mapped exactly once; the counts per treatment sum and equal the typed ones. Returns a list of problems (empty = green)."""
    if files is None:
        return ["the tool refused or failed: there is no table"]
    probs = []
    A = table_rows(files[OUT_A], r"A\d{3}")
    B = table_rows(files[OUT_B], r"B\d{3}")
    if len(A) != len(src_a):
        probs.append("appendix A holds %d entries, the source has %d" % (len(A), len(src_a)))
    if len(B) != len(src_b):
        probs.append("appendix B holds %d entries, the source has %d" % (len(B), len(src_b)))
    if sorted((c[2], c[3]) for c in A) != sorted((a, f) for (_, a, f) in src_a):
        probs.append("appendix A's (action, field) multiset is not the source's")
    if sorted(int(c[1].split(":")[1]) for c in A) != sorted(n for (n, _, _) in src_a):
        probs.append("appendix A's Q4 line numbers are not the source's, each once")
    if sorted((c[2], c[3]) for c in B) != sorted(src_b):
        probs.append("appendix B's (action, path) multiset is not the source's")
    by_id = {c[0]: c for c in A}
    if len(by_id) != len(A):
        probs.append("an appendix A id is used twice")
    seen_a = set()
    for c in B:
        a = by_id.get(c[1])
        if a is None:
            probs.append("appendix B %s names the missing appendix A line %s" % (c[0], c[1]))
            continue
        seen_a.add(c[1])
        path = c[3][len("payload."):] if c[3].startswith("payload.") else c[3]
        if a[2] != c[2] or not field_rx(a[3]).fullmatch(path):
            probs.append("appendix B %s is not under the appendix A line %s that it names" % (c[0], c[1]))
        if a[7] != c[9]:
            probs.append("appendix B %s treatment %s differs from its appendix A line's %s" % (c[0], c[9], a[7]))
    if seen_a != set(by_id):
        probs.append("%d appendix A lines have no raw key path behind them" % len(set(by_id) - seen_a))
    for name, rows_, idx, count in (("A", A, 7, count_a), ("B", B, 9, count_b)):
        got = {}
        for c in rows_:
            got[c[idx]] = got.get(c[idx], 0) + 1
        if sum(got.values()) != len(rows_):
            probs.append("appendix %s counts do not sum" % name)
        if count is not None and got != count:
            probs.append("appendix %s counts per treatment %r differ from the typed %r" % (name, got, count))
    return probs


def check_ii(files):
    """NO LOSS: an entry treated as dropped or slot-carried names a probe fraction n/m with n == m; KEEP-EXCEPTIONS names n < m."""
    if files is None:
        return ["the tool refused or failed: there is no table"]
    probs = []
    for c in table_rows(files[OUT_A], r"A\d{3}"):
        t, probe = c[7], c[8]
        m = re.fullmatch(r"(\d+)/(\d+)", probe)
        if t in ("SLOT-CARRIED", "DROP-RECOMPUTED", "DROP-CONSTANT"):
            if not m:
                probs.append("%s %s %s is %s and names no probe fraction (%r)" % (c[0], c[2], c[3], t, probe))
            elif int(m.group(1)) != int(m.group(2)):
                probs.append("%s %s %s is %s on a fraction under 100 percent (%s)" % (c[0], c[2], c[3], t, probe))
        if t == "KEEP-EXCEPTIONS" and (not m or int(m.group(1)) >= int(m.group(2))):
            probs.append("%s %s %s is KEEP-EXCEPTIONS but its probe %r is not under 100 percent" % (c[0], c[2], c[3], probe))
    return probs


def check_iii(files, expect_ops=None, totals=(TOTAL_STATIC, TOTAL_RUN), top=None, thin_pairs=None):
    """THE TOKEN APPENDIX: ranks, marks, shares and THIN marks, recomputed from the printed integers."""
    if files is None:
        return ["the tool refused or failed: there is no table"]
    probs = []
    text = files[OUT_T]
    rows = table_rows(text.split("## 2. RULES")[0], r"\d+")
    if expect_ops is not None and len(rows) != expect_ops:
        probs.append("%d ranked operations, expected %d" % (len(rows), expect_ops))
    if [int(c[0]) for c in rows] != list(range(1, len(rows) + 1)):
        probs.append("ranks do not run 1 to N without a gap")
    marks = [c[1] for c in rows]
    ones = [m for m in marks if len(m) == 1]
    if len(ones) != 20:
        probs.append("%d one-character marks, expected exactly 20" % len(ones))
    if marks[:20] != ones:
        probs.append("the one-character marks are not the first twenty ranks")
    if len(set(marks)) != len(marks):
        probs.append("a mark is repeated")
    if any(len(m) > 2 for m in marks):
        probs.append("a mark is longer than two characters")
    for m in marks:
        if any(r in m for r in RESERVED_TYPED):
            probs.append("mark %r holds a reserved mark" % m)
    ts, tr = totals
    w = [(Fraction(int(c[4]), ts) + Fraction(int(c[5]), tr)) / 2 for c in rows]
    if any(w[i] < w[i + 1] for i in range(len(w) - 1)):
        probs.append("the weights are not non-increasing down the ranks")
    for i in range(len(rows) - 1):
        if w[i] == w[i + 1] and (-int(rows[i][4]), rows[i][2]) > (-int(rows[i + 1][4]), rows[i + 1][2]):
            probs.append("a tie at rank %d is not broken by static calls then name" % (i + 1))
    cum = [float(c[10]) for c in rows]
    if any(cum[i] > cum[i + 1] + 1e-9 for i in range(len(cum) - 1)):
        probs.append("the cumulative share is not monotone")
    if abs(cum[-1] - 1.0) > 1e-5:
        probs.append("the last cumulative share is %r, not one" % cum[-1])
    thin_n = 0
    for i, c in enumerate(rows):
        shown = c[12] == TOO_CLOSE
        if i + 1 < len(rows) and w[i] != 0:
            want = (w[i] - w[i + 1]) / w[i] < Fraction(1, 10)
        else:
            want = False
        thin_n += 1 if want else 0
        if shown != want:
            probs.append("rank %d THIN mark is %s, recomputed %s" % (i + 1, shown, want))
    if top is not None and [c[2] for c in rows[:len(top)]] != top:
        probs.append("the head of the ranking %r is not the typed %r" % ([c[2] for c in rows[:len(top)]], top))
    if thin_pairs is not None and thin_n != thin_pairs:
        probs.append("%d THIN pairs, typed %d" % (thin_n, thin_pairs))
    return probs


# ------------------------------------------------------------------------------------------------------------------------------ a small synthetic census (plant 2 and the command tests)

def synth(folder, probe=(99, 100), extra_lines=()):
    """Write a tiny Q4 / paths / q3 triple in the census formats: one class-D line with a probe fraction PROBE over a field present in every row, one class A, one class C relation end,
    and 22 pack operations so the token appendix has its twenty-first rank. Returns (q4, paths, q3)."""
    n, m = probe
    a_lines = [
        "X-ACT | name | 100/100 | 0/0 | str1 | 5/0 | 100/0 | D | W0:- | R0:- | 0 | equals the object tail, probe %d/%d" % (n, m),
        "X-ACT | note | 100/100 | 0/0 | str1 | 5/0 | 100/0 | A | W0:- | R0:- | 0 | content: prose",
        "X-ACT | peer | 100/100 | 0/0 | str1 | 5/0 | 100/0 | C | W0:- | R0:- | 0 | a relation end (the target slot)",
    ] + list(extra_lines)
    f_lines = [("X-ACT", "payload.name"), ("X-ACT", "payload.note"), ("X-ACT", "payload.peer")]
    q4 = ["Q4 SYNTHETIC", "", "SECTION A. ONE LINE PER SUB-FIELD (%d lines; %d raw key paths behind them)" % (len(a_lines), len(f_lines)),
          "action | field | pack rows | world rows | types | distinct pack/world | leaf bytes pack/world | class | writers(src) | readers(src) | test files naming it | reason"]
    q4 += a_lines + ["", "SECTION B. UNCLASSIFIED LINES: 0", "", "SECTION F. EVERY RAW KEY PATH, ONE LINE EACH (%d lines): action | path | ..." % len(f_lines)]
    tsv = ["PACK rows 100 ; WORLD rows 0 ; distinct (action,path) lines %d" % len(f_lines),
           "action\tpath\tpack_rows/of\tworld_rows/of\ttypes\tdistinct_vals_pack\tdistinct_vals_world\texample"]
    for a, p in f_lines:
        row = (a, p, "100/100", "-", "str100", "5", "-", '"v"')
        tsv.append("\t".join(row))
        q4.append(" | ".join(row))
    q3 = ["\t".join(("op", "class", "pack_row", "law_cited", "namespace", "static_calls", "src", "tools", "tests", "test_files", "run_rows_acts",
                     "run_rows_founding_replay", "dispatch_reachable", "static_share", "run_share", "combined_share", "parent_head", "grandparent_head"))]
    statics = [200 - 7 * i for i in range(22)]
    runs = [(30 - i) if i < 6 else 0 for i in range(22)]
    ts, tr = sum(statics), sum(runs)
    for i in range(22):
        ss, rs = Fraction(statics[i], ts), Fraction(runs[i], tr)
        q3.append("\t".join(("OP-%02d" % i, "PACK", str(i), "LAW-%d" % (i % 4), "NS", str(statics[i]), "1", "0", "0", "0", str(runs[i]), "0", "False",
                             "%.4f" % float(ss), "%.4f" % float(rs), "%.4f" % float((ss + rs) / 2), "None", "None")))
    paths = [os.path.join(folder, "Q4.txt"), os.path.join(folder, "q4-paths.tsv"), os.path.join(folder, "q3-table.tsv")]
    write(paths[0], "\n".join(q4) + "\n")
    write(paths[1], "\n".join(tsv) + "\n")
    write(paths[2], "\n".join(q3) + "\n")
    return tuple(paths)


# ------------------------------------------------------------------------------------------------------------------------------ the real run, once

REAL = {}


def setUpModule():
    global OVERRIDES
    OVERRIDES = baseline_overrides()
    REAL["files"] = gen(TOOL_DIR)
    REAL["src_a"] = q4_source()
    REAL["src_b"] = tsv_source()


class TestT0Static(unittest.TestCase):
    def test_the_census_inputs_are_the_ones_the_counts_were_typed_from(self):
        self.assertEqual(sha(Q4), Q4_SHA)
        self.assertEqual(sha(PATHS), PATHS_SHA)
        self.assertEqual(sha(Q3), Q3_SHA)

    def test_the_tool_carries_the_header_and_no_working_word_and_no_planning_path(self):
        src = read(TOOL).decode("utf-8")
        self.assertTrue(src.startswith("#!/usr/bin/env python3\n# Awig OS provenance"))
        self.assertIsNone(re.search(r"gov[-_]?os", src, re.I))
        self.assertNotIn("planning/", src)        # the release renderer refuses a tool that opens a planning/ path
        tst = read(os.path.join(HERE, os.path.basename(__file__))).decode("utf-8")
        self.assertIsNone(re.search(r"gov[-_]?os", tst, re.I))

    def test_each_plant_term_occurs_exactly_once(self):
        src = read(TOOL).decode("utf-8")
        for n, (old, _new) in PLANT_TERMS.items():
            self.assertEqual(src.count(old), 1, "plant %d term %r" % (n, old))


class TestT1TheLaw(unittest.TestCase):
    def test_the_tool_imports_only_the_standard_library(self):
        tree = ast.parse(read(TOOL).decode("utf-8"))
        mods = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                mods.update(a.name.split(".")[0] for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                mods.add((node.module or "").split(".")[0])
        self.assertEqual(sorted(mods), ["argparse", "csv", "fractions", "hashlib", "os", "re", "string", "sys"])

    def test_the_tool_names_no_pack_and_no_world_file(self):
        src = read(TOOL).decode("utf-8")
        for word in ("founding-pack", "rec.jsonl", "load_pack", "awigos", "translate", "rule_table", "subprocess", "json"):
            self.assertNotIn(word, src, word)

    def test_a_run_leaves_the_three_census_inputs_byte_equal(self):
        before = (sha(Q4), sha(PATHS), sha(Q3))
        self.assertIsNotNone(gen(TOOL_DIR))
        self.assertEqual((sha(Q4), sha(PATHS), sha(Q3)), before)


class TestT2Coverage(unittest.TestCase):
    def test_the_real_source_counts_are_the_plans(self):
        self.assertEqual(len(REAL["src_a"]), N_A)
        self.assertEqual(len(REAL["src_b"]), N_F)

    def test_coverage_is_green_on_the_real_census(self):
        self.assertEqual(check_i(REAL["files"], REAL["src_a"], REAL["src_b"], COUNT_A, COUNT_B), [])

    def test_the_counts_per_treatment_sum_to_the_totals(self):
        self.assertEqual(sum(COUNT_A.values()), N_A)
        self.assertEqual(sum(COUNT_B.values()), N_F)

    def test_three_hand_picked_lines_each_appear_once_with_the_treatment_their_rule_gives(self):
        A = table_rows(REAL["files"][OUT_A], r"A\d{3}")
        B = table_rows(REAL["files"][OUT_B], r"B\d{3}")
        want = [("CREATE-ACTOR", "role", "A", "KEEP-PAYLOAD", "-"),                # a class A line
                ("CREATE-OP", "rule_id", "C", "SLOT-CARRIED", "99/99"),            # a class C line carried by a slot, probe 99/99
                ("CREATE-OP", "name", "D", "DROP-RECOMPUTED", "99/99")]            # a class D line under a full probe
        for action, field, cls, treatment, probe in want:
            hit = [c for c in A if c[2] == action and c[3] == field]
            self.assertEqual(len(hit), 1, (action, field))
            self.assertEqual((hit[0][4], hit[0][7], hit[0][8]), (cls, treatment, probe))
            under = [c for c in B if c[1] == hit[0][0]]
            self.assertEqual(len(under), 1)
            self.assertEqual(under[0][9], treatment)

    def test_the_status_fields_and_the_pattern_row_and_row_shape_lines_are_unruled_by_design(self):
        A = table_rows(REAL["files"][OUT_A], r"A\d{3}")
        by = {(c[2], c[3]): c for c in A}
        for key in (("CREATE-RULE", "enforcement"), ("GRANT", "enforcement"), ("CREATE-RULE", "scope")):
            self.assertEqual(by[key][7], "UNRULED", key)
        stems = {"condition structure; design/76 7.2/7.4 moves conditions to pattern rows INFERRED": 59,
                 "declares a row's shape (field names): structure, not content (design/76 10)": 11}
        for stem, n in stems.items():
            got = [c for c in A if c[11] == stem]
            self.assertEqual(len(got), n, stem)
            self.assertTrue(all(c[7] == "UNRULED" for c in got), stem)

    def test_the_first_line_of_each_output_states_the_limit(self):
        for name in (OUT_A, OUT_B, OUT_T):
            first = REAL["files"][name].split("\n")[0]
            self.assertIn("LIMIT: counts are at least these (the counting script's lower bounds) and the class letters are the counting script's reading", first)
            self.assertEqual(REAL["files"][name].split("\n")[1], "<!-- doc: class=REVIEW-PAPER-APPENDIX status=GENERATED verified=2026-10-24 -->")


class TestT3NoLoss(unittest.TestCase):
    def test_no_entry_is_dropped_on_a_fraction_under_100_percent(self):
        self.assertEqual(check_ii(REAL["files"]), [])

    def test_the_dropping_treatments_are_present_and_named(self):
        A = table_rows(REAL["files"][OUT_A], r"A\d{3}")
        n = sum(1 for c in A if c[7] in ("SLOT-CARRIED", "DROP-RECOMPUTED", "DROP-CONSTANT"))
        self.assertEqual(n, COUNT_A["SLOT-CARRIED"] + COUNT_A["DROP-RECOMPUTED"] + COUNT_A["DROP-CONSTANT"])
        self.assertGreater(n, 0)
        # the lines whose probe is under 100 percent are KEPT for the exception rows, never dropped
        kept = {(c[2], c[3]): c[8] for c in A if c[7] == "KEEP-EXCEPTIONS"}
        self.assertEqual(kept[("CREATE-OP", "text")], "67/99")
        self.assertEqual(kept[("CREATE-INFO", "name")], "28/31")
        self.assertEqual(kept[("CREATE-OP", "definition.structural_params")], "93/94")

    def test_a_probe_that_is_full_but_a_field_that_is_not_present_in_every_row_is_not_dropped(self):
        A = table_rows(REAL["files"][OUT_A], r"A\d{3}")
        by = {(c[2], c[3]): c for c in A}
        for key in (("CREATE-VIEW", "when"), ("CREATE-VIEW", "then")):        # probe 35/35, present in 35 of 42 rows
            self.assertEqual(by[key][7], "UNRULED")
            self.assertIn("presence is information", by[key][9])


class TestT4TheTokenAppendix(unittest.TestCase):
    def test_the_checks_are_green_on_the_real_census(self):
        self.assertEqual(check_iii(REAL["files"], N_OPS, top=TOP5, thin_pairs=THIN_PAIRS), [])

    def test_the_ranked_set_is_the_pack_and_the_native_operations_and_not_the_test_probes(self):
        text = REAL["files"][OUT_T]
        self.assertIn("The 116 real operations: the 99 the founding pack declares (class PACK) and the 17 native ones the code writes (class NATIVE). The 133 other names", text)
        names = [c[2] for c in table_rows(text.split("## 2. RULES")[0], r"\d+")]
        for probe in ("SPEND", "FROB", "NO-SUCH-OP"):
            self.assertNotIn(probe, names)

    def test_the_boundary_between_rank_20_and_rank_21_is_stated_and_recomputed(self):
        text = REAL["files"][OUT_T]
        rows = table_rows(text.split("## 2. RULES")[0], r"\d+")
        w = [(Fraction(int(c[4]), TOTAL_STATIC) + Fraction(int(c[5]), TOTAL_RUN)) / 2 for c in rows]
        thin = (w[19] - w[20]) / w[19] < Fraction(1, 10)
        self.assertTrue(thin)                      # typed from the first run: MEM-GRANT against VERIFY-ACCOUNT
        self.assertIn("BOUNDARY. Rank 20 (MEM-GRANT, mark j) to rank 21 (VERIFY-ACCOUNT, mark 00)", text)
        self.assertIn("falls inside a pair too close to call", text)

    def test_rules_streams_and_ontology_are_stated_and_the_unknowns_are_printed_as_unknown(self):
        text = REAL["files"][OUT_T]
        self.assertIn("Stream marks: UNKNOWN", text)
        self.assertIn("Marks: UNKNOWN. The ontological terms are not in the old record", text)
        rules = table_rows(text.split("## 2. RULES")[1].split("## 3.")[0], r"\d+")
        self.assertEqual(rules[0][1:3], ["CAP-IS-LAW", "21"])
        marks = [c[1] for c in table_rows(text.split("## 2. RULES")[0], r"\d+")] + [c[4] for c in rules]
        self.assertEqual(len(set(marks)), len(marks))        # one identifier space: no mark repeats across operations and rules

    def test_a_sort_that_is_not_by_weight_is_caught_by_the_check(self):
        # the check can fail: feed it the real table with ranks 1 and 2 swapped in the text
        t = REAL["files"][OUT_T]
        lines = t.split("\n")
        i = [k for k, ln in enumerate(lines) if ln.startswith("| 1 | ")][0]
        lines[i], lines[i + 1] = lines[i + 1], lines[i]
        self.assertNotEqual(check_iii(dict(REAL["files"], **{OUT_T: "\n".join(lines)}), N_OPS), [])


class TestT5Determinism(unittest.TestCase):
    def test_two_runs_give_equal_bytes_in_every_output(self):
        a, b = gen(TOOL_DIR), gen(TOOL_DIR)
        self.assertIsNotNone(a)
        for name in (OUT_A, OUT_B, OUT_T, OUT_C):
            self.assertEqual(a[name].encode("utf-8"), b[name].encode("utf-8"), name)
            self.assertEqual(a[name], REAL["files"][name], name)


class TestT6Overrides(unittest.TestCase):
    def over(self, body):
        d = scratch_dir()
        p = os.path.join(d, "ov.tsv")
        write(p, body)
        return p

    def test_the_shipped_overrides_file_rules_every_line_and_prints_its_group_headings(self):
        # mtr's rulings (board :8034): UNRULED is ZERO, the counts are the typed ones, the status-field group prints a heading of its own with its two lines
        files = gen(TOOL_DIR, overrides=OVERRIDES)
        self.assertIsNotNone(files)
        self.assertEqual(check_i(files, REAL["src_a"], REAL["src_b"], RULED_A, RULED_B), [])
        self.assertEqual(check_ii(files), [])
        a = files[OUT_A]
        self.assertIn("No ruling yet: 0 (none: every line is ruled)", a)
        self.assertEqual(sum(1 for c in table_rows(a, r"A\d{3}") if c[7] == "UNRULED"), 0)
        self.assertEqual(table_rows(a.split("## OPEN")[1].split("\n## ")[0], r"A\d{3}"), [])
        heads = [h[len("## GROUP - "):] for h in re.findall(r"^## GROUP - .*$", a, re.M)]
        self.assertEqual(len(heads), len(RULED_GROUPS))
        for stem, n in RULED_GROUPS.items():
            hit = [h for h in heads if h.startswith(stem)]
            self.assertEqual(len(hit), 1, stem)
            body = a.split("## GROUP - " + hit[0])[1].split("\n## ")[0]
            self.assertEqual(len(table_rows(body, r"A\d{3}")), n, stem)
        status = a.split("## GROUP - STATUS FIELDS: YOUR WORD")[1].split("\n## ")[0]
        self.assertEqual(sorted(c[2:4] for c in table_rows(status, r"A\d{3}")), [["CREATE-RULE", "enforcement"], ["GRANT", "enforcement"]])

    def test_a_ruling_gives_a_line_its_place_and_a_group_label_prints_its_own_heading_once(self):
        p = self.over("S1\tCREATE-RULE\tenforcement\tD\t*\tRULED-OTHER\tcomputed from events, not stored\tSTATUS FIELDS\tthe owner's word on status\n"
                      "S2\tGRANT\tenforcement\t*\t*\tRULED-OTHER\tcomputed from events, not stored\tSTATUS FIELDS\tthe owner's word on status\n")
        files = gen(TOOL_DIR, overrides=p)
        self.assertEqual(check_i(files, REAL["src_a"], REAL["src_b"]), [])
        a = files[OUT_A]
        self.assertEqual(a.count("## GROUP - STATUS FIELDS"), 1)
        group = a.split("## GROUP - STATUS FIELDS")[1].split("\n## ")[0]
        self.assertEqual(len(table_rows(group, r"A\d{3}")), 2)
        rows = table_rows(a, r"A\d{3}")
        self.assertEqual(sum(1 for c in rows if c[7] == "UNRULED"), COUNT_A["UNRULED"] - 2)
        self.assertEqual(len([c for c in rows if c[2:4] in (["CREATE-RULE", "enforcement"], ["GRANT", "enforcement"])]), 2)
        self.assertIn("No ruling yet: %d" % (COUNT_A["UNRULED"] - 2), a)
        self.assertEqual(check_ii(files), [])

    def test_a_group_only_line_keeps_the_line_unruled_and_moves_it_under_the_heading(self):
        p = self.over("G1\t*\t.*\t*\tmoves conditions to pattern rows\t-\t-\tPATTERN-ROW STRUCTURE\t-\n")
        files = gen(TOOL_DIR, overrides=p)
        a = files[OUT_A]
        group = a.split("## GROUP - PATTERN-ROW STRUCTURE")[1].split("\n## ")[0]
        members = table_rows(group, r"A\d{3}")
        self.assertEqual(len(members), 59)
        self.assertTrue(all(c[7] == "UNRULED" for c in members))
        self.assertEqual(sum(1 for c in table_rows(a, r"A\d{3}") if c[7] == "UNRULED"), COUNT_A["UNRULED"])
        self.assertEqual(check_i(files, REAL["src_a"], REAL["src_b"]), [])

    def test_the_first_matching_line_applies(self):
        p = self.over("F1\tGRANT\tenforcement\t*\t*\tRULED-KEEP\tkept\tFIRST\tbasis one\n"
                      "F2\tGRANT\t.*\t*\t*\t-\t-\tSECOND\t-\n"
                      "F3\tCREATE-RULE\tenforcement\t*\t*\tRULED-DROP\tdropped\t-\tbasis three\n")
        a = gen(TOOL_DIR, overrides=p)[OUT_A]
        row = [c for c in table_rows(a, r"A\d{3}") if c[2:4] == ["GRANT", "enforcement"]][0]
        self.assertEqual(row[7], "RULED-KEEP")
        first = a.split("## GROUP - FIRST")[1].split("\n## ")[0]
        second = a.split("## GROUP - SECOND")[1].split("\n## ")[0]
        self.assertEqual([c[3] for c in table_rows(first, r"A\d{3}")], ["enforcement"])
        self.assertNotIn("enforcement", [c[3] for c in table_rows(second, r"A\d{3}")])
        self.assertGreater(len(table_rows(second, r"A\d{3}")), 0)

    def test_refusals(self):
        bad = {
            "stale": "Z1\tNO-SUCH-ACTION\t.*\t*\t*\tRULED-OTHER\tp\t-\tb\n",
            "over a built-in treatment": "Z2\tCREATE-ACTOR\trole\t*\t*\tRULED-OTHER\tp\t-\tb\n",
            "unknown treatment": "Z3\tGRANT\tenforcement\t*\t*\tINVENTED\tp\t-\tb\n",
            "eight fields": "Z4\tGRANT\tenforcement\t*\t*\tRULED-OTHER\tp\t-\n",
            "a ruling without a basis": "Z5\tGRANT\tenforcement\t*\t*\tRULED-OTHER\tp\t-\t-\n",
            "a dash with no group": "Z6\tGRANT\tenforcement\t*\t*\t-\t-\t-\t-\n",
            "a duplicate id": "Z7\tGRANT\tenforcement\t*\t*\tRULED-OTHER\tp\t-\tb\nZ7\tCREATE-RULE\tenforcement\t*\t*\tRULED-OTHER\tp\t-\tb\n",
            "a regex that does not compile": "Z8\tGRANT\t(\t*\t*\tRULED-OTHER\tp\t-\tb\n",
        }
        for why, body in bad.items():
            self.assertIsNone(gen(TOOL_DIR, overrides=self.over(body)), why)

    def test_comments_and_blank_lines_are_ignored(self):
        self.assertIsNotNone(gen(TOOL_DIR, overrides=self.over("# a comment\n\n#another\n")))


class TestT7TheCommand(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, "-B", TOOL] + list(args), capture_output=True, timeout=120)

    def test_exit_0_writes_the_four_files_and_prints_the_coverage(self):
        out = os.path.join(scratch_dir(), "o")
        r = self.run_cli("--q4", Q4, "--paths", PATHS, "--q3", Q3, "--out", out, "--expect-a", "359", "--expect-f", "737")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(sorted(os.listdir(out)), sorted([OUT_A, OUT_B, OUT_T, OUT_C]))
        self.assertIn(b"UNRULED = ", r.stdout)

    def test_exit_2_on_a_refusal_and_nothing_is_written(self):
        out = os.path.join(scratch_dir(), "o")
        r = self.run_cli("--q4", Q4, "--paths", PATHS, "--q3", Q3, "--out", out, "--expect-a", "358")
        self.assertEqual(r.returncode, 2)
        self.assertFalse(os.path.exists(out))
        self.assertIn(b"REFUSED", r.stderr)

    def test_exit_3_when_require_ruled_finds_unruled_above_zero(self):
        out = os.path.join(scratch_dir(), "o")
        r = self.run_cli("--q4", Q4, "--paths", PATHS, "--q3", Q3, "--out", out, "--require-ruled")
        self.assertEqual(r.returncode, 3)
        self.assertTrue(os.path.exists(os.path.join(out, OUT_A)))

    def test_exit_0_under_require_ruled_with_the_shipped_overrides_on_the_real_census(self):
        out = os.path.join(scratch_dir(), "o")
        r = self.run_cli("--q4", Q4, "--paths", PATHS, "--q3", Q3, "--overrides", OVERRIDES, "--out", out, "--expect-a", "359", "--expect-f", "737", "--require-ruled")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(b"UNRULED = 0", r.stdout)

    def test_exit_0_under_require_ruled_when_every_line_is_ruled(self):
        d = scratch_dir()
        q4, paths, q3 = synth(d, probe=(100, 100))
        out = os.path.join(d, "o")
        r = self.run_cli("--q4", q4, "--paths", paths, "--q3", q3, "--out", out, "--require-ruled")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(b"UNRULED = 0", r.stdout)

    def test_the_tool_writes_nothing_beside_the_out_folder(self):
        d = scratch_dir()
        out = os.path.join(d, "o")
        before = sorted(os.listdir(C1))
        self.run_cli("--q4", Q4, "--paths", PATHS, "--q3", Q3, "--out", out)
        self.assertEqual(sorted(os.listdir(C1)), before)
        self.assertEqual(sorted(os.listdir(d)), ["o"])


# ------------------------------------------------------------------------------------------------------------------------------ the plants

PLANT_TERMS = {
    1: ("REL_STEM = r'relation end'", "REL_STEM = r'relation endZZ'"),
    2: ("return n == m", "return n * 100 >= m * 99"),
    3: ("ranked.sort(key=lambda o: (-o.w, -o.static, o.name))", "ranked.sort(key=lambda o: (o.w, o.static, o.name))"),
    4: ("ALPHABET = [c for c in BASE if c not in RESERVED]", "ALPHABET = [\";\"] + [c for c in BASE if c not in RESERVED]"),
    5: ("for off, ln in enumerate(lines[i_a + 2:i_b]):", "for off, ln in enumerate(lines[i_a + 3:i_b]):"),
}


def plant_copy(n):
    """a scratch folder holding the live tool's source with ONE term changed (asserted to occur once)."""
    folder = scratch_dir()
    src = read(TOOL).decode("utf-8")
    old, new = PLANT_TERMS[n]
    assert src.count(old) == 1, "plant %d term occurs %d times" % (n, src.count(old))
    write(os.path.join(folder, "papers_tables.py"), src.replace(old, new))
    return folder


def plant_outcomes():
    """[(n, name of the check that must red, live problems, plant problems)] - each plant against the check the plan names; used by the tests and by the first-run log."""
    out = []
    sa, sb = q4_source(), tsv_source()
    # 1 a treatment rule removed -> UNRULED above the typed count -> (i) reds
    out.append((1, "A2 (i) coverage with UNRULED = 0", check_i(gen(TOOL_DIR, overrides=OVERRIDES), sa, sb, RULED_A, RULED_B),
                check_i(gen(plant_copy(1), overrides=OVERRIDES), sa, sb, RULED_A, RULED_B)))
    # 2 a 99 percent derivation treated as dropped -> (ii) reds; the real census has no 99 percent line, so the synthetic one carries it
    d = scratch_dir()
    q4, paths, q3 = synth(d, probe=(99, 100))
    out.append((2, "A2 (ii) no loss", check_ii(gen(TOOL_DIR, q4, paths, q3, expect=None)), check_ii(gen(plant_copy(2), q4, paths, q3, expect=None))))
    # 3 the rank sort reversed -> (iii) reds
    out.append((3, "A2 (iii) token appendix", check_iii(gen(TOOL_DIR), N_OPS, top=TOP5, thin_pairs=THIN_PAIRS), check_iii(gen(plant_copy(3)), N_OPS, top=TOP5, thin_pairs=THIN_PAIRS)))
    # 4 a mark drawn from a reserved separator -> (iii) reds
    out.append((4, "A2 (iii) token appendix", check_iii(gen(TOOL_DIR), N_OPS, top=TOP5, thin_pairs=THIN_PAIRS), check_iii(gen(plant_copy(4)), N_OPS, top=TOP5, thin_pairs=THIN_PAIRS)))
    # 5 an input line skipped -> (i) reds
    out.append((5, "A2 (i) coverage with UNRULED = 0", check_i(gen(TOOL_DIR, overrides=OVERRIDES), sa, sb, RULED_A, RULED_B),
                check_i(gen(plant_copy(5), overrides=OVERRIDES), sa, sb, RULED_A, RULED_B)))
    return out


class TestT8Plants(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = {n: (name, live, planted) for (n, name, live, planted) in plant_outcomes()}

    def test_each_live_check_is_empty_and_each_plants_check_is_not(self):
        self.assertEqual(sorted(self.out), [1, 2, 3, 4, 5])
        for n, (name, live, planted) in sorted(self.out.items()):
            self.assertEqual(live, [], "live check %s (plant %d) is not green: %r" % (name, n, live))
            self.assertNotEqual(planted, [], "plant %d does not red %s" % (n, name))

    def test_plant_1_leaves_unruled_above_the_typed_count(self):
        files = gen(plant_copy(1), overrides=OVERRIDES)
        n = sum(1 for c in table_rows(files[OUT_A], r"A\d{3}") if c[7] == "UNRULED")
        self.assertEqual(n, COUNT_A["RELATION-ROW"])                    # from zero to the seven relation-end lines

    def test_plant_2_drops_a_99_percent_line(self):
        d = scratch_dir()
        q4, paths, q3 = synth(d, probe=(99, 100))
        live = {(c[2], c[3]): c[7] for c in table_rows(gen(TOOL_DIR, q4, paths, q3, expect=None)[OUT_A], r"A\d{3}")}
        planted = {(c[2], c[3]): c[7] for c in table_rows(gen(plant_copy(2), q4, paths, q3, expect=None)[OUT_A], r"A\d{3}")}
        self.assertEqual(live[("X-ACT", "name")], "KEEP-EXCEPTIONS")
        self.assertEqual(planted[("X-ACT", "name")], "DROP-RECOMPUTED")

    def test_plant_4_puts_a_reserved_mark_in_the_first_rank(self):
        rows = table_rows(gen(plant_copy(4))[OUT_T].split("## 2. RULES")[0], r"\d+")
        self.assertEqual(rows[0][1], ";")

    def test_plant_5_makes_the_tool_refuse(self):
        self.assertIsNone(gen(plant_copy(5), overrides=OVERRIDES))

    def test_the_synthetic_census_is_a_fair_live_case(self):
        d = scratch_dir()
        q4, paths, q3 = synth(d, probe=(100, 100))
        files = gen(TOOL_DIR, q4, paths, q3, expect=None)
        by = {(c[2], c[3]): c[7] for c in table_rows(files[OUT_A], r"A\d{3}")}
        self.assertEqual(by, {("X-ACT", "name"): "DROP-RECOMPUTED", ("X-ACT", "note"): "KEEP-PAYLOAD", ("X-ACT", "peer"): "RELATION-ROW"})
        self.assertEqual(check_ii(files), [])
        self.assertEqual(check_iii(files, 22, totals=(sum(200 - 7 * i for i in range(22)), sum((30 - i) if i < 6 else 0 for i in range(22)))), [])



# ============================================================================================================================== W2: THE TOKEN APPENDIX PRINTS THE RANKING THREE WAYS
# AWIG-REFOUND-W2 (planning/exec/AWIG-REFOUND-W2-THE-TOKEN-APPENDIX-PRINTS-THE-RANKING-THREE-WAYS-AND-MARKS-EVERY-OPERATION-WHOSE-MARK-OR-RANK-FLIPS.md, plan sha256
# 8cd2ccd7b77ac9c87652e710924eb3a496ecd623122250b4c9d8537f572dfd55). New cases only; the one-table cases above are unchanged and still run on the one-table path.
#   T9   the three real weight tables hold the same names; the real trio prints no CLASS-FLIP and 57 RANK-FLIPs, recounted here from the three tables by this module's own sort
#   T10  A2 (i) three copies of the filed table: no flip, and every other column equal to the one-table appendix
#   T11  A2 (ii) a crafted trio of 22 operations (the least that has a rank 21): one pair trades places across the cut, one pair trades places inside the first twenty, and a tie of equal
#        weight whose static calls and names disagree; a second crafted trio holds an operation of zero weight under both further tables
#   T12  A2 (iv) a table with an operation missing refuses by name; a lone further table refuses; the command's exit codes
#   T13  A2 (v) determinism; A2 (vi) the four plants of this plan, each run once on the real check before it was believed

C2 = os.path.join(REPO, "planning", "evidence", "AWIG-REFOUND-C2-THE-CALL-CENSUS-AGAIN-WITH-THE-FULL-SWEEP-LOGS-LEFT-OUT-SO-NO-SINGLE-MARK-RESTS-ON-ONE-PRINTING-TEST-SPIKE")
Q3_W3 = os.path.join(C2, "q3-table-without3.tsv")
Q3_W6 = os.path.join(C2, "q3-table-without6.tsv")
Q3_W3_SHA = "aad8131768cddf41b51121d9a9f89fb870b6e190bf8c7e3584d90295a425ba52"          # typed from the unit's A0 census
Q3_W6_SHA = "95d64263b818859e30417b87c292380e3338f4074bac69bd2dda93100c924f71"
N_ALL_NAMES = 249
RANK_DIFF_W3, RANK_DIFF_W6 = 44, 57            # operations whose rank differs from the filed one (A0 iv, by the one-file script)
REAL_CLASS_FLIPS, REAL_RANK_FLIPS = 0, 57      # the real trio (A2 iii, by the separate recount)
REAL_CUT_RATIOS = ["0.9760", "0.9824", "0.9945"]   # rank 20 to 21, FILED, WITHOUT 3, WITHOUT 6 (MEM-GRANT against VERIFY-ACCOUNT each time)
Q3_HEAD = ("op", "class", "pack_row", "law_cited", "namespace", "static_calls", "src", "tools", "tests", "test_files", "run_rows_acts",
           "run_rows_founding_replay", "dispatch_reachable", "static_share", "run_share", "combined_share", "parent_head", "grandparent_head")
ONE_CHARACTERS = 20


def run3(tool_dir, q4=Q4, paths=PATHS, q3=Q3, w3=Q3_W3, w6=Q3_W6, overrides=None, expect=(N_A, N_F), rulings=False, supersede=None):
    """Run the tool with the two further tables (RULINGS: the switch for the corrected check results; SUPERSEDE: the second switch, AWIG-REFOUND-T2C - None leaves it at the tool's default, the call as it was before that unit);
    returns (files, None) or (None, the refusal text)."""
    T = load_tool(tool_dir)
    out = scratch_dir()
    try:
        extra = () if supersede is None else (supersede,)
        res = T.build(q4, paths, q3, overrides, expect[0] if expect else None, expect[1] if expect else None, w3, w6, rulings, *extra)
        T.write_all(res, out)
    except T.Refusal as e:
        return None, str(e)
    except Exception as e:                    # a plant that makes the tool fail
        return None, "FAILED: %r" % (e,)
    return {n: read(os.path.join(out, n)).decode("utf-8") for n in (OUT_A, OUT_B, OUT_T, OUT_C)}, None


def own_rank(path):
    """this module's own ranking of one weight table: PACK and NATIVE rows by combined weight (exact fractions from the columns), then static calls, then name -> {name: rank}."""
    rows = list(csv.DictReader(read(path).decode("utf-8").split("\n"), delimiter="\t"))
    ts = sum(int(r["static_calls"]) for r in rows)
    tr = sum(int(r["run_rows_acts"]) for r in rows)
    ops = [(r["op"], (Fraction(int(r["static_calls"]), ts) + Fraction(int(r["run_rows_acts"]), tr)) / 2, int(r["static_calls"])) for r in rows if r["class"] in ("PACK", "NATIVE")]
    ops.sort(key=lambda x: (-x[1], -x[2], x[0]))
    return dict((o[0], i + 1) for i, o in enumerate(ops))


def three_rows(text):
    body = text.split("## 2. RULES")[0].split("## 1. OPERATIONS")[1]
    return [c for c in (cells(ln) for ln in body.split("\n") if ln.startswith("| ")) if c and re.fullmatch(r"\d+", c[0])]


def check_flips(files, tables, class_n=None, rank_n=None, class_names=None, rank_names=None):
    """A2 (iii): the three ranks, both marks and the header counts of every row, recounted from the three weight tables. Returns the problems (empty = green)."""
    if files is None:
        return ["the tool refused or failed: there is no table"]
    probs = []
    rk = [own_rank(t) for t in tables]
    text = files[OUT_T]
    rows = three_rows(text)
    if sorted(c[2] for c in rows) != sorted(rk[0]):
        probs.append("the ranked names are not the tables'")
    cf, rf = [], []
    for c in rows:
        if len(c) != 17:
            probs.append("a row holds %d cells, expected 17" % len(c))
            continue
        want = tuple(r[c[2]] for r in rk)
        if (int(c[0]), int(c[13]), int(c[14])) != want:
            probs.append("%s ranks %r are not the recount %r" % (c[2], (c[0], c[13], c[14]), want))
        wc = len(set(r <= ONE_CHARACTERS for r in want)) > 1
        wr = len(set(want)) > 1
        if (c[15] == LEN_CHANGES) != wc:
            probs.append("%s CLASS-FLIP mark is %r, recount %s" % (c[2], c[15], wc))
        if (c[16] == RANK_CHANGES) != wr:
            probs.append("%s RANK-FLIP mark is %r, recount %s" % (c[2], c[16], wr))
        if c[15] == LEN_CHANGES:
            cf.append(c[2])
        if c[16] == RANK_CHANGES:
            rf.append(c[2])
    m = re.search(r"COUNTS\. The token length changes: (\d+) of (\d+) operations\. The rank changes: (\d+) of (\d+) operations\.", text)
    if not m or (int(m.group(1)), int(m.group(3))) != (len(cf), len(rf)):
        probs.append("the header counts %r are not the marks' (%d, %d)" % (m and m.groups(), len(cf), len(rf)))
    if class_n is not None and len(cf) != class_n:
        probs.append("%d CLASS-FLIPs, expected %d" % (len(cf), class_n))
    if rank_n is not None and len(rf) != rank_n:
        probs.append("%d RANK-FLIPs, expected %d" % (len(rf), rank_n))
    if class_names is not None and sorted(cf) != sorted(class_names):
        probs.append("CLASS-FLIP on %r, expected %r" % (sorted(cf), sorted(class_names)))
    if rank_names is not None and sorted(rf) != sorted(rank_names):
        probs.append("RANK-FLIP on %r, expected %r" % (sorted(rf), sorted(rank_names)))
    return probs


# ------------------------------------------------------------------------------------------------------------------------------ the crafted trios

CT_TS, CT_TR = 2000, 200               # column totals of every crafted table; with these a row's weight is proportional to static + 10 x run, so a tie is an equation in whole numbers


def crafted_ops(table, zero=False):
    """the 22 operations OP-00..OP-21 as [name, static, run] for table 1, 2 or 3. Weights descend by 5 from OP-00; static calls are the same in the three tables, only the run column moves:
    table 2: OP-20 gains one run row and so passes OP-19 (they trade ranks 20 and 21: a flip across the cut); table 3: OP-03 gains one and so passes OP-02 (a flip inside the first twenty).
    OP-10 and OP-11 tie exactly in weight in every table while OP-11 has more static calls and the later name loses: static calls decide, not names.
    With ZERO set the two moves above are left out and a further operation ZR has no static call and 30 run rows in table 1 and none in tables 2 and 3."""
    ops = []
    for k in range(22):
        score = 140 - 5 * k
        ops.append(["OP-%02d" % k, 20 + score % 10, score // 10 - 2])
    ops[11][1] = 30
    if zero:
        ops.append(["ZR", 0, 30 if table == 1 else 0])
    else:
        if table == 2:
            ops[20][2] += 1
        if table == 3:
            ops[3][2] += 1
    return ops


def write_crafted_q3(path, ops):
    """a weight table of the census format: PACK rows for OPS, one OTHER filler row that tops the column totals up to CT_TS and CT_TR (so the weights are exactly proportional to static + 10 run)."""
    fill_s = CT_TS - sum(o[1] for o in ops)
    fill_r = CT_TR - sum(o[2] for o in ops)
    assert fill_s >= 0 and fill_r >= 0, (fill_s, fill_r)
    lines = ["\t".join(Q3_HEAD)]
    for i, (name, st, ru) in enumerate(ops + [["FILL-OTHER", fill_s, fill_r]]):
        cls = "OTHER" if name == "FILL-OTHER" else "PACK"
        ss, rs = Fraction(st, CT_TS), Fraction(ru, CT_TR)
        lines.append("\t".join((name, cls, str(i), "LAW-%d" % (i % 4), "NS", str(st), "1", "0", "0", "0", str(ru), "0", "False", "%.4f" % float(ss), "%.4f" % float(rs),
                                "%.4f" % float((ss + rs) / 2), "None", "None")))
    write(path, "\n".join(lines) + "\n")


def crafted_trio(zero=False):
    d = scratch_dir()
    q4, paths, _ = synth(d)
    tabs = []
    for t in (1, 2, 3):
        p = os.path.join(d, "t%d.tsv" % t)
        write_crafted_q3(p, crafted_ops(t, zero))
        tabs.append(p)
    return q4, paths, tabs


def gen_crafted(tool_dir, zero=False):
    q4, paths, tabs = crafted_trio(zero)
    files, why = run3(tool_dir, q4, paths, tabs[0], tabs[1], tabs[2], expect=None)
    return files, tabs


CRAFTED_CLASS = ["OP-19", "OP-20"]                       # the pair that trades ranks 20 and 21 under table 2
CRAFTED_RANK = ["OP-02", "OP-03", "OP-19", "OP-20"]      # and the pair that trades ranks 3 and 4 under table 3


class TestT9TheRealTrio(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files, cls.why = run3(TOOL_DIR, overrides=OVERRIDES)

    def test_the_two_further_tables_are_the_ones_the_counts_were_typed_from(self):
        self.assertEqual(sha(Q3_W3), Q3_W3_SHA)
        self.assertEqual(sha(Q3_W6), Q3_W6_SHA)

    def test_the_three_tables_hold_the_same_names_and_the_ranks_differ_as_counted_at_the_a0(self):
        names = [set(r["op"] for r in csv.DictReader(read(p).decode("utf-8").split("\n"), delimiter="\t")) for p in (Q3, Q3_W3, Q3_W6)]
        self.assertEqual([len(n) for n in names], [N_ALL_NAMES] * 3)
        self.assertEqual(names[0] ^ names[1], set())
        self.assertEqual(names[0] ^ names[2], set())
        r1, r2, r3 = own_rank(Q3), own_rank(Q3_W3), own_rank(Q3_W6)
        self.assertEqual(sum(1 for n in r1 if r1[n] != r2[n]), RANK_DIFF_W3)
        self.assertEqual(sum(1 for n in r1 if r1[n] != r3[n]), RANK_DIFF_W6)

    def test_the_tool_ran_and_the_flips_equal_the_separate_recount(self):
        self.assertIsNone(self.why)
        self.assertEqual(check_flips(self.files, (Q3, Q3_W3, Q3_W6), REAL_CLASS_FLIPS, REAL_RANK_FLIPS), [])

    def test_the_one_table_checks_still_pass_on_the_three_way_appendix(self):
        self.assertEqual(check_iii(self.files, N_OPS, top=TOP5, thin_pairs=THIN_PAIRS), [])

    def test_the_header_block_names_no_entry_and_no_exit_and_prints_the_cut_under_each_table(self):
        t = self.files[OUT_T]
        self.assertIn("COUNTS. The token length changes: 0 of 116 operations. The rank changes: 57 of 116 operations.", t)
        self.assertIn("FIRST 20, WITHOUT 3: leave the first 20: none. Enter the first 20: none.", t)
        self.assertIn("FIRST 20, WITHOUT 6: leave the first 20: none. Enter the first 20: none.", t)
        cut = [c for c in (cells(ln) for ln in t.split("THE CUT AT RANK 20 TO 21")[1].split("## 1.")[0].split("\n") if ln.startswith("| ")) if c[0] in ("FILED", "WITHOUT 3", "WITHOUT 6")]
        self.assertEqual([c[0] for c in cut], ["FILED", "WITHOUT 3", "WITHOUT 6"])
        self.assertEqual([c[3] for c in cut], REAL_CUT_RATIOS)
        self.assertTrue(all(c[1] == "MEM-GRANT" and c[2] == "VERIFY-ACCOUNT" and c[4] == TOO_CLOSE for c in cut))

    def test_the_filed_mark_never_changes_and_the_two_inputs_are_named_by_sha(self):
        t = self.files[OUT_T]
        self.assertIn("q3-table-without3.tsv " + Q3_W3_SHA, t)
        self.assertIn("q3-table-without6.tsv " + Q3_W6_SHA, t)
        one = REAL["files"][OUT_T]
        self.assertEqual([c[:2] for c in three_rows(t)], [c[:2] for c in table_rows(one.split("## 2. RULES")[0], r"\d+")])

    def test_a_rank_that_moves_inside_the_first_twenty_is_a_rank_flip_and_not_a_class_flip(self):
        by = dict((c[2], c) for c in three_rows(self.files[OUT_T]))
        row = by["CREATE-ACTOR"]                                             # filed rank 5, rank 13 under both further tables
        self.assertEqual((row[0], row[13], row[14], row[15], row[16]), ("5", "13", "13", "", RANK_CHANGES))
        row = by["WRITE-ACTIVITY"]                                           # rank 1 under all three
        self.assertEqual((row[0], row[13], row[14], row[15], row[16]), ("1", "1", "1", "", ""))

    def test_the_other_outputs_are_the_one_table_outputs_byte_for_byte(self):
        self.assertEqual(self.files[OUT_A], gen(TOOL_DIR, overrides=OVERRIDES)[OUT_A])
        self.assertEqual(self.files[OUT_B], gen(TOOL_DIR, overrides=OVERRIDES)[OUT_B])


class TestT10IdenticalTables(unittest.TestCase):
    def test_three_copies_of_the_filed_table_give_no_flip_and_the_same_columns_as_the_one_table_appendix(self):
        files, why = run3(TOOL_DIR, w3=Q3, w6=Q3, overrides=OVERRIDES)
        self.assertIsNone(why)
        self.assertEqual(check_flips(files, (Q3, Q3, Q3), 0, 0), [])
        one = gen(TOOL_DIR, overrides=OVERRIDES)[OUT_T]
        three = files[OUT_T]
        self.assertIn("COUNTS. The token length changes: 0 of 116 operations. The rank changes: 0 of 116 operations.", three)
        self.assertEqual([c[:13] for c in three_rows(three)], [c[:13] for c in table_rows(one.split("## 2. RULES")[0], r"\d+")])
        self.assertTrue(all((c[13], c[14]) == (c[0], c[0]) for c in three_rows(three)))
        self.assertEqual(three.split("## 2. RULES")[1], one.split("## 2. RULES")[1])          # rules, totals, streams, ontology: the same bytes
        self.assertEqual(three.split("INPUTS (the two further")[0], one.split("## 1. OPERATIONS")[0])   # everything before the added block: the same bytes


class TestT11CraftedTrios(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files, cls.tabs = gen_crafted(TOOL_DIR)

    def test_the_crafted_tables_are_a_fair_case_by_this_modules_own_sort(self):
        r = [own_rank(t) for t in self.tabs]
        self.assertEqual((r[0]["OP-19"], r[0]["OP-20"], r[1]["OP-19"], r[1]["OP-20"]), (20, 21, 21, 20))
        self.assertEqual((r[0]["OP-02"], r[0]["OP-03"], r[2]["OP-02"], r[2]["OP-03"]), (3, 4, 4, 3))
        self.assertEqual((r[0]["OP-11"], r[0]["OP-10"]), (11, 12))      # the tie of equal weight: more static calls first, though the name is later

    def test_exactly_the_pair_across_the_cut_is_marked_class_flip_and_that_pair_with_the_inner_pair_rank_flip(self):
        self.assertEqual(check_flips(self.files, self.tabs, 2, 4, CRAFTED_CLASS, CRAFTED_RANK), [])

    def test_the_header_block_names_who_enters_and_who_leaves_the_first_twenty(self):
        t = self.files[OUT_T]
        self.assertIn("FIRST 20, WITHOUT 3: leave the first 20: OP-19 (rank 20 to 21). Enter the first 20: OP-20 (rank 21 to 20).", t)
        self.assertIn("FIRST 20, WITHOUT 6: leave the first 20: none. Enter the first 20: none.", t)
        self.assertIn("COUNTS. The token length changes: 2 of 22 operations. The rank changes: 4 of 22 operations.", t)

    def test_the_mark_column_stays_the_filed_one_beside_a_class_flip(self):
        by = dict((c[2], c) for c in three_rows(self.files[OUT_T]))
        self.assertEqual((by["OP-19"][0], by["OP-19"][1], by["OP-19"][15]), ("20", "j", LEN_CHANGES))
        self.assertEqual((by["OP-20"][0], by["OP-20"][1], by["OP-20"][15]), ("21", "00", LEN_CHANGES))

    def test_an_exact_tie_is_broken_by_static_calls_then_name(self):
        by = dict((c[2], c) for c in three_rows(self.files[OUT_T]))
        self.assertEqual((by["OP-11"][0], by["OP-10"][0]), ("11", "12"))
        self.assertEqual(check_iii(self.files, 22, totals=(CT_TS, CT_TR)), [])

    def test_an_operation_of_zero_weight_under_both_further_tables_is_kept_and_ranked_after_every_weighed_one(self):
        files, tabs = gen_crafted(TOOL_DIR, zero=True)
        self.assertEqual(check_flips(files, tabs, 2, 23, ["OP-19", "ZR"]), [])
        by = dict((c[2], c) for c in three_rows(files[OUT_T]))
        self.assertEqual((by["ZR"][0], by["ZR"][13], by["ZR"][14], by["ZR"][15], by["ZR"][16]), ("1", "23", "23", LEN_CHANGES, RANK_CHANGES))
        self.assertEqual((by["OP-19"][0], by["OP-19"][13], by["OP-19"][15]), ("21", "20", LEN_CHANGES))
        t = files[OUT_T]
        self.assertIn("ZERO WEIGHT, WITHOUT 3, that is not zero in the filed table: ZR.", t)
        self.assertIn("ZERO WEIGHT, WITHOUT 6, that is not zero in the filed table: ZR.", t)
        self.assertIn("FIRST 20, WITHOUT 3: leave the first 20: ZR (rank 1 to 23). Enter the first 20: OP-19 (rank 21 to 20).", t)


class TestT12Refusals(unittest.TestCase):
    def table_without(self, src, drop_name):
        d = scratch_dir()
        lines = [ln for ln in read(src).decode("utf-8").split("\n") if not ln.startswith(drop_name + "\t")]
        self.assertEqual(len(lines), len(read(src).decode("utf-8").split("\n")) - 1, drop_name)
        p = os.path.join(d, "short.tsv")
        write(p, "\n".join(lines))
        return p

    def test_a_table_with_a_test_probe_name_missing_refuses_by_name(self):
        files, why = run3(TOOL_DIR, w6=self.table_without(Q3_W6, "SPEND"))
        self.assertIsNone(files)
        self.assertIn("operation SPEND is absent from the without 6 table", why)

    def test_a_table_with_a_ranked_operation_missing_refuses_by_name(self):
        files, why = run3(TOOL_DIR, w3=self.table_without(Q3_W3, "WRITE-ACTIVITY"))
        self.assertIsNone(files)
        self.assertIn("WRITE-ACTIVITY", why)

    def test_the_filed_table_missing_a_name_the_others_hold_refuses_by_name(self):
        files, why = run3(TOOL_DIR, q3=self.table_without(Q3, "MEM-GRANT"))
        self.assertIsNone(files)
        self.assertIn("operation MEM-GRANT is absent from the filed table", why)

    def test_a_name_ranked_in_one_table_and_not_in_another_refuses_by_name(self):
        d = scratch_dir()
        text = read(Q3_W6).decode("utf-8").replace("\nCOMPARE\tPACK\t", "\nCOMPARE\tOTHER\t")
        self.assertNotEqual(text, read(Q3_W6).decode("utf-8"))
        p = os.path.join(d, "reclassed.tsv")
        write(p, text)
        files, why = run3(TOOL_DIR, w6=p)
        self.assertIsNone(files)
        self.assertIn("COMPARE", why)

    def test_one_further_table_alone_refuses(self):
        T = load_tool(TOOL_DIR)
        with self.assertRaises(T.Refusal):
            T.build(Q4, PATHS, Q3, None, None, None, Q3_W3, None)
        with self.assertRaises(T.Refusal):
            T.build(Q4, PATHS, Q3, None, None, None, None, Q3_W6)

    def test_the_command_takes_both_further_tables_and_refuses_with_the_name_and_exit_2(self):
        tool = [sys.executable, "-B", TOOL, "--q4", Q4, "--paths", PATHS, "--q3", Q3, "--expect-a", "359", "--expect-f", "737"]
        out = os.path.join(scratch_dir(), "o")
        r = subprocess.run(tool + ["--q3-without3", Q3_W3, "--q3-without6", Q3_W6, "--out", out], capture_output=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(b"TOKENS THREE WAYS: CLASS-FLIP 0, RANK-FLIP 57 of 116 operations", r.stdout)
        out2 = os.path.join(scratch_dir(), "o")
        r = subprocess.run(tool + ["--q3-without3", Q3_W3, "--out", out2], capture_output=True, timeout=120)
        self.assertEqual(r.returncode, 2)
        self.assertFalse(os.path.exists(out2))
        out3 = os.path.join(scratch_dir(), "o")
        r = subprocess.run(tool + ["--q3-without3", Q3_W3, "--q3-without6", self.table_without(Q3_W6, "SPEND"), "--out", out3], capture_output=True, timeout=120)
        self.assertEqual(r.returncode, 2)
        self.assertIn(b"SPEND", r.stderr)
        self.assertFalse(os.path.exists(out3))

    def test_the_tool_still_reads_the_census_only_and_leaves_the_inputs_byte_equal(self):
        before = [sha(p) for p in (Q4, PATHS, Q3, Q3_W3, Q3_W6)]
        self.assertIsNotNone(run3(TOOL_DIR)[0])
        self.assertEqual([sha(p) for p in (Q4, PATHS, Q3, Q3_W3, Q3_W6)], before)


class TestT13DeterminismAndPlants(unittest.TestCase):
    def test_two_runs_give_equal_bytes_in_every_output(self):
        a, _ = run3(TOOL_DIR, overrides=OVERRIDES)
        b, _ = run3(TOOL_DIR, overrides=OVERRIDES)
        self.assertIsNotNone(a)
        for name in (OUT_A, OUT_B, OUT_T, OUT_C):
            self.assertEqual(a[name].encode("utf-8"), b[name].encode("utf-8"), name)

    def test_each_w2_plant_term_occurs_exactly_once(self):
        src = read(TOOL).decode("utf-8")
        for n, (old, _new) in PLANT_TERMS_W2.items():
            self.assertEqual(src.count(old), 1, "plant %d term %r" % (n, old))

    def test_each_live_check_is_empty_and_each_plants_check_is_not(self):
        out = dict((n, (name, live, planted)) for (n, name, live, planted) in plant_outcomes_w2())
        self.assertEqual(sorted(out), [1, 2, 3, 4])
        for n, (name, live, planted) in sorted(out.items()):
            self.assertEqual(live, [], "live check %s (plant %d) is not green: %r" % (name, n, live))
            self.assertNotEqual(planted, [], "plant %d does not red %s" % (n, name))

    def test_plant_4_does_not_change_the_real_trio_because_the_real_tables_hold_no_such_tie(self):
        # recorded, not hidden: the three real tables hold 60, 61 and 61 exact ties and none has unequal static calls, so only the crafted trio can red this plant
        for p in (Q3, Q3_W3, Q3_W6):
            rows = list(csv.DictReader(read(p).decode("utf-8").split("\n"), delimiter="\t"))
            ts, tr = sum(int(r["static_calls"]) for r in rows), sum(int(r["run_rows_acts"]) for r in rows)
            ops = [((Fraction(int(r["static_calls"]), ts) + Fraction(int(r["run_rows_acts"]), tr)) / 2, int(r["static_calls"])) for r in rows if r["class"] in ("PACK", "NATIVE")]
            by_w = {}
            for w, st in ops:
                by_w.setdefault(w, set()).add(st)
            self.assertTrue(all(len(v) == 1 for v in by_w.values()), p)


PLANT_TERMS_W2 = {
    1: ("o.class_flip = len(set(r <= ONE_CHAR for r in o.ranks)) > 1", "o.class_flip = len(set(o.ranks)) > 1"),
    2: ('("without 6", q3_without6_path)', '("without 6", q3_without3_path)'),
    3: ('raise Refusal("operation %s is absent from the %s table" % (", ".join(gone), TABLE_LABELS[i]))', "pass"),
    4: ("ranked.sort(key=lambda o: (-o.w, -o.static, o.name))", "ranked.sort(key=lambda o: (-o.w, o.name))"),
}


def plant_copy_w2(n):
    folder = scratch_dir()
    src = read(TOOL).decode("utf-8")
    old, new = PLANT_TERMS_W2[n]
    assert src.count(old) == 1, "plant %d term occurs %d times" % (n, src.count(old))
    write(os.path.join(folder, "papers_tables.py"), src.replace(old, new))
    return folder


def refusal_check(tool_dir):
    """A2 (iv): the tool must refuse a table with a test-probe name missing, by that name. Returns the problems (empty = green)."""
    d = scratch_dir()
    p = os.path.join(d, "short.tsv")
    write(p, "\n".join(ln for ln in read(Q3_W6).decode("utf-8").split("\n") if not ln.startswith("SPEND\t")))
    files, why = run3(tool_dir, w6=p)
    if files is not None:
        return ["the tool wrote a table although SPEND is absent from the without 6 table"]
    if "SPEND" not in why:
        return ["the tool refused without naming SPEND: %r" % why]
    return []


def plant_outcomes_w2():
    """[(n, the check that must red, live problems, plant problems)], each plant against the check the plan names."""
    out = []
    # the crafted tables are rewritten per run into a fresh folder; the check reads the tables that run used
    def crafted_check(tool_dir):
        files, tabs = gen_crafted(tool_dir)
        return check_flips(files, tabs, 2, 4, CRAFTED_CLASS, CRAFTED_RANK)

    def real_check(tool_dir):
        files, _ = run3(tool_dir, overrides=OVERRIDES)
        return check_flips(files, (Q3, Q3_W3, Q3_W6), REAL_CLASS_FLIPS, REAL_RANK_FLIPS)
    out.append((1, "A2 (ii) crafted trio: exactly the pair across the cut is CLASS-FLIP", crafted_check(TOOL_DIR), crafted_check(plant_copy_w2(1))))
    out.append((2, "A2 (iii) real trio: counts equal the separate recount", real_check(TOOL_DIR), real_check(plant_copy_w2(2))))
    out.append((3, "A2 (iv) a table with a name missing refuses by name", refusal_check(TOOL_DIR), refusal_check(plant_copy_w2(3))))
    out.append((4, "A2 (i)/(iii) crafted trio: an exact tie is broken by static calls then name", crafted_check(TOOL_DIR), crafted_check(plant_copy_w2(4))))
    return out


# ============================================================================================================================== C9-MAINT-70: THE THREE APPENDICES SAY EVERYTHING IN THE OWNER'S WORDS
# C9-MAINT-70 (planning/exec/C9-MAINT-70-THE-TWO-PAPERS-APPENDICES-SAY-EVERYTHING-IN-THE-OWNERS-WORDS-AND-A-TEST-HOLDS-THE-WORD-LIST.md, plan sha256
# ed097bd43f89807652ee6fe220504d8568ff239fee3160a5ada235f14c2fa9f7). New cases only; the earlier cases changed only where they named a printed token or sentence (table_rows maps a printed label back).
#   T14  THE WORD TEST (A2 (i)): the three files hold no word of tools/refound/owner_words.tsv outside the counting script's own reason cells, its own example cells and the one paragraph that
#        defines the seat words the reason cells still hold; every list word left in a reason cell is defined in that paragraph (the check can fail: four plants)
#   T15  NOTHING ELSE MOVED (A2 (ii)): digests of every cell but the place sentence (labels mapped back), of the heading shape, of the count tables and of the token appendix core equal the
#        digests taken from the files before the edit; the overrides' first six columns equal the hash taken at the A0; three lines read by hand
#   T16  A2 (iii) the regeneration is byte-equal on two runs and equal to the files under planning/method; A2 (iv) the four plants, each run once on the real check before it was believed

OWNER_WORDS = os.path.join(TOOL_DIR, "owner_words.tsv")
METHOD = os.path.join(REPO, "planning", "method")
REASON_HEAD = "the counting script's own reason, in its words"
EXAMPLE_HEAD = "the counting script's own example"
DEFS_MARK = "WORDS THE COUNTING SCRIPT'S OWN REASONS STILL USE, AND WHAT EACH MEANS."
LIST_WORDS = ["slot", "positional", "pattern row", "pattern", "anchor", "fingerprint", "ontology", "floors", "nil", "class tag", "stored form", "declared world", "identifier", "ceremony",
              "census", "probe", "THIN", "CLASS-FLIP", "RANK-FLIP", "INFERRED"]
# the cells that quote a count or a key name: the counting script's own reason, its own example, and the raw key names (the field of Appendix A, the raw key path of Appendix B). Nothing else is exempt.
EXEMPT_HEADS = (REASON_HEAD, EXAMPLE_HEAD, "field", "raw key path")
# taken once by command from the three files BEFORE the edit (planning/evidence/C9-MAINT-70-*/commands/a2_digest.py run on the folder the W2 command wrote at the A0) and typed here (rule 16)
BEFORE_DIGEST = {
    "A-ROWS": "f771132c63a48d9817b9659a54ae3e8af4c219ab6470eb54e0652b62817c8d49",
    "B-ROWS": "3b49233bb4505c6798d03b096b63926113466f19ca5b6707ecedab07b24c64e3",
    "A-SHAPE": "c251eb8e1e7b7513554cabd94d459ae2cfdb667291379313103fe0ee35e00b88",
    "B-SHAPE": "f91a25dff31c14d5c24b4875a396370f0d0f149881fdda97b26904b26a2b26f3",
    "A-COUNTS": "244a8ee44490fa450d55a736cc18303c8e31fa4f9ca9cca590b43a823dfd472b",
    "B-COUNTS": "d4d5fcbb21fe23854704fe84913a4d58fc90e3251b4d9b49dc5f62a695132603",
    # the token appendix: every table line between "## 0." and "## 4." with the three reworded cell values mapped back, and every number in that stretch (taken before the follow-up, which changed words only)
    "T-TABLES": "f8e0a119c848f5423226d2a22222c7b4edcbc35502fb184bf785e22d84917c57",
    "T-NUMBERS": "04d51ca05c7de0942dd7679e29291ed831e40271c9ae438148c8cd71331bdaf1",
}
TOKEN_BACK = {"not too close to call": "not thin", "too close to call": "THIN", "the token length changes": "CLASS-FLIP", "the rank changes": "RANK-FLIP"}
# the overrides file's first six columns of every data line, joined by TAB then by newline, hashed (taken at the A0 before the edit)
OVERRIDES_FIRST_SIX_SHA = "921e1e8f3d6ffbe1db52e0f201fad35a8b454533462cce4b24b48595edab80ee"


def read_word_list(path=OWNER_WORDS):
    """[(banned word, plain phrase, source comment)] from the word list file; a data line without a source comment directly above it raises."""
    out, prev = [], None
    for ln in read(path).decode("utf-8").split("\n"):
        if not ln.strip():
            continue
        if ln.startswith("#"):
            prev = ln
            continue
        f = ln.split("\t")
        if len(f) != 2 or not f[0].strip() or not f[1].strip():
            raise ValueError("word list line is not two columns: %r" % ln)
        if prev is None or not prev.startswith("# source:"):
            raise ValueError("word list line has no source comment above it: %r" % ln)
        out.append((f[0], f[1], prev))
        prev = None
    return out


def word_rx(w):
    """the whole-word pattern for one listed word: its plural too (-s, -es, y to ies); an underscore or a letter beside it makes it part of a longer name, not the word."""
    stem = w[:-1] if w.endswith("s") else w
    if stem.endswith("y"):
        return re.compile(r"\b" + re.escape(stem[:-1]) + r"(?:y|ies)\b", re.I)
    return re.compile(r"\b" + re.escape(stem) + r"(?:s|es)?\b", re.I)


def word_problems(files, words, names=(OUT_A, OUT_B, OUT_T)):
    """A2 (i): a list word outside the reason cells, the example cells and the one definitions paragraph is a problem; a list word inside a reason cell with no definition in that paragraph is a problem."""
    if files is None:
        return ["the tool refused or failed: there is no table"]
    probs = []
    rxs = [(w, word_rx(w)) for w in words]
    for name in names:
        lines = files[name].split("\n")
        defs = [ln for ln in lines if ln.startswith(DEFS_MARK)]
        if len(defs) > 1:
            probs.append("%s holds %d definitions paragraphs" % (name, len(defs)))
        defs_text = defs[0] if defs else ""
        in_reason = set()
        head, prev_table = None, False
        for n, ln in enumerate(lines, 1):
            if ln.startswith(DEFS_MARK):
                continue
            if not ln.startswith("|"):
                prev_table, head = False, None
                for w, rx in rxs:
                    if rx.search(ln):
                        probs.append("%s:%d %r outside a reason cell (text)" % (name, n, w))
                continue
            c = cells(ln)
            if not prev_table:
                head, prev_table = c, True
                parts = [("(head)", v) for v in c]
            elif set("".join(c)) <= set("-"):
                continue
            elif len(c) == len(head):
                parts = list(zip(head, c))
            else:
                parts = [("(row of another shape)", ln)]
            for h, v in parts:
                for w, rx in rxs:
                    if rx.search(v):
                        if h == REASON_HEAD:
                            in_reason.add(w)
                        elif h not in EXEMPT_HEADS:
                            probs.append("%s:%d %r outside a reason cell (column %r)" % (name, n, w, h))
        for w, rx in rxs:
            if w in in_reason and not rx.search(defs_text):
                probs.append("%s: %r is in a reason cell and the head paragraph does not define it" % (name, w))
    return probs


def reason_words_in(files, words, name=OUT_A):
    """the list words that sit inside the reason cells of one file (so the case that they are defined is not vacuous)."""
    found = set()
    head = None
    for ln in files[name].split("\n"):
        if not ln.startswith("|"):
            head = None
            continue
        c = cells(ln)
        if head is None:
            head = c
            continue
        if len(c) == len(head):
            for h, v in zip(head, c):
                if h == REASON_HEAD:
                    found.update(w for w in words if word_rx(w).search(v))
    return found


def sha_lines(lines):
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()


def digests_of(files):
    """what must not move when only the wording changes (this module's own reading of the text; the evidence script a2_digest.py reads it separately)."""
    out = {}
    for kind, name, pi in (("A", OUT_A, 9), ("B", OUT_B, 10)):
        rows = [c for c in table_rows(files[name], kind + r"\d{3}")]
        out[kind + "-ROWS"] = sha_lines(["\t".join(v for i, v in enumerate(c) if i != pi) for c in rows])
        shape, cur, counts, in_counts = [], None, [], False
        for ln in files[name].split("\n"):
            if ln.startswith("## "):
                in_counts = ln.startswith("## COUNT")
                cur = None
                if ln.startswith("## OPEN"):
                    cur = ["OPEN"]
                elif ln.startswith("## GROUP - "):
                    cur = ["GROUP"]
                elif ln.startswith("## ACTION - "):
                    cur = [ln]
                if cur is not None:
                    shape.append(cur)
                continue
            if in_counts and ln.startswith("| ") and not ln.startswith("| what happens"):
                c = cells(ln)
                counts.append("%s=%s" % (LABEL_TO_TOKEN.get(c[0], c[0]), c[1]))
            if cur is not None and re.match(r"\| %s\d{3} \|" % kind, ln):
                cur.append(cells(ln)[0])
        out[kind + "-SHAPE"] = sha_lines([" ".join(x) for x in shape])
        out[kind + "-COUNTS"] = sha_lines(counts)
    t = files[OUT_T]
    core = t[t.index("## 0. THE RANKING THREE WAYS"):t.index("## 4. ")]
    trows = []
    for ln in core.split("\n"):
        if ln.startswith("|"):
            c = cells(ln)
            if c and (c[0] in ("rank", "table") or set("".join(c)) <= set("-")):
                continue
            trows.append("\t".join(TOKEN_BACK.get(x, x) for x in c))
    out["T-TABLES"] = sha_lines(trows)
    out["T-NUMBERS"] = hashlib.sha256(" ".join(re.findall(r"\d+(?:\.\d+)?", core)).encode("utf-8")).hexdigest()
    return out


def first_six_sha(path):
    rows = [ln.rstrip("\n").split("\t") for ln in read(path).decode("utf-8").split("\n") if ln.strip() and not ln.startswith("#")]
    return hashlib.sha256("\n".join("\t".join(r[:6]) for r in rows).encode("utf-8")).hexdigest()


M70 = {}


def m70_real():
    """the real run as the regeneration command writes it: the shipped overrides, the two further weight tables."""
    if "files" not in M70:
        files, why = run3(TOOL_DIR, overrides=OVERRIDES)
        assert files is not None, why
        M70["files"] = files
    return M70["files"]


def m70_committed():
    return dict((n, read(os.path.join(METHOD, n)).decode("utf-8")) for n in (OUT_A, OUT_B, OUT_T))


class TestT14TheWordTest(unittest.TestCase):
    def test_the_word_list_is_two_columns_each_row_sourced_and_holds_the_plans_fourteen_words(self):
        rows = read_word_list()
        self.assertEqual([r[0] for r in rows], LIST_WORDS)
        for w, plain, src in rows:
            self.assertNotEqual(w, plain)
            self.assertIsNone(word_rx(w).search(plain), "the plain phrase for %r holds the banned word" % w)
            self.assertTrue(src.startswith("# source: ") and len(src) > 30, src)          # every row says where it comes from, or says that the lexicon has no row of its own

    def test_the_words_of_the_list_are_the_ones_the_word_test_searches(self):
        self.assertEqual([r[0] for r in read_word_list()], LIST_WORDS)
        self.assertIsNotNone(word_rx("floors").search("counts are C1's floor"))
        self.assertIsNotNone(word_rx("ceremony").search("the ceremonies"))
        self.assertIsNone(word_rx("anchor").search("definition.anchor_guard"))      # a longer name is not the word
        self.assertIsNone(word_rx("ontology").search("ontological term"))           # his own phrase is not the banned noun

    def test_the_three_files_hold_no_list_word_outside_the_counting_scripts_reason_and_example_cells_and_the_definitions(self):
        self.assertEqual(word_problems(m70_real(), LIST_WORDS), [])

    def test_the_three_files_under_planning_method_hold_none_either(self):
        self.assertEqual(word_problems(m70_committed(), LIST_WORDS), [])

    def test_the_list_words_left_in_the_reason_cells_are_defined_and_the_check_is_not_vacuous(self):
        f = m70_real()
        inside = reason_words_in(f, LIST_WORDS)
        self.assertEqual(inside, {"slot", "pattern row", "pattern", "fingerprint", "probe", "INFERRED"})
        defs = [ln for ln in f[OUT_A].split("\n") if ln.startswith(DEFS_MARK)]
        self.assertEqual(len(defs), 1)
        for w in inside:
            self.assertIsNotNone(word_rx(w).search(defs[0]), w)
        self.assertEqual(reason_words_in(f, LIST_WORDS, OUT_B), set())               # Appendix B has no reason cell
        self.assertEqual([ln for ln in f[OUT_B].split("\n") if ln.startswith(DEFS_MARK)], [])
        self.assertEqual([ln for ln in f[OUT_T].split("\n") if ln.startswith(DEFS_MARK)], [])

    def test_the_head_paragraphs_define_the_class_letters_and_the_seat_words_in_his_kind_of_sentence(self):
        a = m70_real()[OUT_A]
        self.assertIn("Class A is content. Class B is a hash of content. Class C is carried by another field of the row. Class D is worked out from something else, or the same in every row.", a)
        defs = [ln for ln in a.split("\n") if ln.startswith(DEFS_MARK)][0]
        self.assertIn("A slot is a field of the row: the actor, the action, the object or the target.", defs)
        self.assertIn("A pattern is a condition of a rule", defs)
        self.assertIn("INFERRED means the counting script read it and no code confirms it.", defs)
        self.assertIn("A probe is a test that the field matches the value the reason names.", defs)

    def test_the_census_example_and_key_names_that_hold_a_listed_word_are_kept_whole(self):
        # stop (b) of the plan, priced at the A0: one census example value and one key name; neither is renamed
        f = m70_real()
        self.assertIn('| "ontology-terms" |', f[OUT_A])
        self.assertIn('| "ontology-terms" |', f[OUT_B])
        self.assertIn("definition.anchor_guard", f[OUT_A])
        self.assertIn("payload.definition.anchor_guard", f[OUT_B])

    def test_the_old_wording_is_gone_from_the_places_the_owner_reads(self):
        f = m70_real()
        for name in (OUT_A, OUT_B):
            for old in ("UNRULED", "KEEP-PAYLOAD", "SLOT-CARRIED", "RULED-KEEP", "R-C-SLOT", "OVERRIDE O", "C1's", "Q4 line"):
                self.assertNotIn(old, f[name], (name, old))
        self.assertNotIn("floors", f[OUT_T])
        self.assertNotIn("ONTOLOGY TERMS", f[OUT_T])
        for old in ("THIN", "CLASS-FLIP", "RANK-FLIP", "census", "probe"):
            self.assertNotIn(old, f[OUT_T], old)
        self.assertNotIn("census", f[OUT_A].lower())
        self.assertNotIn("census", f[OUT_B].lower())


def put_word_in(files, name, head, word):
    """a copy of the files with WORD added to the first data cell under the column HEAD of the first table that has that column in file NAME (text-level: the generated text is edited, nothing is regenerated)."""
    out = dict(files)
    lines = files[name].split("\n")
    header, prev_table, done = None, False, False
    for i, ln in enumerate(lines):
        if not ln.startswith("|"):
            prev_table, header = False, None
            continue
        c = cells(ln)
        if not prev_table:
            header, prev_table = c, True
            continue
        if set("".join(c)) <= set("-") or header is None or len(c) != len(header) or head not in header:
            continue
        j = header.index(head)
        c[j] = (c[j] + " " + word).strip()
        lines[i] = "| " + " | ".join(c) + " |"
        done = True
        break
    assert done, (name, head)
    out[name] = "\n".join(lines)
    return out


WIDEN_REDS = ((OUT_A, "where it goes in the new row form, or why it is dropped"), (OUT_A, "decided by"), (OUT_A, "what happens to the field"), (OUT_A, "action"), (OUT_A, "id"),
              (OUT_B, "where it goes in the new row form, or why it is dropped"), (OUT_B, "what happens to the field"), (OUT_B, "action"),
              (OUT_T, "operation"), (OUT_T, "too close to call"), (OUT_T, "mark"))
WIDEN_KEPT = ((OUT_A, EXAMPLE_HEAD), (OUT_A, "field"), (OUT_B, EXAMPLE_HEAD), (OUT_B, "raw key path"))


class TestT14bTheExemptionCannotWiden(unittest.TestCase):
    def test_a_listed_word_added_to_any_other_cell_reds_the_word_test(self):
        f = m70_real()
        for word in ("nil", "census", "THIN"):
            for name, head in WIDEN_REDS:
                probs = word_problems(put_word_in(f, name, head, word), LIST_WORDS)
                self.assertTrue(any("%r outside a reason cell" % word in p for p in probs), (word, name, head, probs[:2]))

    def test_the_same_word_added_to_an_example_cell_or_a_key_name_does_not_red(self):
        f = m70_real()
        for name, head in WIDEN_KEPT:
            self.assertEqual(word_problems(put_word_in(f, name, head, "nil"), LIST_WORDS), [], (name, head))

    def test_a_listed_word_added_to_a_reason_cell_reds_until_the_head_paragraph_defines_it(self):
        probs = word_problems(put_word_in(m70_real(), OUT_A, REASON_HEAD, "nil"), LIST_WORDS)
        self.assertEqual(probs, ["%s: 'nil' is in a reason cell and the head paragraph does not define it" % OUT_A])

    def test_a_word_in_a_heading_or_a_text_line_reds(self):
        f = dict(m70_real())
        f[OUT_A] = f[OUT_A].replace("## COUNT BY WHAT HAPPENS TO THE FIELD", "## COUNT BY WHAT HAPPENS TO THE FIELD nil", 1)
        self.assertTrue(any("'nil' outside a reason cell (text)" in p for p in word_problems(f, LIST_WORDS)))


class TestT15NothingElseMoved(unittest.TestCase):
    def test_every_cell_but_the_place_sentence_the_heading_shape_the_counts_and_the_token_core_equal_the_files_before_the_edit(self):
        got = digests_of(m70_real())
        self.assertEqual(got, BEFORE_DIGEST)

    def test_the_counts_are_359_and_737_and_no_ruling_yet_is_zero_under_the_plain_labels(self):
        f = m70_real()
        a, b = table_rows(f[OUT_A], r"A\d{3}"), table_rows(f[OUT_B], r"B\d{3}")
        self.assertEqual((len(a), len(b)), (N_A, N_F))
        self.assertEqual(sum(1 for c in a if c[7] == "UNRULED"), 0)
        self.assertEqual(check_i(f, REAL["src_a"], REAL["src_b"], RULED_A, RULED_B), [])
        self.assertIn("| my ruling: stays | 117 |", f[OUT_A])
        self.assertIn("| my ruling: stays | 139 |", f[OUT_B])
        self.assertIn("| (total) | 359 |", f[OUT_A])
        self.assertIn("| (total) | 737 |", f[OUT_B])

    def test_the_overrides_first_six_columns_are_the_ones_taken_at_the_a0_and_the_file_still_rules_every_line(self):
        self.assertEqual(first_six_sha(OVERRIDES), OVERRIDES_FIRST_SIX_SHA)
        rows = [ln.split("\t") for ln in read(OVERRIDES).decode("utf-8").split("\n") if ln.strip() and not ln.startswith("#")]
        self.assertEqual(len(rows), 25)
        self.assertEqual(set(len(r) for r in rows), {9})

    def test_the_token_appendix_still_prints_the_ranking_three_ways_and_the_twenty_one_character_marks(self):
        t = m70_real()[OUT_T]
        self.assertIn("## 0. THE RANKING THREE WAYS", t)
        self.assertIn("COUNTS. The token length changes: 0 of 116 operations. The rank changes: 57 of 116 operations.", t)
        self.assertEqual(check_iii(m70_real(), N_OPS, top=TOP5, thin_pairs=THIN_PAIRS), [])
        self.assertIn("## 4. ONTOLOGICAL TERMS (the kinds of thing the record knows)", t)

    def test_three_lines_read_by_hand_carry_the_plain_label_and_no_listed_word(self):
        a = table_rows(m70_real()[OUT_A], r"A\d{3}")
        by = {(c[2], c[3]): c for c in a}
        role = by[("CREATE-ACTOR", "role")]
        self.assertEqual((role[7], role[9]), ("KEEP-PAYLOAD", "stays in the payload under the same name (role)"))
        scope = by[("CREATE-RULE", "scope")]
        self.assertEqual(scope[7], "RULED-KEEP")
        self.assertTrue(scope[9].startswith("stays in the rule's payload on the 76 rules that carry it"))
        status = by[("CREATE-RULE", "enforcement")]
        self.assertEqual(status[7], "RULED-OTHER")
        self.assertTrue(status[9].startswith("leaves the stored row; the status is computed from the drafting and approving rows"))
        for c in (role, scope, status):
            for cell in (c[9], c[7], c[12]):
                for w in LIST_WORDS:
                    self.assertIsNone(word_rx(w).search(cell), (c[0], w))
        raw = [ln for ln in m70_real()[OUT_A].split("\n") if ln.startswith("| " + status[0] + " |")][0]
        self.assertIn("| my ruling: another way (the place sentence says how) |", raw)
        self.assertIn("| my ruling O14 |", raw)

    def test_a_built_in_place_sentence_names_the_field_of_the_row_and_not_the_slot(self):
        a = table_rows(m70_real()[OUT_A], r"A\d{3}")
        by = {(c[2], c[3]): c for c in a}
        self.assertEqual(by[("CREATE-OP", "rule_id")][9], "leaves the payload; the object field of the row carries it")
        self.assertEqual(by[("CREATE-OP", "name")][9], "dropped and worked out again by the rule the counting script's reason names")


class TestT16RegenerationAndPlants(unittest.TestCase):
    def test_two_regenerations_are_byte_equal_and_equal_to_the_files_under_planning_method(self):
        a, _ = run3(TOOL_DIR, overrides=OVERRIDES)
        b, _ = run3(TOOL_DIR, overrides=OVERRIDES)
        self.assertIsNotNone(a)
        for n in (OUT_A, OUT_B, OUT_T, OUT_C):
            self.assertEqual(a[n].encode("utf-8"), b[n].encode("utf-8"), n)
        for n in (OUT_A, OUT_B, OUT_T):
            self.assertEqual(a[n].encode("utf-8"), read(os.path.join(METHOD, n)), n)

    def test_each_m70_plant_term_occurs_exactly_once(self):
        src = read(TOOL).decode("utf-8")
        for n, (old, _new) in PLANT_TERMS_M70.items():
            self.assertEqual(src.count(old), 1, "plant %d term %r" % (n, old))
        self.assertEqual(read(OVERRIDES).decode("utf-8").count(M70_PLANT3_OLD), 1)

    def test_each_live_check_is_empty_and_each_plants_check_is_not(self):
        out = dict((n, (name, live, planted)) for (n, name, live, planted) in plant_outcomes_m70())
        self.assertEqual(sorted(out), [1, 2, 3, 4, 5, 6])
        for n, (name, live, planted) in sorted(out.items()):
            self.assertEqual(live, [], "live check %s (plant %d) is not green: %r" % (name, n, live))
            self.assertNotEqual(planted, [], "plant %d does not red %s" % (n, name))

    def test_plant_1_puts_the_word_slot_back_in_a_place_sentence_and_the_word_test_names_it(self):
        files, _ = run3(plant_copy_m70(1), overrides=OVERRIDES)
        probs = word_problems(files, LIST_WORDS)
        self.assertTrue(any("'slot' outside a reason cell (column 'where it goes in the new row form, or why it is dropped')" in p for p in probs), probs[:3])

    def test_plant_2_removes_the_definitions_paragraph_and_every_word_in_a_reason_cell_is_undefined(self):
        files, _ = run3(plant_copy_m70(2), overrides=OVERRIDES)
        probs = word_problems(files, LIST_WORDS)
        for w in ("slot", "pattern row", "pattern", "fingerprint"):
            self.assertIn("%s: %r is in a reason cell and the head paragraph does not define it" % (OUT_A, w), probs)

    def test_plant_3_changes_one_rulings_treatment_and_the_row_digest_moves(self):
        files, _ = run3(TOOL_DIR, overrides=plant_overrides_m70())
        got = digests_of(files)
        self.assertNotEqual(got["A-ROWS"], BEFORE_DIGEST["A-ROWS"])
        self.assertNotEqual(got["B-ROWS"], BEFORE_DIGEST["B-ROWS"])
        self.assertEqual(got["A-SHAPE"], BEFORE_DIGEST["A-SHAPE"])

    def test_plant_4_removes_one_definition_and_only_that_word_is_undefined(self):
        files, _ = run3(plant_copy_m70(4), overrides=OVERRIDES)
        probs = [p for p in word_problems(files, LIST_WORDS) if "does not define it" in p]
        self.assertEqual(probs, ["%s: 'fingerprint' is in a reason cell and the head paragraph does not define it" % OUT_A])


PLANT_TERMS_M70 = {
    1: ("(r'^equals the object slot', 'the object field of the row'),", "(r'^equals the object slot', 'the object slot'),"),
    2: ("    if defs:\n", "    if False:\n"),
    4: ('    (r"\\bfingerprints?\\b", "A fingerprint is a hash of the content."),\n', ""),
    5: ('"counts with no translation run over any row). LIMIT: "', '"census files with no translation run over any row). LIMIT: "'),
}
M70_PLANT3_OLD = "O13\tCREATE-INFO\tkind\tD\tfollows the object prefix\tRULED-DROP\t"


def plant_copy_m70(n):
    folder = scratch_dir()
    src = read(TOOL).decode("utf-8")
    old, new = PLANT_TERMS_M70[n]
    assert src.count(old) == 1, "plant %d term occurs %d times" % (n, src.count(old))
    write(os.path.join(folder, "papers_tables.py"), src.replace(old, new))
    return folder


def plant_overrides_m70():
    """a scratch copy of the shipped overrides with ONE ruling's treatment changed (O13: RULED-DROP to RULED-KEEP)."""
    d = scratch_dir()
    txt = read(OVERRIDES).decode("utf-8")
    assert txt.count(M70_PLANT3_OLD) == 1
    p = os.path.join(d, "ov.tsv")
    write(p, txt.replace(M70_PLANT3_OLD, "O13\tCREATE-INFO\tkind\tD\tfollows the object prefix\tRULED-KEEP\t"))
    return p


def plant_outcomes_m70():
    """[(n, the check that must red, live problems, plant problems)], each plant against the check the plan names."""
    out = []
    live_files = m70_real()
    live_words = word_problems(live_files, LIST_WORDS)

    def words_of(tool_dir):
        files, _ = run3(tool_dir, overrides=OVERRIDES)
        return word_problems(files, LIST_WORDS)

    def moved_of(overrides):
        files, why = run3(TOOL_DIR, overrides=overrides)
        if files is None:
            return ["the tool refused: " + str(why)]
        got = digests_of(files)
        return ["%s moved" % k for k in sorted(got) if got[k] != BEFORE_DIGEST[k]]

    out.append((1, "A2 (i) the word test", live_words, words_of(plant_copy_m70(1))))
    out.append((2, "A2 (i) the word test", live_words, words_of(plant_copy_m70(2))))
    out.append((3, "A2 (ii) nothing else moved", moved_of(OVERRIDES), moved_of(plant_overrides_m70())))
    out.append((4, "A2 (i) the word test", live_words, words_of(plant_copy_m70(4))))
    out.append((5, "A2 (i) the word test (a new word, census, put back in the provenance line)", live_words, words_of(plant_copy_m70(5))))
    out.append((6, "A2 (i) the exemption cannot widen (listed words added to a place sentence, a decided-by cell, a token-appendix operation cell)",
                live_words, word_problems(put_word_in(put_word_in(put_word_in(live_files, OUT_A, "where it goes in the new row form, or why it is dropped", "THIN"), OUT_A, "decided by", "RANK-FLIP"),
                                                       OUT_T, "operation", "probe"), LIST_WORDS)))
    return out


# ============================================================================================================================== C9-MAINT-71: THE VIEW TEXT LINE SAYS 7 OF 42
# C9-MAINT-71 (planning/exec/C9-MAINT-71-THE-APPENDIX-A-LINE-FOR-A-VIEWS-TEXT-SAYS-7-OF-42-AT-THE-GENERATOR-AND-THE-REGENERATED-APPENDIX-IS-A-VERSION-2-BESIDE-THE-OWNERS-COPY.md, plan sha256
# a25d17e357d23a110d8ca13662c33bee343c40927f17a711c4f835754bfaf6d9). New cases only. The cases above run on the shipped overrides cut before the ruling this unit adds (setUpModule), so they keep
# proving the files the owner holds; these cases run on the shipped file whole.
#   T17  A2 (i) the version 2 line for CREATE-VIEW text says 7 of 42 and names the three populations, and a line-by-line diff against the owner's files prints exactly the INPUTS line, the two count
#        lines and that line (Appendix B: the same, with its mapped line); A2 (ii) the counts; A2 (iii) the owner's three files are byte-equal to the hashes taken at the A0; A2 (iv) two runs give
#        equal bytes; A2 (v) the word test of C9-MAINT-70 passes on the new files; the three version 2 files equal the regeneration
#   T17b the mechanism: a corrected check result applies to exactly one line that the check-result rule treats, and refuses in every other case
#   T18  A2 (vi) three plants, each run once on the real check before it was believed

M71_SUFFIX = "-VERSION-2"
V2_NAME = dict((n, n[:-3] + M71_SUFFIX + ".md") for n in (OUT_A, OUT_B, OUT_T))
# the owner's three files, sha256 taken by command at the A0 of this unit before any edit (typed)
OWNER_SHA = {OUT_A: "27758b1402dccd27fba6db4447ed618def69494fe58baa0e47b7457548095a3b",
             OUT_B: "578f4cdd249f2d26a3e67c06d7a9a3aca0ce68e5e70c9403767ea8dcb6aaf0c6",
             OUT_T: "49975fb3d1bf014ccc6f8852f95b7ac7f90912309ef4c6f23572b3d820f459e9"}
# the counts with the ruling applied: one line moves from "worked out again" to "dropped where its rule holds, kept on the rows that break it"; the totals stay 359 and 737
M71_A = dict(RULED_A, **{"DROP-RECOMPUTED": 5, "KEEP-EXCEPTIONS": 5})
M71_B = dict(RULED_B, **{"DROP-RECOMPUTED": 5, "KEEP-EXCEPTIONS": 5})
KEPT_LABEL = "dropped where its rule holds, kept on the rows that break the rule"
WORKED_LABEL = "dropped and worked out again"
M71 = {}


def m71_real():
    """the real run with the SHIPPED overrides whole (the ruling included), the two further weight tables: the regeneration command's invocation."""
    if "files" not in M71:
        files, why = run3(TOOL_DIR, overrides=OVERRIDES_SHIPPED, rulings=True)
        assert files is not None, why
        M71["files"] = files
    return M71["files"]


def owner_files():
    return dict((n, read(os.path.join(METHOD, n)).decode("utf-8")) for n in (OUT_A, OUT_B, OUT_T))


def line_label(ln):
    """what a changed line is, for the diff: the INPUTS line, a count line (by its first cell), or an entry row (by its id)."""
    if ln.startswith("INPUTS (the counting script's files"):
        return "INPUTS"
    m = re.match(r"\| ([AB]\d{3}) \|", ln)
    if m:
        return "ROW " + m.group(1)
    if ln.startswith("| ") and re.search(r"\| \d+ \|$", ln):
        return "COUNT " + cells(ln)[0]
    return "OTHER " + ln[:60]


def changed_labels(old, new):
    """the labels of the lines that differ, line by line; a difference in the number of lines is itself a label."""
    a, b = old.split("\n"), new.split("\n")
    if len(a) != len(b):
        return ["LINE-COUNT %d to %d" % (len(a), len(b))]
    return sorted(line_label(y) for x, y in zip(a, b) if x != y)


M71_EXPECT = {OUT_A: sorted(["INPUTS", "COUNT " + KEPT_LABEL, "COUNT " + WORKED_LABEL, "ROW A251"]),
              OUT_B: sorted(["INPUTS", "COUNT " + KEPT_LABEL, "COUNT " + WORKED_LABEL, "ROW B576"]),
              OUT_T: ["INPUTS"]}


def check_m71_i(files):
    """A2 (i): the line for CREATE-VIEW text says 7 of 42 and names the three populations (12 and 23), and the diff against the owner's files is exactly the expected lines. -> problems."""
    if files is None:
        return ["the tool refused or failed: there is no table"]
    probs = []
    by = dict(((c[2], c[3]), c) for c in table_rows(files[OUT_A], r"A\d{3}"))
    row = by[("CREATE-VIEW", "text")]
    if row[7] != "KEEP-EXCEPTIONS":
        probs.append("A251 treatment is %s, not the kept-on-the-rows-that-break-it treatment" % row[7])
    if row[8] != "7/42":
        probs.append("A251 check result is %s, not 7/42" % row[8])
    for need in ("7 master views", "12 bound tree nodes", "23 derived tree nodes", "the other 35"):
        if need not in row[9]:
            probs.append("A251 place sentence does not say %r" % need)
    owner = owner_files()
    for n in (OUT_A, OUT_B, OUT_T):
        got = changed_labels(owner[n], files[n])
        if got != M71_EXPECT[n]:
            probs.append("%s: the lines that differ from the owner's file are %r, expected %r" % (n, got, M71_EXPECT[n]))
    return probs


class TestT17TheViewTextLine(unittest.TestCase):
    def test_the_shipped_overrides_are_the_baseline_plus_the_one_ruling(self):
        cut = read(OVERRIDES)                                       # the scratch copy setUpModule made
        self.assertEqual(hashlib.sha256(cut).hexdigest(), OVERRIDES_BEFORE_M71_SHA)
        shipped = read(OVERRIDES_SHIPPED).decode("utf-8")
        self.assertTrue(shipped.encode("utf-8").startswith(cut))
        rows = [ln.split("\t") for ln in shipped.split("\n") if ln.strip() and not ln.startswith("#")]
        self.assertEqual(len(rows), 26 + 7)                         # AWIG-REFOUND-T2C adds seven (pinned in TestT20)
        self.assertEqual(hashlib.sha256("\n".join("\t".join(r[:6]) for r in rows[:25]).encode("utf-8")).hexdigest(), OVERRIDES_FIRST_SIX_SHA)
        self.assertEqual(set(len(r) for r in rows[:25]), {9})
        o23 = rows[25]
        self.assertEqual((len(o23), o23[0], o23[1], o23[2], o23[3]), (10, "O23", "CREATE-VIEW", "text", "D"))
        self.assertEqual((o23[5], o23[7], o23[9]), ("-", "-", "7/42"))

    def test_the_view_text_line_reads_7_of_42_and_names_the_three_populations(self):
        f = m71_real()
        self.assertEqual(check_m71_i(f), [])
        line = [ln for ln in f[OUT_A].split("\n") if ln.startswith("| A251 |")][0]
        self.assertIn("| " + KEPT_LABEL + " | 7/42 |", line)
        self.assertIn("(the check result 7/42 is under 100 percent)", line)
        self.assertTrue(line.endswith("| built-in: worked out again |"))
        self.assertNotIn("| 42/42 | dropped and worked out again", line)
        place = cells(line)[9]
        for need in ("kept on the 35 rows that break it", ". My ruling O23 on the check result: The text is exact on the 7 master views", "12 bound tree nodes", "23 derived tree nodes", "in 3 of them it is the same as the fold's name",
                     "in the other 9 no field of the row holds it", "14 of the 23 begin with the parent's label, 9 do not"):
            self.assertIn(need, place)
        bline = [ln for ln in f[OUT_B].split("\n") if ln.startswith("| B576 |")][0]
        self.assertIn("| A251 |", bline)
        self.assertIn(place, bline)

    def test_the_counts_are_359_and_737_with_one_line_moved_each_way_and_appendix_b_follows(self):
        f = m71_real()
        self.assertEqual(check_i(f, REAL["src_a"], REAL["src_b"], M71_A, M71_B), [])
        self.assertIn("| " + KEPT_LABEL + " | 5 |", f[OUT_A])
        self.assertIn("| " + WORKED_LABEL + " | 5 |", f[OUT_A])
        self.assertIn("| " + KEPT_LABEL + " | 5 |", f[OUT_B])
        self.assertIn("| " + WORKED_LABEL + " | 5 |", f[OUT_B])
        self.assertIn("| (total) | 359 |", f[OUT_A])
        self.assertIn("| (total) | 737 |", f[OUT_B])
        self.assertIn("No ruling yet: 0 (none: every line is ruled)", f[OUT_A])

    def test_the_owners_three_files_are_byte_equal_to_the_hashes_taken_at_the_a0_and_the_baseline_regeneration_still_equals_them(self):
        for n in (OUT_A, OUT_B, OUT_T):
            self.assertEqual(sha(os.path.join(METHOD, n)), OWNER_SHA[n], n)
        base, why = run3(TOOL_DIR, overrides=OVERRIDES)
        self.assertIsNotNone(base, why)
        for n in (OUT_A, OUT_B, OUT_T):
            self.assertEqual(base[n].encode("utf-8"), read(os.path.join(METHOD, n)), n)

    def test_two_runs_give_equal_bytes(self):
        a, _ = run3(TOOL_DIR, overrides=OVERRIDES_SHIPPED, rulings=True)
        b, _ = run3(TOOL_DIR, overrides=OVERRIDES_SHIPPED, rulings=True)
        for n in (OUT_A, OUT_B, OUT_T, OUT_C):
            self.assertEqual(a[n].encode("utf-8"), b[n].encode("utf-8"), n)

    def test_the_three_version_2_files_beside_the_owners_equal_the_regeneration(self):
        f, why = run3(TOOL_DIR, overrides=overrides_v2(), rulings=True)             # the file as it stood when version 2 was written: AWIG-REFOUND-T2C added rows after it
        self.assertIsNotNone(f, why)
        for n in (OUT_A, OUT_B, OUT_T):
            path = os.path.join(METHOD, V2_NAME[n])
            self.assertTrue(os.path.isfile(path), V2_NAME[n])
            self.assertEqual(read(path), f[n].encode("utf-8"), V2_NAME[n])
            self.assertNotEqual(V2_NAME[n], n)

    def test_the_word_test_of_the_earlier_unit_passes_on_the_new_files_and_they_hold_no_old_estate_name(self):
        files = dict((n, read(os.path.join(METHOD, V2_NAME[n])).decode("utf-8")) for n in (OUT_A, OUT_B, OUT_T))
        self.assertEqual(word_problems(files, LIST_WORDS), [])
        self.assertTrue(reason_words_in(files, LIST_WORDS))             # not vacuous: list words do sit in reason cells, and are defined
        # the old estate name occurs in these files only where the census itself holds it (a raw key name of a guest-held file, kept by the rename ruling): exactly as the owner's files hold it
        owner = owner_files()
        for n, t in files.items():
            self.assertEqual(re.findall(r"[\w./-]*gov[-_]?os[\w./-]*", t, re.I), re.findall(r"[\w./-]*gov[-_]?os[\w./-]*", owner[n], re.I), n)

    def test_no_other_line_changed_its_treatment_its_check_result_or_its_place(self):
        f, owner = m71_real(), owner_files()
        a1, a2 = table_rows(owner[OUT_A], r"A\d{3}"), table_rows(f[OUT_A], r"A\d{3}")
        self.assertEqual(len(a1), len(a2))
        moved = [x[0] for x, y in zip(a1, a2) if x != y]
        self.assertEqual(moved, ["A251"])
        b1, b2 = table_rows(owner[OUT_B], r"B\d{3}"), table_rows(f[OUT_B], r"B\d{3}")
        self.assertEqual([x[0] for x, y in zip(b1, b2) if x != y], ["B576"])


def build_error(extra_rows, base=None):
    """build the tool's tables with the baseline overrides plus EXTRA_ROWS (tab-joined lines); returns (None, the Refusal text) or (the line objects, None)."""
    d = scratch_dir()
    p = os.path.join(d, "ov.tsv")
    write(p, read(base or OVERRIDES) + ("\n".join(extra_rows) + "\n").encode("utf-8"))
    T = load_tool(TOOL_DIR)
    try:
        res = T.build(Q4, PATHS, Q3, p, N_A, N_F, None, None, True)
    except T.Refusal as e:
        return None, str(e)
    return res, None


def row10(oid, action, field, cls, reason, fix, treatment="-", group="-", place="a place", basis="a basis"):
    return "\t".join([oid, action, field, cls, reason, treatment, place, group, basis, fix])


class TestT17bTheCorrectedCheckResult(unittest.TestCase):
    def test_a_second_correction_on_another_line_moves_that_line_only(self):
        res, why = build_error([row10("O24", "CREATE-INFO", "name", "D", "equals the object after the first colon", "27/31", place="a second correction")])
        self.assertIsNone(why)
        L = dict(((x.action, x.field), x) for x in res.lines)[("CREATE-INFO", "name")]
        self.assertEqual((L.treatment, L.probe, L.rule, L.override), ("KEEP-EXCEPTIONS", "27/31", "R-D-PROBE", "O24"))
        self.assertIn("kept on the 4 rows that break it", L.place)
        self.assertTrue(L.place.endswith(". My ruling O24 on the check result: a second correction"))
        base, _ = build_error([])
        a, b = dict(((x.aid), x) for x in base.lines), dict(((x.aid), x) for x in res.lines)
        self.assertEqual([k for k in a if (a[k].treatment, a[k].probe, a[k].place, a[k].rule) != (b[k].treatment, b[k].probe, b[k].place, b[k].rule)], [L.aid])

    def test_a_correction_applies_to_exactly_one_line(self):
        for fields, word in (
                (("NO-SUCH-ACTION", "name", "D", "*"), "not one"),               # a stale ruling
                (("*", "name", "D", "*"), "not one")):                           # a wide match
            _, why = build_error([row10("O24", *fields, fix="1/2")])
            self.assertIsNotNone(why, fields)
            self.assertIn(word, why)

    def test_a_correction_that_corrects_nothing_or_is_not_a_fraction_refuses(self):
        _, why = build_error([row10("O24", "CREATE-INFO", "name", "D", "equals the object after the first colon", "28/31")])
        self.assertIn("corrects nothing", why)
        for bad in ("7-42", "43/42", "0/0", "x/y", "7/"):
            _, why = build_error([row10("O24", "CREATE-INFO", "name", "D", "equals the object after the first colon", bad)])
            self.assertIsNotNone(why, bad)
            self.assertIn("corrected check result", why)

    def test_a_correction_keeps_the_built_in_treatment_so_a_treatment_or_a_group_refuses(self):
        for kw in (dict(treatment="RULED-KEEP"), dict(group="a heading")):
            _, why = build_error([row10("O24", "CREATE-INFO", "name", "D", "equals the object after the first colon", "27/31", **kw)])
            self.assertIn("keeps the built-in treatment", why)
        _, why = build_error([row10("O24", "CREATE-INFO", "name", "D", "equals the object after the first colon", "27/31", place="-")])
        self.assertIn("needs a place and a basis", why)

    def test_two_corrections_of_one_line_refuse(self):
        _, why = build_error([row10("O24", "CREATE-INFO", "name", "D", "equals the object after the first colon", "27/31"),
                              row10("O25", "CREATE-INFO", "name", "D", "equals the object after the first colon", "26/31")])
        self.assertIn("already corrects", why)

    def test_a_correction_on_a_line_the_check_result_rule_does_not_treat_refuses(self):
        # CREATE-ACTOR role is class A (kept as it is): the reason holds no check result to correct
        _, why = build_error([row10("O24", "CREATE-ACTOR", "role", "A", "*", "1/2")])
        self.assertIn("corrects a check result", why)
        # a class C line carried by the object slot: the slot rule, not the check-result rule, decides it
        res, _ = build_error([])
        slot = [x for x in res.lines if x.rule == "R-C-SLOT"][0]
        _, why = build_error([row10("O24", slot.action, re.escape(slot.field), slot.cls, "*", "1/2")])
        self.assertIsNotNone(why)

    def test_an_old_nine_field_file_is_read_as_before_and_a_ruling_still_cannot_overwrite_a_built_in_treatment(self):
        res, why = build_error([])
        self.assertIsNone(why)
        self.assertTrue(all(o.probe_fix == "-" for o in res.overrides))
        _, why = build_error(["\t".join(["O24", "CREATE-INFO", "name", "D", "*", "RULED-KEEP", "a place", "-", "a basis"])])
        self.assertIn("already treats", why)


class TestT19TheSwitch(unittest.TestCase):
    def test_switch_off_the_shipped_overrides_with_o23_reproduce_the_owners_three_files_byte_equal(self):
        off, why = run3(TOOL_DIR, overrides=OVERRIDES_SHIPPED)                     # the default: rulings=False
        self.assertIsNotNone(off, why)
        owner = owner_files()
        self.assertEqual(changed_labels(owner[OUT_A], off[OUT_A]), ["INPUTS"])
        self.assertEqual(changed_labels(owner[OUT_B], off[OUT_B]), ["INPUTS"])
        self.assertEqual(changed_labels(owner[OUT_T], off[OUT_T]), ["INPUTS"])

    def test_switch_on_the_shipped_overrides_give_the_three_version_2_files(self):
        on, why = run3(TOOL_DIR, overrides=overrides_v2(), rulings=True)
        self.assertIsNotNone(on, why)
        for n in (OUT_A, OUT_B, OUT_T):
            self.assertEqual(on[n].encode("utf-8"), read(os.path.join(METHOD, V2_NAME[n])), n)
        # with the file as it stands now (the seven rows added) and the first switch alone, the tables are version 2 but for the INPUTS line: the second switch is off
        now, why = run3(TOOL_DIR, overrides=OVERRIDES_SHIPPED, rulings=True)
        self.assertIsNotNone(now, why)
        for n in (OUT_A, OUT_B, OUT_T):
            self.assertEqual(changed_labels(read(os.path.join(METHOD, V2_NAME[n])).decode("utf-8"), now[n]), ["INPUTS"], n)

    def test_the_default_is_off_for_build_and_for_the_command(self):
        T = load_tool(TOOL_DIR)
        res = T.build(Q4, PATHS, Q3, OVERRIDES_SHIPPED, N_A, N_F)
        L = dict(((x.action, x.field), x) for x in res.lines)[("CREATE-VIEW", "text")]
        self.assertEqual((L.treatment, L.probe), ("DROP-RECOMPUTED", "42/42"))
        self.assertIn("--apply-check-rulings", read(TOOL).decode("utf-8"))
        self.assertIn("--apply-check-rulings", read(os.path.join(HERE, "..", "planning", "evidence", "C9-MAINT-71-THE-APPENDIX-A-LINE-FOR-A-VIEWS-TEXT-SAYS-7-OF-42-AT-THE-GENERATOR-AND-THE-REGENERATED-APPENDIX-IS-A-VERSION-2-BESIDE-THE-OWNERS-COPY", "commands", "regen.sh")).decode("utf-8"))


M71_PLANT3_OLD = "        pr = (fix[0], fix[1])\n"


M71_PLANT4_OLD = "    if check_rulings:\n"


def plant_copy_m71(n=3):
    folder = scratch_dir()
    src = read(TOOL).decode("utf-8")
    old, new = (M71_PLANT3_OLD, "        pr = pr\n") if n == 3 else (M71_PLANT4_OLD, "    if False:\n")
    assert src.count(old) == 1, "plant %d term occurs %d times" % (n, src.count(old))
    write(os.path.join(folder, "papers_tables.py"), src.replace(old, new))
    return folder


def plant_overrides_m71(n):
    """a scratch copy of the SHIPPED overrides: plant 1 without the O23 row; plant 2 with a second correction (another id) after it."""
    d = scratch_dir()
    lines = read(OVERRIDES_SHIPPED).decode("utf-8").split("\n")
    p = os.path.join(d, "ov.tsv")
    if n == 1:
        kept = [ln for ln in lines if not ln.startswith("O23\t")]
        assert len(kept) == len(lines) - 1
        write(p, "\n".join(kept))
    else:
        write(p, "\n".join(lines).rstrip("\n") + "\n" + row10("O24", "CREATE-INFO", "name", "D", "equals the object after the first colon", "27/31", place="a second id") + "\n")
    return p


def plant_outcomes_m71():
    """[(n, the check that must red, live problems, plant problems)]."""
    live = check_m71_i(m71_real())
    out = []
    f1, _ = run3(TOOL_DIR, overrides=plant_overrides_m71(1), rulings=True)
    out.append((1, "A2 (i) the view text line and the diff (the ruling O23 removed)", live, check_m71_i(f1)))
    f2, _ = run3(TOOL_DIR, overrides=plant_overrides_m71(2), rulings=True)
    out.append((2, "A2 (i) the view text line and the diff (the correction applied to a second id)", live, check_m71_i(f2)))
    f3, _ = run3(plant_copy_m71(), overrides=OVERRIDES_SHIPPED, rulings=True)
    out.append((3, "A2 (i) the view text line and the diff (the check result printed as 42 of 42 again)", live, check_m71_i(f3)))
    f4, _ = run3(plant_copy_m71(4), overrides=OVERRIDES_SHIPPED, rulings=True)
    out.append((4, "A2 (i) the view text line and the diff (the switch ignored: always off)", live, check_m71_i(f4)))
    return out


class TestT18Plants(unittest.TestCase):
    def test_the_plant_term_occurs_exactly_once(self):
        self.assertEqual(read(TOOL).decode("utf-8").count(M71_PLANT3_OLD), 1)
        self.assertEqual(read(TOOL).decode("utf-8").count(M71_PLANT4_OLD), 1)
        self.assertEqual(sum(1 for ln in read(OVERRIDES_SHIPPED).decode("utf-8").split("\n") if ln.startswith("O23\t")), 1)

    def test_each_live_check_is_empty_and_each_plants_check_is_not(self):
        out = plant_outcomes_m71()
        self.assertEqual([x[0] for x in out], [1, 2, 3, 4])
        for (n, name, live, planted) in out:
            self.assertEqual(live, [], "live check %s (plant %d) is not green: %r" % (name, n, live))
            self.assertNotEqual(planted, [], "plant %d does not red %s" % (n, name))

    def test_plant_3_prints_42_of_42_again_in_the_view_text_line(self):
        f3, _ = run3(plant_copy_m71(), overrides=OVERRIDES_SHIPPED, rulings=True)
        row = dict(((c[2], c[3]), c) for c in table_rows(f3[OUT_A], r"A\d{3}"))[("CREATE-VIEW", "text")]
        self.assertEqual((row[7], row[8]), ("DROP-RECOMPUTED", "42/42"))

# ============================================================================================================================ AWIG-REFOUND-T2C: A NAMED RULING MAY REPLACE A BUILT-IN TREATMENT
#   T20  the second switch and the SUPERSEDES clause (archi, board :8312 (1)): with both switches off the tables are the owner's files and version 2 (INPUTS line aside); with the second switch on, the seven
#        lines the rulings moved print as ruled and show the built-in rule and the board line they replace; every other line equals version 2; a ruling with no clause over a built-in treatment still
#        refuses, switch on or off; a clause must name the rule that really treats the line and apply to exactly one line; the version 3 set beside the owner's files and version 2 equals the regeneration
#   T21  A2 (vi) plants, each run once on the real check before it was believed (planning/evidence/AWIG-REFOUND-T2C-*/A2-vi-plants-first-run.txt)

T2C_V3_NAME = dict((n, n[:-3] + "-VERSION-3.md") for n in (OUT_A, OUT_B, OUT_T))
# version 2's three files, sha256 taken by command at the A0 of AWIG-REFOUND-T2C before any edit (typed)
V2_SHA = {OUT_A: "b6a003d1d8b97ec0d795ddf55b03330666a047d27730de98757dadd0f30b49b8",
          OUT_B: "97e5cac0238c5e4fef8e2c06639f9b2bd29b8e3d967b51ecdd936b35357999ce",
          OUT_T: "9251d4b42e2b2c920dbe6ff47ae239b72af0994587cbee6470cad465bd8526b5"}
T2C_BUILTIN_LABEL = {"R-A": "built-in: class A stays", "R-C-REL": "built-in: row linking two things"}
T2C_REL_PLACE = "becomes a row linking two things: the object and target fields both filled, the order mark attached (design/76 7.4)"
# the seven lines, typed by hand from the A0 census and archi's lines: (Appendix A id, action, field as Appendix A prints it, the ruled treatment, the built-in rule it replaces, the board line, the override id)
T2C_SEVEN = [
    ("A001", "CREATE-ACTOR", "actor_class", "RULED-RELATION", "R-A", "8155", "O24"),
    ("A003", "CREATE-ACTOR", "role", "RULED-RELATION", "R-A", "8172", "O25"),
    ("A235", "CREATE-TUNNEL", "permitted", "RULED-RELATION", "R-A", "8172", "O26"),
    ("A238", "CREATE-VIEW", "bind", "RULED-RELATION", "R-A", "8218", "O27"),
    ("A004", "CREATE-INFO", "amends", "RULED-OTHER", "R-C-REL", "8245", "O28"),
    ("A010", "CREATE-INFO", "composed_from", "RULED-OTHER", "R-C-REL", "8245", "O29"),
    ("A011", "CREATE-INFO", "composed_from.<pack>", "RULED-OTHER", "R-C-REL", "8245", "O30"),
]
T2C_IDS = [x[0] for x in T2C_SEVEN]
T2C_COUNT_A = dict(M71_A, **{"KEEP-PAYLOAD": 172, "RELATION-ROW": 4, "RULED-RELATION": 4, "RULED-OTHER": 15})
T2C_COUNT_B = dict(M71_B, **{"KEEP-PAYLOAD": 474, "RELATION-ROW": 4, "RULED-RELATION": 4, "RULED-OTHER": 16})
T2C = {}


def v3_real():
    """the real run with the SHIPPED overrides whole, both switches on, the two further weight tables: the version 3 regeneration."""
    if "files" not in T2C:
        files, why = run3(TOOL_DIR, overrides=OVERRIDES_SHIPPED, rulings=True, supersede=True)
        assert files is not None, why
        T2C["files"] = files
    return T2C["files"]


def v2_files():
    return dict((n, read(os.path.join(METHOD, V2_NAME[n])).decode("utf-8")) for n in (OUT_A, OUT_B, OUT_T))


def count_cells(text):
    """{printed label: count} of the COUNT BY WHAT HAPPENS TO THE FIELD table of an appendix."""
    out = {}
    on = False
    for ln in text.split("\n"):
        if ln.startswith("## COUNT BY"):
            on = True
        elif on and ln.startswith("## "):
            break
        elif on and re.match(r"\| .* \| \d+ \|$", ln) and not ln.startswith("| (total)") and not ln.startswith("| what happens"):
            c = cells(ln)
            out[c[0]] = int(c[1])
    return out


def check_t2c_i(default_files):
    """A2 (i) DEFAULT UNCHANGED: with both switches off the three tables are the owner's three files but for the INPUTS line. -> problems."""
    if default_files is None:
        return ["the tool refused or failed: there is no table"]
    owner = owner_files()
    return ["%s: the lines that differ from the owner's file are %r, expected only the INPUTS line" % (n, changed_labels(owner[n], default_files[n]))
            for n in (OUT_A, OUT_B, OUT_T) if changed_labels(owner[n], default_files[n]) != ["INPUTS"]]


def check_t2c_ii(files):
    """A2 (ii) THE SEVEN: each prints as ruled and shows the built-in rule and the board line it replaces; every other line of A and B equals version 2; the counts are the typed ones. -> problems."""
    if files is None:
        return ["the tool refused or failed: there is no table"]
    probs = []
    v2 = v2_files()
    a, a2 = dict((c[0], c) for c in table_rows(files[OUT_A], r"A\d{3}")), dict((c[0], c) for c in table_rows(v2[OUT_A], r"A\d{3}"))
    b, b2 = dict((c[0], c) for c in table_rows(files[OUT_B], r"B\d{3}")), dict((c[0], c) for c in table_rows(v2[OUT_B], r"B\d{3}"))
    if sorted(a) != sorted(a2) or sorted(b) != sorted(b2):
        return ["the ids of the entries are not version 2's"]
    for (aid, action, field, token, rule, board, oid) in T2C_SEVEN:
        row = a[aid]
        if (row[2], row[3]) != (action, field):
            probs.append("%s is %s %s, not %s %s" % (aid, row[2], row[3], action, field))
        if row[7] != token:
            probs.append("%s prints %s, not the ruled %s" % (aid, row[7], token))
        want = "OVERRIDE %s, over %s (board :%s)" % (oid, T2C_BUILTIN_LABEL[rule], board)
        if row[12] != want:
            probs.append("%s decided-by is %r, expected %r" % (aid, row[12], want))
        old = a2[aid]
        if "My ruling at board :%s replaces the built-in treatment (%s), which was: %s" % (board, T2C_BUILTIN_LABEL[rule], old[9]) not in row[9]:
            probs.append("%s place does not show the built-in rule, its old treatment and the board line" % aid)
        if old[9] == row[9] or old[7] == row[7]:
            probs.append("%s did not move from version 2" % aid)
    for aid in sorted(a):
        if aid not in T2C_IDS and a[aid] != a2[aid]:
            probs.append("%s differs from version 2 and is not one of the seven" % aid)
    for bid in sorted(b):
        if b[bid][1] not in T2C_IDS and b[bid] != b2[bid]:
            probs.append("%s (line %s) differs from version 2 and is not under one of the seven" % (bid, b[bid][1]))
        if b[bid][1] in T2C_IDS:
            row = b[bid]
            tok = [x[3] for x in T2C_SEVEN if x[0] == row[1]][0]
            if row[9] != tok or ("replaces the built-in treatment" not in row[10]):
                probs.append("%s (line %s) does not follow its Appendix A line" % (bid, row[1]))
    if changed_labels(v2[OUT_T], files[OUT_T]) != ["INPUTS"]:
        probs.append("the token appendix differs from version 2 beyond the INPUTS line")
    for name, expect, total in ((OUT_A, T2C_COUNT_A, N_A), (OUT_B, T2C_COUNT_B, N_F)):
        got = count_cells(files[name])
        want = dict((LABEL_OF[t], n) for t, n in expect.items())
        if got != want:
            probs.append("%s: the counts are %r, expected %r" % (name, got, want))
    if "No ruling yet: 0 (none: every line is ruled)" not in files[OUT_A]:
        probs.append("Appendix A still has lines with no ruling")
    return probs


LABEL_OF = dict((tok, lab) for lab, tok in LABEL_TO_TOKEN.items())


def clauseless_row(oid, aid_row):
    """a plain ruling (no clause) over the line of one of the seven, as the tool's tenth-and-eleventh-field-free form: nine fields."""
    (aid, action, field, token, rule, board, _o) = aid_row
    return "\t".join([oid, action, re.escape(field).replace("\\<", "<").replace("\\>", ">"), "*", "*", token, "a place", "-", "a basis"])


def build_with(tool_dir, base, rows, rulings, supersede):
    """build with the BASE overrides plus the tab-joined ROWS; -> (None, the refusal text) or (the lines, None)."""
    d = scratch_dir()
    p = os.path.join(d, "ov.tsv")
    write(p, read(base) + ("\n".join(rows) + "\n" if rows else "").encode("utf-8"))
    T = load_tool(tool_dir)
    try:
        return T.build(Q4, PATHS, Q3, p, N_A, N_F, None, None, rulings, supersede), None
    except T.Refusal as e:
        return None, str(e)


def check_t2c_iii(tool_dir=TOOL_DIR, shipped=OVERRIDES_SHIPPED):
    """A2 (iii) REFUSAL STANDS: the shipped overrides generate under both switches (no ruling without its clause sits over a built-in treatment), and a ruling with no clause over each of the seven
    lines refuses with the switch on and with it off. -> problems."""
    probs = []
    f, why = run3(tool_dir, overrides=shipped, rulings=True, supersede=True)
    if f is None:
        probs.append("the shipped overrides do not generate under both switches: %s" % why)
    for row in T2C_SEVEN:
        for rulings in (False, True):
            for sup in (False, True):
                res, why = build_with(tool_dir, overrides_v2(), [clauseless_row("Z1", row)], rulings, sup)
                if why is None or "already treats" not in why:
                    probs.append("a ruling without a clause over %s was not refused (check switch %s, supersede switch %s): %s" % (row[0], rulings, sup, why))
    return probs


def plant_overrides_t2c(n):
    """a scratch copy of the SHIPPED overrides for the data plants: 1 the row O24 without its clause; 2 the row O24 naming a rule that does not treat its line; 4 an eighth row for a line outside the seven."""
    lines = read(OVERRIDES_SHIPPED).decode("utf-8").split("\n")
    out = []
    for ln in lines:
        if n == 1 and ln.startswith("O24\t"):
            f = ln.split("\t")
            ln = "\t".join(f[:9])
        elif n == 2 and ln.startswith("O24\t"):
            ln = ln.replace("\tR-A@8155", "\tR-C-REL@8155")
        out.append(ln)
    if n == 4:
        T = load_tool(TOOL_DIR)
        res = T.build(Q4, PATHS, Q3, OVERRIDES_SHIPPED, N_A, N_F)
        other = [L for L in res.lines if L.rule == "R-A" and L.aid not in T2C_IDS][0]
        out = [x for x in out if x != ""] + ["\t".join(["O31", other.action, re.escape(other.field), other.cls, "*", "RULED-RELATION", "an eighth place", "-", "an eighth basis", "-", "R-A@8155"])] + [""]
        T2C["eighth"] = (other.aid, other.action, other.field)
    d = scratch_dir()
    p = os.path.join(d, "ov.tsv")
    write(p, "\n".join(out))
    return p


T2C_PLANT3_OLD = "q3_without6_path=None, check_rulings=False, supersede=False):"
T2C_PLANT5_OLD = '                if L.treatment != "UNRULED":\n                    raise Refusal("override %s rules'
T2C_PLANT6_OLD = "        if L.rule != o.sup_rule:\n"


def plant_copy_t2c(n):
    folder = scratch_dir()
    src = read(TOOL).decode("utf-8")
    old, new = {3: (T2C_PLANT3_OLD, "q3_without6_path=None, check_rulings=False, supersede=True):"),
                5: (T2C_PLANT5_OLD, '                if False:\n                    raise Refusal("override %s rules'),
                6: (T2C_PLANT6_OLD, "        if False:\n")}[n]
    assert src.count(old) == 1, "plant %d term occurs %d times" % (n, src.count(old))
    write(os.path.join(folder, "papers_tables.py"), src.replace(old, new))
    return folder


def plant_outcomes_t2c():
    """[(n, the check that must red, live problems, plant problems)]; plants 1 to 4 are the plan's, 5 and 6 are two more that remove the two refusals from the tool itself."""
    live_i = check_t2c_i(run3(TOOL_DIR, overrides=OVERRIDES_SHIPPED)[0])
    live_ii = check_t2c_ii(v3_real())
    live_iii = check_t2c_iii()
    out = []
    out.append((1, "A2 (iii) the shipped overrides generate under both switches (the row O24 without its clause)", live_iii, check_t2c_iii(shipped=plant_overrides_t2c(1))))
    f2, _ = run3(TOOL_DIR, overrides=plant_overrides_t2c(2), rulings=True, supersede=True)
    out.append((2, "A2 (ii) the seven print as ruled (the row O24 names a rule that does not treat its line)", live_ii, check_t2c_ii(f2)))
    out.append((3, "A2 (i) the default is unchanged (the second switch's default flipped on)", live_i, check_t2c_i(run3(plant_copy_t2c(3), overrides=OVERRIDES_SHIPPED)[0])))
    f4, _ = run3(TOOL_DIR, overrides=plant_overrides_t2c(4), rulings=True, supersede=True)
    out.append((4, "A2 (ii) every other line equals version 2 (an eighth row for a line outside the seven)", live_ii, check_t2c_ii(f4)))
    out.append((5, "A2 (iii) a ruling with no clause is refused (the refusal removed from the tool)", live_iii, check_t2c_iii(tool_dir=plant_copy_t2c(5))))
    f6, _ = run3(plant_copy_t2c(6), overrides=plant_overrides_t2c(2), rulings=True, supersede=True)
    out.append((6, "A2 (ii) the seven print as ruled (the rule-match check removed from the tool, and the row O24 naming the wrong rule)", live_ii, check_t2c_ii(f6)))
    return out


class TestT20TheSupersession(unittest.TestCase):
    def test_the_seven_rows_are_the_shipped_files_last_rows_and_each_is_typed_here(self):
        shipped = read(OVERRIDES_SHIPPED).decode("utf-8")
        self.assertEqual(shipped.count(T2C_MARK), 1)
        self.assertEqual(hashlib.sha256(read(overrides_v2())).hexdigest(), OVERRIDES_BEFORE_T2C_SHA)
        self.assertTrue(shipped.encode("utf-8").startswith(read(overrides_v2())))
        rows = [ln.split("\t") for ln in shipped.split("\n") if ln.strip() and not ln.startswith("#")]
        self.assertEqual(len(rows), 33)
        self.assertEqual(set(len(r) for r in rows[:25]), {9})
        self.assertEqual(len(rows[25]), 10)
        tail = rows[26:]
        self.assertEqual([r[0] for r in tail], [x[6] for x in T2C_SEVEN])
        for r, (aid, action, field, token, rule, board, oid) in zip(tail, T2C_SEVEN):
            self.assertEqual(len(r), 11, oid)
            self.assertEqual((r[1], r[5], r[7], r[9], r[10]), (action, token, "-", "-", "%s@%s" % (rule, board)), oid)
            self.assertNotIn("\\", r[6])
            self.assertTrue(re.compile(r[2]).fullmatch(field), oid)
            self.assertIn("board :" + board, r[8], oid)
        # the seventh-line block holds no sixth column twice: the first six columns of the earlier 26 rows are still the ones taken at the M70 A0
        self.assertEqual(hashlib.sha256("\n".join("\t".join(r[:6]) for r in rows[:25]).encode("utf-8")).hexdigest(), OVERRIDES_FIRST_SIX_SHA)

    def test_both_switches_off_the_tables_are_the_owners_files_and_the_second_switch_is_off_by_default(self):
        f, why = run3(TOOL_DIR, overrides=OVERRIDES_SHIPPED)
        self.assertEqual(check_t2c_i(f), [])
        f, why = run3(TOOL_DIR, overrides=OVERRIDES_SHIPPED, supersede=False)
        self.assertEqual(check_t2c_i(f), [])
        T = load_tool(TOOL_DIR)
        self.assertEqual(T.build.__defaults__[-2:], (False, False))
        res = T.build(Q4, PATHS, Q3, OVERRIDES_SHIPPED, N_A, N_F)
        by = dict((x.aid, x) for x in res.lines)
        for (aid, _a, _f, _t, rule, _b, _o) in T2C_SEVEN:
            self.assertEqual((by[aid].rule, by[aid].supersedes), (rule, None), aid)
        self.assertIn("--apply-superseding-rulings", read(TOOL).decode("utf-8"))

    def test_the_first_switch_alone_is_version_2_but_for_the_inputs_line(self):
        f, why = run3(TOOL_DIR, overrides=OVERRIDES_SHIPPED, rulings=True, supersede=False)
        self.assertIsNotNone(f, why)
        v2 = v2_files()
        for n in (OUT_A, OUT_B, OUT_T):
            self.assertEqual(changed_labels(v2[n], f[n]), ["INPUTS"], n)

    def test_both_switches_on_the_seven_print_as_ruled_and_show_what_they_replace_and_nothing_else_moves(self):
        self.assertEqual(check_t2c_ii(v3_real()), [])
        f = v3_real()
        line = [ln for ln in f[OUT_A].split("\n") if ln.startswith("| A001 |")][0]
        self.assertTrue(line.endswith("| my ruling O24, over built-in: class A stays (board :8155) |"))
        self.assertIn("My ruling at board :8155 replaces the built-in treatment (built-in: class A stays), which was: stays in the payload under the same name (actor_class)", line)
        blob = [ln for ln in f[OUT_A].split("\n") if ln.startswith("| A004 |")][0]
        self.assertIn("becomes a blob", blob)
        self.assertIn("which was: " + T2C_REL_PLACE, blob)
        self.assertIn("SUPERSEDED BUILT-IN TREATMENTS: 7", f[OUT_C])
        for aid in T2C_IDS:
            self.assertIn(aid + " |", f[OUT_C])

    def test_the_counts_follow_and_the_totals_stay(self):
        f = v3_real()
        self.assertIn("| (total) | 359 |", f[OUT_A])
        self.assertIn("| (total) | 737 |", f[OUT_B])
        self.assertEqual(count_cells(f[OUT_A])["stays in the payload"], 172)
        self.assertEqual(count_cells(f[OUT_A])["my ruling: becomes a row linking two things"], 4)
        self.assertEqual(count_cells(f[OUT_B])["my ruling: another way (the place sentence says how)"], 16)

    def test_two_runs_give_equal_bytes(self):
        a, _ = run3(TOOL_DIR, overrides=OVERRIDES_SHIPPED, rulings=True, supersede=True)
        for n in (OUT_A, OUT_B, OUT_T, OUT_C):
            self.assertEqual(a[n].encode("utf-8"), v3_real()[n].encode("utf-8"), n)

    def test_a_ruling_with_no_clause_over_a_built_in_treatment_is_refused_with_the_switch_on_and_off(self):
        self.assertEqual(check_t2c_iii(), [])
        # first match wins: against the shipped file, whose clause row comes first, the second switch on never reaches a clauseless row for the same line, and off it does and refuses
        res, why = build_with(TOOL_DIR, OVERRIDES_SHIPPED, [clauseless_row("Z1", T2C_SEVEN[0])], False, False)
        self.assertIn("already treats", why)
        res, why = build_with(TOOL_DIR, OVERRIDES_SHIPPED, [clauseless_row("Z1", T2C_SEVEN[0])], True, True)
        self.assertIn("applies to no line: a stale ruling", why)            # the clause row decided the line, so the later clauseless row is never reached

    def test_the_clause_must_be_well_formed(self):
        base = overrides_v2()
        ok = ["O24", "CREATE-ACTOR", "actor_class", "A", "*", "RULED-RELATION", "p", "-", "b", "-"]
        for bad, word in (("R-X@8155", "supersedes clause"), ("R-A@", "supersedes clause"), ("R-A8155", "supersedes clause"), ("R-A:8155", "supersedes clause"), ("-@8155", "supersedes clause"),
                          ("R-A@81x5", "supersedes clause"), ("R-A@8155 ", "supersedes clause"), ("@8155", "supersedes clause")):
            for sup in (False, True):
                res, why = build_with(TOOL_DIR, base, ["\t".join(ok + [bad])], False, sup)
                self.assertIn(word, why or "", bad)
        res, why = build_with(TOOL_DIR, base, ["\t".join(ok[:5] + ["-", "p", "grp", "b", "-", "R-A@8155"])], False, True)
        self.assertIn("needs a ruling treatment", why)
        res, why = build_with(TOOL_DIR, base, ["\t".join(ok[:9] + ["1/2", "R-A@8155"])], True, True)
        self.assertIn("keeps the built-in treatment", why)
        res, why = build_with(TOOL_DIR, base, ["\t".join(ok + ["R-A@8155", "extra"])], False, True)
        self.assertIn("expected 9, 10 or 11", why)
        res, why = build_with(TOOL_DIR, base, ["\t".join(ok[:6] + ["-", "-", "b", "-", "R-A@8155"])], False, True)
        self.assertIn("needs a place and a basis", why)

    def test_the_clause_must_name_the_rule_that_treats_the_line_and_apply_to_one_line(self):
        base = overrides_v2()
        row = lambda oid, action, field, cls, sup: "\t".join([oid, action, field, cls, "*", "RULED-RELATION", "p", "-", "b", "-", sup])
        # a rule that does not treat the line
        res, why = build_with(TOOL_DIR, base, [row("O24", "CREATE-ACTOR", "actor_class", "A", "R-C-REL@8155")], False, True)
        self.assertIn("names the built-in rule R-C-REL", why)
        self.assertIn("the rule R-A", why)
        # a line no built-in rule treats (it is UNRULED until a plain ruling gives it a place)
        free = [L for L in load_tool(TOOL_DIR).build(Q4, PATHS, Q3, None, N_A, N_F).lines if L.treatment == "UNRULED"][0]
        res, why = build_with(TOOL_DIR, base, [], False, True)
        self.assertIsNone(why)
        d = scratch_dir()
        p = os.path.join(d, "ov.tsv")
        write(p, "\t".join(["Z9", free.action, re.escape(free.field), free.cls, "*", "RULED-RELATION", "p", "-", "b", "-", "R-A@8155"]) + "\n")
        T = load_tool(TOOL_DIR)
        with self.assertRaises(T.Refusal) as cm:
            T.build(Q4, PATHS, Q3, p, N_A, N_F, None, None, False, True)
        self.assertIn("no built-in rule", str(cm.exception))
        # no line, and more than one line
        res, why = build_with(TOOL_DIR, base, [row("O24", "NO-SUCH-ACTION", "x", "A", "R-A@8155")], False, True)
        self.assertIn("applies to 0 lines, not one", why)
        res, why = build_with(TOOL_DIR, base, [row("O24", "CREATE-ACTOR", ".*", "A", "R-A@8155")], False, True)
        self.assertIn("not one", why)
        # two rows for one line
        res, why = build_with(TOOL_DIR, base, [row("O24", "CREATE-ACTOR", "actor_class", "A", "R-A@8155"), row("O25", "CREATE-ACTOR", "actor_class", "A", "R-A@8155")], False, True)
        self.assertIn("already supersedes", why)

    def test_with_the_second_switch_off_a_clause_row_is_read_and_ignored_and_is_not_a_stale_ruling(self):
        base = overrides_v2()
        # even a row that names no line and a wrong rule is only read for form when the switch is off
        row = "\t".join(["O24", "NO-SUCH-ACTION", "x", "A", "*", "RULED-RELATION", "p", "-", "b", "-", "R-A@8155"])
        res, why = build_with(TOOL_DIR, base, [row], False, False)
        self.assertIsNone(why)
        res, why = build_with(TOOL_DIR, base, [row], False, True)
        self.assertIn("applies to 0 lines", why)

    def test_the_command_takes_the_second_switch_and_the_default_command_is_the_owners_files(self):
        out_off, out_on = scratch_dir(), scratch_dir()
        base = [sys.executable, "-B", TOOL, "--q4", Q4, "--paths", PATHS, "--q3", Q3, "--overrides", OVERRIDES_SHIPPED, "--q3-without3", Q3_W3, "--q3-without6", Q3_W6,
                "--expect-a", str(N_A), "--expect-f", str(N_F), "--require-ruled"]
        r = subprocess.run(base + ["--out", out_off], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        r = subprocess.run(base + ["--out", out_on, "--apply-check-rulings", "--apply-superseding-rulings"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("SUPERSEDED BUILT-IN TREATMENTS: 7", r.stdout)
        owner = owner_files()
        off = dict((n, read(os.path.join(out_off, n)).decode("utf-8")) for n in (OUT_A, OUT_B, OUT_T))
        on = dict((n, read(os.path.join(out_on, n)).decode("utf-8")) for n in (OUT_A, OUT_B, OUT_T, OUT_C))
        self.assertEqual(check_t2c_i(off), [])
        self.assertEqual(check_t2c_ii(on), [])
        for n in (OUT_A, OUT_B, OUT_T):
            self.assertEqual(on[n], v3_real()[n], n)


class TestT20bTheVersion3Set(unittest.TestCase):
    def test_the_three_version_3_files_stand_beside_the_owners_and_version_2_and_equal_the_regeneration(self):
        f = v3_real()
        for n in (OUT_A, OUT_B, OUT_T):
            path = os.path.join(METHOD, T2C_V3_NAME[n])
            self.assertTrue(os.path.isfile(path), T2C_V3_NAME[n])
            self.assertEqual(read(path), f[n].encode("utf-8"), T2C_V3_NAME[n])
            self.assertEqual(len(set([n, V2_NAME[n], T2C_V3_NAME[n]])), 3)

    def test_the_owners_three_files_and_the_three_version_2_files_are_byte_equal_to_the_hashes_taken_at_the_a0(self):
        for n in (OUT_A, OUT_B, OUT_T):
            self.assertEqual(sha(os.path.join(METHOD, n)), OWNER_SHA[n], n)
            self.assertEqual(sha(os.path.join(METHOD, V2_NAME[n])), V2_SHA[n], V2_NAME[n])

    def test_the_word_test_of_the_earlier_unit_passes_on_the_version_3_files_and_they_hold_no_old_estate_name(self):
        files = dict((n, read(os.path.join(METHOD, T2C_V3_NAME[n])).decode("utf-8")) for n in (OUT_A, OUT_B, OUT_T))
        self.assertEqual(word_problems(files, LIST_WORDS), [])
        self.assertTrue(reason_words_in(files, LIST_WORDS))
        owner = owner_files()
        for n, t in files.items():
            self.assertEqual(re.findall(r"[\w./-]*gov[-_]?os[\w./-]*", t, re.I), re.findall(r"[\w./-]*gov[-_]?os[\w./-]*", owner[n], re.I), n)

    def test_the_version_3_files_differ_from_version_2_in_the_inputs_line_the_count_lines_and_the_seven_lines_only(self):
        self.assertEqual(check_t2c_ii(dict((n, read(os.path.join(METHOD, T2C_V3_NAME[n])).decode("utf-8")) for n in (OUT_A, OUT_B, OUT_T))), [])


T2C_PLANT_ORDER = [1, 2, 3, 4, 5, 6]


class TestT21Plants(unittest.TestCase):
    def test_each_plant_term_occurs_exactly_once(self):
        src = read(TOOL).decode("utf-8")
        for old in (T2C_PLANT3_OLD, T2C_PLANT5_OLD, T2C_PLANT6_OLD):
            self.assertEqual(src.count(old), 1, old)
        shipped = read(OVERRIDES_SHIPPED).decode("utf-8")
        self.assertEqual(shipped.count("\nO24\t"), 1)
        self.assertEqual(shipped.count("\tR-A@8155\n"), 1)

    def test_each_live_check_is_empty_and_each_plants_check_is_not(self):
        out = plant_outcomes_t2c()
        self.assertEqual([x[0] for x in out], T2C_PLANT_ORDER)
        for (n, name, live, planted) in out:
            self.assertEqual(live, [], "live check %s (plant %d) is not green: %r" % (name, n, live))
            self.assertNotEqual(planted, [], "plant %d does not red %s" % (n, name))

    def test_plant_4_changes_exactly_one_more_line_and_the_check_names_it(self):
        f4, why = run3(TOOL_DIR, overrides=plant_overrides_t2c(4), rulings=True, supersede=True)
        self.assertIsNotNone(f4, why)
        aid = T2C["eighth"][0]
        self.assertTrue(any(aid in pr for pr in check_t2c_ii(f4)), check_t2c_ii(f4)[:2])

    def test_plant_1_is_refused_by_the_tool_because_the_clause_is_what_lets_a_ruling_over_a_built_in_stand(self):
        f, why = run3(TOOL_DIR, overrides=plant_overrides_t2c(1), rulings=True, supersede=True)
        self.assertIsNone(f)
        self.assertIn("already treats", why)

    def test_plant_6_prints_the_wrong_rule_in_the_decided_by_cell(self):
        f6, why = run3(plant_copy_t2c(6), overrides=plant_overrides_t2c(2), rulings=True, supersede=True)
        self.assertIsNotNone(f6, why)
        row = dict((c[0], c) for c in table_rows(f6[OUT_A], r"A\d{3}"))["A001"]
        self.assertIn("over built-in: row linking two things (board :8155)", row[12])


class TestT22TheCitedSupersessionReachesOnlyTheLinesABuiltInRuleTreats(unittest.TestCase):
    """AWIG-REFOUND-T2D, stopped at its A0 and raised: the supersession names the BUILT-IN rule that treats the line (papers_tables.supersession_check), so a line that no built-in rule treats and a plain ruling of the
    overrides file gives its place (the 144 lines O01 to O23 rule: the checks group A051 to A110 among them) cannot take a clause at all, whatever rule it names. The census at the A0 drove 115 of the 237 lines
    that disagree with a filed table onto such lines (commands/a0_reach_probe.py: 115 of 115 refused one by one, the 122 on built-in lines accepted together). This class pins the cause on the tool: it flips
    only when the tool is ruled to reach plain rulings, and that plan moves these pins."""

    N_UNTREATED, N_TREATED = 144, 215

    @classmethod
    def setUpClass(cls):
        cls.T = load_tool(TOOL_DIR)
        cls.lines = cls.T.build(Q4, PATHS, Q3, None, N_A, N_F).lines
        cls.free = [L for L in cls.lines if L.treatment == "UNRULED"]
        cls.treated = [L for L in cls.lines if L.treatment != "UNRULED"]

    def clause_row(self, L, rule):
        return "\t".join(["Z1", L.action, re.escape(L.field), L.cls, "*", "RULED-OTHER", "a place", "-", "a basis", "-", "%s@8221" % rule])

    def check(self, L, rule):
        return self.T.supersession_check(self.lines, self.T.read_overrides(self.clause_row(L, rule)))

    def test_the_census_is_144_lines_no_built_in_rule_treats_and_215_it_treats(self):
        self.assertEqual((len(self.free), len(self.treated)), (self.N_UNTREATED, self.N_TREATED))
        self.assertEqual(sum(1 for L in self.lines if L.rule == "-"), self.N_UNTREATED)

    def test_every_one_of_the_144_is_ruled_by_a_plain_override_of_the_shipped_file_and_none_by_a_clause(self):
        T = self.T
        shipped = T.build(Q4, PATHS, Q3, OVERRIDES_SHIPPED, N_A, N_F).lines
        plain = [L for L in shipped if L.rule.startswith("OVERRIDE ") and L.supersedes is None]
        self.assertEqual(sorted(L.aid for L in plain), sorted(L.aid for L in self.free))
        self.assertEqual(len(plain), self.N_UNTREATED)

    def test_a_clause_over_any_of_the_144_is_refused_whatever_built_in_rule_it_names(self):
        rules = [r for r in self.T.RULE_LABEL if r != "-"]
        self.assertEqual(len(rules), 6)
        for L in self.free:
            for rule in rules:
                with self.assertRaises(self.T.Refusal, msg="%s %s %s" % (L.aid, L.action, L.field)) as cm:
                    self.check(L, rule)
                self.assertIn("no built-in rule", str(cm.exception))

    def test_a_clause_over_any_line_a_built_in_rule_treats_is_accepted_when_it_names_that_rule(self):
        for L in self.treated:
            got = self.check(L, L.rule)
            self.assertEqual(list(got), [L.aid], L.aid)

    def test_the_checks_group_through_the_full_build_is_refused_with_both_switches_on(self):
        a051 = [L for L in self.free if (L.action, L.field) == ("CREATE-OP", "definition.checks")][0]
        res, why = build_with(TOOL_DIR, OVERRIDES_SHIPPED, [self.clause_row(a051, "R-C-REL")], True, True)
        self.assertIsNone(res)
        self.assertIn("no built-in rule", why)
        self.assertEqual(a051.aid, "A051")


if __name__ == "__main__":
    unittest.main()
