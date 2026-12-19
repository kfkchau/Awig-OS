# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the chain's readers of the row checker's reds: a red whose line cell is a label is read by its label in every reader, and the one reading is called, never copied).
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-PG2 - A LABELLED RED IS READ BY ITS LABEL IN THE CHAIN's OTHER READERS: tools/refound/oath_row.py (run_rowcheck, the step's refusal by name) and tools/refound/genesis_order.py (red_line, newly_refused, the plants block's use of it).
Each check is shown to fail on a mutant of the tool's own source: a reader that takes the cell as a number, a second copy of the label reading, a newly_refused that indexes by the line, a refusal block that is gone."""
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
OR_PATH = os.path.join(REPO, "tools", "refound", "oath_row.py")
OT_PATH = os.path.join(HERE, "test_awigos_or1_the_oath_row.py")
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


GO = load("awigos_pg2_genesis_order", GO_PATH)
OR = load("awigos_pg2_oath_row", OR_PATH)
OT = load("awigos_pg2_or1_helpers", OT_PATH)          # its crafted candidate (Base.run_tool) is the one whole-run input of step 4
CC4 = load("awigos_pg2_cc4_helpers", CC4_PATH)          # its crafted candidate (Script, RUN_ROWS, DEC_EXTRA) is the whole-run input of step 3
with open(GO_PATH, encoding="utf-8") as _fh:
    GO_SRC = _fh.read()
with open(OR_PATH, encoding="utf-8") as _fh:
    OR_SRC = _fh.read()

LABEL = "case C40c"
WHY = "the worked case C40c is answered other than the answer written for it"
STUB = r'''
import os, sys
out = sys.argv[sys.argv.index("--out") + 1]
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, "REDS.tsv"), "w", encoding="utf-8") as fh:
    fh.write("line\tcheck\tobject\trefusal_by_name\towner\n")
    fh.write("12\tc5cite\tthing-x\tthe rule is decided later\tCC4\n")
    fh.write("case C40c\tc5region\tC40c\t%s\tarchi\n" % os.environ.get("PG2_WHY", "w"))
    fh.write("region rows\tc5region\tthe region store\tthe region rows are refused\tCC4\n")
'''
# the real checker plus one labelled red in the REDS.tsv of every run whose folder name holds the marker in argv[1] (the plant copy), or of every run when the marker is empty
WRAP = r'''
import os, subprocess, sys
real, marker = sys.argv[1], sys.argv[2]
rest = sys.argv[3:]
out = rest[rest.index("--out") + 1]
cp = subprocess.run([sys.executable, "-I", real] + rest, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
sys.stdout.write(cp.stdout)
if marker in " ".join(rest):
    with open(os.path.join(out, "REDS.tsv"), "w", encoding="utf-8") as fh:
        fh.write("line\tcheck\tobject\trefusal_by_name\towner\n")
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


def mutant(src, path, name, old, new):
    assert src.count(old) == 1, name
    d = tempfile.mkdtemp()
    p = os.path.join(d, os.path.basename(path))
    s = src.replace(old, new).replace("HERE = os.path.dirname(os.path.abspath(__file__))", "HERE = %r" % os.path.dirname(path))
    put(p, s)
    MUTANT_DIRS.append(d)
    return load("awigos_pg2_mutant_" + name, p)


def launcher(tmp, marker):
    wrap = os.path.join(tmp, "wrap.py")
    put(wrap, WRAP)
    launch = os.path.join(tmp, "launch.py")
    put(launch, "import runpy, sys\nsys.argv = [sys.argv[0], %r, %r] + sys.argv[1:]\nrunpy.run_path(%r, run_name='__main__')\n" % (OR.ROWCHECK_PATH, marker, wrap))
    return launch


class Tmp(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.d, True)


class T1TheOneReading(Tmp):
    def test_a_number_is_a_number_and_a_label_is_its_label(self):
        self.assertEqual(GO.red_line("12"), 12)
        self.assertEqual(GO.red_line(LABEL), LABEL)
        self.assertEqual(GO.red_line("region rows"), "region rows")

    def test_the_reading_stands_once_a_second_copy_turns_red(self):
        self.assertEqual(GO_SRC.count("int(cell)"), 1)
        self.assertNotIn("int(c[0])", GO_SRC)          # the genesis tool's reader calls red_line
        self.assertNotIn("except ValueError", OR_SRC)          # the oath tool holds no reading of its own
        self.assertIn("go.red_line(c[0])", OR_SRC)
        # a copy in the oath tool turns the pins above red
        copy = OR_SRC.replace("go.red_line(c[0])", "(int(c[0]) if c[0].isdigit() else c[0])")
        self.assertNotIn("go.red_line(c[0])", copy)


class T2StepFour(Tmp):
    def read(self, mod):
        stub = os.path.join(self.d, "stub.py")
        put(stub, STUB)
        keep = mod.ROWCHECK_PATH
        mod.ROWCHECK_PATH = stub
        try:
            out = os.path.join(self.d, "o")
            os.makedirs(out, exist_ok=True)
            return mod.run_rowcheck(self.d, out)[1]
        finally:
            mod.ROWCHECK_PATH = keep

    def test_the_reader_keeps_a_labelled_red_by_its_label_and_a_numbered_red_by_its_number(self):
        reds = self.read(OR)
        self.assertEqual([r[0] for r in reds], [12, LABEL, "region rows"])

    def test_a_reader_that_takes_the_cell_as_a_number_turns_red(self):
        m = mutant(OR_SRC, OR_PATH, "num", "go.red_line(c[0])", "int(c[0])")
        with self.assertRaises(ValueError):
            self.read(m)

    def test_a_reader_that_drops_the_labelled_red_turns_red(self):
        m = mutant(OR_SRC, OR_PATH, "drop", "if len(c) > 3:          # NOTE[OR1]", "if c[0].isdigit() and len(c) > 3:          # NOTE[OR1]")
        self.assertEqual([r[0] for r in self.read(m)], [12])
        self.assertNotEqual([r[0] for r in self.read(m)], [r[0] for r in self.read(OR)])


class T3TheStepRefusesByName(OT.Base):
    def run_with(self, mod, marker=""):
        keep = mod.ROWCHECK_PATH
        mod.ROWCHECK_PATH = launcher(self.tmp, marker)
        try:
            out = os.path.join(self.tmp, "out")
            code, rep = mod.run(self.inp, out, say=lambda x: None, rowcheck=True, is_z=OT.IS_Z)
            return code, "\n".join(rep)
        finally:
            mod.ROWCHECK_PATH = keep

    def test_step_four_over_a_labelled_red_refuses_it_by_name_without_a_traceback(self):
        code, text = self.run_with(OR)
        self.assertEqual(code, 1, text)
        self.assertIn("REFUSED BY NAME: the checker over the input holds a red labelled '%s'" % LABEL, text)
        self.assertIn("REFUSED BY NAME: the checker over the copy holds a red labelled '%s'" % LABEL, text)
        self.assertIn("(iii) THE CHECKER over the input", text)

    def test_without_the_refusal_block_the_run_does_not_reach_its_name(self):
        old = '''        for where, r in labelled:
            emit("     REFUSED BY NAME'''
        m = mutant(OR_SRC, OR_PATH, "noblock", old, '''        for where, r in []:
            emit("     REFUSED BY NAME''')
        try:
            code, text = self.run_with(m)
        except Exception:
            return          # a crash is the failure the block ends
        self.assertNotIn("REFUSED BY NAME", text)

    def test_a_numbered_only_checker_is_read_as_before(self):
        code, text = self.run_with(OR, marker="no-such-folder-name-ever")
        self.assertNotIn("REFUSED BY NAME", text)
        self.assertIn("the oath row (line %d) is refused: c2" % (OT.CUT + 1), text)


class T4NewlyRefused(Tmp):
    def test_a_labelled_red_of_the_plant_copy_is_new_when_the_unplanted_copy_lacks_it(self):
        base = [(3, "c5cite", "a", "r")]
        plant = [(3, "c5cite", "a", "r"), (LABEL, "c5region", "C40c", WHY)]
        got = GO.newly_refused(plant, [0, 1, 2], base, [0, 1, 2])
        self.assertEqual([r[0] for r in got], [LABEL])

    def test_a_labelled_red_the_unplanted_copy_holds_too_is_not_new(self):
        base = [(3, "c5cite", "a", "r"), (LABEL, "c5region", "C40c", WHY)]
        plant = [(3, "c5cite", "a", "r"), (LABEL, "c5region", "C40c", WHY)]
        self.assertEqual(GO.newly_refused(plant, [0, 1, 2], base, [0, 1, 2]), [])

    def test_a_numbered_red_is_judged_by_its_old_row_as_before(self):
        base = [(1, "c5cite", "a", "r")]
        plant = [(2, "c5cite", "a", "r")]          # the row old 0 moved to line 2: the same cell, not new
        self.assertEqual(GO.newly_refused(plant, [1, 0], base, [0, 1]), [])
        self.assertEqual([r[0] for r in GO.newly_refused([(1, "c5cite", "a", "r")], [1, 0], [], [0, 1])], [1])

    def test_a_newly_refused_that_indexes_a_label_turns_red(self):
        m = mutant(GO_SRC, GO_PATH, "idx", "key = lambda line, order: order[line - 1] if isinstance(line, int) else line", "key = lambda line, order: order[line - 1]")
        with self.assertRaises(TypeError):
            m.newly_refused([(LABEL, "c5region", "C40c", WHY)], [0, 1], [], [0, 1])


class T5ThePlantsBlock(Tmp):
    def whole(self, mod, marker):
        src = os.path.join(self.d, "in")
        CC4.Script(CC4.RUN_ROWS + CC4.DEC_EXTRA).write(src)
        pack = os.path.join(self.d, "pack.json")
        CC4.put(pack, json.dumps({"mother_space": "root-space", "steps": [{"records": [{"action": "CREATE-RULE", "object": "BOOT-INT", "payload": {"root": True, "tier": "constitutional"}},
                                                                                  {"action": "CREATE-RULE", "object": "ROOT-A", "payload": {"root": True}}]}]}))
        led = os.path.join(self.d, "ledger.tsv")
        CC4.put(led, "id\tterm\tlayer\nW01\tx\t1\nA01\tx\t2\nL01\tx\t2\n")
        keep = mod.ROWCHECK_PATH
        wrap = os.path.join(self.d, "wrap.py")
        put(wrap, WRAP)
        launch = os.path.join(self.d, "launch.py")
        put(launch, "import runpy, sys\nsys.argv = [sys.argv[0], %r, %r] + sys.argv[1:]\nrunpy.run_path(%r, run_name='__main__')\n" % (keep, marker, wrap))
        mod.ROWCHECK_PATH = launch
        try:
            return mod.run(src, os.path.join(self.d, "o"), pack, led, say=lambda x: None, rowcheck=True, do_plants=True)
        finally:
            mod.ROWCHECK_PATH = keep

    def test_the_plants_block_names_a_labelled_red_of_the_plant_copy_without_a_traceback(self):
        code, rep = self.whole(GO, "plant1-copy")
        text = "\n".join(rep)
        line = [l for l in rep if l.startswith("PLANT 1 by the row checker")]
        self.assertTrue(line, text)
        self.assertNotIn("NOT REFUSED by the checker", line[0])

    def test_a_plants_block_that_prints_a_label_with_a_number_format_turns_red(self):
        old = '"RED as it must be, new line %s %s: %s" % (hit[0][0]'
        m = mutant(GO_SRC, GO_PATH, "fmt", old, '"RED as it must be, new line %d %s: %s" % (hit[0][0]')
        with self.assertRaises(TypeError):
            self.whole(m, "plant1-copy")


if __name__ == "__main__":
    unittest.main()
