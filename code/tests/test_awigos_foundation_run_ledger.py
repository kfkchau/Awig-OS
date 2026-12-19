# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tests · OS-architecture vocabulary (tests for a standard-library runner over the derivation ledger that prints one line per ledger row with one verdict per kind of test, yes, no with the failing case, or not checked with the missing piece named, and shows each kind's own plant going red on a scratch copy). NON-GOAL: no offensive capability. Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-RN1A - THE RUNNER, PART ONE (tools/foundation/run_ledger.py), on the module of AWIG-CC2D (tools/foundation/words.py) and its runner (tools/foundation/run_chain.py);
moved by AWIG-RN1D to the runner's OWN pinned ledger and to an order check that reads layer 2 as one block (design/79 section 2); moved by AWIG-CC2G to the ledger v0.18
(273 rows, nine columns read by their header) and design/79 v0.33, by AWIG-CC2K to the ledger v0.20 and design/79 v0.35 (the live-tie line is read by its form, never the number 0); moved by AWIG-RN1G to read the five kind tests of the words module (T-K-005 to T-K-009 and C01 to C05 on kind (c)).

Host only; the runner, the module and the pinned copies are tree files. Every verification probe of the unit lands here as a check that can fail.
The binding read of this module in tests/suite_classes.py is the runner's path: tools/foundation/run_ledger.py.

  TestStatic       the header; standard library only; no write outside a temporary folder and no bytecode; no retired working word.
  TestChecksCanFail  each kind's check on small made-up inputs: a forward cite, a term on a term, an unknown token, a repeated id, a forward call in a
                   made-up module, a refused import, a word with no derive test, a function with no row and a gap in a family each read 'no'.
  TestOwnPin       the runner names its own ledger copy by its own hash; a byte changed in that copy is refused before one row is read; the words
                   module's pin moved to another ledger on a scratch copy changes nothing the runner prints; the runner's text never names that pin.
  TestOrderByLayer made-up rows: layer 1 strict, layer 2 one block (a forward cite and a term citing a term are lawful, a cite of layer 3 or of no row is
                   named), every other layer strict with no term on a term; a function calling a word outside its layer-2 row's built_from is named.
  TestRealRun      the real copies: 273 lines in ledger order, a verdict per kind on each; every W and C06 to C11 row yes on (b) and (c) and on (a)
                   unless the module's own tie names it; the 17 rows the strict order check once named yes on (b); the terms of layer 3 yes with W, C
                   and L ids only; every L, A, K, R, S and T row 'not checked' on (a), (c) and (e) with its missing piece named, never yes; the counts
                   per kind; the chain verdict and the live tie line; the command line and the in-process run print byte-equal text; the module, the
                   runner and the pinned copies are unchanged by the run and no file or bytecode is written.
  TestPlants       eight plants on scratch copies, each red on its own kind (a forward call; a cited id moved below its user; a term citing a term; a
                   wrong example answer; a row struck; a law row struck; AWIG-RN1G: a wrong kind answer in a scratch copy of the words module's test file, and a
                   construction's ending moved onto a kind that does not cite it); a plant that does not apply is refused; a plant that stays green is exit 1;
                   the real inputs and the temporary folders are left as found.
  TestKindTests    AWIG-RN1G: the five kinds of dimension read through the chain runner's --kinds flag. T-K-005 to T-K-009 and C01 to C05 read yes on (c), each naming
                   the tests it read, each construction checked against its kind row's built_from in the runner's own ledger; (e) names the kind tests present and
                   stays 'not checked'; every other row reads as before; the flag on a made-up test file (groups, a red, a group with no test, a refused import)
                   and the default output of the chain runner a byte-equal prefix of the flagged output; the stop conditions of the plan as checks over the words
                   module's test names (each opens with its kind row, each construction it names is cited by that kind row in built_from).
  TestNonDerivation AWIG-RN1E, kind (n): four derivations the words must refuse (no line from dots told apart whose pair carries no tag; no direction from
                   an untagged pair; no existence from a distinction; no information of an actor from extents alone), each read over the real words module
                   (refusal naming the word or no value), each with its control that derives, each caught when the words refuse everything, each with its
                   planted copy (the words text with that one refusal removed, run in memory) reading no and naming the word; the command line, byte-equal.
                   AWIG-RN1F adds eleven: N3b (the second side of N3: the same distinction beside an observation of E 0 and one of E 1, both lawful) and ten
                   non-equivalences of CG (occurrence and representation; observation and representation; representation and recording; governance and
                   universe; time order and duration; change and happening; overlap and interaction; information change and intention; frame equality and
                   occurrence identity; syntax and execution), each a call that would read the pair as one, each with its control and its plant that
                   turns only its own check red (test_n3b_*, test_n5_* to test_n14_*).
  TestMachineTests AWIG-RN1I, kind (m): the side file planning/method/AWIG-MACHINE-TESTS-v0.1-2026-11-06.tsv (pinned by hash, archi's form), the sixteen cases run (an entry the
                   committed report holds as owed reads no, W03-a until CC2I and W13-b until CC2J; V-a reads not run, never yes), the check able to fail (a literal, a refusal by name, a crash, a name outside the words),
                   a malformed or moved side file refused, and PLANT 1 (a refusal removed on a scratch copy of the words module) turning exactly its own test red.
  TestBaseline     AWIG-RN1I: the committed report tests/baselines/LEDGER-RUNNER-REPORT.txt holds every reading; --baseline prints no variant on the tree as committed and exactly
                   the variants a planted module causes (exit 1 until declared); the live tie's alert a variant; a declaration is <row>:<kind>:<old>=><new>; --rebaseline writes only
                   with every variant declared and nothing with none; the command line takes the modes. The typed figures of the COUNTS and CHAIN lines, C08's calls, W09's
                   examples and R08's cites now read the committed report (moves named in TestRealRun).
  TestSuiteEntry   tests/suite_classes.py names this module once, tree-bound, with the runner's path as its binding read.
"""
import ast
import collections
import contextlib
import glob
import hashlib
import importlib.util
import os
import io
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TOOL_PATH = os.path.join(REPO, "tools", "foundation", "run_ledger.py")      # tools/foundation/run_ledger.py
WORDS_PATH = os.path.join(REPO, "tools", "constitution", "words.py")
CHAIN_PATH = os.path.join(REPO, "tools", "foundation", "run_chain.py")
TESTS_OF_WORDS = os.path.join(REPO, "tests", "test_awigos_foundation_words.py")
PINNED = os.path.join(REPO, "tools", "constitution", "pinned")
PIN_LEDGER = os.path.join(PINNED, "ledger-v0.20-0dc68c14.tsv")
PIN_LEDGER_SHA = "0dc68c1400d7acb681f6dc8eede522123cf9f0ef89042bcbb3c6637ccdc7a10a"
LIVE_LEDGER = os.path.join(REPO, "planning", "method", "AWIG-DERIVATION-LEDGER-v0.20-2026-11-06.tsv")
OLD_PIN_LEDGER = os.path.join(PINNED, "ledger-v0.6-d5bf5693.tsv")                 # an older pinned copy, used only to move the words module's pin on a scratch copy
FAMILIES = {"W": 24, "C": 19, "L": 25, "A": 10, "K": 12, "R": 16, "S": 1, "T": 166}
ROW_LINE = re.compile(r"^([WCLAKRS]\d\d|T-[A-Z]-\d\d\d) (.*?) \| a (.*?) \| b (.*?) \| c (.*?) \| e (.*)$")
KIND_ROWS = ("T-K-005", "T-K-006", "T-K-007", "T-K-008", "T-K-009", "C01", "C02", "C03", "C04", "C05")      # AWIG-RN1G: the rows the kind tests carry
CARRIER = {"C01": "T-K-005", "C02": "T-K-008", "C03": "T-K-008", "C04": "T-K-007", "C05": "T-K-008"}         # the kind row whose test names each construction (archi :9229 (1))
KIND_TEST_DEF = re.compile(r"^    def (test_kind_t_k_(\d{3})_\w+)\(self\):", re.M)
THE_17 = "R01 R04 R13 L01 L02 L03 L04 L05 L07 L09 L12 L14 L15 L20 A01 A02 A03".split()      # the layer-2 rows the strict order check named over the ledger v0.17 (mgr :9187)
LAYER_OF_FAMILY = {"W": "1", "C": "1", "L": "2", "A": "2", "R": "2"}                  # a made-up row of any other family is layer 3


def _load_tool():
    sys.dont_write_bytecode = True        # importing the tool here must leave no bytecode of it in the tree either
    spec = importlib.util.spec_from_file_location("run_ledger_under_test", TOOL_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


TOOL = _load_tool()                       # executing the tool sets sys.dont_write_bytecode, which this process keeps from here on


def _snapshot():
    """The files the run reads, with size and modification time (the module, its runner, the pinned copies, the module's tests, the tool itself), and the
    bytecode files of the tool. Only these: another seat may add a file to the same folder while this runs, and that is no business of this check."""
    out = {}
    named = [WORDS_PATH, CHAIN_PATH, TESTS_OF_WORDS, TOOL_PATH] + sorted(glob.glob(os.path.join(PINNED, "*")))
    named += sorted(glob.glob(os.path.join(REPO, "tools", "foundation", "__pycache__", "run_ledger*")))
    for f in named:
        st = os.stat(f)
        out[f] = (st.st_size, st.st_mtime_ns)
    return out


def _sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


_REAL = {}


def real():
    """One command-line run (a separate process) and one in-process run of the real copies, taken once for the module."""
    if not _REAL:
        before = _snapshot()
        hashes_before = {p: _sha(p) for p in (WORDS_PATH, CHAIN_PATH, TESTS_OF_WORDS, PIN_LEDGER)}
        proc = subprocess.run([sys.executable, "-B", TOOL_PATH], capture_output=True, text=True, timeout=900, cwd=REPO)
        rep = TOOL.run()
        _REAL.update(code=proc.returncode, stdout=proc.stdout, stderr=proc.stderr, rep=rep, before=before, after=_snapshot(),
                     hashes_before=hashes_before, hashes_after={p: _sha(p) for p in hashes_before})
    return _REAL


_PLANTS = {}


def plants():
    if not _PLANTS:
        tmp_before = set(glob.glob(os.path.join(tempfile.gettempdir(), "run-ledger-plants-*")))
        base, results = TOOL.run_plants(base=real()["rep"])
        _PLANTS.update(results=results, tmp_before=tmp_before, tmp_after=set(glob.glob(os.path.join(tempfile.gettempdir(), "run-ledger-plants-*"))),
                       hash_after=_sha(WORDS_PATH), ledger_after=_sha(PIN_LEDGER))
    return _PLANTS


def _rows(*triples):
    """Made-up ledger rows: (id, built_from) or (id, built_from, layer); the layer of a pair is its family's (LAYER_OF_FAMILY)."""
    return [{"id": t[0], "term": t[0].lower(), "layer": t[2] if len(t) > 2 else LAYER_OF_FAMILY.get(t[0][0], "3"), "built_from": t[1]} for t in triples]


def _tie_state():
    """What the words module's own tie names against the runner's pinned ledger, read straight from the module: (the ids kind (a) must read 'no': a function whose
    calls differ from its built_from, or a row with no function; the ids kind (e) must read 'no': those with no function and those whose function text or term differs
    from the row; the number of lines). The module is tied to the ledger only after a re-tie lands (AWIG-CC2E); until then the runner reports that state, and the
    tests below hold the runner to the module's own reading in both states."""
    machinery = TOOL._load(WORDS_PATH, "words_for_tie_state")
    with open(WORDS_PATH, encoding="utf-8") as fh:
        lines = machinery.tie(PIN_LEDGER, fh.read())
    no_function = {ln.split(" ", 1)[0] for ln in lines if "NO FUNCTION" in ln}
    a_no = no_function | {ln.split(" ", 1)[0] for ln in lines if "| CALLS" in ln}
    e_no = no_function | {ln.split(" ", 1)[0] for ln in lines if "FORMULA TEXT differs" in ln or "TERM differs" in ln}
    return a_no, e_no, len(lines)


class TestStatic(unittest.TestCase):
    def test_the_header(self):
        with open(TOOL_PATH, encoding="utf-8") as fh:
            lines = fh.read().split("\n")
        self.assertTrue(lines[0].startswith("#!/usr/bin/env python3"))
        self.assertTrue(lines[1].startswith("# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling"))
        for needle in ("NON-GOAL: no offensive capability", "SCOPE-STATEMENT.md"):
            self.assertIn(needle, lines[1])

    def test_standard_library_only(self):
        with open(TOOL_PATH, encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        names = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names |= {a.name.split(".")[0] for a in node.names}
            elif isinstance(node, ast.ImportFrom):
                names.add((node.module or "").split(".")[0])
        self.assertTrue(names)
        self.assertEqual(sorted(n for n in names if n not in sys.stdlib_module_names), ["tools"])          # "tools": the one estate module the runner reads by import, tools.constitution.words

    def test_the_runner_writes_nothing_in_the_repository(self):
        """Every open() for writing, copytree, makedirs and rmtree sits in run_plants, whose scratch root is made by tempfile.mkdtemp, and in write_baseline (AWIG-RN1I), which only run_rebaseline calls; no other write call exists; bytecode is off."""
        with open(TOOL_PATH, encoding="utf-8") as fh:
            src = fh.read()
        tree = ast.parse(src)
        writers = []
        for fn in [n for n in tree.body if isinstance(n, ast.FunctionDef)]:
            for n in ast.walk(fn):
                if not isinstance(n, ast.Call):
                    continue
                f = n.func
                name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
                owner = f.value.id if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) else ""
                if name == "open":
                    mode = n.args[1].value if len(n.args) > 1 and isinstance(n.args[1], ast.Constant) else next((k.value.value for k in n.keywords if k.arg == "mode"), "r")
                    if any(c in str(mode) for c in "wax+"):
                        writers.append((fn.name, "open " + str(mode)))
                elif owner in ("os", "shutil", "tempfile") or name in ("write", "write_text", "write_bytes", "mkdir", "touch"):
                    if name not in ("join", "abspath", "dirname", "relpath", "basename", "exists", "walk", "listdir", "getcwd", "stat", "fspath", "gettempdir"):
                        writers.append((fn.name, name))
        self.assertTrue(writers, "the plants write into a scratch folder, so some writer must exist")
        self.assertEqual(sorted({w[0] for w in writers}), ["run_plants", "write_baseline"], writers)      # MOVED by AWIG-RN1I: was run_plants alone; write_baseline is the committed report's one writer
        self.assertIn(("run_plants", "mkdtemp"), writers)
        callers = sorted(fn.name for fn in tree.body if isinstance(fn, ast.FunctionDef) and any(isinstance(n, ast.Call) and getattr(n.func, "id", "") == "write_baseline" for n in ast.walk(fn)))
        self.assertEqual(callers, ["run_rebaseline"], "only --rebaseline writes the committed report")
        self.assertIn("sys.dont_write_bytecode = True", src)
        self.assertLess(src.index("sys.dont_write_bytecode = True"), src.index("import importlib.util"))

    def test_the_runner_never_names_the_words_modules_pin_or_its_reader(self):
        """The runner's ledger is its own constant; PINNED_LEDGER (the words module's pin) and read_ledger (its reader) appear nowhere in the runner's text."""
        with open(TOOL_PATH, encoding="utf-8") as fh:
            src = fh.read()
        for needle in ("PINNED_LEDGER", "read_ledger", "PINNED_DESIGN79"):
            self.assertNotIn(needle, src, needle)
        self.assertEqual(TOOL.OWN_LEDGER, PIN_LEDGER)
        self.assertEqual(TOOL.OWN_LEDGER_SHA, PIN_LEDGER_SHA)

    def test_no_retired_working_word(self):
        retired = re.compile("gov" + "[-_]?os", re.I)
        for path in (TOOL_PATH, os.path.join(HERE, os.path.basename(__file__))):
            with open(path, encoding="utf-8") as fh:
                self.assertIsNone(retired.search(fh.read()), path)


class TestChecksCanFail(unittest.TestCase):
    """Each check is run on small made-up inputs whose answer is known, the red ones included: a check that cannot fail proves nothing."""

    def test_kind_b_reads_yes_and_each_failure_by_name(self):
        rows = _rows(("W01", "given"), ("W02", "W01"), ("L01", "W02 W01"), ("K01", "W02 L01"))
        self.assertEqual([s for s, _t in TOOL.kind_b(rows)], ["yes"] * 4)
        self.assertIn("W, C and L ids only", TOOL.kind_b(rows)[3][1])
        s, t = TOOL.kind_b(_rows(("W01", "given"), ("W02", "W03"), ("W03", "W01")))[1]
        self.assertEqual(s, "no")
        self.assertIn("cites W03, which is below it", t)
        s, t = TOOL.kind_b(_rows(("W01", "given"), ("W02", "W01"), ("K01", "W02"), ("K02", "K01")))[3]
        self.assertEqual(s, "no")
        self.assertIn("a term on a term: cites K01", t)
        s, t = TOOL.kind_b(_rows(("W01", "given"), ("L01", "W01"), ("A01", "L01 R09")))[2]
        self.assertEqual(s, "no")
        self.assertIn("cites R09, which is no row", t)
        s, t = TOOL.kind_b(_rows(("W01", "given"), ("W02", "banana")))[1]
        self.assertEqual((s, "no id" in t), ("no", True))
        s, t = TOOL.kind_b(_rows(("W01", "given"), ("W02", "W02")))[1]
        self.assertEqual((s, t), ("no", "cites itself"))
        self.assertEqual(TOOL.kind_b(_rows(("W01", "given"), ("W01", "given")))[1][0], "no")
        self.assertEqual(TOOL.kind_b(_rows(("W01", "")))[0][0], "no")

    def test_a_law_may_cite_a_law_and_a_word_may_not_cite_a_later_law(self):
        self.assertEqual(TOOL.kind_b(_rows(("W01", "given"), ("L01", "W01"), ("L02", "L01")))[2][0], "yes")
        self.assertEqual(TOOL.kind_b(_rows(("W01", "given"), ("W02", "L01"), ("L01", "W01")))[1][0], "no")

    def _mini(self, tmp, body_w1="return 0"):
        source = ('@word("W01", "distinction", "f1")\ndef distinction(a):\n    %s\n\n'
                  '@word("W02", "dot", "f2")\ndef dot(a):\n    return distinction(a)\n') % body_w1
        ledger = os.path.join(tmp, "ledger.tsv")
        with open(ledger, "w", encoding="utf-8", newline="") as fh:
            fh.write("id\tterm\tlayer\tbuilt_from\tformula_or_law\tsource\truled\ttest\n"
                     "W01\tdistinction\t1\tgiven\tf1\ts\tr\tt\nW02\tdot\t1\tW01\tf2\ts\tr\tt\nL01\tlaw\t2\tW02\tf\ts\tr\tt\n")
        return source, ledger

    def test_kind_a_reads_the_calls_of_a_made_up_module(self):
        machinery = TOOL._load(WORDS_PATH, "words_for_kind_a_test")
        with tempfile.TemporaryDirectory() as tmp:
            source, ledger = self._mini(tmp)
            rows, _p = TOOL.read_rows(ledger, machinery)
            got = TOOL.kind_a(rows, TOOL.module_reading(source, ledger, machinery), machinery)
            self.assertEqual([s for s, _t in got], ["yes", "yes", "not checked"])
            self.assertIn("calls W01", got[1][1])
            source, ledger = self._mini(tmp, "return dot(a)")                       # W01 calls W02, which sits below it
            got = TOOL.kind_a(rows, TOOL.module_reading(source, ledger, machinery), machinery)
            self.assertEqual(got[0][0], "no")
            self.assertIn("W01 distinction calls W02 dot, which is not above it", got[0][1])
            self.assertEqual(got[2][0], "not checked")                                # a law has no function: never yes
            rows_more = rows + [{"id": "W03", "term": "tag", "built_from": "W02"}]    # a word row whose function is absent
            got = TOOL.kind_a(rows_more, TOOL.module_reading(self._mini(tmp)[0], ledger, machinery), machinery)
            self.assertEqual(got[3], ("no", "NO FUNCTION for this ledger row"))

    def test_kind_c_reads_a_pass_a_red_a_refusal_and_a_row_with_no_checker(self):
        rows = _rows(("W01", "given"), ("W02", "W01"), ("C03", "W01"), ("L01", "W02"), ("K01", "W02"))
        chain = {"verdicts": {"W01": True, "W02": False}, "reds": {"W02": ["test_w02_x: AssertionError: 1 != 2"]}, "refused": None, "chain": "CHAIN no", "live": None}
        got = TOOL.kind_c(rows, chain, collections.Counter({"W01": 2, "W02": 1}))
        self.assertEqual(got[0], ("yes", "2 derive tests pass"))
        self.assertEqual(got[1][0], "no")
        self.assertIn("AssertionError", got[1][1])
        self.assertEqual([g[0] for g in got[2:]], ["not checked"] * 3)
        self.assertIn("CC3A", got[3][1])
        chain["refused"] = "IMPORT REFUSED: ForwardCallError: x"
        self.assertIn("refuses its own import", TOOL.kind_c(rows, chain, collections.Counter())[1][1])

    def test_kind_e_names_the_pieces_and_the_missing_rows(self):
        machinery = TOOL._load(WORDS_PATH, "words_for_kind_e_test")
        rows = _rows(("W01", "given"), ("W02", "W01"), ("L01", "W01"), ("L03", "W01"))
        calls = {"W01": set(), "W02": {"W01"}, "W09": {"W01"}}                         # W09 has a function and no row
        reading = (calls, {}, [], {})
        got, extras = TOOL.kind_e(rows, reading, collections.Counter({"W01": 1}), machinery)
        self.assertEqual(got[0][0], "not checked")                                      # clause rows are awaited, so never yes
        self.assertIn("present: function, 1 derive test", got[0][1])
        self.assertEqual(got[1][0], "no")                                               # W-family has tests built, W02 has none
        self.assertIn("checker (a derive test)", got[1][1])
        self.assertIn("checker (none until CC3A)", got[2][1])
        ids = [e[0] for e in extras]
        self.assertIn("W09", ids)                                                       # a function with no row
        self.assertIn("L02", ids)                                                       # a gap: L03 is in the file and L02 is not
        for nb in ("C01", "C05"):
            self.assertIn(nb, ids)                                                      # the kinds of W10 named by the module with no row

    def test_a_row_with_every_piece_would_read_yes_and_a_missing_one_cannot(self):
        machinery = TOOL._load(WORDS_PATH, "words_for_kind_e_yes_test")
        saved = TOOL.CLAUSE_ROWS_PRESENT
        try:
            TOOL.CLAUSE_ROWS_PRESENT = frozenset({"W01"})
            rows = _rows(("W01", "given"))
            got, _x = TOOL.kind_e(rows, ({"W01": set()}, {}, [], {}), collections.Counter({"W01": 1}), machinery)
            self.assertEqual(got[0][0], "yes")
        finally:
            TOOL.CLAUSE_ROWS_PRESENT = saved

    def test_a_plant_that_does_not_apply_is_refused_not_passed(self):
        with self.assertRaises(RuntimeError):
            TOOL._replace_once("nothing here", "absent text", "x")
        with self.assertRaises(RuntimeError):
            TOOL._replace_once("a a", "a", "b")
        specs = {s[0]: s for s in TOOL.plant_specs()}
        with self.assertRaises(RuntimeError):
            specs["P2"][4]("id\tterm\nW01\tx\n")                                          # no W05 and W06 rows to swap
        with self.assertRaises(RuntimeError):
            specs["P3"][4]("id\tterm\nW01\tx\n")                                          # no R08 row
        with self.assertRaises(RuntimeError):
            specs["P5"][4]("id\tterm\nW01\tx\n")                                          # no W09 row
        with self.assertRaises(RuntimeError):
            specs["P1"][4]("def bound():\n    pass\n")

    def test_the_command_line_refuses_bad_arguments_and_missing_inputs(self):
        for argv, want in ((["--nonsense"], 3), (["--ledger"], 3)):
            p = subprocess.run([sys.executable, "-B", TOOL_PATH] + argv, capture_output=True, text=True, timeout=120, cwd=REPO)
            self.assertEqual(p.returncode, want, argv)
        p = subprocess.run([sys.executable, "-B", TOOL_PATH, "--ledger", os.path.join(tempfile.gettempdir(), "no-such-ledger.tsv")], capture_output=True, text=True, timeout=120, cwd=REPO)
        self.assertEqual(p.returncode, 2)
        self.assertTrue(p.stdout.startswith("RUNNER CANNOT RUN"))


class TestOrderByLayer(unittest.TestCase):
    """AWIG-RN1D: the order check reads the row's layer (design/79 section 2). Each case is a made-up ledger whose answer is known, the red ones included."""

    def _b(self, *triples):
        return TOOL.kind_b(_rows(*triples))

    def test_layer_1_stays_strict(self):
        got = self._b(("W01", "given"), ("W02", "W03"), ("W03", "W01"))
        self.assertEqual(got[1][0], "no")
        self.assertIn("cites W03, which is below it", got[1][1])
        self.assertEqual(self._b(("W01", "given"), ("W02", "W01"))[1][0], "yes")
        got = self._b(("W01", "given"), ("W02", "L01"), ("L01", "W01"))                  # a word citing a law that stands below it
        self.assertEqual(got[1][0], "no")

    def test_layer_2_is_one_block_a_row_may_cite_a_row_below_it(self):
        got = self._b(("W01", "given"), ("L01", "W01 L02"), ("L02", "W01"))                # L01 cites L02, which stands below it
        self.assertEqual([s for s, _t in got], ["yes"] * 3)
        self.assertIn("layer 2, one block", got[1][1])
        self.assertIn("cites W01 L02", got[1][1])
        got = self._b(("W01", "given"), ("L01", "W01 L02"), ("L02", "W01 L01"))            # two laws citing each other
        self.assertEqual([s for s, _t in got], ["yes"] * 3)

    def test_a_term_of_layer_2_may_cite_a_term_of_layer_2_and_a_term_of_layer_3_may_not(self):
        got = self._b(("W01", "given"), ("A01", "W01 R01"), ("R01", "W01 A01"))
        self.assertEqual([s for s, _t in got], ["yes"] * 3)
        got = self._b(("W01", "given"), ("K01", "W01"), ("K02", "W01 K01"))
        self.assertEqual(got[2][0], "no")
        self.assertIn("a term on a term: cites K01", got[2][1])
        self.assertEqual(got[1][0], "yes")
        self.assertIn("W, C and L ids only", got[1][1])

    def test_layer_2_cites_layers_1_and_2_only_and_the_cited_row_must_exist(self):
        got = self._b(("W01", "given"), ("K01", "W01", "3"), ("L01", "W01 K01"))
        self.assertEqual(got[2][0], "no")
        self.assertIn("cites K01, a row of layer 3", got[2][1])
        got = self._b(("W01", "given"), ("L01", "W01 L09"))
        self.assertEqual(got[1][0], "no")
        self.assertIn("cites L09, which is no row", got[1][1])
        got = self._b(("W01", "given"), ("L01", "W01 L01"))
        self.assertEqual((got[1][0], got[1][1]), ("no", "cites itself"))
        got = self._b(("W01", "given"), ("L01", "W01"), ("L01", "W01"))
        self.assertEqual(got[2][0], "no")                                                  # a repeated id stays named inside layer 2
        self.assertIn("repeats the row", got[2][1])

    def test_a_row_of_another_layer_is_strict_against_layers_1_and_2(self):
        got = self._b(("W01", "given"), ("K01", "L01", "3"), ("L01", "W01"))               # a row of layer 3 citing a layer-2 row that stands below it
        self.assertEqual(got[1][0], "no")
        self.assertIn("cites L01, which is below it", got[1][1])
        got = self._b(("W01", "given"), ("L01", "W01"), ("K01", "L01", "3"))
        self.assertEqual([s for s, _t in got], ["yes"] * 3)

    def test_a_ledger_with_no_layer_column_is_refused_by_the_reader(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "ledger.tsv")
            with open(path, "w", encoding="utf-8", newline="") as fh:
                fh.write("id\tterm\tbuilt_from\nW01\tdistinction\tgiven\n")
            with self.assertRaises(ValueError):
                TOOL.read_rows(path)

    def test_a_function_calling_a_word_outside_the_built_from_of_its_layer_2_row_is_still_named(self):
        """Kind (a) is the code's side of the same measure: a made-up construction row of layer 2 whose function calls W01 while its built_from names W02 reads 'no'."""
        machinery = TOOL._load(WORDS_PATH, "words_for_layer_2_call_test")
        source = ('@word("W01", "distinction", "f1")\ndef distinction(a):\n    return 0\n\n'
                  '@word("W02", "dot", "f2")\ndef dot(a):\n    return distinction(a)\n\n'
                  '@construction("C12", "lay", "f3")\ndef lay(a):\n    return distinction(a)\n')
        header = "id\tterm\tlayer\tbuilt_from\tformula_or_law\tsource\truled\ttest\n"
        with tempfile.TemporaryDirectory() as tmp:
            for built, want in (("W02", "no"), ("W01", "yes")):
                ledger = os.path.join(tmp, "ledger-%s.tsv" % built)
                with open(ledger, "w", encoding="utf-8", newline="") as fh:
                    fh.write(header + "W01\tdistinction\t1\tgiven\tf1\ts\tr\tt\nW02\tdot\t1\tW01\tf2\ts\tr\tt\n"
                             "C12\tlay\t2\t%s\tf3\ts\tr\tt\n" % built)
                rows, _p = TOOL.read_rows(ledger)
                self.assertEqual(TOOL.kind_b(rows)[2][0], "yes")                            # the order check passes both: the call is kind (a)'s
                got = TOOL.kind_a(rows, TOOL.module_reading(source, ledger, machinery), machinery)
                self.assertEqual(got[2][0], want, got[2])
                if want == "no":
                    self.assertIn("CALLS", got[2][1])


class TestOwnPin(unittest.TestCase):
    """AWIG-RN1D: the runner names its own pinned ledger by its own hash; no other tool's pin moves what it reads."""

    def test_a_byte_changed_in_the_runners_copy_is_refused_before_one_row_is_read(self):
        """PLANT 2: one byte of the runner's copy changed on a scratch copy; the hash is asserted first and the reader raises; no row is parsed; the command refuses (exit 2)."""
        with open(PIN_LEDGER, "rb") as fh:
            data = bytearray(fh.read())
        data[len(data) // 2] ^= 1
        saved_path, saved_dict_reader = TOOL.OWN_LEDGER, TOOL.csv.DictReader
        parsed = []
        with tempfile.TemporaryDirectory() as tmp:
            planted = os.path.join(tmp, "ledger.tsv")
            with open(planted, "wb") as fh:
                fh.write(bytes(data))
            try:
                TOOL.OWN_LEDGER = planted
                TOOL.csv.DictReader = lambda *a, **k: parsed.append(1) or saved_dict_reader(*a, **k)
                with self.assertRaises(ValueError) as ctx:
                    TOOL.read_rows(None)
                self.assertIn("not the pinned bytes", str(ctx.exception))
                self.assertEqual(parsed, [], "a row was parsed before the hash was refused")
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    code = TOOL.main([])
                self.assertEqual(code, 2)
                self.assertEqual(parsed, [], "a row was parsed before the hash was refused")
                self.assertTrue(out.getvalue().startswith("RUNNER CANNOT RUN: ValueError"), out.getvalue()[:200])
            finally:
                TOOL.OWN_LEDGER, TOOL.csv.DictReader = saved_path, saved_dict_reader
        self.assertEqual(_sha(PIN_LEDGER), PIN_LEDGER_SHA)

    def test_a_move_of_the_words_modules_pin_changes_nothing_the_runner_prints(self):
        """PLANT 1: the words module's pin constants moved to an older ledger copy on a scratch copy of the module; the runner, given that module as its machinery, prints the
        same lines as with the real one. A runner that read the module's pin would print the older ledger's 97 rows. The chain result (kind (c)) is supplied: it is the words
        module's own TEST module run by run_chain.py, and the test of W13 reads the ledger through the module's pin, so in the command form that one line moves with the pin
        (PLANT-1-AND-2-CLI.txt in the evidence folder); that is the module's reading and is not claimed here."""
        with tempfile.TemporaryDirectory() as tmp:
            scratch = os.path.join(tmp, "tools", "constitution")
            os.makedirs(scratch)
            shutil.copytree(PINNED, os.path.join(scratch, "pinned"))
            with open(WORDS_PATH, encoding="utf-8") as fh:
                text = fh.read()
            text, n1 = re.subn(r'(?m)^PINNED_LEDGER = .*$', 'PINNED_LEDGER = os.path.join(PINNED, "%s")' % os.path.basename(OLD_PIN_LEDGER), text)
            text, n2 = re.subn(r'(?m)^PINNED_LEDGER_SHA = ".*"$', 'PINNED_LEDGER_SHA = "%s"' % _sha(OLD_PIN_LEDGER), text)
            self.assertEqual((n1, n2), (1, 1))
            moved = os.path.join(scratch, "words.py")
            with open(moved, "w", encoding="utf-8", newline="") as fh:
                fh.write(text)
            machinery = TOOL._load(moved, "words_with_a_moved_pin")
            self.assertEqual(len(machinery.read_ledger()), 97, "the plant did not move the module's pin")           # control: the module itself now reads the older ledger
            chain = real()["rep"]["chain"]
            real_lines = TOOL.render(TOOL.run(chain=chain))
            moved_lines = TOOL.render(TOOL.run(machinery=machinery, chain=chain))
        self.assertEqual(moved_lines, real_lines)
        self.assertTrue(any(ln.endswith(", 273 rows") for ln in moved_lines))
        self.assertFalse(any(", 97 rows" in ln for ln in moved_lines))


class TestRealRun(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = real()
        cls.rep = cls.r["rep"]
        cls.lines = cls.r["stdout"].split("\n")
        cls.by_id = {}
        for ln in cls.lines:
            m = ROW_LINE.match(ln)
            if m:
                cls.by_id[m.group(1)] = {"a": m.group(3), "b": m.group(4), "c": m.group(5), "e": m.group(6), "line": ln}

    def test_the_command_line_ran_and_printed_what_the_in_process_run_renders(self):
        a_no, e_no, _n = _tie_state()
        self.assertEqual(self.r["code"], 1 if (a_no or e_no) else 0, self.r["stdout"][-600:] + self.r["stderr"][-600:])      # 0 once the module is tied to the ledger, 1 while the tie names a row
        self.assertEqual(self.r["stderr"], "")
        self.assertEqual(self.r["stdout"], "\n".join(TOOL.render(self.rep)) + "\n")             # two runs, byte-equal

    def test_the_runners_own_pinned_ledger_is_the_input_and_has_273_rows(self):
        self.assertEqual(_sha(PIN_LEDGER), PIN_LEDGER_SHA)
        self.assertEqual(self.rep["files"]["ledger"], (PIN_LEDGER, PIN_LEDGER_SHA))
        self.assertEqual(len(self.rep["rows"]), 273)
        self.assertEqual(dict(collections.Counter(r["id"][0] for r in self.rep["rows"])), FAMILIES)
        self.assertEqual(len({r["id"] for r in self.rep["rows"]}), 273)
        with open(PIN_LEDGER, "rb") as pinned, open(LIVE_LEDGER, "rb") as live:
            self.assertEqual(pinned.read(), live.read(), "the runner's copy is the ledger v0.20 byte for byte")

    def test_one_line_per_row_in_ledger_order_with_a_verdict_per_kind(self):
        row_lines = [ln for ln in self.lines if ROW_LINE.match(ln)]
        self.assertEqual(len(row_lines), 273)
        self.assertEqual([ROW_LINE.match(ln).group(1) for ln in row_lines], [r["id"] for r in self.rep["rows"]])
        for rid, d in self.by_id.items():
            for k in "abce":
                self.assertRegex(d[k], r"^(yes \(.+\)|no: .+|not checked: .+)$", "%s %s" % (rid, k))
        self.assertEqual([ln for ln in self.lines if ln.startswith("MISSING")], [])

    def test_every_word_and_construction_with_a_function_is_yes_on_a_b_and_c(self):
        """Yes on (b) and (c) always. Yes on (a) unless the module's own tie names the row against the ledger (the module is tied only after a re-tie lands, AWIG-CC2E): then 'no'."""
        a_no, _e_no, _n = _tie_state()
        ids = ["W%02d" % i for i in range(1, 25)] + ["C%02d" % i for i in range(6, 12)]
        for rid in ids:
            for k in "bc":
                self.assertTrue(self.by_id[rid][k].startswith("yes"), "%s %s: %s" % (rid, k, self.by_id[rid][k]))
            self.assertEqual(self.by_id[rid]["a"].startswith("yes"), rid not in a_no, "%s a: %s" % (rid, self.by_id[rid]["a"]))

    def test_kinds_a_and_e_report_exactly_what_the_modules_own_tie_names(self):
        """The runner's (a) and (e) are the module's tie against the RUNNER'S ledger: every row the tie names by calls or by a missing function reads 'no' on (a), every row
        it names by formula text or term reads 'no' on (e), and no other row reads 'no' there. A module tied to the ledger has no 'no' on either kind."""
        a_no, e_no, _n = _tie_state()
        for rid, d in self.by_id.items():
            self.assertEqual(d["a"].startswith("no: "), rid in a_no, "%s a: %s" % (rid, d["a"]))
            self.assertEqual(d["e"].startswith("no: "), rid in e_no, "%s e: %s" % (rid, d["e"]))
        self.assertEqual([ln for ln in self.lines if ln.startswith("MISSING")], [])

    def test_the_kinds_of_w10_are_yes_on_b_and_c_and_not_checked_on_a_and_e(self):
        """MOVED by AWIG-RN1G: was 'yes on (b) and not checked elsewhere'. Kind (c) now reads the kind tests, so C01 to C05 read yes there (TestKindTests holds the reading); (a) and (e) stay not checked."""
        for rid in ("C01", "C02", "C03", "C04", "C05"):
            d = self.by_id[rid]
            self.assertTrue(d["b"].startswith("yes"), rid)
            self.assertTrue(d["c"].startswith("yes ("), "%s c: %s" % (rid, d["c"]))
            for k in "ae":
                self.assertTrue(d[k].startswith("not checked: "), "%s %s" % (rid, k))
            self.assertIn("kind of W10", d["a"])

    def test_no_term_of_layer_3_stands_on_a_term_and_a_term_of_layer_2_stands_in_its_block(self):
        terms = [r for r in self.rep["rows"] if r["id"][0] in "AKRS"]
        self.assertEqual(len(terms), 39)
        self.assertEqual(dict(collections.Counter(r["layer"] for r in terms)), {"2": 22, "3": 17})
        layer = {r["id"]: r["layer"] for r in self.rep["rows"]}
        terms_citing_terms = 0
        for r in terms:
            rid, b = r["id"], self.by_id[r["id"]]["b"]
            self.assertTrue(b.startswith("yes"), rid)
            cited = re.findall(r"\b[A-Z]\d\d\b", b)
            self.assertTrue(cited, rid)
            if r["layer"] == "3":
                self.assertIn("W, C and L ids only", b, rid)
                self.assertTrue(all(c[0] in "WCL" for c in cited), (rid, cited))
            else:
                self.assertIn("layer 2, one block", b, rid)
                self.assertTrue(all(layer[c] in ("1", "2") for c in cited), (rid, cited))
                terms_citing_terms += any(c[0] in "AKRS" for c in cited)
        self.assertGreaterEqual(terms_citing_terms, 3, "A01, A02 and A03 cite a term of layer 2 and read yes")

    def test_the_17_rows_the_strict_order_check_named_are_yes_by_their_built_from(self):
        """R01 R04 R13, eleven laws and A01 to A03 were named over the ledger v0.17 (mgr :9187): each is a layer-2 row and reads yes on (b), citing exactly the ids of its built_from."""
        by_row = {r["id"]: r for r in self.rep["rows"]}
        self.assertEqual(len(THE_17), 17)
        for rid in THE_17:
            self.assertEqual(by_row[rid]["layer"], "2", rid)
            b = self.by_id[rid]["b"]
            self.assertTrue(b.startswith("yes (cites "), "%s: %s" % (rid, b))
            self.assertIn("layer 2, one block", b, rid)
            self.assertEqual(re.findall(r"\b[A-Z]\d\d\b", b), by_row[rid]["built_from"].split(), rid)

    def test_every_law_distinction_kind_of_work_record_term_and_the_scope_names_its_missing_piece(self):
        for r in self.rep["rows"]:
            rid = r["id"]
            if rid[0] not in "LAKRST":
                continue
            for k in ("ae" if rid in KIND_ROWS else "ace"):      # AWIG-RN1G: T-K-005 to T-K-009 read yes on (c) through their kind tests
                self.assertTrue(self.by_id[rid][k].startswith("not checked: ") and len(self.by_id[rid][k]) > len("not checked: ") + 8, "%s %s: %s" % (rid, k, self.by_id[rid][k]))
            self.assertIn("clause rows in a candidate (none until CC1B)", self.by_id[rid]["e"])
        self.assertIn("CC3A", self.by_id["L09"]["c"])
        self.assertIn("CC3A", self.by_id["L09"]["e"])

    def test_nothing_reads_yes_that_cannot_be_checked(self):
        for rid, d in self.by_id.items():
            if d["a"].startswith("yes"):
                self.assertRegex(rid, r"^[WC]\d\d$")
                self.assertNotIn(rid, ("C01", "C02", "C03", "C04", "C05"))      # (a) reads a function's calls: the kinds of W10 have none
            if d["c"].startswith("yes"):
                self.assertTrue(rid in self.rep["chain"]["verdicts"] or rid in KIND_ROWS, rid)      # AWIG-RN1G: or one of the ten rows the kind tests carry
                if rid in KIND_ROWS:
                    self.assertIn(rid, self.rep["chain"]["kinds"])
            self.assertFalse(d["e"].startswith("yes"), rid)                       # clause rows exist in no candidate until CC1B

    def test_the_closing_read_of_the_plan_w09_l09_and_r08(self):
        w09, l09, r08 = self.by_id["W09"], self.by_id["L09"], self.by_id["R08"]
        self.assertTrue(w09["a"].startswith("yes") and w09["b"].startswith("yes") and w09["c"].startswith("yes ("))
        self.assertEqual(w09["c"], baseline_reading("W09", "c"))                          # MOVED by AWIG-RN1I: was typed "yes (3 derive tests"; the committed report holds the figure
        self.assertTrue(l09["c"].startswith("not checked: no checker"))
        self.assertIn("CC3A", l09["c"])
        self.assertEqual(r08["b"], baseline_reading("R08", "b"))                          # MOVED by AWIG-RN1I: was typed "yes (cites C11 W10 W12 W13 W14 W23 W24 C16; layer 2, one block: ...)"
        self.assertTrue(r08["b"].startswith("yes (cites ") and "layer 2, one block" in r08["b"])

    def test_c08_reads_yes_on_a_with_w01_among_its_calls_once_the_module_is_re_tied_to_the_ledger_v0_18(self):
        c08 = self.by_id["C08"]
        self.assertEqual(c08["a"], baseline_reading("C08", "a"))      # MOVED by AWIG-RN1I: was typed "yes (calls W01 W03 W10 W12 W13, ...)"; the committed report holds it
        self.assertIn("calls W01 ", c08["a"])                                                                     # v0.18: C08's built_from gained W01 and the module's closed kind calls it
        self.assertTrue(c08["b"].startswith("yes (cites W03 W10 W12 W13 C11 W01"), c08["b"])
        self.assertTrue(c08["c"].startswith("yes ("), c08["c"])

    def test_the_nine_columns_are_read_by_their_header_so_a_ledger_with_its_columns_in_another_order_prints_the_same_rows(self):
        head, *body = [ln.split("\t") for ln in open(PIN_LEDGER, encoding="utf-8", newline="").read().split("\n") if ln]
        self.assertEqual(head, ["id", "term", "layer", "built_from", "formula_or_law", "source", "ruled", "test", "kind"])
        self.assertEqual(len(body), 273)
        self.assertTrue(all(len(r) == 9 for r in body), "every row has nine cells")
        self.assertEqual(sorted(self.rep["rows"][0]), sorted(head), "the runner's rows carry the nine columns by name")
        order = [8, 3, 0, 7, 1, 6, 2, 5, 4]                                           # the kind column first, built_from second, id third ...
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "ledger-permuted.tsv")
            with open(path, "w", encoding="utf-8", newline="") as fh:
                fh.write("\n".join("\t".join(r[i] for i in order) for r in [head] + body) + "\n")
            moved = TOOL.render(TOOL.run(ledger_path=path, chain=self.rep["chain"]))
        keep = lambda lines: [ln for ln in lines if ROW_LINE.match(ln) or ln.startswith(("COUNTS", "CHAIN", "live tie"))]
        self.assertEqual(keep(moved), keep(TOOL.render(self.rep)))
        self.assertEqual(len(keep(moved)), 273 + 3)

    def test_the_counts_and_the_last_lines(self):
        t = self.rep["tally"]
        got = {k: (t[k]["yes"], t[k]["no"], t[k]["not checked"]) for k in "abce"}
        a_no, e_no, _n = _tie_state()
        # MOVED by AWIG-RN1I: the typed figures of the COUNTS line (b 273/0/0, c 40/0/233, a 30/0/243, e 0/0/273) and the typed CHAIN line are now read from the COMMITTED report,
        # so a moved figure is a variant that a unit declares and no test retypes it; what stays is what the figures must satisfy.
        self.assertEqual(got["a"][1], len(a_no))                                        # (a) 'no' is what the module's tie names, no more and no less
        self.assertEqual(got["e"][1], len(e_no))
        for k in "abce":
            self.assertEqual(sum(got[k]), 273)
        self.assertEqual(got["b"][1:], (0, 0))                                          # the order check reads layer 2 as one block: no row is named
        self.assertIn("COUNTS " + " | ".join("%s: yes %d, no %d, not checked %d" % ((k,) + got[k]) for k in "abce"), self.lines)
        self.assertEqual([ln for ln in self.lines if ln.startswith("COUNTS")], [baseline_reading("COUNTS", "-")])
        chain = [ln for ln in self.lines if ln.startswith("CHAIN")]
        self.assertEqual(len(chain), 1)
        self.assertTrue(chain[0].startswith(baseline_reading("CHAIN", "-") + " ("), chain)                 # the printed line adds the runner's own gloss after the committed reading
        live = [ln for ln in self.lines if ln.startswith("live tie:")]
        self.assertEqual(len(live), 1)
        self.assertRegex(live[0], r"\Alive tie: \d+ differences\Z")                        # AWIG-CC2K, mtr :9346: the line's FORM, never the number 0 (run_chain's rule: information, never a failure); a newer ledger's alert is RN1I's baseline mode

    def test_the_run_changed_nothing(self):
        self.assertEqual(self.r["before"], self.r["after"])
        self.assertEqual(self.r["hashes_before"], self.r["hashes_after"])
        self.assertFalse([k for k in self.r["after"] if "run_ledger" in k and "__pycache__" in k], "the tool left bytecode of itself in the tree")

    def test_a_row_failing_a_kind_is_listed_no_and_makes_the_exit_one(self):
        """Not fixed here: a planted order defect in a copy of the ledger prints no and the command line exits 1 (cheap: a chain result is supplied)."""
        text = open(PIN_LEDGER, encoding="utf-8", newline="").read()
        planted = TOOL.plant_specs()[2][4](text)                                       # K02 gains K01 (a term of layer 3 on a term)
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "ledger.tsv")
            with open(path, "w", encoding="utf-8", newline="") as fh:
                fh.write(planted)
            rep = TOOL.run(path, chain=self.rep["chain"])
        self.assertEqual(rep["tally"]["b"]["no"], 1)
        self.assertTrue(any(ln.startswith("K02 ") and "| b no: a term on a term: cites K01" in ln for ln in TOOL.render(rep)))


class TestPlants(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = plants()
        cls.res = {x["name"]: x for x in cls.p["results"]}

    def test_eight_plants_each_red_on_its_own_kind(self):
        """MOVED by AWIG-RN1G: was six plants (P1 to P6); P7 and P8 are the kind tests' plants."""
        self.assertEqual(sorted(self.res), ["P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8"])
        for name, x in self.res.items():
            self.assertTrue(x["red"], "%s stayed green: %s" % (name, x))
            self.assertIn(x["row"], x["red_rows"])
            self.assertNotEqual(x["real"], x["planted"])
        self.assertEqual({x["kind"] for x in self.res.values()}, {"a", "b", "c", "e"})

    def test_the_real_line_is_not_red_where_the_planted_line_is(self):
        for name, x in self.res.items():
            self.assertNotIn(" no: ", x["real"], name)
            self.assertTrue(" no: " in x["planted"], name)

    def test_each_plant_reds_for_the_reason_it_was_made(self):
        self.assertIn("W05 bound calls W07 unit, which is not above it", self.res["P1"]["planted"])
        self.assertIn("cites W05, which is below it", self.res["P2"]["planted"])
        self.assertIn("a term on a term: cites K01", self.res["P3"]["planted"])
        self.assertRegex(self.res["P4"]["planted"], r"W09 nested \| c no: .*test_w09")
        self.assertTrue(self.res["P5"]["planted"].startswith("MISSING W09 | e no: the module holds a function for W09"))
        self.assertTrue(self.res["P6"]["planted"].startswith("MISSING L07 | e no: no ledger row L07"))
        self.assertRegex(self.res["P7"]["planted"], r"^T-K-005 .*\| c no: test_kind_t_k_005_.*AssertionError: Tuples differ: \(0, 1\) != \(0, 2\)")
        self.assertIn("c no: mismatch: its test sits under T-K-006, whose built_from (W06 W07 W10) does not cite C01", self.res["P8"]["planted"])

    def test_the_two_kind_plants_turn_exactly_their_own_rows_red(self):
        """P7: the kind row and the construction it names, no other row. P8: the construction, no other row (the kind rows still read yes: their tests pass)."""
        self.assertEqual(self.res["P7"]["red_rows"], ["C01", "T-K-005"])
        self.assertEqual(self.res["P8"]["red_rows"], ["C01"])
        self.assertEqual(TOOL.PLANT_ONLY_RED, {"P7": ["C01", "T-K-005"], "P8": ["C01"]})
        for name in ("P7", "P8"):
            self.assertEqual(self.res[name]["kind"], "c")
            self.assertTrue(self.res[name]["red"], name)

    def test_the_inputs_and_the_temporary_folders_are_left_as_found(self):
        self.assertEqual(self.p["hash_after"], real()["hashes_before"][WORDS_PATH])
        self.assertEqual(self.p["ledger_after"], PIN_LEDGER_SHA)
        self.assertEqual(self.p["tmp_after"], self.p["tmp_before"])

    def test_the_plants_print_and_a_green_plant_is_exit_one(self):
        lines = TOOL.render_plants(self.p["results"])
        self.assertIn("PLANTS 8 of 8 red; kinds (a), (b), (c), (e) each have a red plant", lines)
        self.assertEqual(len([ln for ln in lines if ln.strip().startswith("RED (")]), 8)
        saved = TOOL.run_plants
        try:
            green = [dict(x, red=False, red_rows=[]) for x in self.p["results"]]
            TOOL.run_plants = lambda *a, **k: (None, green)
            self.assertEqual(TOOL.main(["--plants"]), 1)
            self.assertTrue(any("GREEN - STOP" in ln for ln in TOOL.render_plants(green)))
            TOOL.run_plants = lambda *a, **k: (None, self.p["results"])
            self.assertEqual(TOOL.main(["--plants"]), 0)
        finally:
            TOOL.run_plants = saved


class TestKindTests(unittest.TestCase):
    """AWIG-RN1G: the five kinds of dimension (T-K-005 to T-K-009) and the constructions C01 to C05 under them, read by their derive tests (test_kind_t_k_00N_..., named in the words
    module by CC2F re-cut 2) through the chain runner's --kinds flag. The names of the tests are taken here from the test file's own text, not from the runner's reading."""

    @classmethod
    def setUpClass(cls):
        cls.r = real()
        cls.rep = cls.r["rep"]
        cls.by_id = {}
        for ln in cls.r["stdout"].split("\n"):
            m = ROW_LINE.match(ln)
            if m:
                cls.by_id[m.group(1)] = {"a": m.group(3), "b": m.group(4), "c": m.group(5), "e": m.group(6)}

    @staticmethod
    def _found():
        with open(TESTS_OF_WORDS, encoding="utf-8") as fh:
            text = fh.read()
        return [(m.group(1), "T-K-" + m.group(2)) for m in KIND_TEST_DEF.finditer(text)]

    def _names(self):
        out = collections.defaultdict(list)
        for name, kind_row in self._found():
            out[kind_row].append(name)
            m = re.search(r"_c(\d\d)(?:_under_it)?$", name)
            if m:
                out["C" + m.group(1)].append(name)
        return out

    def test_the_ten_rows_read_yes_on_c_naming_the_tests_they_read(self):
        want = self._names()
        self.assertEqual({k: len(v) for k, v in want.items()},
                         {"T-K-005": 1, "T-K-006": 1, "T-K-007": 1, "T-K-008": 3, "T-K-009": 1, "C01": 1, "C02": 1, "C03": 1, "C04": 1, "C05": 1})
        rows = {r["id"]: r for r in self.rep["rows"]}
        for rid in KIND_ROWS:
            c = self.by_id[rid]["c"]
            n = len(want[rid])
            self.assertTrue(c.startswith("yes (%d kind test%s: " % (n, " passes" if n == 1 else "s pass")), "%s c: %s" % (rid, c))
            for name in want[rid]:
                self.assertIn(name[len("test_kind_"):], c, rid)
            if rid in CARRIER:
                self.assertIn("; under %s, whose built_from cites %s" % (CARRIER[rid], rid), c)
                self.assertIn(rid, rows[CARRIER[rid]]["built_from"].split(), "the ledger the runner reads")
            else:
                self.assertNotIn("; under ", c, rid)
        self.assertEqual(self.by_id["T-K-008"]["c"].count("t_k_008_"), 3)

    def test_the_ten_rows_name_the_kind_tests_present_on_e_and_stay_not_checked_on_a_and_e(self):
        want = self._names()
        for rid in KIND_ROWS:
            e = self.by_id[rid]["e"]
            n = len(want[rid])
            self.assertTrue(e.startswith("not checked: "), "%s e: %s" % (rid, e))
            self.assertIn("clause rows in a candidate (none until CC1B)", e)
            self.assertIn("present: %d kind test%s (" % (n, "" if n == 1 else "s"), e)
            for name in want[rid]:
                self.assertIn(TOOL._tag(name), e, rid)
            self.assertTrue(self.by_id[rid]["a"].startswith("not checked: no function"), rid)
        self.assertIn("present: 3 kind tests (t_k_008_c05, t_k_008_c02, t_k_008_c03)", self.by_id["T-K-008"]["e"])

    def test_every_other_row_reads_on_c_as_it_did_before(self):
        for rid, d in self.by_id.items():
            if rid in KIND_ROWS:
                continue
            if rid in self.rep["chain"]["verdicts"]:
                self.assertRegex(d["c"], r"^yes \(\d+ derive tests? pass(es)?\)$", rid)
            elif rid[0] == "L":
                self.assertTrue(d["c"].startswith("not checked: no checker: the laws' checks are CC3A's"), "%s: %s" % (rid, d["c"]))
            else:
                self.assertEqual(d["c"], "not checked: no function and no checker for this row", rid)

    def test_the_plant_and_control_tests_of_the_kinds_are_not_read_and_each_test_is_read_once_per_group(self):
        kinds = self.rep["chain"]["kinds"]
        self.assertEqual(sorted(kinds), sorted(KIND_ROWS))
        everything = [n for g in kinds.values() for n in g["read"]]
        self.assertFalse([n for n in everything if "plant" in n or "control" in n], everything)
        self.assertEqual(sum(len(kinds[k]["read"]) for k in KIND_ROWS if k[0] == "T"), 7)
        self.assertEqual(sum(len(kinds[k]["read"]) for k in KIND_ROWS if k[0] == "C"), 5)
        for g in kinds.values():
            self.assertEqual(len(g["read"]), len(set(g["read"])))
            self.assertTrue(g["ok"] and not g["reds"])

    def test_every_kind_test_opens_with_its_kind_row_and_names_only_a_construction_that_kind_row_cites(self):
        """Plan stop conditions (b) and (c) held as checks: a test that opens with t_k_00N names a row of the ledger, and a construction at its end is cited by that row's built_from."""
        rows = {r["id"]: r for r in self.rep["rows"]}
        found = self._found()
        self.assertEqual(len(found), 7)
        for name, kind_row in found:
            self.assertIn(kind_row, rows, name)
            m = re.search(r"_c(\d\d)(?:_under_it)?$", name)
            if m:
                self.assertIn("C" + m.group(1), rows[kind_row]["built_from"].split(), name)
        for kind_row in ("T-K-006", "T-K-009"):
            self.assertEqual(re.findall(r"\bC0[1-5]\b", rows[kind_row]["built_from"]), [], kind_row)
            self.assertFalse([n for n, k in found if k == kind_row and re.search(r"_c\d\d(?:_under_it)?$", n)], kind_row)

    def test_kind_row_c_reads_a_pass_a_red_a_mismatch_a_missing_test_and_a_refused_import(self):
        rows = _rows(("W10", "given"), ("C01", "W10"), ("T-K-005", "W10 C01"), ("T-K-006", "W10"))
        name = "test_kind_t_k_005_x_c01_under_it"
        group = lambda **kw: dict({"ok": True, "read": [name], "carried_by": ["T-K-005"], "reds": []}, **kw)

        def chain(kinds, refused=None):
            return {"verdicts": {}, "reds": {}, "refused": refused, "chain": "CHAIN yes", "live": None, "kinds": kinds}
        got = TOOL.kind_c(rows, chain({"C01": group(), "T-K-005": group(carried_by=["T-K-005"])}), collections.Counter())
        self.assertEqual(got[1], ("yes", "1 kind test passes: t_k_005_x_c01_under_it; under T-K-005, whose built_from cites C01"))
        self.assertEqual(got[2], ("yes", "1 kind test passes: t_k_005_x_c01_under_it"))
        self.assertEqual(got[0][0], "not checked")                                           # W10 is no kind row: it reads as before
        s, t = TOOL.kind_c(rows, chain({"C01": group(carried_by=["T-K-006"])}), collections.Counter())[1]
        self.assertEqual(s, "no")
        self.assertEqual(t, "mismatch: its test sits under T-K-006, whose built_from (W10) does not cite C01")
        s, t = TOOL.kind_c(rows, chain({"C01": group(carried_by=["T-K-009"])}), collections.Counter())[1]
        self.assertEqual((s, t), ("no", "mismatch: its test sits under T-K-009, which is no row of this ledger"))
        s, t = TOOL.kind_c(rows, chain({"T-K-005": group(ok=False, reds=["test_kind_t_k_005_x_c01_under_it: AssertionError: boom"])}), collections.Counter())[2]
        self.assertEqual((s, t), ("no", "test_kind_t_k_005_x_c01_under_it: AssertionError: boom"))
        s, t = TOOL.kind_c(rows, chain({"T-K-005": group(ok=False, reds=[])}), collections.Counter())[2]
        self.assertEqual((s, t), ("no", "a kind test fails"))
        s, t = TOOL.kind_c(rows, chain({"C01": group(ok=False, read=[], carried_by=[])}), collections.Counter())[1]
        self.assertEqual((s, t), ("no", "no kind test names this row"))
        s, t = TOOL.kind_c(rows, chain({"C01": group(ok=False, read=[], carried_by=[])}, "IMPORT REFUSED: ForwardCallError: x"), collections.Counter())[1]
        self.assertEqual(s, "no")
        self.assertIn("the module refuses its own import: ForwardCallError: x", t)
        plain = {"verdicts": {}, "reds": {}, "refused": None, "chain": "CHAIN yes", "live": None}                     # a chain result with no kind groups reads the ten rows as before
        got = TOOL.kind_c(rows, plain, collections.Counter())
        self.assertEqual(got[1][0], "not checked")
        self.assertIn("no derive test names this row", got[1][1])
        self.assertEqual(got[2], ("not checked", "no function and no checker for this row"))

    def test_kind_e_names_the_kind_tests_present_and_adds_no_family_to_the_ones_that_have_tests(self):
        machinery = TOOL._load(WORDS_PATH, "words_for_kind_e_kinds_test")
        rows = _rows(("W02", "given"), ("C01", "W02"), ("T-K-005", "C01"), ("T-K-007", "C01"))
        reading = ({"W02": set()}, {}, [], {})
        tests = {"C01": ["test_kind_t_k_005_x_c01_under_it"], "T-K-005": ["test_kind_t_k_005_x_c01_under_it"]}
        got, _extras = TOOL.kind_e(rows, reading, collections.Counter({"W02": 1}), machinery, tests)
        self.assertEqual([s for s, _t in got], ["not checked"] * 4)                           # the family T gained no test: T-K-007 is not 'missing: checker'
        self.assertIn("present: 1 kind test (t_k_005_c01)", got[1][1])
        self.assertIn("present: 1 kind test (t_k_005_c01)", got[2][1])
        self.assertIn("checker (none exists)", got[3][1])
        self.assertNotIn("kind test", got[3][1])
        got2, _x = TOOL.kind_e(rows, reading, collections.Counter({"W02": 1}), machinery)
        self.assertNotIn("kind test", " ".join(t for _s, t in got2))

    def _tiny(self, tmp):
        path = os.path.join(tmp, "tiny_tests.py")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("import unittest\n\n\nclass T(unittest.TestCase):\n"
                     "    def test_w01_a(self):\n        pass\n"
                     "    def test_kind_t_k_005_a_two_choices_c01_under_it(self):\n        pass\n"
                     "    def test_kind_t_k_006_b_a_line(self):\n        self.assertEqual(1, 2)\n"
                     "    def test_kind_t_k_008_c_dots_c02(self):\n        pass\n"
                     "    def test_kind_t_k_008_d_segments_c03(self):\n        pass\n"
                     "    def test_kind_plant_e_never_run(self):\n        self.fail('a plant is not run')\n"
                     "    def test_kind_control_f_never_run(self):\n        self.fail('a control is not run')\n")
        return path

    @staticmethod
    def _chain(*args):
        return subprocess.run([sys.executable, "-B", CHAIN_PATH] + list(args), capture_output=True, text=True, cwd=REPO, timeout=900)

    def test_the_flag_reads_the_groups_after_the_default_output_and_the_default_is_unmoved(self):
        with tempfile.TemporaryDirectory() as tmp:
            tiny = self._tiny(tmp)
            plain, flagged = self._chain("--tests", tiny), self._chain("--kinds", "--tests", tiny)
            self.assertEqual((plain.returncode, flagged.returncode), (1, 1))                  # the chain is no on a file that tests one word
            self.assertNotIn("KIND", plain.stdout)
            self.assertTrue(flagged.stdout.startswith(plain.stdout), "the flagged output opens with the default output, byte for byte")
            self.assertEqual(flagged.stdout[len(plain.stdout):].splitlines(), [
                "KIND T-K-005 yes", "    read test_kind_t_k_005_a_two_choices_c01_under_it",
                "KIND T-K-006 no", "    read test_kind_t_k_006_b_a_line", "    red test_kind_t_k_006_b_a_line: AssertionError: 1 != 2",
                "KIND T-K-007 no", "    no kind test names this row",
                "KIND T-K-008 yes", "    read test_kind_t_k_008_c_dots_c02", "    read test_kind_t_k_008_d_segments_c03",
                "KIND T-K-009 no", "    no kind test names this row",
                "KIND C01 yes", "    read test_kind_t_k_005_a_two_choices_c01_under_it of T-K-005",
                "KIND C02 yes", "    read test_kind_t_k_008_c_dots_c02 of T-K-008",
                "KIND C03 yes", "    read test_kind_t_k_008_d_segments_c03 of T-K-008",
                "KIND C04 no", "    no kind test names this row",
                "KIND C05 no", "    no kind test names this row"])
            self.assertNotIn("never_run", flagged.stdout)
            parsed = TOOL.run_chain_result(WORDS_PATH, tiny)["kinds"]                         # and the ledger runner's parse of those lines
            self.assertEqual(parsed["C02"], {"ok": True, "read": ["test_kind_t_k_008_c_dots_c02"], "carried_by": ["T-K-008"], "reds": []})
            self.assertEqual(parsed["T-K-006"], {"ok": False, "read": ["test_kind_t_k_006_b_a_line"], "carried_by": ["T-K-006"],
                                                 "reds": ["test_kind_t_k_006_b_a_line: AssertionError: 1 != 2"]})
            self.assertEqual(parsed["C05"], {"ok": False, "read": [], "carried_by": [], "reds": []})
            self.assertEqual(sorted(parsed), sorted(KIND_ROWS))
        self.assertEqual(self._chain("--bogus").returncode, 3)

    def test_a_refused_import_prints_every_group_no_and_the_ledger_runner_reads_it_as_the_import_refused(self):
        with open(WORDS_PATH, encoding="utf-8") as fh:
            src = fh.read()
        needle = "    if frm != marked or bound(frm, ref)"
        self.assertEqual(src.count(needle), 1)
        with tempfile.TemporaryDirectory() as tmp:
            planted = os.path.join(tmp, "words_planted.py")
            with open(planted, "w", encoding="utf-8") as fh:
                fh.write(src.replace(needle, "    entity(ref, None, None, None)\n" + needle))
            plain, flagged = self._chain("--words", planted), self._chain("--kinds", "--words", planted)
            self.assertEqual((plain.returncode, flagged.returncode), (1, 1))
            self.assertIn("IMPORT REFUSED: ForwardCallError", flagged.stdout)
            self.assertTrue(flagged.stdout.startswith(plain.stdout))
            self.assertEqual(flagged.stdout[len(plain.stdout):].splitlines(), ["KIND %s no" % k for k in KIND_ROWS])
            chain = TOOL.run_chain_result(planted, TESTS_OF_WORDS)
            rows = _rows(("C01", "W10"), ("T-K-005", "W10 C01"))
            for s, t in TOOL.kind_c(rows, chain, collections.Counter()):
                self.assertEqual(s, "no")
                self.assertIn("the module refuses its own import: ForwardCallError", t)


class TestNonDerivation(unittest.TestCase):
    """AWIG-RN1E, kind (n): four derivations the words must REFUSE (CA's four countermodels), each read over the real words module, each with its control and its
    planted copy. A planted copy is the words text with ONE refusal removed, run in memory (nothing is written)."""

    @classmethod
    def setUpClass(cls):
        cls.hash_before = _sha(WORDS_PATH)
        cls.real, cls.results = TOOL.run_nonderivation()
        cls.by_id = {c["id"]: c for c in cls.real}
        cls.plant = {p["check"]: p for p in cls.results}
        cls.words = TOOL._load(WORDS_PATH, "words_for_nonderivation")

    def _reads_yes(self, cid, refusal, control_has):
        """The check reads yes: every call with too little is a refusal that names the word, or no value; its control derives."""
        c = self.by_id[cid]
        self.assertEqual(c["state"], "yes", c["text"])
        self.assertTrue(c["premise"][0], c["premise"][1])
        self.assertTrue(c["calls"])
        for lab, (state, text) in c["calls"]:
            self.assertIn(state, (TOOL.REFUSES, TOOL.NO_VALUE), (lab, state, text))
        for lab, (state, text) in c["calls"]:
            if state == TOOL.REFUSES:
                self.assertTrue(text.startswith(refusal), (lab, text))
        self.assertEqual(c["control"][1][0], TOOL.DERIVES, c["control"])
        self.assertIn(control_has, c["control"][1][1])

    def _pass_everything_is_caught(self, cid, name, check):
        """A words module that refuses EVERYTHING reads no: the control does not derive, so a check that passes on anything is not a check."""
        real = self.words

        class Refuses:
            def __getattr__(self, n):
                return getattr(real, n)

        def never(*a, **k):
            raise ValueError("%s: refuses everything" % name)
        stub = Refuses()
        setattr(stub, name, never)
        c = check(stub)
        self.assertEqual(c["state"], "no", c["text"])
        self.assertIn("the control does not derive", c["text"])

    def _plant_is_red(self, cid, words, calls_name):
        """The planted copy turns its own check to no and the reason names the word; the real check is yes."""
        p = self.plant[cid]
        self.assertEqual((p["real"]["state"], p["planted"]["state"]), ("yes", "no"))
        self.assertTrue(p["red"], p)
        self.assertIn(words, p["planted"]["text"])
        self.assertIn(calls_name, p["planted"]["text"])
        self.assertIn(TOOL.DERIVES, [st for _lab, (st, _tx) in p["planted"]["calls"]])
        return p

    def test_n1_no_line_from_distinguished_dots_whose_pair_carries_no_rule(self):
        self._reads_yes("N1", "tag: q does not split the pair", "'kind': 'segment'")
        self.assertEqual(self.words.distinction("a", "b"), 1)                         # the dots ARE told apart; it is the rule that is missing
        self.assertEqual(self.words.line(TOOL._nd_ref(self.words, True), 0, 3)["kind"], "segment")        # the same dots with the tag make a line
        self._pass_everything_is_caught("N1", "line", TOOL.nd_line)
        p = self._plant_is_red("N1", "W06 line", "line(S(0,3))")
        self.assertEqual([st for _l, (st, _t) in p["planted"]["calls"]], [TOOL.DERIVES, TOOL.DERIVES])
        self.assertEqual(p["also_red"], [])                                           # the planted refusal is word 6's own; word 4 still refuses by itself
        self.assertEqual(self.by_id["N2"]["state"], "yes")

    def test_n2_no_direction_from_an_untagged_pair(self):
        self._reads_yes("N2", "tag: q does not split the pair", "((1, 'a', 'b'), (-1, 'a', 'b'))")
        bare = TOOL._nd_ref(self.words, False)
        for x1, x2 in (("a", "b"), ("b", "a")):                                       # exchanging the two dots changes nothing, so neither order gives a direction
            with self.assertRaises(ValueError):
                self.words.direction(x1, x2, bare.q)
        self._pass_everything_is_caught("N2", "direction", TOOL.nd_direction)
        p = self._plant_is_red("N2", "W04 direction", "direction(a, b) with no tag")
        self.assertEqual(p["also_red"], [])                                           # word 6 still refuses the untagged pair through the tag
        self.assertEqual(self.by_id["N1"]["state"], "yes")

    def test_n3_no_existence_from_a_distinction_only_an_observation_gives_it(self):
        self._reads_yes("N3", "observation: nothing observed", "([1, 1, 1, 1], 1)")
        c = self.by_id["N3"]
        self.assertEqual(c["calls"][0][1][0], TOOL.NO_VALUE)                          # E has no value: listed, never 0
        self.assertEqual(c["calls"][1][1][0], TOOL.REFUSES)                           # an observation of what nobody observed is refused by name
        self._pass_everything_is_caught("N3", "observation", TOOL.nd_existence)
        p = self._plant_is_red("N3", "W12 entity", "E of e1 and e2")
        self.assertEqual(p["planted"]["calls"][0][1][0], TOOL.DERIVES)
        # the observation's OWN refusal, removed alone, also turns the check to no (it derives E = 0 from nothing): the second arm can fail by itself
        edit = lambda src: TOOL._replace_once(src, '            raise ValueError("observation: nothing observed on %r at t, which is neither 1 nor 0" % (name,))\n', '            v = 0\n')
        arm = TOOL.nd_existence(TOOL._planted_words(WORDS_PATH, edit, "planted_words_n3_observation"))
        self.assertEqual(arm["state"], "no", arm["text"])
        self.assertEqual(arm["calls"][0][1][0], TOOL.NO_VALUE)
        self.assertEqual(arm["calls"][1][1][0], TOOL.DERIVES)

    def test_n4_no_information_of_an_actor_from_extents_alone(self):
        self._reads_yes("N4", "actor:", "'actor': True")
        c = self.by_id["N4"]
        self.assertTrue(c["premise"][0], c["premise"][1])                              # the isolating case: nested by box, its rest unchanged, an output present
        got = c["calls"][0][1]
        self.assertEqual(got[0], TOOL.NO_VALUE)
        self.assertIn("'actor': False, 'info_changed': False", got[1])
        self._pass_everything_is_caught("N4", "actor", TOOL.nd_information)
        p = self._plant_is_red("N4", "W22 actor", "actor(ag) with m3 and mout nested by their boxes")
        self.assertIn("'actor': True, 'info_changed': True", p["planted"]["calls"][0][1][1])
        self.assertEqual(p["also_red"], [])

    # ---- AWIG-RN1F: N3b and N5 to N14 -----------------------------------------------------------------------------------------------------
    def _refuses_everything_reads_no(self, name, check, control_text=True):
        """A words module that refuses the named word for every call reads no (a check that passes on anything is not a check). Where the word is also in the check's
        premise the premise fails first, and the check still reads no."""
        real = self.words

        class Refuses:
            def __getattr__(self, n):
                return getattr(real, n)

        def never(*a, **k):
            raise ValueError("%s: refuses everything" % name)
        stub = Refuses()
        setattr(stub, name, never)
        c = check(stub)
        self.assertEqual(c["state"], "no", c["text"])
        if control_text:
            self.assertIn("the control does not derive", c["text"])
        return c

    def _only_own_check_is_red(self, cid):
        p = self.plant[cid]
        self.assertEqual(p["also_red"], [], p["also_red"])
        for other, c in self.by_id.items():
            self.assertEqual(c["state"], "yes", other)

    def test_n3b_the_distinction_settles_neither_existence_0_nor_existence_1(self):
        self._reads_yes("N3b", "", "([1, 1, 1, 1], 1)")
        c = self.by_id["N3b"]
        self.assertEqual(c["calls"][0][1][0], TOOL.NO_VALUE)
        self.assertIn("both lawful", c["calls"][0][1][1])
        ref = TOOL._nd_ref(self.words, True, TOOL.ND_IDS_F)                               # the two sides read by hand: the same d, a 0 and a 1, both observations derive
        W, o = TOOL._nf_world(self.words, ref)
        gone = [TOOL._nd_thing(self.words, ref, i, E={0: 1, 1: 0, 2: 0, 3: 0}, P={0: p}, Q={0: 20}, X={0: (p, p + 2)}) for i, p in (("e1", 20), ("e2", 30))]
        here = [TOOL._nf_thing(self.words, ref, "e1", 20), TOOL._nf_thing(self.words, ref, "e2", 30)]
        got = []
        for pair in (gone, here):
            self.assertEqual(self.words.distinction(pair[0]["id"], pair[1]["id"]), 1)
            got.append(self.words.observation(ref, W, [o] + pair, o, ("existence",), pair[0], 1, (3, 5), t1=0, tc=1, ident="ob-n3b-hand")["reps"][0]["v"])
        self.assertEqual(got, [0, 1])
        self._refuses_everything_reads_no("observation", TOOL.nd_existence_second_side)
        p = self._plant_is_red("N3b", "W12 entity and W20 observation", "the values of E an observation lawfully gives beside the distinction")
        self.assertIn("only E = 1 is lawful", p["planted"]["calls"][0][1][1])
        self._only_own_check_is_red("N3b")
        # the other side, removed alone, reads no as well: only E = 0 lawful is a derivation too
        edit = lambda src: TOOL._replace_once(src, '        if v is None:\n            raise ValueError("observation: nothing observed on %r at t, which is neither 1 nor 0" % (name,))\n',
                                              '        if v is None or (name == "existence" and v == 1):\n            raise ValueError("observation: nothing observed on %r at t, which is neither 1 nor 0" % (name,))\n')
        other = TOOL.nd_existence_second_side(TOOL._planted_words(WORDS_PATH, edit, "planted_words_n3b_other"))
        self.assertEqual(other["state"], "no", other["text"])
        self.assertIn("only E = 0 is lawful", other["calls"][0][1][1])

    def test_n5_an_occurrence_is_not_its_representation(self):
        self._reads_yes("N5", "", "(20, 20)")
        c = self.by_id["N5"]
        self.assertEqual([tx for _l, (_s, tx) in c["calls"]], ["(None, 1)", "(20, 40)"])        # the thing keeps its own reading (none, or 20); the representation holds what its holder read
        self.assertTrue(c["premise"][0], c["premise"][1])
        self._refuses_everything_reads_no("representation", TOOL.nd_occurrence, control_text=False)
        p = self._plant_is_red("N5", "W18 representation", "representation of existence 1 for e1, whom nobody observed")
        self.assertEqual([tx for _l, (_s, tx) in p["planted"]["calls"]][:2], ["(1, 1)", "(40, 40)"])
        self._only_own_check_is_red("N5")

    def test_n6_an_observation_attempt_is_not_the_representation_it_may_make(self):
        self._reads_yes("N6", "observation: nothing observed on", "['existence', 'position']")
        c = self.by_id["N6"]
        self.assertEqual([st for _l, (st, _t) in c["calls"]], [TOOL.REFUSES, TOOL.REFUSES])
        self.assertIn("'position'", c["calls"][0][1][1])
        self.assertIn("'quality'", c["calls"][1][1][1])
        self._refuses_everything_reads_no("observation", TOOL.nd_observation_attempt, control_text=False)
        p = self._plant_is_red("N6", "W20 observation", "observation of existence and position of e1, whose position nobody observed")
        self.assertEqual([tx for _l, (_s, tx) in p["planted"]["calls"]], ["['existence']", "['existence']"])        # an item made for what it found, none for what it did not
        self._only_own_check_is_red("N6")

    def test_n7_a_representation_is_not_its_recording(self):
        self._reads_yes("N7", "recording: the copy takes a new id", "('rep3', 20, ")
        c = self.by_id["N7"]
        self.assertTrue(c["premise"][0], c["premise"][1])                              # r is held by o and V does not hold it
        self._refuses_everything_reads_no("recording", TOOL.nd_recording)
        p = self._plant_is_red("N7", "W21 recording", "recording(r, V) under the id of r itself")
        self.assertEqual(p["planted"]["calls"][0][1][1], "rep-n7")         # the copy kept the id of the representation (MOVED by AWIG-CC2L: the fixture gives its identity 'rep-n7', as the words now require)
        self._only_own_check_is_red("N7")

    def test_n8_a_governance_mark_is_not_an_occurrence(self):
        self._reads_yes("N8", "not_tag: E(b) = 1 is observed in the scope", "(0, False)")
        c = self.by_id["N8"]
        self.assertEqual([st for _l, (st, _t) in c["calls"]], [TOOL.REFUSES, TOOL.NO_VALUE])
        self.assertEqual(c["calls"][1][1][1], "(None, True)")                          # a NOT named with no tag leaves E with no value, unknown
        self._refuses_everything_reads_no("not_tag", TOOL.nd_governance)
        p = self._plant_is_red("N8", "C08 NOT-tag", "NOT x in W as a tag, where x is observed present in W")
        self.assertEqual(p["planted"]["calls"][0][1][1], "(0, False)")                 # the tag negated an occurrence observed
        self._only_own_check_is_red("N8")

    def test_n9_time_order_is_not_elapsed_duration(self):
        self._reads_yes("N9", "time: a time with no measure is not attached", "(3, 3)")
        c = self.by_id["N9"]
        self.assertEqual(c["calls"][0][1], (TOOL.NO_VALUE, "(3, 6)"))                  # the order's count 3, the time distance 6 at measure 1/2
        self.assertEqual(c["calls"][1][1][0], TOOL.REFUSES)                            # no measure, no duration
        self._refuses_everything_reads_no("time", TOOL.nd_duration, control_text=False)
        p = self._plant_is_red("N9", "W11 time", "time over positions 0 to 3 at measure 1/2")
        self.assertEqual(p["planted"]["calls"][0][1][1], "(3, 3)")
        self._only_own_check_is_red("N9")

    def test_n10_an_overlap_is_not_an_interaction(self):
        self._reads_yes("N10", "", "True, ('c1', 'c2')")
        c = self.by_id["N10"]
        self.assertTrue(c["premise"][0], c["premise"][1])                              # word 9 reads IN and AD; nothing changes
        self.assertEqual([tx for _l, (_s, tx) in c["calls"]], ["(False, ())", "(False, ())"])
        self._refuses_everything_reads_no("interaction", TOOL.nd_overlap)
        p = self._plant_is_red("N10", "W19 interaction", "interaction over positions 0 to 3 of two static things whose segments overlap (IN)")
        self.assertEqual(p["planted"]["calls"][0][1][1], "(True, ('a1', 'a2'))")
        self.assertEqual(p["planted"]["calls"][1][1][1], "(True, ('b1', 'b2'))")
        self._only_own_check_is_red("N10")

    def test_n11_an_information_change_is_not_an_intention(self):
        self._reads_yes("N11", "", "'actor': True")
        c = self.by_id["N11"]
        self.assertIn("'actor': False, 'info_changed': True", c["calls"][0][1][1])    # the information changed, and that alone is no actor
        self.assertNotIn("intention", repr(self.words.actor.__code__.co_varnames))     # the actor takes no intention or awareness
        self._refuses_everything_reads_no("actor", TOOL.nd_intention, control_text=False)
        p = self._plant_is_red("N11", "W22 actor", "actor(ag) with its information changed")
        self.assertIn("'actor': True, 'info_changed': True", p["planted"]["calls"][0][1][1])
        self._only_own_check_is_red("N11")

    def test_n12_equal_content_is_not_the_same_row(self):
        self._reads_yes("N12", "", "(('z', 1), ('z', 1))")
        c = self.by_id["N12"]
        self.assertTrue(c["premise"][0], c["premise"][1])                              # two rows, equal content, two ids
        self.assertEqual(c["calls"][0][1][1], "(('z', 1), ('z', 2))")                  # two ranks
        self._refuses_everything_reads_no("identity", TOOL.nd_row_identity)
        p = self._plant_is_red("N12", "W24 identity", "identity of row 0 and of row 1, two rows of equal content")
        self.assertEqual(p["planted"]["calls"][0][1][1], "(('z', 1), ('z', 1))")
        self._only_own_check_is_red("N12")

    def test_n13_a_change_is_not_a_happening(self):
        self._reads_yes("N13", "", "(1, 1)")
        c = self.by_id["N13"]
        self.assertEqual(c["calls"][0][1], (TOOL.NO_VALUE, "(0, 1)"))                  # no change between the ends, and the thing is in the happening
        self._refuses_everything_reads_no("happening", TOOL.nd_happening)
        p = self._plant_is_red("N13", "W15 change and W16 happening", "x goes out and returns over positions 0 to 2")
        self.assertEqual(p["planted"]["calls"][0][1][1], "(0, 0)")
        self._only_own_check_is_red("N13")

    def test_n14_a_declared_action_is_not_an_executed_act(self):
        self._reads_yes("N14", "act: ", "(True, ('move',))")
        c = self.by_id["N14"]
        self.assertTrue(c["premise"][0], c["premise"][1])                              # the action is declared and the output happens
        self.assertTrue(c["calls"][0][1][1].startswith("act: no actor, no act"))
        self.assertTrue(c["calls"][1][1][1].startswith("act: how is output, observation or recording"))
        self._refuses_everything_reads_no("act", TOOL.nd_execution)
        p = self._plant_is_red("N14", "W23 act", "act(ag, mout, 2) naming the action 'move', no information held in ag")
        self.assertEqual(p["planted"]["calls"][0][1][1], "(True, ('move',))")
        self._only_own_check_is_red("N14")

    def test_the_fifteen_checks_and_plants_are_listed_by_name_and_a_broken_fixture_reads_no_not_a_crash(self):
        self.assertEqual([c["id"] for c in self.real], ["N1", "N2", "N3", "N4", "N3b", "N5", "N6", "N7", "N8", "N9", "N10", "N11", "N12", "N13", "N14"])
        self.assertEqual([p["check"] for p in self.results], [c["id"] for c in self.real])
        self.assertEqual([p["name"] for p in self.results], ["PLANT %d" % i for i in range(1, 16)])
        self.assertTrue(all(c["state"] == "yes" for c in self.real) and all(p["red"] for p in self.results))
        # PLANT 3 takes word 12's root away (an unobserved thing exists); the fixtures that stand on an unobserved thing say so and read no: listed, never a crash
        p3 = self.plant["N3"]
        self.assertIn("N4", p3["also_red"])
        self.assertTrue(all(i not in p3["also_red"] for i in ("N1", "N2", "N9", "N10", "N13")))
        broken = TOOL._nd_guarded(lambda w: (_ for _ in ()).throw(RuntimeError("representation: refuses")), self.words, "N7", "W21 recording")
        self.assertEqual((broken["state"], broken["id"]), ("no", "N7"))
        self.assertIn("W21 recording", broken["text"])
        self.assertTrue(TOOL.render_nonderivation(WORDS_PATH, [broken], [])[2].startswith("N7 "))

    def test_the_command_line_prints_and_two_runs_are_byte_equal_and_the_words_are_unchanged(self):
        def run(seed):                                                            # two hash seeds: a set printed in hash order would differ between the two runs
            return subprocess.run([sys.executable, "-B", TOOL_PATH, "--nonderivation"], capture_output=True, text=True, timeout=900, cwd=REPO,
                                  env=dict(os.environ, PYTHONHASHSEED=seed))
        first, again = run("1"), run("2")
        self.assertEqual((first.returncode, first.stderr), (0, ""), first.stdout[-600:])
        self.assertEqual(first.stdout, again.stdout)                                  # two runs byte-equal
        lines = first.stdout.split("\n")
        self.assertIn("NON-DERIVATION 15 of 15 checks yes; 15 of 15 plants red", lines)
        self.assertEqual(len([ln for ln in lines if ln.strip().startswith("RED (")]), 15)
        self.assertEqual([ln.split(" ")[0] for ln in lines if re.match(r"^N\d+b? ", ln)], ["N1", "N2", "N3", "N4", "N3b", "N5", "N6", "N7", "N8", "N9", "N10", "N11", "N12", "N13", "N14"])
        self.assertEqual(_sha(WORDS_PATH), self.hash_before)                          # the words module is run and never edited
        saved = TOOL.run_nonderivation
        try:                                                                          # a plant that stays green, or a check that reads no, is exit 1
            green = [dict(p, red=False) for p in self.results]
            TOOL.run_nonderivation = lambda *a, **k: (self.real, green)
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(TOOL.main(["--nonderivation"]), 1)
            bad = [dict(c, state="no") for c in self.real]
            TOOL.run_nonderivation = lambda *a, **k: (bad, self.results)
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(TOOL.main(["--nonderivation"]), 1)
        finally:
            TOOL.run_nonderivation = saved


MACHINE_PATH = os.path.join(REPO, "planning", "method", "AWIG-MACHINE-TESTS-v0.1-2026-11-06.tsv")
BASELINE_PATH = os.path.join(REPO, "tests", "baselines", "LEDGER-RUNNER-REPORT.txt")
SIXTEEN = ["W01-a", "W03-a", "W06-a", "W08-a", "W08-b", "W08-c", "W10-a", "W13-a", "W13-b", "W15-a", "W16-a", "W17-b", "W19-a", "W20-a", "W22-a", "V-a"]
OWED_BY = {"W03-a": "CC2I", "W13-b": "CC2J"}        # who owes each machine test that read no on the tree as CC2K left it (mtr :9440): names only, never the state
# NOTE[CC2I]: mechanical fence amend (mtr/mgr NOTED on CC2I): the owed state is read from the COMMITTED report, never typed here, so a unit that lands a variant (CC2I's W03-a, CC2J's W13-b) breaks no test of this module.


def baseline_reading(key, kind):
    """What the COMMITTED report holds for one (row or line, kind): the one place a figure of the report is read from, so a moved figure is a variant and no test retypes it."""
    got = [r for k, kd, r in TOOL.read_baseline(BASELINE_PATH) if (k, kd) == (key, kind)]
    assert len(got) == 1, (key, kind, got)
    return got[0]


def owed():
    """{case id: reading} of the machine tests the COMMITTED report holds as 'no': the ones a later unit still owes. Read from the report, so it moves when a unit declares its variant."""
    return {k: r for k, kd, r in TOOL.read_baseline(BASELINE_PATH) if kd == "m" and r.startswith("no: ")}


def _words_module():
    return TOOL._load(WORDS_PATH, "words_for_machine_tests")


class TestMachineTests(unittest.TestCase):
    """AWIG-RN1I, kind (m): the sixteen cases of the 423 pass as machine tests in archi's form (:9344), read from the side file."""

    @classmethod
    def setUpClass(cls):
        cls.rep = real()["rep"]
        cls.by_case = {cid: (rid, state, text) for cid, rid, state, text in cls.rep["machine"]}

    def test_the_side_file_is_pinned_and_holds_the_sixteen_cases_in_archis_form(self):
        self.assertEqual(_sha(MACHINE_PATH), TOOL.MACHINE_TESTS_SHA)
        self.assertEqual(TOOL.MACHINE_TESTS, MACHINE_PATH)
        entries = TOOL.read_machine_tests()
        CLAUSES = ["W17-c", "W18-c", "C07-c"]                                         # AWIG-CC2L: the three clauses the code did not do, one entry each
        self.assertEqual([c for _r, c, _k, _e in entries if "#" not in c and c not in CLAUSES], SIXTEEN)      # MOVED by AWIG-CC2L: the sixteen, and beside them the three clause entries
        self.assertEqual(sorted(c for _r, c, _k, _e in entries if c in CLAUSES), sorted(CLAUSES))
        for rid, cid, call, expect in entries:
            self.assertTrue(re.fullmatch(r"[A-Z]\d\d", rid), rid)
            if not expect.startswith(("REFUSED: ", "NOT-RUNNABLE: ")):
                ast.literal_eval(expect)                                               # a literal expect is a literal
            self.assertNotIn(" | ", call)
            self.assertNotIn(" || ", call)
        with open(MACHINE_PATH, encoding="utf-8") as fh:
            self.assertEqual(fh.read().split("\n")[0], "id\tmachine_tests")
        by = {c: (r, k, e) for r, c, k, e in entries}
        self.assertEqual(by["W08-a"][2], "1")                                        # mtr :9440 (1): the signed sum, archi :9312 and design/79 v0.34
        self.assertEqual(by["W08-c"][2], "REFUSED: line")
        self.assertEqual(by["W13-b"][2], "REFUSED: world")                           # mtr :9440 (3)
        self.assertIn("tuple_slots", by["W03-a"][1])                                 # mtr :9440 (2)
        self.assertTrue(by["V-a"][2].startswith("NOT-RUNNABLE: "))

    def test_the_sixteen_run_and_each_reads_yes_no_or_not_run_as_the_tree_gives_it(self):
        for cid in SIXTEEN:
            self.assertIn(cid, self.by_case)
            rid, state, text = self.by_case[cid]
            if cid in owed():
                self.assertEqual(state, "no", "%s is owed (%s) and reads no: %s" % (cid, OWED_BY.get(cid, "a later unit"), text))
            elif cid == "V-a":
                self.assertEqual((rid, state), ("R05", "not run"))
            else:
                self.assertEqual(state, "yes", "%s: %s" % (cid, text))
        for cid, (_rid, state, _t) in self.by_case.items():                         # every entry the report does not hold as owed reads yes or not run, never no
            if cid not in owed():
                self.assertNotEqual(state, "no", cid)
        for cid, reading in owed().items():                                         # what an owed entry says, by the reason it is owed: the function is not there, or the cycle is accepted
            self.assertTrue(("NameError" in reading) or ("not refused, where world was to refuse it" in reading) or reading.startswith("no:"), (cid, reading))

    def test_a_not_runnable_entry_reads_not_run_and_never_yes(self):
        entries = TOOL.read_machine_tests()
        nr = [cid for _r, cid, _c, e in entries if e.startswith("NOT-RUNNABLE:")]
        self.assertEqual(nr, ["V-a"])
        w = _words_module()
        for call in ("distance(REF, 3, 2, op='sum')", "1 +", "boom()"):                # even a call that would give a value, or crash, is not run
            self.assertEqual(TOOL.machine_entry(w, call, "NOT-RUNNABLE: because")[0], "not run")
        self.assertEqual(self.rep["machine_tally"]["yes"] + self.rep["machine_tally"]["no"] + self.rep["machine_tally"]["not run"], len(entries))

    def test_the_check_can_fail_a_literal_a_refusal_a_name_a_crash_and_a_name_outside_the_words(self):
        w = _words_module()
        run = lambda call, expect: TOOL.machine_entry(w, call, expect)
        self.assertEqual(run('distance(REF, 3, 2, op="sum")', "5")[0], "yes")
        self.assertEqual(run('distance(REF, 3, 2, op="sum")', "6")[0], "no")
        self.assertIn("gave 5, where 6 was to be given", run('distance(REF, 3, 2, op="sum")', "6")[1])
        self.assertEqual(run("1 == 1", "True")[0], "yes")
        self.assertEqual(run("1 == 1", "1")[0], "no")                                  # True is not 1
        self.assertEqual(run("(1, 2)", "(1, 2)")[0], "yes")
        self.assertEqual(run("set([2, 1])", "{1, 2}")[0], "yes")
        self.assertEqual(run('line(REF, start=0, stop=-2)', "REFUSED: line")[0], "yes")
        self.assertEqual(run('line(REF, start=0, stop=-2)', "REFUSED: dimension")[0], "no")          # refused, but not by that word
        self.assertEqual(run('line(REF, start=-2, stop=0)["kind"]', "REFUSED: line")[0], "no")        # not refused at all
        self.assertIn("not refused, where line was to refuse it", run('line(REF, start=-2, stop=0)["kind"]', "REFUSED: line")[1])
        self.assertEqual(run('line(REF, start=0, stop=-2)', "REFUSED: line: a segment runs")[0], "yes")  # a longer name is a longer prefix
        self.assertEqual(run('line(REF, start=0, stop=-2)', "REFUSED: line: something else")[0], "no")
        self.assertEqual(run("{}['k']", "REFUSED: line")[0], "no")                     # a KeyError is a crash, not a refusal
        self.assertEqual(run("no_such_word(REF)", "1")[0], "no")
        self.assertIn("NameError", run("no_such_word(REF)", "1")[1])
        self.assertEqual(run("open('/etc/hostname')", "1")[0], "no")                   # the builtins are a short list
        self.assertEqual(run("__import__('os')", "1")[0], "no")
        self.assertEqual(run("1", "not a literal")[0], "no")

    def test_the_namespace_holds_the_words_modules_own_callables_and_the_fixtures_only(self):
        w = _words_module()
        ns = TOOL.machine_namespace(w)
        for name in ("distance", "line", "world", "observation", "counting_by_slots", "Ref", "ent", "link", "REF", "IDS"):
            self.assertIn(name, ns)
        for name in ("os", "sys", "hashlib", "collections", "re", "subprocess"):
            self.assertNotIn(name, ns)                                                 # modules the words module imports are not its names
        self.assertEqual(sorted(ns["__builtins__"]), sorted(TOOL.MT_BUILTINS))

    def test_the_side_file_is_refused_when_its_bytes_move_or_an_entry_is_malformed(self):
        with tempfile.TemporaryDirectory() as tmp:
            def made(text):
                path = os.path.join(tmp, "side.tsv")
                with open(path, "w", encoding="utf-8", newline="") as fh:
                    fh.write(text)
                return path
            ok = made("id\tmachine_tests\nW08\tW08-b | counting_by_slots(REF, [])[\"count\"] | 0\n")
            self.assertEqual(TOOL.read_machine_tests(ok), [("W08", "W08-b", 'counting_by_slots(REF, [])["count"]', "0")])
            for text in ("id\tcases\nW08\tX | 1 | 1\n", "id\tmachine_tests\nW08\tonly one part\n", "id\tmachine_tests\nW08\tX | 1\n",
                         "id\tmachine_tests\nW08\tX | 1 | 1 || X | 2 | 2\n", "id\tmachine_tests\nW08\tX | 1 | 1\textra\n", "id\tmachine_tests\nW08\t | 1 | 1\n"):
                with self.assertRaises(ValueError, msg=text):
                    TOOL.read_machine_tests(made(text))
            saved = TOOL.MACHINE_TESTS
            try:
                with open(MACHINE_PATH, "rb") as fh:
                    moved = fh.read().replace(b"W08-b", b"W08-x", 1)
                TOOL.MACHINE_TESTS = made(moved.decode("utf-8"))
                with self.assertRaisesRegex(ValueError, "read_machine_tests: the side file is not the pinned bytes"):
                    TOOL.read_machine_tests()
            finally:
                TOOL.MACHINE_TESTS = saved

    def test_an_entry_naming_a_row_the_ledger_lacks_reads_no(self):
        got = TOOL.kind_m([("Z99", "Z99-a", "1", "1"), ("W08", "W08-b", 'counting_by_slots(REF, [])["count"]', "0")], self.rep["rows"], _words_module())
        self.assertEqual([(c, s) for c, _r, s, _t in got], [("Z99-a", "no"), ("W08-b", "yes")])
        self.assertIn("the ledger has none", got[0][3])

    def test_the_report_prints_one_machine_line_per_entry_and_a_count_and_the_row_lines_keep_their_form(self):
        lines = TOOL.render(self.rep)
        mlines = [ln for ln in lines if ln.startswith("MACHINE ") and not ln.startswith("MACHINE TESTS")]
        self.assertEqual(len(mlines), len(self.rep["machine"]))
        self.assertTrue(all(re.match(r"^MACHINE \S+ \([A-Z]\d\d\) \| m (yes \(|no: |not run: )", ln) for ln in mlines))
        self.assertFalse([ln for ln in mlines if ROW_LINE.match(ln)])
        t = self.rep["machine_tally"]
        self.assertIn("MACHINE TESTS: yes %d, no %d, not run %d" % (t["yes"], t["no"], t["not run"]), lines)
        self.assertEqual(t["no"], len(owed()))
        for ln in lines:
            if ROW_LINE.match(ln):
                self.assertNotIn("| m ", ln)

    def test_a_planted_words_module_with_one_refusal_removed_turns_exactly_its_machine_tests_red(self):
        """PLANT 1 of AWIG-RN1I (kind m, in process with the real chain supplied): the refusal 'a representation is not nested in its holder' removed on a scratch copy of the
        words module; W22-a reads no, naming the call that was not refused, and no other machine test moves."""
        with open(WORDS_PATH, encoding="utf-8") as fh:
            planted = TOOL._replace_once(fh.read(), '        raise ValueError("representation: it is not nested in its holder")', "        pass")
        with tempfile.TemporaryDirectory() as tmp:
            folder = os.path.join(tmp, "tools", "constitution")
            os.makedirs(folder)
            shutil.copytree(PINNED, os.path.join(folder, "pinned"))
            path = os.path.join(folder, "words.py")
            with open(path, "w", encoding="utf-8", newline="") as fh:
                fh.write(planted)
            rep = TOOL.run(words_path=path, chain=self.rep["chain"])
        moved = {c: (s, t) for c, _r, s, t in rep["machine"] if (self.by_case[c][1], self.by_case[c][2]) != (s, t)}
        self.assertEqual(sorted(moved), ["W22-a"])
        self.assertEqual(moved["W22-a"][0], "no")
        self.assertIn("not refused, where representation was to refuse it", moved["W22-a"][1])
        self.assertEqual(rep["machine_tally"]["no"], len(owed()) + 1)

    def test_a_words_module_that_does_not_load_reads_every_runnable_entry_no_and_the_not_runnable_one_not_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "words.py")
            with open(path, "w", encoding="utf-8", newline="") as fh:
                fh.write("raise RuntimeError('broken on import')\n")
            rep = TOOL.run(words_path=path, chain=self.rep["chain"])
        states = {c: s for c, _r, s, _t in rep["machine"]}
        self.assertEqual({c: s for c, s in states.items() if s != "no"}, {"V-a": "not run"})
        self.assertTrue(all("could not be loaded" in t for c, _r, s, t in rep["machine"] if s == "no"))


class TestBaseline(unittest.TestCase):
    """AWIG-RN1I: the baseline mode. The report compared with the COMMITTED report; only the variants printed; one command writes the report."""

    @classmethod
    def setUpClass(cls):
        cls.rep = real()["rep"]

    def test_the_committed_report_holds_every_reading_of_the_report_and_no_hash_line(self):
        self.assertTrue(os.path.exists(BASELINE_PATH))
        self.assertEqual(TOOL.BASELINE, BASELINE_PATH)
        committed = TOOL.read_baseline(BASELINE_PATH)
        now = TOOL.report_readings(self.rep)
        self.assertEqual([(k, kd) for k, kd, _r in committed], [(k, kd) for k, kd, _r in now])        # the same readings in the same order
        self.assertEqual(len(committed), 273 * 4 + len(self.rep["machine"]) + 3)
        with open(BASELINE_PATH, encoding="utf-8") as fh:
            text = fh.read()
        self.assertNotIn("sha256", text.split("\n", 1)[1])
        self.assertEqual([k for k, kd, _r in committed if kd == "-"], ["COUNTS", "CHAIN", "live tie"])
        self.assertEqual(sorted(k for k, kd, _r in committed if kd == "m"), sorted(c for c, _r, _s, _t in self.rep["machine"]))

    def test_on_the_tree_as_committed_baseline_prints_no_variant_and_exits_0(self):
        lines, code = TOOL.run_baseline(self.rep)
        self.assertEqual(code, 0, lines)
        self.assertEqual(len(lines), 1)
        self.assertRegex(lines[0], r"^BASELINE tests/baselines/LEDGER-RUNNER-REPORT\.txt: 0 variants, 0 declared, 0 not declared$")

    def test_the_known_reds_are_in_the_committed_report(self):
        for cid, reading in owed().items():                                                          # whatever a later unit still owes is held as a no, with the reason
            self.assertTrue(reading.startswith("no: "), (cid, reading))
            self.assertIn(cid, OWED_BY)
        self.assertTrue(baseline_reading("V-a", "m").startswith("not run: "))
        self.assertTrue(baseline_reading("W08-a", "m").startswith("yes ("))

    def test_a_planted_words_module_makes_baseline_print_exactly_the_variants_it_causes_and_exit_1(self):
        """PLANT 1 of A2 (ii): the refusal 'a representation is not nested in its holder' removed on a scratch copy of the words module. With the real chain supplied
        the one variant is W22-a on kind (m), yes to no; undeclared, so exit 1; declared by its state words, exit 0 and the declaration is the only thing that changed."""
        with open(WORDS_PATH, encoding="utf-8") as fh:
            planted = TOOL._replace_once(fh.read(), '        raise ValueError("representation: it is not nested in its holder")', "        pass")
        with tempfile.TemporaryDirectory() as tmp:
            folder = os.path.join(tmp, "tools", "constitution")
            os.makedirs(folder)
            shutil.copytree(PINNED, os.path.join(folder, "pinned"))
            path = os.path.join(folder, "words.py")
            with open(path, "w", encoding="utf-8", newline="") as fh:
                fh.write(planted)
            rep = TOOL.run(words_path=path, chain=self.rep["chain"])
        lines, code = TOOL.run_baseline(rep)
        self.assertEqual(code, 1)
        self.assertEqual(len(lines), 2, lines)
        self.assertTrue(lines[0].startswith("VARIANT W22-a | m | yes (refused: representation: it is not nested in its holder) => no: not refused, where representation was to refuse it; gave "), lines[0])
        self.assertTrue(lines[0].endswith("[NOT DECLARED]"))
        self.assertEqual(lines[1], "BASELINE tests/baselines/LEDGER-RUNNER-REPORT.txt: 1 variant, 0 declared, 1 not declared")
        lines, code = TOOL.run_baseline(rep, [TOOL.parse_declaration("W22-a:m:yes=>no")])
        self.assertEqual(code, 0, lines)
        self.assertTrue(lines[0].endswith("[DECLARED]"))

    def test_variants_name_a_changed_a_new_and_a_removed_reading(self):
        old = [("W01", "a", "yes (x)"), ("W01", "b", "yes (y)"), ("W02", "a", "no: z"), ("live tie", "-", "live tie: 0 differences")]
        new = [("W01", "a", "yes (x)"), ("W01", "b", "no: y moved"), ("W03", "a", "yes (n)"), ("live tie", "-", "live tie: 20 differences")]
        self.assertEqual(TOOL.variants(old, new), [("W01", "b", "yes (y)", "no: y moved"), ("W03", "a", "absent", "yes (n)"),
                                                   ("live tie", "-", "live tie: 0 differences", "live tie: 20 differences"), ("W02", "a", "no: z", "absent")])
        self.assertEqual(TOOL.variants(old, old), [])

    def test_the_live_ties_alert_of_a_newer_ledger_is_a_variant_never_a_pinned_zero(self):
        self.assertRegex(baseline_reading("live tie", "-"), r"^live tie: \d+ differences$")
        lines = [ln for ln in TOOL.baseline_text(self.rep).split("\n") if ln.startswith("live tie\t")]
        self.assertEqual(len(lines), 1)
        rep = dict(self.rep, chain=dict(self.rep["chain"], live="live tie: 999 differences"))
        out, code = TOOL.run_baseline(rep)
        self.assertEqual(code, 1)
        self.assertTrue(out[0].startswith("VARIANT live tie | - | live tie: "), out)
        self.assertTrue(out[0].endswith("=> live tie: 999 differences [NOT DECLARED]"), out)
        out, code = TOOL.run_baseline(rep, [TOOL.parse_declaration("live tie:-:%s=>live tie: 999 differences" % baseline_reading("live tie", "-"))])
        self.assertEqual(code, 0, out)

    def test_a_declaration_is_row_kind_old_new_and_a_state_word_declares_a_move_of_state_only(self):
        self.assertEqual(TOOL.parse_declaration("W03-a:m:no=>yes"), ("W03-a", "m", "no", "yes"))
        self.assertEqual(TOOL.parse_declaration("live tie:-:live tie: 0 differences=>live tie: 20 differences"), ("live tie", "-", "live tie: 0 differences", "live tie: 20 differences"))
        for bad in ("W03-a:m:no", "W03-a:no=>yes", "no=>yes"):
            with self.assertRaises(ValueError, msg=bad):
                TOOL.parse_declaration(bad)
        move = ("W03-a", "m", "no: raised NameError: x", "yes (gave True)")
        self.assertTrue(TOOL._declares(("W03-a", "m", "no", "yes"), move))
        self.assertTrue(TOOL._declares(("W03-a", "m", "no: raised NameError: x", "yes (gave True)"), move))        # the whole reading declares it too
        self.assertTrue(TOOL._declares(("W03-a", "m", "no: raised NameError: x", "yes"), move))                    # either side may be a state word
        self.assertFalse(TOOL._declares(("W03-a", "m", "yes", "no"), move))                                       # the other way round is no declaration of this move
        self.assertFalse(TOOL._declares(("W13-b", "m", "no", "yes"), move))                                       # another row
        self.assertFalse(TOOL._declares(("W03-a", "c", "no", "yes"), move))                                       # another kind
        text = ("W20", "c", "yes (2 derive tests pass)", "yes (3 derive tests pass)")
        self.assertFalse(TOOL._declares(("W20", "c", "yes", "yes"), text))                                        # a change of text inside one state needs the whole reading
        self.assertTrue(TOOL._declares(("W20", "c", "yes (2 derive tests pass)", "yes (3 derive tests pass)"), text))
        self.assertTrue(TOOL._declares(("W99", "a", "absent", "yes"), ("W99", "a", "absent", "yes (new)")))

    def test_rebaseline_writes_only_when_every_variant_is_declared_and_never_with_no_declaration(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "baselines", "report.txt")
            lines, code = TOOL.run_rebaseline(self.rep, (), False, path)                    # no committed report: it names the first command
            self.assertEqual(code, 2)
            self.assertFalse(os.path.exists(path))
            lines, code = TOOL.run_rebaseline(self.rep, [TOOL.parse_declaration("W03-a:m:no=>yes")], True, path)       # --first takes no declaration
            self.assertEqual((code, os.path.exists(path)), (1, False))
            lines, code = TOOL.run_rebaseline(self.rep, (), True, path)
            self.assertEqual(code, 0, lines)
            first = open(path, "rb").read()
            self.assertEqual(first.decode("utf-8"), TOOL.baseline_text(self.rep))
            lines, code = TOOL.run_rebaseline(self.rep, (), True, path)                     # a second --first: refused, the file is the same bytes
            self.assertEqual((code, open(path, "rb").read()), (1, first))
            self.assertEqual(TOOL.run_baseline(self.rep, (), path)[1], 0)                   # the tree as written prints no variant
            flip = [c for c, _r, s, _t in self.rep["machine"] if s == "yes"][:2]                      # two entries that read yes, made to read no: a synthetic pair, never a case a unit owes
            moved = [(c, r, "no" if c in flip else s, "gave 1" if c in flip else t) for c, r, s, t in self.rep["machine"]]
            rep2 = dict(self.rep, machine=moved, machine_tally=collections.Counter(s for _c, _r, s, _t in moved))
            lines, code = TOOL.run_baseline(rep2, (), path)
            self.assertEqual(code, 1)
            self.assertEqual(len([ln for ln in lines if ln.startswith("VARIANT ")]), 2)
            lines, code = TOOL.run_rebaseline(rep2, (), False, path)                        # no declaration: nothing written
            self.assertEqual((code, open(path, "rb").read()), (1, first))
            self.assertIn("no declaration, nothing written (2 variants)", lines[0])
            lines, code = TOOL.run_rebaseline(rep2, [TOOL.parse_declaration("%s:m:yes=>no" % flip[0])], False, path)           # one variant missed: refused by name, nothing written
            self.assertEqual((code, open(path, "rb").read()), (1, first))
            self.assertTrue(any(ln.startswith("REFUSED, NOT DECLARED: %s | m | " % flip[1]) for ln in lines), lines)
            self.assertFalse(any(flip[0] + " |" in ln and "NOT DECLARED" in ln for ln in lines), lines)
            lines, code = TOOL.run_rebaseline(rep2, [TOOL.parse_declaration("%s:m:yes=>no" % flip[0]), TOOL.parse_declaration("%s:m:yes=>no" % flip[1]),
                                                     TOOL.parse_declaration("W13-b:m:no=>yes")], False, path)             # a declaration that is no variant: refused
            self.assertEqual((code, open(path, "rb").read()), (1, first))
            self.assertTrue(any(ln.startswith("REFUSED, DECLARED BUT NO VARIANT: W13-b:m:no=>yes") for ln in lines), lines)
            lines, code = TOOL.run_rebaseline(rep2, [TOOL.parse_declaration("%s:m:yes=>no" % flip[0]), TOOL.parse_declaration("%s:m:yes=>no" % flip[1])], False, path)
            self.assertEqual(code, 0, lines)
            self.assertNotEqual(open(path, "rb").read(), first)
            self.assertEqual(TOOL.run_baseline(rep2, (), path), (["BASELINE %s: 0 variants, 0 declared, 0 not declared" % path], 0))      # a second --baseline prints none
            self.assertEqual(os.listdir(os.path.dirname(path)), ["report.txt"])               # the sibling file is gone

    def test_the_command_line_takes_the_modes_and_refuses_bad_arguments_before_running_anything(self):
        for argv in (["--first"], ["--baseline", "--rebaseline"], ["W03-a:m:no=>yes"], ["--baseline", "W03-a:m:no"], ["--baseline", "x=>y"]):
            p = subprocess.run([sys.executable, "-B", TOOL_PATH] + argv, capture_output=True, text=True, timeout=120, cwd=REPO)
            self.assertEqual(p.returncode, 3, argv)
        saved = TOOL.run_chain_result
        TOOL.run_chain_result = lambda *a, **k: self.rep["chain"]                           # the chain is the real one; only the dispatch of main() is under test here
        try:
            with tempfile.TemporaryDirectory() as tmp:
                path = os.path.join(tmp, "r.txt")
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    self.assertEqual(TOOL.main(["--rebaseline", "--first", "--baseline-file", path]), 0)
                    self.assertEqual(TOOL.main(["--baseline", "--baseline-file", path]), 0)
                    self.assertEqual(TOOL.main(["--rebaseline", "--baseline-file", path]), 0)           # no variant, no declaration: nothing to write, exit 0
                    self.assertEqual(TOOL.main(["--baseline", "--baseline-file", path, "--machine-tests", MACHINE_PATH]), 0)
                self.assertIn("0 variants", out.getvalue())
                self.assertEqual(open(path, encoding="utf-8").read(), TOOL.baseline_text(self.rep))
        finally:
            TOOL.run_chain_result = saved


class TestSuiteEntry(unittest.TestCase):
    def test_the_census_names_this_module_once_tree_bound_with_the_runners_path(self):
        sys.path.insert(0, HERE)
        try:
            import suite_classes
        finally:
            sys.path.pop(0)
        name = os.path.basename(__file__)[:-3]
        self.assertEqual(suite_classes.SUITE_CLASSES[name], (suite_classes.TREE_BOUND, "tools/foundation/run_ledger.py"))
        with open(os.path.join(HERE, name + ".py"), encoding="utf-8") as fh:
            self.assertIn("tools/foundation/run_ledger.py", fh.read())


if __name__ == "__main__":
    unittest.main()
