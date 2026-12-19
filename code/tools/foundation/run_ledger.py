#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a standard-library runner over the derivation ledger that prints one line per ledger row (the words, the constructions, the laws, the distinctions, the kinds of work, the record terms and the uniqueness scope) with one verdict per kind of test: yes, no with the failing case, or 'not checked' with the missing piece named; and shows each kind's own plant going red on a scratch copy; it reads the ledger, the foundation module and its tests and writes nothing in the repository). NON-GOAL: no offensive capability. Validate by running it. Full declaration: SCOPE-STATEMENT.md.
"""run_ledger.py - THE RUNNER, PART ONE (AWIG-RN1A): the ledger made runnable, one line per row, four kinds and the plants.

    python3 tools/foundation/run_ledger.py [--ledger PATH] [--words PATH] [--tests PATH]     one line per ledger row, the counts, the chain verdict, the live tie
    python3 tools/foundation/run_ledger.py --plants [--ledger PATH] [--words PATH] [--tests PATH]     kind (f): one plant per kind on a scratch copy, each red or STOP
    python3 tools/foundation/run_ledger.py --nonderivation [--words PATH]     kind (n), AWIG-RN1E and AWIG-RN1F: fifteen derivations the words must REFUSE (see below), each with its control and its plant
    python3 tools/foundation/run_ledger.py --baseline [DECLARATION ...] [--words PATH]     AWIG-RN1I: the whole report compared with the COMMITTED report (tests/baselines/LEDGER-RUNNER-REPORT.txt); only the variants are printed
    python3 tools/foundation/run_ledger.py --rebaseline [DECLARATION ...]     AWIG-RN1I: the ONE command that writes the committed report, only when every variant is declared
    python3 tools/foundation/run_ledger.py --rebaseline --first     AWIG-RN1I: the very first report, only where none exists
    (options for tests and plants: --machine-tests PATH, --baseline-file PATH)

The default inputs are the runner's OWN pinned ledger (tools/foundation/pinned/ledger-v0.20-0dc68c14.tsv, named by this file's own constant and hashed
before it is read; the words module's pin is never read here, so a move of that pin changes nothing this runner reads), tools/foundation/words.py and its
test module.
A line is: the row id and term, then one verdict per kind - 'yes', 'no: <the failing case>' or 'not checked: <the missing piece>'.

  (a) CLOSED VOCABULARY   on the CODE'S CALLS (design/81 section 6; the text check is advisory and is not run): for a row with a function, the function
                          calls only words above it and exactly the words of built_from (the module's own tie and its walk for a forward call, read from
                          the source text, so a planted copy that refuses its own import is still read). A row with no function is 'not checked'.
  (b) ORDER               on the LEDGER TEXT, every row, by the row's layer (design/79 section 2): LAYER 1 in strict order, each id cited in built_from is
                          a row earlier in the file than the row that cites it; LAYER 2 is ONE BLOCK, each id it cites is a row of layer 1 or of layer 2
                          at any place in the file (a term of layer 2 may cite a term of layer 2); every other layer is strict as layer 1, and a row of
                          A, K, R or S there cites W, C and L ids only (no term on a term, L24). This is the one place 'built_from names only earlier
                          ids' is run; kind (a) takes the code's side of it, so one measure has one name.
  (c) EXAMPLES            the module's derive tests of a word or construction (test_wNN_, test_cNN_), run by tools/foundation/run_chain.py as it runs
                          them: yes when every one passes. The test column's examples are not matched to tests one by one here. A row with no
                          function and no checker is 'not checked'.
                          AWIG-RN1G: the five kinds of dimension are read the same way, through the chain runner's --kinds flag (which this runner always passes):
                          the derive tests named test_kind_t_k_00N_... group under the kind row T-K-00N and, by the construction their name ends with
                          (_c01_under_it, _c02 ...), under C01 to C05. A kind row (T-K-005 to T-K-009) is yes when it has a test and every one passes. A construction
                          C01 to C05 is yes when every test named for it passes AND the kind row whose test carries it cites it in built_from in THIS RUNNER'S OWN
                          LEDGER; a test that sits under a kind row whose built_from does not cite the construction reads 'no', the mismatch named. A group with no
                          test reads 'no'.
  (e) COMPLETENESS        each row's pieces, present or named missing: its function, its clause rows in a candidate, its checker (for the ten kind rows of (c) the
                          kind tests present are named; clause rows still wait for CC1B, so those ten stay 'not checked'). A piece that exists
                          for the row's family and is absent from the row is 'no'; a piece that no row of the family has yet is named as awaited
                          and the row is 'not checked' - never yes. A function with no ledger row, a kind of W10 (NOT_BUILT) with no row, and a gap in a
                          family's numbers print as a MISSING line, 'no' on (e).
  (f) THE PLANTS          --plants: a forward call; a cited id moved below its user; a term citing a term; a wrong example answer; a row struck (a word
                          row, and a law row for the gap); AWIG-RN1G adds P7, a wrong expected answer in the kind test of T-K-005 on a scratch copy of the test file
                          (T-K-005 and C01 turn 'no' on (c), no other row), and P8, the ending of that test moved onto the test of T-K-006, whose built_from does not
                          cite C01 (C01 turns 'no', the mismatch named). Each is made on a scratch copy and must turn its own kind red where the real run is not.
                          A plant that stays green is a STOP (exit 1). Kinds (d), (g) and (h) are other units and print no verdict here.
  (n) THE FOUR NON-DERIVATIONS (--nonderivation, AWIG-RN1E; CA's four countermodels, the section 'Why the distinction-only closure cannot be claimed'):
                          each calls the words with TOO LITTLE and reads 'yes' only when the words refuse (an error that names the word) or give no value; a
                          derivation that succeeds reads 'no', the defect. N1 no line from distinguished dots whose pair carries no rule (word 6); N2 no
                          direction from an untagged pair (word 4); N3 no existence from a distinction, only from an observation (words 12 and 20); N4 no
                          information of an actor from extents alone, only from representations nested in it (words 18 and 22). Each has its CONTROL (the same call
                          with what the word needs derives, so a check that passes on everything is caught) and its PLANT (the words text with that refusal
                          removed, built IN MEMORY, never a file: the check reads 'no' and names the word). Exit 0 when all read yes and all plants are red.
  (n) AWIG-RN1F ADDS ELEVEN: N3b the second side of N3 (the same distinction beside an observation of E 0 and one of E 1, both lawful, so the distinction decides
                          neither; CA's countermodel 3) and CG's ten non-equivalences, each a call that would read the two of a pair as one: N5 an occurrence and
                          its representation (word 18); N6 an observation attempt and the representation it may make (word 20); N7 a representation and its
                          recording (word 21); N8 a governance mark and an occurrence (construction 8, NOT); N9 time order and duration (word 11, the measure); N10 an
                          overlap and an interaction (words 9 and 19); N11 an information change and an intention (word 22); N12 equal content and one row (word 24);
                          N13 a change and a happening (words 15 and 16); N14 a declared action and an executed act (word 23). Same form: premise, calls with too
                          little, control, plant (PLANT 5 to PLANT 15, each changing ONE place of the words text). A check whose fixture the words refuse to build reads 'no'.

  (m) THE MACHINE TESTS (AWIG-RN1I): the sixteen cases of the 423 pass, each one call in the names of the words module and of the runner's fixtures, read from the side file
                          planning/method/AWIG-MACHINE-TESTS-v0.1-2026-11-06.tsv (archi's form, :9344; its sha256 a constant here, asserted before it is read). An entry reads
                          'yes' when the call gives its literal or is refused by the name it gives, 'no: <what it gave>' when not, and 'not run: <reason>' for a NOT-RUNNABLE entry,
                          never yes. Printed as MACHINE lines and a MACHINE TESTS count line; no part of the exit code of the default run - the baseline carries its reds.
  THE BASELINE (AWIG-RN1I): --baseline prints only the VARIANTS of the whole report against the committed one (a row, a kind, the old reading, the new), each red (exit 1)
                          until a unit DECLARES it as an argument '<row>:<kind>:<old>=><new>' (old and new the whole reading or its state word); --rebaseline alone writes the
                          committed report, only when every variant is declared and every declaration is a variant, and writes nothing with no declaration.

The runner writes nothing in the repository but the committed report (--rebaseline): no other file, no bytecode. The plants live in a temporary folder that is removed. Exit 0 when no row is 'no';
1 when a row is 'no' (listed, never fixed here) or a plant stays green; 2 when it cannot run; 3 on bad arguments. No time and no path of the machine
is printed for the default inputs, so two runs are byte-equal.
"""
import sys

sys.dont_write_bytecode = True        # the runner imports files of the tree; none of them may leave a bytecode file behind

import ast
import builtins
import collections
import csv
import hashlib
import importlib.util
import os
import re
import shutil
import subprocess
import tempfile
import types

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
if REPO not in sys.path:                    # run by its path: the repository root on the path
    sys.path.insert(0, REPO)
from tools.constitution import words as _words
DEFAULT_WORDS = os.path.join(REPO, "tools", "constitution", "words.py")
DEFAULT_TESTS = os.path.join(REPO, "tests", "test_awigos_foundation_words.py")
RUN_CHAIN = os.path.join(HERE, "run_chain.py")
OWN_LEDGER = os.path.join(REPO, "tools", "constitution", "pinned", "ledger-v0.20-0dc68c14.tsv")      # this runner's own ledger: a byte copy of planning/method/AWIG-DERIVATION-LEDGER-v0.20-2026-11-06.tsv (nine columns, read by their header)
OWN_LEDGER_SHA = "0dc68c1400d7acb681f6dc8eede522123cf9f0ef89042bcbb3c6637ccdc7a10a"

ID = re.compile(r"[A-Z]\d\d")
BASE_FAMILIES = ("W", "C", "L")               # a term (A, K, R, S) stands on these only (L24, the owner's law of 2 Nov 08:20)
TERM_FAMILIES = ("A", "K", "R", "S")
GIVEN = ("given",)                            # the one assumption W01 stands on (L24); it is no row
LAYER_STRICT, LAYER_BLOCK = "1", "2"          # the layer column: layer 1 is checked in file order; layer 2 is one block (design/79 section 2); any other layer is strict
KINDS = ("a", "b", "c", "e")
YES, NO, NC = "yes", "no", "not checked"
CLAUSE_UNIT = "CC1B"                          # the unit that writes the clause rows into a candidate; no candidate carries one yet (A0 of AWIG-RN1A)
CHECKER_UNIT = {"L": "CC3A"}                  # the unit that builds the laws' checks; no other family has a checker named
CLAUSE_ROWS_PRESENT = frozenset()             # ledger ids that have clause rows in a candidate: none today. A later unit that writes them sets this.
DERIVE_TEST = re.compile(r"^\s*def test_([wc])(\d\d)_\w*", re.M)
KIND_TEST_PREFIX = "test_kind_"               # AWIG-RN1G: the derive tests of the five kinds of dimension; the chain runner's --kinds flag reads them
TEXT_LIMIT = 230
MACHINE_TESTS = os.path.join(REPO, "planning", "method", "AWIG-MACHINE-TESTS-v0.1-2026-11-06.tsv")      # NOTE[RN1I]: kind (m)'s side file, keyed by ledger row id until the ledger v0.21 folds it in (archi :9344)
MACHINE_TESTS_SHA = "f0ee869010b55f23440e7382511aadedc2139d1c694b1fe7481579c9572c3a30"                                                                          # NOTE[RN1I]: the side file's sha256, asserted before it is read; a unit that edits an entry sets it
BASELINE = os.path.join(REPO, "tests", "baselines", "LEDGER-RUNNER-REPORT.txt")                       # NOTE[RN1I]: the COMMITTED report --baseline compares with and --rebaseline alone writes
NOTRUN = "not run"                                                                                    # kind (m): a NOT-RUNNABLE entry never reads yes


def _clip(text):
    text = " ".join(str(text).split())
    return text if len(text) <= TEXT_LIMIT else text[:TEXT_LIMIT - 3] + "..."


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _sha_file(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def _rel(path):
    path = os.path.abspath(path)
    return os.path.relpath(path, REPO) if path.startswith(REPO + os.sep) else path


def family(rid):
    return rid[:1]


# ---------------------------------------------------------------------------------------------------------------------
# THE LEDGER
# ---------------------------------------------------------------------------------------------------------------------

def read_rows(ledger_path, machinery=None):
    """[row dict] in file order. With no path this runner's OWN pinned copy (OWN_LEDGER) is read: its bytes are hashed against OWN_LEDGER_SHA and a different
    hash raises before one row is parsed; the words module's pin is never read. The rows are parsed tab separated with no quoting and kept as a LIST, so a
    repeated id is not lost. `machinery` is kept in the signature and is not used."""
    if ledger_path is None:
        ledger_path = OWN_LEDGER
        with open(ledger_path, "rb") as fh:
            data = fh.read()
        got = hashlib.sha256(data).hexdigest()
        if got != OWN_LEDGER_SHA:
            raise ValueError("the runner's pinned ledger copy is not the pinned bytes (sha256 %s)" % got)
    else:
        with open(ledger_path, "rb") as fh:
            data = fh.read()
    rows = list(csv.DictReader(data.decode("utf-8").splitlines(), delimiter="\t", quoting=csv.QUOTE_NONE))
    for col in ("id", "term", "layer", "built_from"):
        if not rows or col not in rows[0]:
            raise ValueError("the ledger has no column %r" % col)
    return rows, ledger_path


# ---------------------------------------------------------------------------------------------------------------------
# KIND (b) ORDER - the ledger text
# ---------------------------------------------------------------------------------------------------------------------

def kind_b(rows):
    """[(state, text)] aligned with rows. By the row's layer (the ledger's layer column, design/79 section 2):
    layer 1   yes when every id cited in built_from is a row ABOVE the citing row;
    layer 2   ONE BLOCK: yes when every id cited is a row of layer 1 or of layer 2, wherever it stands in the file (a layer-2 row may cite a layer-2 row below it,
              a term of layer 2 may cite a term of layer 2); a cited row of any other layer, or no row at all, is named;
    any other layer   as layer 1, and a row of A, K, R or S cites W, C and L ids only (L24)."""
    pos, layer = {}, {}
    for i, r in enumerate(rows):
        pos.setdefault(r["id"], i)
        layer.setdefault(r["id"], r["layer"])
    out = []
    for i, r in enumerate(rows):
        rid, lay = r["id"], r["layer"]
        problems, cited = [], []
        if pos[rid] != i:
            problems.append("its id repeats the row at line %d" % (pos[rid] + 2))
        tokens = r["built_from"].split()
        if not tokens:
            problems.append("built_from is empty")
        for t in tokens:
            if t in GIVEN:
                continue
            if not ID.fullmatch(t):
                problems.append("cites %r, which is no id" % t)
                continue
            cited.append(t)
            if t == rid:
                problems.append("cites itself")
            elif t not in pos:
                problems.append("cites %s, which is no row" % t)
            elif lay == LAYER_BLOCK:
                if layer[t] not in (LAYER_STRICT, LAYER_BLOCK):
                    problems.append("a layer-2 row cites layers 1 and 2 only: cites %s, a row of layer %s" % (t, layer[t]))
            elif pos[t] >= i:
                problems.append("cites %s, which is below it (line %d against line %d)" % (t, pos[t] + 2, i + 2))
            elif family(rid) in TERM_FAMILIES and family(t) not in BASE_FAMILIES:
                problems.append("a term on a term: cites %s, a row of %s" % (t, family(t)))
        if problems:
            out.append((NO, "; ".join(problems)))
        elif not cited:
            out.append((YES, "cites only the given"))
        elif lay == LAYER_BLOCK:
            out.append((YES, "cites %s; layer 2, one block: each a row of layer 1 or 2" % " ".join(cited)))
        else:
            tail = "cites %s, all above it" % " ".join(cited)
            if family(rid) in TERM_FAMILIES:
                tail += "; W, C and L ids only"
            out.append((YES, tail))
    return out


# ---------------------------------------------------------------------------------------------------------------------
# KIND (a) CLOSED VOCABULARY - the code's calls, read from the source text
# ---------------------------------------------------------------------------------------------------------------------

def module_reading(source, ledger_path, machinery):
    """What the module's own machinery says of `source` against the ledger: (calls, attributed problems, global problems, tie differences by id)."""
    attributed, global_problems, calls = collections.defaultdict(list), [], {}
    try:
        machinery.check_source(source)
    except machinery.ForwardCallError as exc:
        for p in str(exc).split("; "):
            m = re.match(r"^([WC]\d\d) ", p)
            (attributed[m.group(1)] if m else global_problems).append(p)
    except SyntaxError as exc:
        global_problems.append("the module source does not parse: %s" % exc)
    try:
        calls = machinery.call_sets(source)
    except SyntaxError:
        calls = {}
    ties = collections.defaultdict(list)
    try:
        for line in machinery.tie(ledger_path, source):
            ties[line.split(" ", 1)[0]].append(line)
    except Exception as exc:                                   # the tie could not be taken: that is one global difference
        global_problems.append("the tie could not be taken: %s: %s" % (type(exc).__name__, exc))
    return calls, attributed, global_problems, ties


def expects_function(rid, machinery):
    return bool(re.fullmatch(r"[WC]\d\d", rid)) and rid not in machinery.NOT_BUILT


def kind_a(rows, reading, machinery):
    calls, attributed, global_problems, ties = reading
    out = []
    for r in rows:
        rid = r["id"]
        if rid in calls:
            probs = list(attributed.get(rid, []))
            probs += [d for d in ties.get(rid, []) if "| CALLS" in d]
            if global_problems:
                probs.append("the module's own reading failed: " + global_problems[0])
            if probs:
                out.append((NO, "; ".join(probs)))
            else:
                mine = sorted(calls[rid])
                out.append((YES, ("calls %s, all above it, the words of built_from" % " ".join(mine)) if mine else "calls no word; built_from is the given"))
        elif expects_function(rid, machinery):
            out.append((NO, "NO FUNCTION for this ledger row"))
        elif rid in machinery.NOT_BUILT:
            out.append((NC, "no function: a kind of W10 built inside dimension() (the module's NOT_BUILT), so there are no calls to read"))
        else:
            out.append((NC, "no function: the code's calls are the verdict and the module holds the words and C06 to C11 only"))
    return out


# ---------------------------------------------------------------------------------------------------------------------
# KIND (c) EXAMPLES - the derive tests, run by run_chain.py
# ---------------------------------------------------------------------------------------------------------------------

def run_chain_result(words_path, tests_path):
    """Run tools/foundation/run_chain.py as a separate process on the given module and test file; parse what it prints."""
    cmd = [sys.executable, "-B", RUN_CHAIN, "--kinds", "--tests", tests_path, "--words", words_path]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=900, cwd=REPO)
    if proc.returncode == 3:
        raise RuntimeError("run_chain.py refused its arguments: " + _clip(proc.stdout))
    verdicts, reds, refused, chain, live, last = {}, collections.defaultdict(list), None, None, None, None
    kinds, last_kind = {}, None
    for line in proc.stdout.splitlines():
        km = re.match(r"^KIND (T-K-\d{3}|C\d\d) (yes|no)$", line)              # AWIG-RN1G: a group of the --kinds flag, with its '    read', '    red' lines below it
        if km:
            kinds[km.group(1)] = {"ok": km.group(2) == "yes", "read": [], "carried_by": [], "reds": []}
            last_kind, last = km.group(1), None
            continue
        if last_kind and line.startswith("    "):
            body, group = line.strip(), kinds[last_kind]
            if body.startswith("read "):
                name, _sep, under = body[len("read "):].partition(" of ")
                group["read"].append(name)
                group["carried_by"].append(under or last_kind)                  # a test read under a construction names the kind row it sits under
            elif body.startswith("red "):
                group["reds"].append(body[len("red "):])
            continue
        m = re.match(r"^([WC]\d\d)(?: (.*))? (yes|no)$", line)
        if m:
            verdicts[m.group(1)] = m.group(3) == "yes"
            last = m.group(1)
        elif line.startswith("    ") and last:
            reds[last].append(line.strip())
        elif line.startswith("IMPORT REFUSED:"):
            refused = line
        elif line.startswith("CHAIN "):
            chain = line
        elif line.startswith("live tie:"):
            live = line
    if not verdicts or chain is None:
        raise RuntimeError("run_chain.py printed no chain: " + _clip(proc.stdout + proc.stderr))
    return {"verdicts": verdicts, "reds": dict(reds), "refused": refused, "chain": chain, "live": live, "kinds": kinds}


def derive_counts(tests_path):
    with open(tests_path, encoding="utf-8") as fh:
        text = fh.read()
    counts = collections.Counter()
    for m in DERIVE_TEST.finditer(text):
        counts[m.group(1).upper() + m.group(2)] += 1
    return counts


def _short(name):
    return name[len(KIND_TEST_PREFIX):] if name.startswith(KIND_TEST_PREFIX) else name


def _tag(name):
    """A kind test by its kind row and its construction only (t_k_008_c02), for the narrow column (e); column (c) carries the whole short name."""
    head = re.match(r"^test_kind_(t_k_\d{3})_", name)
    end = re.search(r"_c\d\d(?=(?:_under_it)?$)", name)
    return (head.group(1) if head else _short(name)) + (end.group(0) if end else "")


def kind_row_c(rid, rows, chain):
    """AWIG-RN1G: (state, text) of one of the ten rows the kind tests carry, read from the chain runner's group for it. A kind row is yes when it has a test and every
    one passes. A construction is yes when the same holds AND each kind row whose test carries it cites it in built_from in `rows` (the ledger this runner reads); else
    'no', naming the mismatch."""
    group = chain["kinds"][rid]
    if chain["refused"]:
        return NO, "the module refuses its own import: " + chain["refused"][len("IMPORT REFUSED: "):]
    if not group["read"]:
        return NO, "no kind test names this row"
    problems = [] if group["ok"] else (list(group["reds"]) or ["a kind test fails"])
    carriers = sorted(set(group["carried_by"]))
    by_id = {}
    for r in rows:
        by_id.setdefault(r["id"], r)
    if rid.startswith("C"):
        for t in carriers:
            if t not in by_id:
                problems.append("mismatch: its test sits under %s, which is no row of this ledger" % t)
            elif rid not in by_id[t]["built_from"].split():
                problems.append("mismatch: its test sits under %s, whose built_from (%s) does not cite %s" % (t, by_id[t]["built_from"], rid))
    if problems:
        return NO, "; ".join(problems)
    n = len(group["read"])
    text = "%d kind test%s: %s" % (n, " passes" if n == 1 else "s pass", ", ".join(_short(x) for x in group["read"]))
    if rid.startswith("C"):
        text += "; under %s, whose built_from cites %s" % (" ".join(carriers), rid)
    return YES, text


def kind_c(rows, chain, counts):
    out = []
    kinds = chain.get("kinds", {})
    for r in rows:
        rid = r["id"]
        if rid in chain["verdicts"]:
            if chain["verdicts"][rid]:
                out.append((YES, "%d derive test%s" % (counts[rid], " passes" if counts[rid] == 1 else "s pass")))
            elif chain["refused"]:
                out.append((NO, "the module refuses its own import: " + chain["refused"][len("IMPORT REFUSED: "):]))
            else:
                out.append((NO, "; ".join(chain["reds"].get(rid, ["a derive test fails"]))))
        elif rid in kinds:
            out.append(kind_row_c(rid, rows, chain))
        elif re.fullmatch(r"C0[1-5]", rid):
            out.append((NC, "no derive test names this row: a kind of W10, its examples sit inside the W10 tests"))
        elif family(rid) == "L":
            out.append((NC, "no checker: the laws' checks are %s's and are not built" % CHECKER_UNIT["L"]))
        else:
            out.append((NC, "no function and no checker for this row"))
    return out


# ---------------------------------------------------------------------------------------------------------------------
# KIND (e) COMPLETENESS - the pieces of each row
# ---------------------------------------------------------------------------------------------------------------------

def kind_e(rows, reading, counts, machinery, kind_tests=None):
    """([(state, text)] aligned with rows, [(id, text)] MISSING entries): the pieces of a row are its function, its clause rows in a candidate and its checker.
    `kind_tests` ({row id: [kind test names]}, AWIG-RN1G) names the kind tests present for the ten rows of kind (c); it never adds a family to the ones that have tests."""
    kind_tests = kind_tests or {}
    calls, _attributed, _global, ties = reading
    ids = [r["id"] for r in rows]
    fn_family = {family(i) for i in calls}
    test_family = {family(i) for i in counts}
    out = []
    for rid in ids:
        fam = family(rid)
        missing, awaited, present = [], [], []
        if rid in calls:
            texts = [d for d in ties.get(rid, []) if "FORMULA TEXT differs" in d or "TERM differs" in d]
            if texts:
                missing.append("function differs from the ledger row (%s)" % texts[0].split("|")[1].strip())
            else:
                present.append("function")
        elif rid in machinery.NOT_BUILT:
            awaited.append("function (none: a kind of W10)")
        elif fam in fn_family:
            missing.append("function")
        else:
            awaited.append("function (none exists)")
        if rid in CLAUSE_ROWS_PRESENT:
            present.append("clause rows")
        else:
            awaited.append("clause rows in a candidate (none until %s)" % CLAUSE_UNIT)
        if counts[rid]:
            present.append("%d derive test%s" % (counts[rid], "" if counts[rid] == 1 else "s"))
        elif kind_tests.get(rid):
            present.append("%d kind test%s (%s)" % (len(kind_tests[rid]), "" if len(kind_tests[rid]) == 1 else "s", ", ".join(_tag(n) for n in kind_tests[rid])))
        elif fam in test_family and rid not in machinery.NOT_BUILT:
            missing.append("checker (a derive test)")
        elif fam in CHECKER_UNIT:
            awaited.append("checker (none until %s)" % CHECKER_UNIT[fam])
        else:
            awaited.append("checker (none exists)")
        if missing:
            out.append((NO, "missing: " + ", ".join(missing)))
        elif awaited:
            out.append((NC, ", ".join(awaited) + ("; present: " + ", ".join(present) if present else "")))
        else:
            out.append((YES, "present: " + ", ".join(present)))
    extras = []
    for fid in calls:                                             # a function whose ledger row is not there
        if fid not in ids:
            extras.append((fid, "the module holds a function for %s and the ledger has no row for it" % fid))
    for nb in machinery.NOT_BUILT:                                # a kind of W10 whose row is not there
        if nb not in ids:
            extras.append((nb, "the module names %s as a kind of W10 and the ledger has no row for it" % nb))
    nums = collections.defaultdict(set)
    for i in ids:
        if ID.fullmatch(i):
            nums[family(i)].add(int(i[1:]))
    for fam in sorted(nums):                                      # a gap in a family's numbers is a row struck
        for n in range(1, max(nums[fam]) + 1):
            rid = "%s%02d" % (fam, n)
            if n not in nums[fam] and rid not in [e[0] for e in extras]:
                extras.append((rid, "no ledger row %s although %s%02d is in the file" % (rid, fam, max(nums[fam]))))
    return out, extras


# ---------------------------------------------------------------------------------------------------------------------
# KIND (m) THE MACHINE TESTS (AWIG-RN1I) - the sixteen cases of the 423 pass, each one call and what it must give, read from the side file
# ---------------------------------------------------------------------------------------------------------------------
# NOTE[RN1I]: archi's form (:9344): a column machine_tests, entries '<case-id> | <call> | <expect>' split by ' || '. The call is ONE expression in the names of the
# words module and of the fixtures below; the expect is a literal, 'REFUSED: <name>' (the call raises, and the text starts with '<name>:' as the module words it), or
# 'NOT-RUNNABLE: <reason>' (reads 'not run', never yes). A second call of one case is '<case>#2'. The side file is keyed by ledger row id.

MT_TICKS = (0, 1, 2, 3)
MT_POS = tuple(range(0, 41))
MT_QUAL = (20, 40, 60, "red", "green")
MT_IDS = tuple(["W", "W2", "m1", "m2", "mout", "mv", "ag", "o", "R", "V", "x", "y", "e1", "e2", "e3", "lk1", "lk2", "lk3", "b1", "b2", "b3",
                "fol", "drv", "file", "per", "wf", "city", "root", "and"] + ["o%d" % i for i in range(10)] + ["rep%d" % i for i in range(12)])      # the case scripts' universe
MT_BUILTINS = ("abs", "all", "any", "bool", "dict", "enumerate", "float", "frozenset", "int", "isinstance", "len", "list", "max", "min", "range", "repr", "reversed",
               "round", "set", "sorted", "str", "sum", "tuple", "zip")


def machine_fixtures(w):
    """The runner's fixtures for a call, built over the words module `w` (the case scripts' own header): REF, ent, link, and the constants. Fresh for every entry."""
    ref = w.Ref("a", "b", lambda d: 1 if d == "a" else 0, measure=1, ticks=MT_TICKS, universe=MT_IDS)
    none = object()

    def per_tick_some(v):
        return {t: x for t, x in zip(MT_TICKS, v) if x is not None} if isinstance(v, list) else {t: v for t in MT_TICKS}

    def where_absent(E, v):
        E_ = E if isinstance(E, list) else [E] * len(MT_TICKS)
        return [None if g == 0 else v for g in E_] if 0 in E_ else v

    def ent(ident, E=1, P=none, Q=none, X=None, quality=MT_QUAL, **more):
        P = where_absent(E, 0) if P is none else P
        Q = where_absent(E, 20) if Q is none else Q
        values = {"E": per_tick_some(E), "P": per_tick_some(P), "Q": per_tick_some(Q)}
        if X is not None:
            values["X"] = {t: x for t, x in zip(MT_TICKS, X) if x is not None} if isinstance(X, list) else {t: X for t in MT_TICKS}
        dims = {"position": MT_POS, "quality": quality}
        for name, (outs, v) in more.items():
            dims[name] = outs
            values[name] = per_tick_some(v)
        return w.entity(ref, ident, dims, values)

    def link(ident, member, container, E=1, name="in"):
        return w.entity(ref, ident, {"member": MT_IDS, "container": MT_IDS, "name": ("in", "of")},
                        {"E": per_tick_some(E), "member": per_tick_some(where_absent(E, member)), "container": per_tick_some(where_absent(E, container)),
                         "name": per_tick_some(where_absent(E, name))})

    return {"REF": ref, "ent": ent, "link": link, "TICKS": MT_TICKS, "POS": MT_POS, "QUAL": MT_QUAL, "IDS": MT_IDS}


def machine_namespace(w):
    """What a call may name: the callables the words module defines, the fixtures, and a short list of builtins; nothing else."""
    ns = {n: v for n, v in vars(w).items() if not n.startswith("_") and callable(v) and getattr(v, "__module__", None) == w.__name__}
    ns.update(machine_fixtures(w))
    ns["__builtins__"] = {n: getattr(builtins, n) for n in MT_BUILTINS}
    return ns


def read_machine_tests(path=None):
    """[(row id, case id, call, expect)] in file order. With no path the pinned side file is read and its bytes are hashed against MACHINE_TESTS_SHA first (a different
    hash raises before one entry is parsed); a path given is read as it is (a made-up file). A malformed entry or a case named twice raises."""
    default = path is None
    with open(path or MACHINE_TESTS, "rb") as fh:
        raw = fh.read()
    if default and hashlib.sha256(raw).hexdigest() != MACHINE_TESTS_SHA:
        raise ValueError("read_machine_tests: the side file is not the pinned bytes (sha256 %s)" % hashlib.sha256(raw).hexdigest())
    lines = raw.decode("utf-8").split("\n")
    if lines[0].split("\t") != ["id", "machine_tests"]:
        raise ValueError("read_machine_tests: the header is id and machine_tests, got %r" % lines[0])
    out, seen = [], set()
    for ln in lines[1:]:
        if not ln or ln.startswith("#"):
            continue
        cells = ln.split("\t")
        if len(cells) != 2:
            raise ValueError("read_machine_tests: a row is two cells, got %d in %r" % (len(cells), _clip(ln)))
        for entry in cells[1].split(" || "):
            parts = [p.strip() for p in entry.split(" | ", 2)]
            if len(parts) != 3 or not all(parts):
                raise ValueError("read_machine_tests: an entry is '<case-id> | <call> | <expect>', got %r" % _clip(entry))
            if parts[0] in seen:
                raise ValueError("read_machine_tests: the case %s is named twice" % parts[0])
            seen.add(parts[0])
            out.append((cells[0], parts[0], parts[1], parts[2]))
    return out


def _head(text, n=90):
    """The first n characters of a value's text, so a long value cannot push what was asked for out of the clipped reading."""
    return text if len(text) <= n else text[:n - 3] + "..."


def machine_entry(w, call, expect):
    """(state, text) of one entry over the words module `w`. NOT-RUNNABLE reads 'not run'; a literal reads yes when the call gives it (compared as written, so True is not 1);
    REFUSED reads yes when the call raises a ValueError or RuntimeError whose text starts with the name; anything else reads no with what the call gave."""
    if expect.startswith("NOT-RUNNABLE:"):
        return NOTRUN, _clip(expect[len("NOT-RUNNABLE:"):])
    try:
        ns = machine_namespace(w)
    except Exception as exc:
        return NO, _clip("the fixtures could not be built: %s: %s" % (type(exc).__name__, exc))
    try:
        value, raised = eval(call, ns), None
    except Exception as exc:
        value, raised = None, exc
    if expect.startswith("REFUSED:"):
        name = expect[len("REFUSED:"):].strip()
        prefix = name if ":" in name else name + ":"
        if raised is None:
            return NO, _clip("not refused, where %s was to refuse it; gave %s" % (name, _head(_show(value))))
        if isinstance(raised, (ValueError, RuntimeError)) and str(raised).startswith(prefix):
            return YES, _clip("refused: %s" % raised)
        return NO, _clip("raised %s: %s, which is not a refusal naming %s" % (type(raised).__name__, raised, name))
    try:
        want = ast.literal_eval(expect)
    except (ValueError, SyntaxError):
        return NO, _clip("the expect %r is no literal, no REFUSED and no NOT-RUNNABLE" % expect)
    if raised is not None:
        return NO, _clip("raised %s: %s, where %s was to be given" % (type(raised).__name__, _head(str(raised)), _head(_show(want))))
    if _show(value) == _show(want):
        return YES, _clip("gave %s" % _show(value))
    return NO, _clip("gave %s, where %s was to be given" % (_head(_show(value)), _head(_show(want))))


def kind_m(entries, rows, words):
    """[(case id, row id, state, text)] in the side file's order. An entry naming a row the ledger lacks reads no."""
    ids = {r["id"] for r in rows}
    out = []
    for rid, cid, call, expect in entries:
        if rid not in ids:
            out.append((cid, rid, NO, "the side file names the row %s and the ledger has none" % rid))
        else:
            out.append((cid,) + (rid,) + machine_entry(words, call, expect))
    return out


# ---------------------------------------------------------------------------------------------------------------------
# THE RUN
# ---------------------------------------------------------------------------------------------------------------------

def _machine_words(words_path, machinery_given, machinery):
    """The module kind (m) calls: the one the caller handed in, else the default module, else the module AT words_path (a planted copy), loaded as a fresh module. A copy
    that cannot be loaded is returned as the error text, never raised, so every entry reads no with the reason."""
    if machinery_given is not None or os.path.abspath(words_path) == os.path.abspath(DEFAULT_WORDS):
        return machinery
    try:
        return _load(words_path, "run_ledger_machine_words")
    except Exception as exc:
        return "%s: %s" % (type(exc).__name__, _clip(exc))


def run(ledger_path=None, words_path=None, tests_path=None, machinery=None, chain=None, machine_path=None):
    """The whole report as data: rows, per-kind verdict lists, MISSING entries, counts, the chain result and the three file hashes. AWIG-RN1I adds kind (m): the machine
    tests of the side file (`machine_path`, else the pinned one), each read over the module at `words_path`; it is no part of `tally` and no part of the exit code."""
    machinery_given = machinery
    machinery = machinery or _words
    words_path = os.path.abspath(words_path or DEFAULT_WORDS)
    tests_path = os.path.abspath(tests_path or DEFAULT_TESTS)
    rows, ledger_used = read_rows(ledger_path, machinery)
    with open(words_path, encoding="utf-8") as fh:
        source = fh.read()
    reading = module_reading(source, ledger_used, machinery)             # the tie is taken against the ledger this runner reads, never the words module's pin
    counts = derive_counts(tests_path)
    chain = chain or run_chain_result(words_path, tests_path)
    verdicts = {
        "a": kind_a(rows, reading, machinery),
        "b": kind_b(rows),
        "c": kind_c(rows, chain, counts),
    }
    verdicts["e"], extras = kind_e(rows, reading, counts, machinery, {k: g["read"] for k, g in chain.get("kinds", {}).items()})
    tally = {k: collections.Counter(s for s, _t in verdicts[k]) for k in KINDS}
    tally["e"][NO] += len(extras)
    entries = read_machine_tests(machine_path)
    m_words = _machine_words(words_path, machinery_given, machinery)
    if isinstance(m_words, str):                                      # the module at words_path does not load: every runnable entry reads no, with the reason
        machine = [(cid, rid, NOTRUN if expect.startswith("NOT-RUNNABLE:") else NO,
                    _clip(expect[len("NOT-RUNNABLE:"):]) if expect.startswith("NOT-RUNNABLE:") else "the module could not be loaded: " + m_words)
                   for rid, cid, _call, expect in entries]
    else:
        machine = kind_m(entries, rows, m_words)
    machine_tally = collections.Counter(state for _c, _r, state, _t in machine)
    return {"rows": rows, "verdicts": verdicts, "extras": extras, "tally": tally, "chain": chain, "global": reading[2], "machine": machine, "machine_tally": machine_tally,
            "files": {"ledger": (ledger_used, _sha_file(ledger_used)), "words": (words_path, _sha_file(words_path)), "tests": (tests_path, _sha_file(tests_path))}}


def _say(state, text):
    """A reading as the report prints it: 'yes (...)', 'no: ...', 'not checked: ...' or 'not run: ...', clipped."""
    return _clip(("yes (%s)" % text) if state == YES else ("no: %s" % text) if state == NO else ("%s: %s" % (state, text)))


def _machine_counts(rep):
    t = rep["machine_tally"]
    return "yes %d, no %d, not run %d" % (t[YES], t[NO], t[NOTRUN])


def render(rep):
    lines = ["RUN-LEDGER part one (AWIG-RN1A): one line per ledger row; kinds (a) closed vocabulary, (b) order, (c) examples, (e) completeness; kind (f) the plants by --plants; kinds (d), (g), (h) are other units and print nothing here",
             "ledger %s sha256 %s, %d rows" % (_rel(rep["files"]["ledger"][0]), rep["files"]["ledger"][1], len(rep["rows"])),
             "module %s sha256 %s" % (_rel(rep["files"]["words"][0]), rep["files"]["words"][1]),
             "tests  %s sha256 %s" % (_rel(rep["files"]["tests"][0]), rep["files"]["tests"][1])]
    for p in rep["global"]:
        lines.append("MODULE PROBLEM: " + _clip(p))
    for i, r in enumerate(rep["rows"]):
        cells = []
        for k in KINDS:
            state, text = rep["verdicts"][k][i]
            cells.append("%s %s" % (k, _clip(("yes (%s)" % text) if state == YES else ("no: %s" % text) if state == NO else ("not checked: %s" % text))))
        lines.append("%s %s | %s" % (r["id"], r["term"], " | ".join(cells)))
    for rid, text in rep["extras"]:
        lines.append("MISSING %s | e no: %s" % (rid, _clip(text)))
    for cid, rid, state, text in rep["machine"]:                    # AWIG-RN1I: kind (m), one line per entry; not a cell of the row lines, so the row lines keep their form
        lines.append("MACHINE %s (%s) | m %s" % (cid, rid, _say(state, text)))
    lines.append("COUNTS " + " | ".join("%s: yes %d, no %d, not checked %d" % (k, rep["tally"][k][YES], rep["tally"][k][NO], rep["tally"][k][NC]) for k in KINDS))
    lines.append("MACHINE TESTS: " + _machine_counts(rep))
    lines.append("KIND (f) THE PLANTS: python3 tools/foundation/run_ledger.py --plants (one plant per kind on a scratch copy; a plant that stays green is a STOP)")
    lines.append(rep["chain"]["chain"] + " (run_chain.py's verdict on the 24 words and C06 to C11)")
    lines.append(rep["chain"]["live"] or "live tie: not printed")
    return lines


# ---------------------------------------------------------------------------------------------------------------------
# THE BASELINE (AWIG-RN1I) - the whole report compared with a COMMITTED report; only the variants are printed, each red until a unit declares it
# ---------------------------------------------------------------------------------------------------------------------
# NOTE[RN1I]: the report is kept as readings keyed by (row, kind): a ledger row's four kinds, a MISSING line, a machine test (kind m, keyed by its case id) and the
# COUNTS, CHAIN and live tie lines (the MACHINE TESTS count line is derived from the machine tests' own readings, so a flipped test is ONE variant). The three sha256 header lines are NOT in it: they move with every edit of the words module and would turn one unit's
# one variant into several. A newer ledger's alert on the live tie line is a variant of this report, never a pinned figure (mtr :9346).

BASELINE_HEAD = ("# LEDGER-RUNNER-REPORT (AWIG-RN1I): the COMMITTED report of tools/foundation/run_ledger.py, one reading per line: <row or line><TAB><kind><TAB><reading>. "
                 "Compared by `run_ledger.py --baseline`, which prints only the variants; written by `run_ledger.py --rebaseline` alone, with every variant declared.")
READING_STATE = re.compile(r"^(not checked|not run|yes|no)(?=$|[ :(])")


def report_readings(rep):
    """[(key, kind, reading)] of the whole report in print order: the rows' four kinds, MISSING, the machine tests, COUNTS, CHAIN, the live tie."""
    out = []
    for i, p in enumerate(rep["global"]):
        out.append(("MODULE PROBLEM %d" % (i + 1), "-", _clip(p)))
    for i, r in enumerate(rep["rows"]):
        for k in KINDS:
            state, text = rep["verdicts"][k][i]
            out.append((r["id"], k, _say(state, text)))
    for rid, text in rep["extras"]:
        out.append(("MISSING " + rid, "e", _say(NO, text)))
    for cid, _rid, state, text in rep["machine"]:
        out.append((cid, "m", _say(state, text)))
    out.append(("COUNTS", "-", "COUNTS " + " | ".join("%s: yes %d, no %d, not checked %d" % (k, rep["tally"][k][YES], rep["tally"][k][NO], rep["tally"][k][NC]) for k in KINDS)))
    out.append(("CHAIN", "-", rep["chain"]["chain"]))
    out.append(("live tie", "-", rep["chain"]["live"] or "live tie: not printed"))
    return out


def baseline_text(rep):
    return "\n".join([BASELINE_HEAD] + ["%s\t%s\t%s" % r for r in report_readings(rep)]) + "\n"


def read_baseline(path):
    """[(key, kind, reading)] of a committed report; a line that is not three cells is refused."""
    with open(path, encoding="utf-8", newline="") as fh:
        text = fh.read()
    out = []
    for ln in text.split("\n"):
        if not ln or ln.startswith("#"):
            continue
        cells = ln.split("\t")
        if len(cells) != 3:
            raise ValueError("read_baseline: a line is <row><TAB><kind><TAB><reading>, got %r" % _clip(ln))
        out.append(tuple(cells))
    return out


def variants(old, new):
    """[(key, kind, old reading, new reading)]: every (key, kind) whose reading differs; a reading present on one side only reads 'absent' on the other. New-side order, then
    the keys only the old report held."""
    o, n = {(k, kd): r for k, kd, r in old}, {(k, kd): r for k, kd, r in new}
    out = [(k, kd, o.get((k, kd), "absent"), r) for (k, kd), r in n.items() if o.get((k, kd)) != r]
    out += [(k, kd, r, "absent") for (k, kd), r in o.items() if (k, kd) not in n]
    return out


def reading_state(reading):
    m = READING_STATE.match(reading)
    return m.group(1) if m else reading


def parse_declaration(text):
    """'<row>:<kind>:<old>=><new>' -> (row, kind, old, new); old and new are a whole reading or its state word (yes, no, not checked, not run, absent)."""
    head = text.split(":", 2)
    if len(head) != 3 or "=>" not in head[2]:
        raise ValueError("a declaration is <row>:<kind>:<old>=><new>, got %r" % text)
    old, new = head[2].split("=>", 1)
    return head[0], head[1], old, new


def _declares(decl, variant):
    row, kind, d_old, d_new = decl
    key, kd, v_old, v_new = variant
    if (row, kind) != (key, kd):
        return False
    moved = reading_state(v_old) != reading_state(v_new)               # a state word declares a MOVE of state; a change of text inside one state needs the whole reading
    return all(d == r or (moved and d == reading_state(r)) for d, r in ((d_old, v_old), (d_new, v_new)))


def judge(found, declarations):
    """(declared variants, undeclared variants, declarations that match no variant)."""
    declared = [v for v in found if any(_declares(d, v) for d in declarations)]
    undeclared = [v for v in found if v not in declared]
    stray = [d for d in declarations if not any(_declares(d, v) for v in found)]
    return declared, undeclared, stray


def _variant_line(v, tag):
    return "VARIANT %s | %s | %s => %s%s" % (v[0], v[1], v[2], v[3], tag)


def run_baseline(rep, declarations=(), path=None):
    """--baseline: (lines, exit code). Only the variants are printed. 0: none, or all declared; 1: a variant not declared, or a declaration that matches none; 2: no committed report."""
    path = path or BASELINE
    if not os.path.exists(path):
        return ["BASELINE MISSING: %s; the first report is written by --rebaseline --first" % _rel(path)], 2
    found = variants(read_baseline(path), report_readings(rep))
    declared, undeclared, stray = judge(found, declarations)
    lines = [_variant_line(v, " [DECLARED]" if v in declared else " [NOT DECLARED]") for v in found]
    lines += ["DECLARED, BUT NO VARIANT: %s:%s:%s=>%s" % d for d in stray]
    lines.append("BASELINE %s: %d variant%s, %d declared, %d not declared" % (_rel(path), len(found), "" if len(found) == 1 else "s", len(declared), len(undeclared) + len(stray)))
    return lines, (1 if undeclared or stray else 0)


def write_baseline(path, text):
    """The one write of the committed report: a sibling file, then a rename over it."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".new"
    with open(tmp, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)
    os.replace(tmp, path)


def run_rebaseline(rep, declarations=(), first=False, path=None):
    """--rebaseline: (lines, exit code). The committed report is written only when every variant is declared and every declaration matches a variant; any other variant is
    refused by name and nothing is written; with no declaration nothing is written. `first` writes the very first report, and only where none exists."""
    path = path or BASELINE
    if first:
        if declarations:
            return ["REFUSED: --first takes no declaration; a first report has no old reading to vary from"], 1
        if os.path.exists(path):
            return ["REFUSED: %s exists; the next report is written by --rebaseline with its variants declared" % _rel(path)], 1
        write_baseline(path, baseline_text(rep))
        return ["REBASELINE FIRST: wrote %s, %d readings" % (_rel(path), len(report_readings(rep)))], 0
    if not os.path.exists(path):
        return ["BASELINE MISSING: %s; the first report is written by --rebaseline --first" % _rel(path)], 2
    found = variants(read_baseline(path), report_readings(rep))
    if not declarations:
        return ["REBASELINE: no declaration, nothing written (%d variant%s)" % (len(found), "" if len(found) == 1 else "s")], (1 if found else 0)
    declared, undeclared, stray = judge(found, declarations)
    if undeclared or stray:
        lines = ["REFUSED, NOT DECLARED: " + _variant_line(v, "")[len("VARIANT "):] for v in undeclared]
        lines += ["REFUSED, DECLARED BUT NO VARIANT: %s:%s:%s=>%s" % d for d in stray]
        lines.append("REBASELINE: refused, nothing written")
        return lines, 1
    write_baseline(path, baseline_text(rep))
    return [_variant_line(v, " [DECLARED]") for v in declared] + ["REBASELINE: wrote %s, %d variant%s declared" % (_rel(path), len(declared), "" if len(declared) == 1 else "s")], 0


# ---------------------------------------------------------------------------------------------------------------------
# KIND (f) THE PLANTS - each made on a scratch copy, each must turn its own kind red
# ---------------------------------------------------------------------------------------------------------------------

def _replace_once(text, old, new):
    if text.count(old) != 1:
        raise RuntimeError("the plant does not apply: %r occurs %d times" % (old, text.count(old)))
    return text.replace(old, new)


def plant_specs():
    """[(name, kind, what it does, kind of input, edit function)]; an edit takes the source text and returns the planted text."""
    def forward_call(src):
        return _replace_once(src, '    raise ValueError("bound: the dot is not an end of the pair")\n',
                             '    raise ValueError("bound: the dot is not an end of the pair", unit)\n')

    def wrong_answer(src):
        return _replace_once(src, '    elif hi == lo and dot(lo, (a1, a2)) and dot(lo, (b1, b2)):\n        w = "AD"\n',
                             '    elif hi == lo and dot(lo, (a1, a2)) and dot(lo, (b1, b2)):\n        w = "UR"\n')

    def moved_below(text):
        lines = text.split("\n")
        i5 = [n for n, ln in enumerate(lines) if ln.startswith("W05\t")]
        i6 = [n for n, ln in enumerate(lines) if ln.startswith("W06\t")]
        if len(i5) != 1 or len(i6) != 1 or i6[0] != i5[0] + 1:
            raise RuntimeError("the plant does not apply: W05 and W06 are not one row each, in turn")
        lines[i5[0]], lines[i6[0]] = lines[i6[0]], lines[i5[0]]
        return "\n".join(lines)

    def term_on_term(text):
        out, hit = [], 0
        for ln in text.split("\n"):
            cols = ln.split("\t")
            if cols[0] == "K02":
                cols[3] = cols[3] + " K01"
                hit += 1
            out.append("\t".join(cols))
        if hit != 1:
            raise RuntimeError("the plant does not apply: K02 occurs %d times" % hit)
        return "\n".join(out)

    def strike(rid):
        def edit(text):
            lines = text.split("\n")
            keep = [ln for ln in lines if not ln.startswith(rid + "\t")]
            if len(keep) != len(lines) - 1:
                raise RuntimeError("the plant does not apply: %s occurs %d times" % (rid, len(lines) - len(keep)))
            return "\n".join(keep)
        return edit

    def wrong_kind_answer(text):
        return _replace_once(text, '            self.assertEqual((d["value"](0), d["value"](1)), (0, 1))\n            for bad in (2, -1, "1", None, 0.5):',
                             '            self.assertEqual((d["value"](0), d["value"](1)), (0, 2))\n            for bad in (2, -1, "1", None, 0.5):')

    def ending_moved(text):
        text = _replace_once(text, "def test_kind_t_k_005_two_choices_is_the_dots_0_and_1_and_nothing_else_c01_under_it(self):",
                             "def test_kind_t_k_005_two_choices_is_the_dots_0_and_1_and_nothing_else(self):")
        return _replace_once(text, "def test_kind_t_k_006_a_line_of_numbers_is_positions_from_an_origin_at_a_measure(self):",
                             "def test_kind_t_k_006_a_line_of_numbers_is_positions_from_an_origin_at_a_measure_c01_under_it(self):")

    return [
        ("P1", "a", "a forward call: W05 bound refers to W07 unit, which sits below it", "words", forward_call, "W05"),
        ("P2", "b", "a cited id moved below its user: the row W05 swapped with the row W06, so W06 cites a row that is now below it", "ledger", moved_below, "W06"),
        ("P3", "b", "a term of layer 3 citing a term: K02 gains K01 in its built_from (layer 2 is one block, so the plant stands on a row that is still strict)", "ledger", term_on_term, "K02"),
        ("P4", "c", "a wrong example answer: nested() gives UR instead of AD where the two segments touch at one end dot (10 to 15 against 0 to 10)", "words", wrong_answer, "W09"),
        ("P5", "e", "a row struck: the ledger row W09 removed while its function stays", "ledger", strike("W09"), "W09"),
        ("P6", "e", "a row struck: the ledger row L07 removed (a law has no function, so only the gap in the numbers can show it)", "ledger", strike("L07"), "L07"),
        ("P7", "c", "a wrong kind answer: the test of the two-choices kind (T-K-005, C01 under it) expects the dot 1 to read 2, on a scratch copy of the test file", "tests", wrong_kind_answer, "T-K-005"),
        ("P8", "c", "a construction's ending on a kind that does not cite it: the ending _c01_under_it moved from the test of T-K-005 to the test of T-K-006, whose built_from does not cite C01", "tests", ending_moved, "C01"),
    ]


PLANT_ONLY_RED = {"P7": ["C01", "T-K-005"], "P8": ["C01"]}      # AWIG-RN1G: the plants that must turn these rows and no others red on their kind


def run_plants(ledger_path=None, words_path=None, tests_path=None, machinery=None, base=None):
    """Make every plant on a scratch copy, run the runner on it and compare with the real run. -> (base report, [plant result dicts]); the scratch is removed.
    `base` is the real run when the caller already holds it (the same three inputs); else it is taken here."""
    machinery = machinery or _words
    base = base or run(ledger_path, words_path, tests_path, machinery)
    words_real, tests_real = base["files"]["words"][0], base["files"]["tests"][0]
    ledger_real = base["files"]["ledger"][0]
    results = []
    tmp = tempfile.mkdtemp(prefix="run-ledger-plants-")
    try:
        for name, kind, what, target, edit, row in plant_specs():
            folder = os.path.join(tmp, name)
            os.makedirs(folder)
            if target == "words":
                scratch_words = os.path.join(folder, "tools", "constitution", "words.py")
                os.makedirs(os.path.dirname(scratch_words))
                shutil.copytree(os.path.join(os.path.dirname(words_real), "pinned"), os.path.join(os.path.dirname(scratch_words), "pinned"))
                with open(words_real, encoding="utf-8") as fh:
                    planted = edit(fh.read())
                with open(scratch_words, "w", encoding="utf-8", newline="") as fh:
                    fh.write(planted)
                rep = run(ledger_path, scratch_words, tests_real, machinery)
            elif target == "tests":
                scratch_tests = os.path.join(folder, "tests", os.path.basename(tests_real))
                os.makedirs(os.path.dirname(scratch_tests))
                with open(tests_real, encoding="utf-8") as fh:
                    planted = edit(fh.read())
                with open(scratch_tests, "w", encoding="utf-8", newline="") as fh:
                    fh.write(planted)
                rep = run(ledger_path, words_real, scratch_tests, machinery)
            else:
                scratch_ledger = os.path.join(folder, "ledger.tsv")
                with open(ledger_real, encoding="utf-8", newline="") as fh:
                    planted = edit(fh.read())
                with open(scratch_ledger, "w", encoding="utf-8", newline="") as fh:
                    fh.write(planted)
                rep = run(scratch_ledger, words_real, tests_real, machinery, chain=base["chain"])
            real_no = {base["rows"][i]["id"] for i, (s, _t) in enumerate(base["verdicts"][kind]) if s == NO} | ({e[0] for e in base["extras"]} if kind == "e" else set())
            now_no = {rep["rows"][i]["id"] for i, (s, _t) in enumerate(rep["verdicts"][kind]) if s == NO} | ({e[0] for e in rep["extras"]} if kind == "e" else set())
            red = sorted(now_no - real_no)
            real_line = _line_of(base, row, kind)
            plant_line = _line_of(rep, row, kind)
            only = PLANT_ONLY_RED.get(name)
            results.append({"name": name, "kind": kind, "what": what, "row": row, "red_rows": red, "red": bool(red) and row in red and (only is None or red == only),
                            "real": real_line, "planted": plant_line})
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return base, results


def _line_of(rep, rid, kind):
    for i, r in enumerate(rep["rows"]):
        if r["id"] == rid:
            state, text = rep["verdicts"][kind][i]
            return "%s %s | %s %s" % (rid, r["term"], kind, _clip(("yes (%s)" % text) if state == YES else ("no: %s" % text) if state == NO else ("not checked: %s" % text)))
    for mid, text in rep["extras"]:
        if mid == rid:
            return "MISSING %s | e no: %s" % (rid, _clip(text))
    return "%s | no line" % rid


def render_plants(results):
    lines = ["PLANTS (kind (f)): each made on a scratch copy of the real input in a temporary folder that is removed; red = the plant's own kind is 'no' on the planted row where the real run is not"]
    for p in results:
        lines.append("%s kind (%s): %s" % (p["name"], p["kind"], p["what"]))
        lines.append("    real    : %s" % p["real"])
        lines.append("    planted : %s" % p["planted"])
        lines.append("    %s (rows red on kind (%s) that were not before: %s)" % ("RED" if p["red"] else "GREEN - STOP", p["kind"], " ".join(p["red_rows"]) or "none"))
    reds = [p for p in results if p["red"]]
    lines.append("PLANTS %d of %d red; kinds (a), (b), (c), (e) each %s" % (len(reds), len(results), "have a red plant" if {p["kind"] for p in reds} >= set(KINDS) else "NOT all red - STOP"))
    return lines


# ---------------------------------------------------------------------------------------------------------------------
# KIND (n) THE FOUR NON-DERIVATIONS (AWIG-RN1E) - each calls the words with TOO LITTLE and must see them refuse; each has its control and its plant
# ---------------------------------------------------------------------------------------------------------------------

ND_TICKS = (0, 1, 2, 3)
ND_POS = tuple(range(0, 41))
ND_QUAL = (20, 40, 60, "red", "green")
ND_IDS = ("a", "b", "e1", "e2", "W", "o", "ag", "mout", "m3")
ND_IDS_F = ND_IDS + ("V", "rep0", "rep1", "rep3", "x", "y", "a1", "a2", "b1", "b2", "c1", "c2")      # AWIG-RN1F: the ids the eleven added checks name (N1 to N4 keep ND_IDS)
REFUSES, NO_VALUE, DERIVES, CRASHES = "refused", "no value", "derived", "crashed"
NAMED = re.compile(r"^[a-z_]+: ")             # a refusal names the word-function that gives it ('tag: q does not split the pair')


def _show(v):
    """A value as text that two processes print alike: sets are sorted (a set prints in hash order, and the hash is not the same in two runs)."""
    if isinstance(v, (set, frozenset)):
        return "{" + ", ".join(sorted(_show(x) for x in v)) + "}"
    if isinstance(v, dict):
        return "{" + ", ".join("%s: %s" % (_show(k), _show(x)) for k, x in v.items()) + "}"
    if isinstance(v, (tuple, list)):
        inner = ", ".join(_show(x) for x in v)
        return ("(" + inner + ("," if len(v) == 1 else "") + ")") if isinstance(v, tuple) else "[" + inner + "]"
    return repr(v)


def _outcome(call, derived, show=_show):
    """One call of the words -> (state, text). `derived(value)` says whether a returned value IS the derivation. An error is a REFUSAL only when it is a
    ValueError or RuntimeError whose text starts with the name of a word-function; any other error is a crash and refuses nothing. `show` writes the value."""
    try:
        value = call()
    except (ValueError, RuntimeError) as exc:
        if NAMED.match(str(exc)):
            return REFUSES, _clip(exc)
        return CRASHES, _clip("%s: %s" % (type(exc).__name__, exc))
    except Exception as exc:
        return CRASHES, _clip("%s: %s" % (type(exc).__name__, exc))
    return (DERIVES if derived(value) else NO_VALUE), _clip(show(value))


def _nd_ref(w, tagged, universe=ND_IDS, measure=1):
    """The pair of dots a, b: tagged = the distinction 'chosen or not' reports 1 for a; untagged = it reports 0 for both (no rule, no tag)."""
    return w.Ref("a", "b", (lambda d: 1 if d == "a" else 0) if tagged else (lambda d: 0), measure=measure, ticks=ND_TICKS, universe=universe)


def _each(ticks, v):
    return {t: v for t in ticks}


def _nd_thing(w, ref, ident, **values):
    """An entity with a position and a quality; each of E, P, Q, X is a {tick: value} map, and a key left out is a dimension nobody gave a value."""
    return w.entity(ref, ident, {"position": ND_POS, "quality": ND_QUAL}, values)


def _nd_finish(cid, title, words, premise, calls, control):
    """calls = [(label, (state, text))], control = (label, (state, text)). Yes only when the premise holds, every call is a refusal or no value, and the control derives."""
    bad = [(lab, st, tx) for lab, (st, tx) in calls if st in (DERIVES, CRASHES)]
    if not premise[0]:
        state, text = NO, "the premise fails (%s)" % premise[1]
    elif bad:
        lab, st, tx = bad[0]
        state = NO
        text = ("%s derives from too little: %s -> %s" % (words, lab, tx)) if st == DERIVES else ("%s did not refuse, it crashed: %s -> %s" % (words, lab, tx))
    elif control[1][0] != DERIVES:
        state, text = NO, "the control does not derive, so the check cannot tell (%s -> %s %s)" % (control[0], control[1][0], control[1][1])
    else:
        state, text = YES, "the words refuse or give no value from too little, and the control derives"
    return {"id": cid, "title": title, "words": words, "state": state, "text": _clip(text), "premise": premise, "calls": calls, "control": control}


def nd_line(w):
    """N1 (CA 1): two dots told apart whose pair carries no tag make no line (word 6); a pair with its tag does."""
    bare, ruled = _nd_ref(w, False), _nd_ref(w, True)
    premise = (w.distinction("a", "b") == 1, "the dots a and b are told apart")
    calls = [("line(S(0,3)) over a, b with no tag", _outcome(lambda: w.line(bare, 0, 3), bool)),
             ("line(laid 2) over a, b with no tag", _outcome(lambda: w.line(bare, laid=2), bool))]
    control = ("line(S(0,3)) and line(laid 2) over a, b with the tag",
               _outcome(lambda: (w.line(ruled, 0, 3), w.line(ruled, laid=2)),
                        lambda v: (v[0]["kind"], v[0]["start"], v[0]["stop"], v[1]["position"]) == ("segment", 0, 3, 2)))
    return _nd_finish("N1", "NO LINE FROM DOTS ALONE", "W06 line", premise, calls, control)


def nd_direction(w):
    """N2 (CA 2): an untagged pair gives no direction, whichever dot is named first (word 4); a tagged pair does, and naming the other dot first reverses it."""
    bare, ruled = _nd_ref(w, False), _nd_ref(w, True)
    premise = (w.distinction("a", "b") == 1, "the dots a and b are told apart")
    calls = [("direction(a, b) with no tag", _outcome(lambda: w.direction("a", "b", bare.q), bool)),
             ("direction(b, a) with no tag", _outcome(lambda: w.direction("b", "a", bare.q), bool))]
    control = ("direction(a, b) and direction(b, a) with the tag on a",
               _outcome(lambda: (w.direction("a", "b", ruled.q), w.direction("b", "a", ruled.q)), lambda v: v == ((1, "a", "b"), (-1, "a", "b"))))
    return _nd_finish("N2", "NO DIRECTION FROM AN UNTAGGED PAIR", "W04 direction", premise, calls, control)


def nd_existence(w):
    """N3 (CA 3): a distinction between two things gives no value of E (word 12), and a thing nobody observed gives an observation nothing to take (word 20);
    a thing with its E observed reads it, and its observation derives."""
    ref = _nd_ref(w, True)
    on = _each(ND_TICKS, 1)
    e1 = _nd_thing(w, ref, "e1", P=_each(ND_TICKS, 20), Q=_each(ND_TICKS, 20), X=_each(ND_TICKS, (20, 22)))                 # no E key: nothing observed
    e2 = _nd_thing(w, ref, "e2", P=_each(ND_TICKS, 30), Q=_each(ND_TICKS, 20), X=_each(ND_TICKS, (30, 32)))
    seen = _nd_thing(w, ref, "e1", E=on, P=_each(ND_TICKS, 20), Q=_each(ND_TICKS, 20), X=_each(ND_TICKS, (20, 22)))
    W = _nd_thing(w, ref, "W", E=on, P=_each(ND_TICKS, 0), Q=_each(ND_TICKS, 20), X=_each(ND_TICKS, (0, 40)))
    o = _nd_thing(w, ref, "o", E=on, P=_each(ND_TICKS, 5), Q=_each(ND_TICKS, 20), X=_each(ND_TICKS, (2, 12)))
    premise = (w.distinction("e1", "e2") == 1, "the things e1 and e2 are told apart")
    calls = [("E of e1 and e2 at the four positions, no observation", _outcome(lambda: [x["E"](t) for x in (e1, e2) for t in ND_TICKS], lambda v: any(g is not None for g in v))),
             ("observation of e1, which nobody observed", _outcome(lambda: w.observation(ref, W, [o, e1], o, ("existence",), e1, 1, (3, 5), t1=0, ident="ob-n3-nobody"), bool))]
    control = ("E of e1 observed at the four positions, and its observation",
               _outcome(lambda: ([seen["E"](t) for t in ND_TICKS], w.observation(ref, W, [o, seen], o, ("existence",), seen, 1, (3, 5), t1=0, tc=1, ident="ob-n3-seen")["reps"][0]["v"]),
                        lambda v: v == ([1, 1, 1, 1], 1)))
    return _nd_finish("N3", "NO EXISTENCE FROM A DISTINCTION", "W12 entity and W20 observation", premise, calls, control)


def _show_actor(v):
    return _show({k: v[k] for k in ("actor", "info_changed", "info", "rest", "outputs")})


def nd_information(w):
    """N4 (CA 4): things nested in an actor by their boxes alone are no information of it (word 22): its info(e) is the representations (word 18) nested in it,
    so extents alone give no actor even where its rest is unchanged and it puts something out; a representation nested in it does."""
    ref = _nd_ref(w, True)
    on = _each(ND_TICKS, 1)
    ag = _nd_thing(w, ref, "ag", E=on, P=_each(ND_TICKS, 5), Q=_each(ND_TICKS, 20), X=_each(ND_TICKS, (2, 16)))
    W = _nd_thing(w, ref, "W", E=on, P=_each(ND_TICKS, 0), Q=_each(ND_TICKS, 20), X=_each(ND_TICKS, (0, 40)))
    mout = _nd_thing(w, ref, "mout", E=on, P={0: 3, 1: 3, 2: 30, 3: 30}, Q=_each(ND_TICKS, 20), X={0: (3, 6), 1: (3, 6), 2: (30, 34), 3: (30, 34)})
    late = (1, 2, 3)                                                       # m3 enters the actor's box at position 1
    m3 = _nd_thing(w, ref, "m3", E=_each(late, 1), P=_each(late, 8), Q=_each(late, 20), X=_each(late, (8, 9)))
    doc = _nd_thing(w, ref, "e1", E=on, P=_each(ND_TICKS, 20), Q=_each(ND_TICKS, 20), X=_each(ND_TICKS, (20, 22)))
    premise = ([m3["id"] in w.world(ref, ag, [m3], t)["Nested"] for t in (0, 1)] == [False, True] and bool(w.crossing(ref, ag, ag, 3, [mout], (), span=(1, 3))["outputs"]),
               "m3 is nested in ag by its box at position 1 and not at 0, and ag puts mout out between 1 and 3")
    calls = [("actor(ag) with m3 and mout nested by their boxes, no representation", _outcome(lambda: w.actor(ref, ag, W, ("existence",), 0, 1, 3, [doc, mout, m3]),
                                                                                             lambda v: bool(v["actor"] or v["info_changed"]), _show_actor))]
    spec = {"e": doc, "t": 1, "extent": (3, 5), "tc": 1, "t1": 0, "ident": "ob-n4"}
    control = ("actor(ag) with an observation of e1 held in it",
               _outcome(lambda: w.actor(ref, ag, W, ("existence",), 0, 1, 3, [doc, mout], obs=[spec]),
                        lambda v: v["actor"] and v["info_changed"] and len(v["info"][1]) == 1, _show_actor))
    return _nd_finish("N4", "NO INFORMATION OF AN ACTOR FROM EXTENTS ALONE", "W22 actor", premise, calls, control)


# ---------------------------------------------------------------------------------------------------------------------
# AWIG-RN1F: N3's SECOND SIDE (CA's countermodel 3) AND CG's TEN NON-EQUIVALENCES (design/owner-captures/CG-..., "Non-equivalence theorems / design safeguards"),
# each a call of the words that would read the two of a pair as ONE, read 'yes' only when the words keep them two (a refusal naming the word, or no value)
# ---------------------------------------------------------------------------------------------------------------------

def _premise(text, fn):
    """(holds, text): a premise that cannot be computed (the word it needs raised) does not hold, and says so."""
    try:
        return bool(fn()), text
    except (ValueError, RuntimeError, KeyError, TypeError) as exc:
        return False, "%s (the premise could not be computed: %s: %s)" % (text, type(exc).__name__, _clip(exc))


def _once(fn):
    """A call made once: the same arguments give the same value (a check calls one word several times on one fixture, and each call costs time)."""
    seen = {}

    def run(*args):
        key = tuple(id(a) if isinstance(a, dict) else a for a in args)
        if key not in seen:
            seen[key] = fn(*args)
        return seen[key]
    return run


def _nf_world(w, ref):
    """W, the world of positions 0 to 40, and the observer o (box 2 to 12), both present at every time position: the fixtures of N3 and N4."""
    on = _each(ND_TICKS, 1)
    W = _nd_thing(w, ref, "W", E=on, P=_each(ND_TICKS, 0), Q=_each(ND_TICKS, 20), X=_each(ND_TICKS, (0, 40)))
    o = _nd_thing(w, ref, "o", E=on, P=_each(ND_TICKS, 5), Q=_each(ND_TICKS, 20), X=_each(ND_TICKS, (2, 12)))
    return W, o


def _nf_thing(w, ref, ident, at, **over):
    """A thing present at every time position with its box at (at, at + 2) and quality 20; `over` replaces a value map, and a value left None is a dimension nobody gave."""
    vals = dict(E=_each(ND_TICKS, 1), P=_each(ND_TICKS, at), Q=_each(ND_TICKS, 20), X=_each(ND_TICKS, (at, at + 2)))
    vals.update(over)
    return _nd_thing(w, ref, ident, **{k: v for k, v in vals.items() if v is not None})


def nd_existence_second_side(w):
    """N3b (CA 3, the second side): the same distinction beside an observation of E 0 and beside one of E 1, both lawful, so the distinction decides neither
    (words 12 and 20). The values of E the words admit beside the distinction are read once; exactly one admitted would be a derivation of E from the distinction."""
    ref = _nd_ref(w, True, ND_IDS_F)
    W, o = _nf_world(w, ref)

    def pair(v):                                                    # e1 and e2 told apart; v = 1 both observed present, v = 0 both observed absent from position 1 on
        if v == 1:
            return [_nf_thing(w, ref, "e1", 20), _nf_thing(w, ref, "e2", 30)]
        return [_nd_thing(w, ref, i, E={0: 1, 1: 0, 2: 0, 3: 0}, P={0: p}, Q={0: 20}, X={0: (p, p + 2)}) for i, p in (("e1", 20), ("e2", 30))]

    pair = _once(pair)

    def observe(v):
        e1, e2 = pair(v)
        return w.observation(ref, W, [o, e1, e2], o, ("existence",), e1, 1, (3, 5), t1=0, tc=1, ident="ob-n3b-%d" % v)
    observe = _once(observe)
    premise = _premise("e1 and e2 are told apart (d = 1) in the model where the observation reports 0 and in the model where it reports 1",
                       lambda: [w.distinction(*[x["id"] for x in pair(v)]) for v in (0, 1)] == [1, 1])
    sides = {v: _outcome(lambda v=v: observe(v), lambda r, v=v: r["reps"][0]["v"] == v, lambda r: r["reps"][0]["v"]) for v in (0, 1)}
    lawful = [v for v in (0, 1) if sides[v][0] == DERIVES]
    if any(sides[v][0] == CRASHES for v in (0, 1)):
        settled = (CRASHES, "an observation crashed: %s" % "; ".join("E %d -> %s %s" % (v, sides[v][0], sides[v][1]) for v in (0, 1)))
    elif len(lawful) == 2:
        settled = (NO_VALUE, "E 0 and E 1 are both lawful beside d = 1 (a report of 0 gives 0, a report of 1 gives 1): the distinction decides neither")
    elif len(lawful) == 1:
        other = 1 - lawful[0]
        settled = (DERIVES, "only E = %d is lawful beside d = 1, so the distinction settles E (E %d -> %s %s)" % (lawful[0], other, sides[other][0], sides[other][1]))
    else:
        settled = (REFUSES, "neither E 0 nor E 1 is lawful beside d = 1: %s" % "; ".join("E %d -> %s" % (v, sides[v][1]) for v in (0, 1)))
    seen = pair(1)[0]
    control = ("E of e1 observed at the four positions, and its observation",
               _outcome(lambda: ([seen["E"](t) for t in ND_TICKS], observe(1)["reps"][0]["v"]),
                        lambda v: v == ([1, 1, 1, 1], 1)))
    return _nd_finish("N3b", "NO EXISTENCE FROM A DISTINCTION, THE SECOND SIDE: E 0 AND E 1 BOTH LAWFUL", "W12 entity and W20 observation", premise,
                      [("the values of E an observation lawfully gives beside the distinction of e1 and e2", settled)], control)


def nd_occurrence(w):
    """N5 (CG 1, occurrence vs representation; L15, L16): a representation holds the value its holder read, so reading it as the occurrence it stands for gives the
    occurrence a value it was never observed to have (word 18: whether v is the thing's value at t is never known, only read)."""
    ref = _nd_ref(w, True, ND_IDS_F)
    W, o = _nf_world(w, ref)
    unseen, held = _nf_thing(w, ref, "e1", 20, E=None), _nf_thing(w, ref, "e1", 20)

    def read(thing, dim, v, key):                                   # (the occurrence's own reading at 1, the value the representation holds)
        r = w.representation(ref, thing, dim, 1, v, o, (3, 5), tc=1, ident="rep-n5")      # NOTE[CC2L]: the identity is the caller's (W18 refuses none)
        return (r["of"][key](1), r["v"])
    one = lambda v: v[0] is not None and v[0] == v[1]
    premise = _premise("the representation (its own id, held by o) and the thing e1 it stands for are told apart",
                       lambda: w.distinction(w.representation(ref, unseen, "existence", 1, 1, o, (3, 5), tc=1, ident="rep-n5")["entity"]["id"], "e1") == 1)
    calls = [("representation of existence 1 for e1, whom nobody observed: the occurrence's E at 1 against the value held", _outcome(lambda: read(unseen, "existence", 1, "E"), one)),
             ("representation of quality 40 for e1, whose own quality at 1 is 20: the occurrence's quality at 1 against the value held", _outcome(lambda: read(held, "quality", 40, "Q"), one))]
    control = ("representation of quality 20 for e1, whose own quality at 1 is 20: the two readings", _outcome(lambda: read(held, "quality", 20, "Q"), one))
    return _nd_finish("N5", "AN OCCURRENCE IS NOT ITS REPRESENTATION", "W18 representation", premise, calls, control)


def nd_observation_attempt(w):
    """N6 (CG 2, observation vs representation; W20, W18): an observation is an attempt whose result may be nothing; applying the distinction does not force the
    creation of an item (CG T09). An attempt that finds nothing on a dimension of d_obs creates no representation at all (word 20: 'not observed' is neither 1 nor 0)."""
    ref = _nd_ref(w, True, ND_IDS_F)
    W, o = _nf_world(w, ref)
    no_pos, no_qual, full = _nf_thing(w, ref, "e1", 20, P=None), _nf_thing(w, ref, "e1", 20, Q=None), _nf_thing(w, ref, "e1", 20)
    obs = _once(lambda e, d: w.observation(ref, W, [o, e], o, d, e, 1, (3, 5), t1=0, tc=1, ident="ob-n6"))
    items = lambda ob: [r["D"] for r in ob["reps"]]
    premise = _premise("an observation of existence alone is lawful for the same thing (the attempt finds E), so the missing dimension is the only difference",
                       lambda: items(obs(no_pos, ("existence",))) == ["existence"] and items(obs(no_qual, ("existence",))) == ["existence"])
    calls = [("observation of existence and position of e1, whose position nobody observed", _outcome(lambda: obs(no_pos, ("existence", "position")), lambda ob: bool(ob["reps"]), items)),
             ("observation of existence and quality of e1, whose quality nobody observed", _outcome(lambda: obs(no_qual, ("existence", "quality")), lambda ob: bool(ob["reps"]), items))]
    control = ("observation of existence and position of e1, whose position was observed",
               _outcome(lambda: obs(full, ("existence", "position")), lambda ob: items(ob) == ["existence", "position"], items))
    return _nd_finish("N6", "AN OBSERVATION ATTEMPT IS NOT THE REPRESENTATION IT MAY MAKE", "W20 observation", premise, calls, control)


def nd_recording(w):
    """N7 (CG 3, representation vs recording; W21): a representation r held by o is not a row of the record V; the recording is another thing made inside V under a
    new id, so a recording under the id of r itself (the representation read as already stored) is refused."""
    ref = _nd_ref(w, True, ND_IDS_F)
    W, o = _nf_world(w, ref)
    V = _nd_thing(w, ref, "V", E=_each(ND_TICKS, 1), P=_each(ND_TICKS, 8), Q=_each(ND_TICKS, 20), X=_each(ND_TICKS, (6, 10)))
    held = _nf_thing(w, ref, "e1", 20)
    r = w.representation(ref, held, "quality", 1, 20, o, (3, 5), tc=1, ident="rep-n7")      # NOTE[CC2L]: the identity is the caller's
    premise = _premise("r is held by o and is no row of the record V: V does not hold it, o does",
                       lambda: r["id"] not in w.world(ref, V, [r["entity"]], 2)["Nested"] and r["id"] in w.world(ref, o, [r["entity"]], 2)["Nested"])
    calls = [("recording(r, V) under the id of r itself", _outcome(lambda: w.recording(ref, r, V, o, r["id"], (7, 8), 2), lambda c: c["id"] == r["id"], lambda c: c["id"]))]
    control = ("recording(r, V) under a new id rep3",
               _outcome(lambda: w.recording(ref, r, V, o, "rep3", (7, 8), 2), lambda c: c["id"] == "rep3" and c["of_r"] == r["id"] and c["v"] == r["v"], lambda c: (c["id"], c["v"], c["of_r"])))
    return _nd_finish("N7", "A REPRESENTATION IS NOT ITS RECORDING", "W21 recording", premise, calls, control)


def nd_governance(w):
    """N8 (CG 4, governance vs universe; L15, C08): a governance mark (the tag of NOT, a rule's refusal) neither creates nor negates an occurrence. A NOT-tag on a
    thing observed present in its scope is refused (C08), and a NOT that names a thing without a tag gives E no value."""
    ref = _nd_ref(w, True, ND_IDS_F)
    scope = _nd_thing(w, ref, "W", E=_each(ND_TICKS, 1), P=_each(ND_TICKS, 0), Q=_each(ND_TICKS, 20), X=_each(ND_TICKS, (0, 40)))
    present, unseen = _nf_thing(w, ref, "x", 20), _nf_thing(w, ref, "x", 20, E=None)
    premise = _premise("x is observed present (E = 1) at position 1 inside the scope W", lambda: present["E"](1) == 1 and w.world(ref, scope, [present], 1)["box"](present["extent"](1), scope["extent"](1)) in ("NS", "EM"))
    calls = [("NOT x in W as a tag, where x is observed present in W", _outcome(lambda: w.not_tag(ref, present, scope, 1, tagged=True), lambda v: v["E"] == 0, lambda v: (v["E"], v["unknown"]))),
             ("NOT x in W named without a tag, where nobody observed x", _outcome(lambda: w.not_tag(ref, unseen, scope, 1), lambda v: v["E"] in (0, 1), lambda v: (v["E"], v["unknown"])))]
    control = ("NOT x in W as a tag, where nobody observed x present", _outcome(lambda: w.not_tag(ref, unseen, scope, 1, tagged=True), lambda v: v["E"] == 0, lambda v: (v["E"], v["unknown"])))
    return _nd_finish("N8", "A GOVERNANCE MARK IS NOT AN OCCURRENCE", "C08 NOT-tag", premise, calls, control)


def nd_duration(w):
    """N9 (CG 5, time order vs duration; W11's measure): the order of the time positions gives a count of steps; a duration is that count read at the measure the
    reference declares (word 11), so at a measure other than 1 the order's count and the time distance differ, and a time with no measure is refused."""
    one_step, half = _nd_ref(w, True, ND_IDS_F), _nd_ref(w, True, ND_IDS_F, measure=0.5)
    ts = lambda ref: w.time(ref, ref.ticks, 0, 3)
    count_is_duration = lambda v: v[0] == v[1]
    premise = _premise("the order of the four time positions is the same at measure 1 and at measure 1/2 (strictly increasing, four positions)",
                       lambda: all(len(t["positions"]) == 4 and list(t["positions"]) == sorted(set(t["positions"])) for t in (ts(one_step), ts(half))))
    calls = [("time over positions 0 to 3 at measure 1/2: the order's count k - j against the time distance", _outcome(lambda: (ts(half)["distance"], ts(half)["time_distance"]), count_is_duration)),
             ("time over positions 0 to 3 with no measure given", _outcome(lambda: w.time(one_step, one_step.ticks, 0, 3, measure=None), lambda t: True, lambda t: t["time_distance"]))]
    control = ("time over positions 0 to 3 at measure 1: the order's count k - j against the time distance", _outcome(lambda: (ts(one_step)["distance"], ts(one_step)["time_distance"]), count_is_duration))
    return _nd_finish("N9", "TIME ORDER IS NOT ELAPSED DURATION", "W11 time", premise, calls, control)


def nd_overlap(w):
    """N10 (CG 7, overlap vs interaction; W09, W19): two things whose segments overlap (word 9 reads IN) or touch (AD) with nothing changing are no interaction;
    an interaction is read from a happening (word 19), and a happening is a change."""
    ref = _nd_ref(w, True, ND_IDS_F)
    on = _each(ND_TICKS, 1)
    W = _nd_thing(w, ref, "W", E=on, P=_each(ND_TICKS, 0), Q=_each(ND_TICKS, 20), X=_each(ND_TICKS, (0, 40)))
    still = lambda ident, box: _nd_thing(w, ref, ident, E=on, P=_each(ND_TICKS, box[0]), Q=_each(ND_TICKS, 20), X=_each(ND_TICKS, box))
    a1, a2, b1, b2 = still("a1", (3, 8)), still("a2", (6, 12)), still("b1", (20, 25)), still("b2", (25, 30))
    moved = lambda ident, box: _nd_thing(w, ref, ident, E=on, P=_each(ND_TICKS, box[0]), Q={0: 20, 1: 40, 2: 40, 3: 40}, X=_each(ND_TICKS, box))
    c1, c2 = moved("c1", (31, 34)), moved("c2", (35, 38))
    premise = _premise("word 9 reads the first pair IN (overlap) and the second AD (contact), and neither changes over positions 0 to 3",
                       lambda: (w.nested(ref, (3, 8), (6, 12)), w.nested(ref, (20, 25), (25, 30))) == ("IN", "AD")
                       and not w.happening(ref, W, [a1, a2, b1, b2], 0, 3))
    show = lambda i: (i["interaction"], i["participants"])
    calls = [("interaction over positions 0 to 3 of two static things whose segments overlap (IN)", _outcome(lambda: w.interaction(ref, W, [a1, a2], 0, 3), lambda i: i["interaction"], show)),
             ("interaction over positions 0 to 3 of two static things whose segments touch (AD)", _outcome(lambda: w.interaction(ref, W, [b1, b2], 0, 3), lambda i: i["interaction"], show))]
    control = ("interaction over positions 0 to 3 of two things that each change quality", _outcome(lambda: w.interaction(ref, W, [c1, c2], 0, 3), lambda i: i["interaction"] and i["participants"] == ("c1", "c2"), show))
    return _nd_finish("N10", "AN OVERLAP IS NOT AN INTERACTION", "W19 interaction", premise, calls, control)


def nd_intention(w):
    """N11 (CG 8, information change vs intention; W22): the actor is a signature (information changed, rest unchanged, an output) and names no intention or
    awareness; information changed alone, read as the agency of the thing, gives no actor (word 22)."""
    ref = _nd_ref(w, True, ND_IDS_F)
    on = _each(ND_TICKS, 1)
    W = _nd_thing(w, ref, "W", E=on, P=_each(ND_TICKS, 0), Q=_each(ND_TICKS, 20), X=_each(ND_TICKS, (0, 40)))
    ag = _nd_thing(w, ref, "ag", E=on, P=_each(ND_TICKS, 5), Q=_each(ND_TICKS, 20), X=_each(ND_TICKS, (2, 16)))
    mout = _nd_thing(w, ref, "mout", E=on, P={0: 3, 1: 3, 2: 30, 3: 30}, Q=_each(ND_TICKS, 20), X={0: (3, 6), 1: (3, 6), 2: (30, 34), 3: (30, 34)})
    doc = _nf_thing(w, ref, "e1", 20)
    spec = {"e": doc, "t": 1, "extent": (3, 5), "tc": 1, "t1": 0, "ident": "ob-n11"}
    mute = _once(lambda: w.actor(ref, ag, W, ("existence",), 0, 1, 3, [doc], obs=[spec]))
    premise = _premise("the information of ag changes (an observation of e1 is held in it) and its rest does not, and nothing is put out",
                       lambda: (lambda a: a["info_changed"] and not a["outputs"] and all(v == 0 for v in a["rest"].values()))(mute()))
    calls = [("actor(ag) with its information changed (an observation of e1 held in it) and nothing put out", _outcome(mute, lambda v: v["actor"], _show_actor))]
    control = ("actor(ag) with the same information change and mout put out, no intention or awareness given",
               _outcome(lambda: w.actor(ref, ag, W, ("existence",), 0, 1, 3, [doc, mout], obs=[spec]), lambda v: v["actor"] and v["info_changed"], _show_actor))
    return _nd_finish("N11", "AN INFORMATION CHANGE IS NOT AN INTENTION", "W22 actor", premise, calls, control)


def nd_row_identity(w):
    """N12 (CG 9, frame equality vs occurrence identity; L12, W24): two rows of equal content (the same thing, dimension, time and value) are two rows with two
    ranks; equal content is not the same row, so the identity of the two reads two ids."""
    ref = _nd_ref(w, True, ND_IDS_F)
    on = _each(ND_TICKS, 1)
    o = _nd_thing(w, ref, "o", E=on, P=_each(ND_TICKS, 5), Q=_each(ND_TICKS, 20), X=_each(ND_TICKS, (0, 40)))
    V = _nd_thing(w, ref, "V", E=on, P=_each(ND_TICKS, 8), Q=_each(ND_TICKS, 20), X=_each(ND_TICKS, (2, 38)))
    e1 = _nf_thing(w, ref, "e1", 20)
    rows = [("rep0", (e1, "existence", 1, 1, o, (3, 5), 1, "rr0"), (6, 8), 1), ("rep1", (e1, "existence", 1, 1, o, (3, 5), 1, "rr1"), (9, 11), 1)]      # NOTE[CC2L]: each row's representation takes its identity from the row (the eighth element)
    ident = _once(lambda k: w.identity(ref, V, rows, None, None, row=k))
    content = lambda spec: (lambda r: (r["e"], r["D"], r["t"], r["v"]))(w.representation(ref, *spec))
    premise = _premise("the two rows rep0 and rep1 hold equal content (e1, existence, 1, 1) and are two ids",
                       lambda: content(rows[0][1]) == content(rows[1][1]) and rows[0][0] != rows[1][0])
    calls = [("identity of row 0 and of row 1, two rows of equal content", _outcome(lambda: (ident(0), ident(1)), lambda v: v[0] == v[1]))]
    control = ("identity of row 0 read twice, the same row", _outcome(lambda: (ident(0), ident(0)), lambda v: v[0] == v[1]))
    return _nd_finish("N12", "EQUAL CONTENT IS NOT THE SAME ROW", "W24 identity", premise, calls, control)


def nd_happening(w):
    """N13 (CG 6, change vs happening; W15, W16): the change of a thing between two ends is a comparison of the ends; the happening is the pairs that changed over the
    segment, so a thing that goes out and returns has no change between its ends and is in the happening (word 15: it moved and returned, changed)."""
    ref = _nd_ref(w, True, ND_IDS_F)
    on = _each(ND_TICKS, 1)
    W = _nd_thing(w, ref, "W", E=on, P=_each(ND_TICKS, 0), Q=_each(ND_TICKS, 20), X=_each(ND_TICKS, (0, 40)))

    def mover(ident, path):
        return _nd_thing(w, ref, ident, E=on, P=dict(enumerate(path)), Q=_each(ND_TICKS, 20), X={t: (p - 1, p + 1) for t, p in enumerate(path)})
    back, stays, away = mover("x", (5, 9, 5, 5)), mover("y", (5, 5, 5, 5)), mover("c1", (5, 9, 9, 9))
    ends = lambda e: w.change(ref, e, "position", 0, 2)["delta"]
    read = lambda e: (ends(e), 1 if (e["id"], "position") in w.happening(ref, W, [e], 0, 2) else 0)
    premise = _premise("x (out and back) and y (still) have the same ends over positions 0 to 2 (the change between them is 0)", lambda: ends(back) == ends(stays) == 0)
    calls = [("x goes out and returns over positions 0 to 2: the change between its ends against its membership in the happening", _outcome(lambda: read(back), lambda v: v[0] == v[1]))]
    control = ("c1 moves away and stays over positions 0 to 2: the change between its ends and its membership", _outcome(lambda: read(away), lambda v: v == (1, 1)))
    return _nd_finish("N13", "A CHANGE IS NOT A HAPPENING", "W15 change and W16 happening", premise, calls, control)


def nd_execution(w):
    """N14 (CG 10, syntax vs execution; design/79 section 2, the body of an action): an action named and its kind declared is syntax; an act is what an actor does
    (word 23), so the same declaration with no actor is no act, and a way the body does not give is refused."""
    ref = _nd_ref(w, True, ND_IDS_F)
    on = _each(ND_TICKS, 1)
    W = _nd_thing(w, ref, "W", E=on, P=_each(ND_TICKS, 0), Q=_each(ND_TICKS, 20), X=_each(ND_TICKS, (0, 40)))
    ag = _nd_thing(w, ref, "ag", E=on, P=_each(ND_TICKS, 5), Q=_each(ND_TICKS, 20), X=_each(ND_TICKS, (2, 16)))
    mout = _nd_thing(w, ref, "mout", E=on, P={0: 3, 1: 3, 2: 30, 3: 30}, Q=_each(ND_TICKS, 20), X={0: (3, 6), 1: (3, 6), 2: (30, 34), 3: (30, 34)})
    doc = _nf_thing(w, ref, "e1", 20)
    spec = {"e": doc, "t": 1, "extent": (3, 5), "tc": 1, "t1": 0, "ident": "ob-n14"}
    act = lambda **k: w.act(ref, ag, mout, 2, ("existence",), 0, 1, W, [doc, mout], f="move", kinds=("move", "fly"), **k)
    show = lambda v: (v["act"], v["same_action"])
    premise = _premise("the action 'move' is declared among ('move', 'fly') and mout leaves ag at position 2",
                       lambda: w.distinction("move", "move") == 0 and ("mout", 2) in w.crossing(ref, ag, ag, 3, [doc, mout], (), span=(1, 3))["outputs"])
    calls = [("act(ag, mout, 2) naming the action 'move', no information held in ag", _outcome(act, lambda v: v["act"], show)),
             ("act(ag, mout, 2) with information held, naming the way 'teleport'", _outcome(lambda: act(obs=[spec], how="teleport"), lambda v: v["act"], show))]
    control = ("act(ag, mout, 2) naming the action 'move', an observation of e1 held in ag", _outcome(lambda: act(obs=[spec]), lambda v: v["act"] and v["same_action"] == ("move",), show))
    return _nd_finish("N14", "A DECLARED ACTION IS NOT AN EXECUTED ACT", "W23 act", premise, calls, control)


def nd_checks(machinery):
    """The checks over a words module -> [result dict]; each is data, nothing printed. N1 to N4 (AWIG-RN1E), then N3b and N5 to N14 (AWIG-RN1F)."""
    later = [(nd_existence_second_side, "N3b", "W12 entity and W20 observation"), (nd_occurrence, "N5", "W18 representation"), (nd_observation_attempt, "N6", "W20 observation"),
             (nd_recording, "N7", "W21 recording"), (nd_governance, "N8", "C08 NOT-tag"), (nd_duration, "N9", "W11 time"), (nd_overlap, "N10", "W19 interaction"),
             (nd_intention, "N11", "W22 actor"), (nd_row_identity, "N12", "W24 identity"), (nd_happening, "N13", "W15 change and W16 happening"), (nd_execution, "N14", "W23 act")]
    return [nd_line(machinery), nd_direction(machinery), nd_existence(machinery), nd_information(machinery)] + [_nd_guarded(fn, machinery, cid, words) for fn, cid, words in later]


def _nd_guarded(check, w, cid, words):
    """AWIG-RN1F: a check of N3b or N5 to N14 whose fixture the words refuse to build (a planted copy can break the word the fixture stands on) reads 'no', naming the word
    and the refusal, instead of ending the run."""
    try:
        return check(w)
    except (ValueError, RuntimeError) as exc:
        return {"id": cid, "title": check.__name__, "words": words, "state": NO, "text": _clip("%s: the fixture of the check cannot be built on this module (%s: %s)" % (words, type(exc).__name__, exc)),
                "premise": (False, "the fixture raised"), "calls": [], "control": ("the fixture", (CRASHES, _clip(exc)))}


def nd_plant_specs():
    """[(name, check id, words, what the plant removes, edit)]; each edit takes the words text and returns the text with ONE refusal removed."""
    def line_reads_no_tag(src):
        return _replace_once(src, '    marked = tag(ref.x1, ref.x2, ref.q)[0]\n    sign, frm, to = direction(ref.x1, ref.x2, ref.q)\n'
                                  '    if frm != marked or bound(frm, ref) != "start" or bound(to, ref) != "stop":\n'
                                  '        raise RuntimeError("line: the ends of the pair do not read start and stop")\n',
                             '    frm, to = ref.x1, ref.x2\n')

    def direction_takes_first(src):
        return _replace_once(src, '    marked = tag(x1, x2, q, d)[0]\n    first_is_marked',
                             '    try:\n        marked = tag(x1, x2, q, d)[0]\n    except ValueError:\n        marked = x1\n    first_is_marked')

    def existence_where_unobserved(src):
        return _replace_once(src, '        return g\n    for t in ref.ticks:', '        return 1 if g is None else g\n    for t in ref.ticks:')

    def info_from_extents(src):
        return _replace_once(src, '    carriers = [r["entity"] for m in made for r in m["reps"]] + [representation(ref, *s)["entity"] for s in reps]\n',
                             '    carriers = [r["entity"] for m in made for r in m["reps"]] + [representation(ref, *s)["entity"] for s in reps] + list(members)\n')

    return [
        ("PLANT 1", "N1", "W06 line", "word 6 takes the pair as origin and direction without reading its tag, so two dots told apart make a line", line_reads_no_tag),
        ("PLANT 2", "N2", "W04 direction", "word 4 falls back to the first dot where the pair is untagged, so an untagged pair gives a direction", direction_takes_first),
        ("PLANT 3", "N3", "W12 entity", "word 12 reads existence 1 where nothing observed it, so a thing with no observation exists and its observation derives", existence_where_unobserved),
        ("PLANT 4", "N4", "W22 actor", "word 22 counts the members nested in the actor by their boxes as its information, so extents alone make an actor", info_from_extents),
    ] + nd_plant_specs_rn1f()


def nd_plant_specs_rn1f():
    """AWIG-RN1F: [(name, check id, words, what the plant changes, edit)] for N3b and N5 to N14; each edit changes ONE place of the words text, in memory."""
    def only_one_side(src):
        return _replace_once(src, '        v = (report or {}).get(name, _read(e2, name, t))\n        if v is None:\n',
                             '        v = (report or {}).get(name, _read(e2, name, t))\n        if v is None or (name == "existence" and v == 0):\n')

    def representation_writes_the_occurrence(src):
        return _replace_once(src, '    e2 = entity(e["ref"], **e["spec"])\n    if D == "time" or D not in e2["D"]:\n',
                             '    key = {"existence": "E", "position": "P", "quality": "Q"}.get(D, D)\n'
                             '    e2 = entity(e["ref"], e["spec"]["ident"], e["spec"]["dims"], {**e["spec"]["values"], key: {**e["spec"]["values"].get(key, {}), t: v}}, e["spec"]["dK"])\n'
                             '    if D == "time" or D not in e2["D"]:\n')

    def attempt_always_makes_what_it_finds(src):
        return _replace_once(src, '            raise ValueError("observation: nothing observed on %r at t, which is neither 1 nor 0" % (name,))\n', '            continue\n')

    def recording_keeps_the_id(src):
        return _replace_once(src, '    if new_ident == r["id"]:\n        raise ValueError("recording: the copy takes a new id")\n', '')

    def not_negates_the_observed(src):
        return _replace_once(src, '    if tagged and e2["E"](t) == 1:\n        raise ValueError("not_tag: E(b) = 1 is observed in the scope, so NOT b cannot hold there")\n', '')

    def duration_is_the_count(src):
        return _replace_once(src, '"time_distance": distance(ref, pos[j], pos[k])}', '"time_distance": k - j}')

    def overlap_is_interaction(src):
        return _replace_once(src, '    n = distance(ref, sorted(part), op="count")\n',
                             '    for x in sorted(pool):\n        for y in sorted(pool):\n'
                             '            ex, ey = pool[x]["extent"](t1), pool[y]["extent"](t1)\n'
                             '            if x < y and W["id"] not in (x, y) and ex and ey and nested(ref, ex["position"], ey["position"]) in ("IN", "AD"):\n'
                             '                part |= {x, y}\n'
                             '    n = distance(ref, sorted(part), op="count")\n')

    def information_is_agency(src):
        return _replace_once(src, '    ok = info_changed and all(v == 0 for v in rest.values()) and bool(outputs)\n', '    ok = info_changed and all(v == 0 for v in rest.values())\n')

    def equal_content_is_one_row(src):
        old = '        same_era = [i for i in range(len(rows)) if ("z" if (oath is None or i < oath) else "y") == era and i <= row]\n'
        return _replace_once(src, old, old + '        same_era = [i for i in same_era if not any((rows[j]["e"], rows[j]["D"], rows[j]["t"], rows[j]["v"]) == (rows[i]["e"], rows[i]["D"], rows[i]["t"], rows[i]["v"]) for j in same_era if j < i)]\n')

    def change_is_the_ends(src):
        return _replace_once(src, '    changed = 1 if any(differs(a, b) for a in vals for b in vals) else (0 if len(vals) >= 2 else None)\n',
                             '    changed = (1 if (v1 is not None and v2 is not None and differs(v1, v2)) else 0) if len(vals) >= 2 else None\n')

    def declaration_is_an_act(src):
        return _replace_once(src, '    if not a["actor"]:\n        raise ValueError("act: no actor, no act")\n', '')

    return [
        ("PLANT 5", "N3b", "W12 entity and W20 observation", "word 20 reads a report of existence 0 as nothing observed, so only E = 1 is lawful beside the distinction and the distinction settles E", only_one_side),
        ("PLANT 6", "N5", "W18 representation", "word 18 writes the value its holder read into the occurrence it stands for, so a representation gives the occurrence a value", representation_writes_the_occurrence),
        ("PLANT 7", "N6", "W20 observation", "word 20 skips a dimension nobody observed and makes the items it did find, so an attempt always makes an item", attempt_always_makes_what_it_finds),
        ("PLANT 8", "N7", "W21 recording", "word 21 lets the recording keep the id of the representation it copies, so a representation is its own recording", recording_keeps_the_id),
        ("PLANT 9", "N8", "C08 NOT-tag", "construction 8 lets a NOT-tag stand where the thing is observed present, so a governance mark negates an occurrence", not_negates_the_observed),
        ("PLANT 10", "N9", "W11 time", "word 11 gives the time distance as the order's count k - j whatever the measure, so the order is a duration", duration_is_the_count),
        ("PLANT 11", "N10", "W19 interaction", "word 19 adds every pair of things whose segments overlap or touch (word 9 IN or AD) to the participants, so an overlap is an interaction", overlap_is_interaction),
        ("PLANT 12", "N11", "W22 actor", "word 22 asks no output of the actor, so an information change alone is an agent", information_is_agency),
        ("PLANT 13", "N12", "W24 identity", "word 24 counts a row of equal content to an earlier row as the same row, so equal content is one id", equal_content_is_one_row),
        ("PLANT 14", "N13", "W15 change and W16 happening", "word 15 reads 'changed' from the two ends of the segment only, so a thing that goes out and returns is not in the happening", change_is_the_ends),
        ("PLANT 15", "N14", "W23 act", "word 23 asks no actor of an act, so a declared action with an output is an act", declaration_is_an_act),
    ]


def _planted_words(words_path, edit, name):
    """The words text with one edit, run IN MEMORY as a fresh module (its __file__ the real path, so its own pinned folder still resolves); nothing is written."""
    with open(words_path, encoding="utf-8") as fh:
        src = edit(fh.read())
    mod = types.ModuleType(name)
    mod.__file__ = words_path
    exec(compile(src, "<planted %s>" % name, "exec"), mod.__dict__)
    return mod


def run_nonderivation(words_path=None, machinery=None):
    """The four checks over the real words module, then each plant: the words text with that one refusal removed, the check run again. -> (checks, plant results).
    A plant is RED when its own check read 'yes' on the real module and reads 'no' on the planted copy with the word's name in the reason."""
    words_path = os.path.abspath(words_path or DEFAULT_WORDS)
    machinery = machinery or _load(words_path, "run_ledger_nd_words")
    real = nd_checks(machinery)
    by_id = {c["id"]: c for c in real}
    results = []
    for name, cid, words, what, edit in nd_plant_specs():
        planted = {c["id"]: c for c in nd_checks(_planted_words(words_path, edit, "planted_words_" + cid.lower()))}
        got = planted[cid]
        red = by_id[cid]["state"] == YES and got["state"] == NO and words in got["text"]
        others = sorted(i for i, c in planted.items() if i != cid and c["state"] == NO)
        results.append({"name": name, "check": cid, "words": words, "what": what, "red": red, "real": by_id[cid], "planted": got, "also_red": others})
    return real, results


def render_nonderivation(words_path, real, results):
    lines = ["NON-DERIVATION (AWIG-RN1E), kind (n): each check calls the words with too little and reads 'yes' only when they refuse (an error naming the word) or give no value; "
             "a derivation that succeeds reads 'no', the defect; each has its control (the same call with what the word needs derives) and its plant (the words text with that refusal removed, built in memory)",
             "module %s sha256 %s" % (_rel(words_path), _sha_file(words_path))]
    for c in real:
        lines.append("%s %s (%s) | %s: %s" % (c["id"], c["title"], c["words"], c["state"], c["text"]))
        lines.append("    premise : %s -> %s" % (c["premise"][1], "holds" if c["premise"][0] else "FAILS"))
        for lab, (st, tx) in c["calls"]:
            lines.append("    too little: %s -> %s: %s" % (lab, st.upper(), tx))
        lines.append("    control : %s -> %s: %s" % (c["control"][0], c["control"][1][0].upper(), c["control"][1][1]))
    for p in results:
        lines.append("%s (%s, %s): %s" % (p["name"], p["check"], p["words"], p["what"]))
        lines.append("    real    : %s %s: %s" % (p["check"], p["real"]["state"], p["real"]["text"]))
        lines.append("    planted : %s %s: %s" % (p["check"], p["planted"]["state"], p["planted"]["text"]))
        for lab, (st, tx) in p["planted"]["calls"]:
            lines.append("      planted call: %s -> %s: %s" % (lab, st.upper(), tx))
        lines.append("    %s (other checks also red on this plant: %s)" % ("RED" if p["red"] else "GREEN - STOP", " ".join(p["also_red"]) or "none"))
    yes = [c for c in real if c["state"] == YES]
    reds = [p for p in results if p["red"]]
    lines.append("NON-DERIVATION %d of %d checks yes; %d of %d plants red%s" % (len(yes), len(real), len(reds), len(results),
                                                                                "" if len(yes) == len(real) and len(reds) == len(results) else " - A FINDING OR A STOP, NAMED ABOVE"))
    return lines


def main(argv):
    ledger = words = tests = machine = baseline_file = None
    do_plants = do_nd = do_base = do_rebase = first = False
    declarations = []
    args = list(argv)
    while args:
        a = args.pop(0)
        if a == "--plants":
            do_plants = True
        elif a == "--nonderivation":
            do_nd = True
        elif a == "--baseline":
            do_base = True
        elif a == "--rebaseline":
            do_rebase = True
        elif a == "--first":
            first = True
        elif a == "--ledger" and args:
            ledger = os.path.abspath(args.pop(0))
        elif a == "--words" and args:
            words = os.path.abspath(args.pop(0))
        elif a == "--tests" and args:
            tests = os.path.abspath(args.pop(0))
        elif a == "--machine-tests" and args:
            machine = os.path.abspath(args.pop(0))
        elif a == "--baseline-file" and args:
            baseline_file = os.path.abspath(args.pop(0))
        elif "=>" in a and not a.startswith("--"):
            try:
                declarations.append(parse_declaration(a))
            except ValueError as exc:
                print(exc)
                return 3
        else:
            print(__doc__)
            return 3
    if (do_base and do_rebase) or (first and not do_rebase) or (declarations and not (do_base or do_rebase)):
        print(__doc__)
        return 3
    try:
        if do_nd:
            real, results = run_nonderivation(words)
            for line in render_nonderivation(words or DEFAULT_WORDS, real, results):
                print(line)
            return 0 if all(c["state"] == YES for c in real) and results and all(p["red"] for p in results) else 1
        if do_plants:
            _base, results = run_plants(ledger, words, tests)
            for line in render_plants(results):
                print(line)
            return 0 if results and all(p["red"] for p in results) else 1
        rep = run(ledger, words, tests, machine_path=machine)
        if do_base or do_rebase:
            lines, code = run_baseline(rep, declarations, baseline_file) if do_base else run_rebaseline(rep, declarations, first, baseline_file)
            for line in lines:
                print(line)
            return code
    except Exception as exc:
        print("RUNNER CANNOT RUN: %s: %s" % (type(exc).__name__, _clip(exc)))
        return 2
    for line in render(rep):
        print(line)
    return 1 if any(rep["tally"][k][NO] for k in KINDS) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
