# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the chain's third step reads the row checker's reds; a red whose line cell is a label is a named refusal of the step, never a crash). HOST ONLY: crafted copies in a scratch folder; no guest, no boot.
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-PG1 - A RED WORKED CASE STOPS THE CHAIN BY NAME, NEVER BY A CRASH: tools/refound/genesis_order.py (run_rowcheck, classify_refusals's labelled red, and the line of the output that names it).
(plan sha256 d82a9f23bbab9001e67768ed42d2c87354b1e0e2f7bbafa5c0776de8549b4d86.) Each check is shown to fail on a mutant of the tool's own source: a reader that crashes, a labelled red that a class holds, a numbered red read as a label.
"""
import importlib.util
import json
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
GO_PATH = os.path.join(REPO, "tools", "refound", "genesis_order.py")
CC4_PATH = os.path.join(HERE, "test_awigos_cc4_the_genesis_order.py")


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = keep
    return mod


GO = load("awigos_pg1_genesis_order", GO_PATH)
CC4 = load("awigos_pg1_cc4_helpers", CC4_PATH)          # its crafted candidate (Script, RUN_ROWS, DEC_EXTRA) is the one whole-run input
with open(GO_PATH, encoding="utf-8") as _fh:
    SRC = _fh.read()

READ_OK = """    try:
        return int(cell)
    except ValueError:"""          # PART G-2 moved the reading whole into red_line(cell), the one reading every reader calls
CLASS_OK = """        if not isinstance(line, int):"""
LABEL = "case C40c"
WHY = "the worked case C40c is answered other than the answer written for it"

# a stand-in for the row checker's folder-writing end: writes REDS.tsv with the reds named by the environment, one numbered and one labelled
STUB = r'''
import os, sys
out = sys.argv[sys.argv.index("--out") + 1]
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, "REDS.tsv"), "w", encoding="utf-8") as fh:
    fh.write("line\tcheck\tobject\trefusal_by_name\towner\n")
    fh.write("12\tc5cite\tthing-x\tthe rule is decided later\tCC4\n")
    fh.write("case C40c\tc5region\tC40c\t%s\tarchi\n" % os.environ.get("PG1_WHY", "w"))
    fh.write("region rows\tc5region\tthe region store\tthe region rows are refused\tCC4\n")
'''

# a wrapper of the real checker that adds one labelled red to its REDS.tsv: the whole run reads it as step 3 does
WRAP = r'''
import os, subprocess, sys
real, d = sys.argv[1], sys.argv[2]
out = sys.argv[sys.argv.index("--out") + 1]
cp = subprocess.run([sys.executable, "-I", real] + sys.argv[2:], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
sys.stdout.write(cp.stdout)
p = os.path.join(out, "REDS.tsv")
with open(p, "a", encoding="utf-8") as fh:
    fh.write("case C40c\tc5region\tC40c\tthe worked case C40c is answered other than the answer written for it\tarchi\n")
sys.exit(cp.returncode)
'''


MUTANT_DIRS = []


def put(path, text):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def tearDownModule():
    for d in MUTANT_DIRS:
        shutil.rmtree(d, ignore_errors=True)


def mutant(old, new, name):
    assert SRC.count(old) == 1, name
    d = tempfile.mkdtemp()
    path = os.path.join(d, "genesis_order_mutant.py")
    # the tool finds its siblings by its own file's folder: keep the folder
    src = SRC.replace(old, new).replace("HERE = os.path.dirname(os.path.abspath(__file__))", "HERE = %r" % os.path.dirname(GO_PATH))
    put(path, src)
    MUTANT_DIRS.append(d)          # the tool reads its own file while it runs: the folder stays until the module ends
    return load("awigos_pg1_mutant_" + name, path)


def read_reds(mod, tmp):
    stub = os.path.join(tmp, "stub_row_check.py")
    put(stub, STUB)
    keep = mod.ROWCHECK_PATH
    mod.ROWCHECK_PATH = stub
    try:
        out = os.path.join(tmp, "o")
        os.makedirs(out, exist_ok=True)
        return mod.run_rowcheck(out)[1]
    finally:
        mod.ROWCHECK_PATH = keep


def whole_run(mod, tmp, with_label=True):
    """-> (code, report lines, REFUSALS-CLASSED.tsv text) of a whole run, rowcheck on, over the crafted copy; the checker is the real one plus one labelled red."""
    src = os.path.join(tmp, "in")
    CC4.Script(CC4.RUN_ROWS + CC4.DEC_EXTRA).write(src)
    pack = os.path.join(tmp, "pack.json")
    CC4.put(pack, json.dumps({"mother_space": "root-space", "steps": [{"records": [{"action": "CREATE-RULE", "object": "BOOT-INT", "payload": {"root": True, "tier": "constitutional"}},
                                                                              {"action": "CREATE-RULE", "object": "ROOT-A", "payload": {"root": True}}]}]}))
    led = os.path.join(tmp, "ledger.tsv")
    CC4.put(led, "id\tterm\tlayer\nW01\tx\t1\nA01\tx\t2\nL01\tx\t2\n")
    keep = mod.ROWCHECK_PATH
    if with_label:
        wrap = os.path.join(tmp, "wrap_row_check.py")
        put(wrap, WRAP)
        # the wrapper takes the real checker's path as its first argument: a one-line launcher stands in for the checker's path
        launch = os.path.join(tmp, "launch_row_check.py")
        put(launch, "import runpy, sys\nsys.argv = [sys.argv[0], %r] + sys.argv[1:]\nrunpy.run_path(%r, run_name='__main__')\n" % (keep, wrap))
        mod.ROWCHECK_PATH = launch
    try:
        code, rep = mod.run(src, os.path.join(tmp, "o"), pack, led, say=lambda x: None, rowcheck=True)
    finally:
        mod.ROWCHECK_PATH = keep
    with open(os.path.join(tmp, "o", "REFUSALS-CLASSED.tsv"), encoding="utf-8") as fh:
        return code, rep, fh.read()


class Tmp(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.d, True)


class T1TheReaderTakesALabel(Tmp):
    def test_a_numbered_red_is_a_number_and_a_labelled_red_is_its_label(self):
        reds = read_reds(GO, self.d)
        self.assertEqual([r[0] for r in reds], [12, LABEL, "region rows"])
        self.assertIsInstance(reds[0][0], int)
        self.assertEqual(reds[1][1:3], ("c5region", "C40c"))

    def test_the_reader_that_crashes_on_a_label_is_caught(self):
        mut = mutant(READ_OK, "    if True:\n        return int(cell)\n    else:", "crash")
        with self.assertRaises(ValueError):
            read_reds(mut, self.d)

    def test_a_numbered_red_read_as_a_label_is_caught(self):
        mut = mutant(READ_OK, "    if True:\n        return cell\n    else:", "alllabel")
        reds = read_reds(mut, self.d)
        self.assertEqual(reds[0][0], "12")
        self.assertNotEqual(reds[0][0], 12)


class T2TheStepRefusesByName(Tmp):
    def test_a_labelled_red_makes_the_run_refuse_it_by_name_and_no_class_holds_it(self):
        code, rep, classed = whole_run(GO, self.d)
        self.assertEqual(code, 1, "\n".join(rep))
        line = [x for x in rep if "UNLISTED line" in x and LABEL in x]
        self.assertEqual(len(line), 1, "\n".join(rep))
        self.assertIn("the worked case C40c is answered other than the answer written for it", line[0])
        row = [r.split("\t") for r in classed.split("\n") if r.startswith(LABEL)]
        self.assertEqual(len(row), 1)
        self.assertEqual(row[0][4], "UNLISTED")

    def test_the_run_without_the_label_is_green_and_its_classed_file_holds_no_label(self):
        code, rep, classed = whole_run(GO, self.d, with_label=False)
        self.assertEqual(code, 0, "\n".join(rep))
        self.assertNotIn(LABEL, classed)
        self.assertNotIn("UNLISTED line", "\n".join(rep))

    def test_a_labelled_red_that_a_class_holds_is_caught(self):
        old = '''            out.append((line, check, obj, reason, "UNLISTED"))
            continue'''
        new = '''            out.append((line, check, obj, reason, "Y-CITES-LATER (a mutant: a class holds the label)"))
            continue'''
        mut = mutant(old, new, "classed")
        code, rep, classed = whole_run(mut, self.d)
        self.assertEqual(code, 0)          # the mutant lets the run pass: the check that the label is UNLISTED can fail
        self.assertNotIn("UNLISTED line case", "\n".join(rep))

    def test_the_labelled_red_that_crashes_the_class_reader_is_caught(self):
        mut = mutant(CLASS_OK, "        if False:", "nolabelguard")
        with self.assertRaises(TypeError):
            whole_run(mut, self.d)


if __name__ == "__main__":
    unittest.main()
