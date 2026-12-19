# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary
# (a host-side regression module that reads the product's source by its syntax tree and its loaded modules in a fresh interpreter, and compares the state-of-a-key reading with the same reading as it stood at a named commit;
# it boots nothing, opens no guest and writes no file of the repository). NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E PART 6, SITTING 1 - NOTHING OF THE PRODUCT READS THE OLD PART AND THE PRODUCT LOADS NO PROOF TOOL (planning/exec/AWIG-SW6E-PART-6-THE-RETIRING-NOTHING-OF-THE-PRODUCT-READS-THE-OLD-PART.md, A2 PLANTS, under archi's marks [A1] to [A4]).

WHAT IS CHECKED, EACH WITH A PLANT THAT MUST RED:
  A  no product file reads the old part: the product files (loop.py, write_acts.py, one_writer.py, region_query.py, derivation_reader.py, words.py, the two readers that PART 6 made, and every file of experiment/shell outside its tests) hold no import of
     awigos.kernel, no import_module of it and no text 'awigos.kernel' or 'awigos/kernel'; and none names the comparison tool (sw6e_comparison) or its recorder. Plant: a product file with such an import reds the same check.
  B  the product loads no proof tool: in a fresh interpreter, importing each product module (and the decider's two lazily loaded readers) loads none of scenarios, sw6e_comparison, sw6e_recorder, old_prior_act_readings or prior_act_reader, and nothing of tools/ that is
     not on the product's own list. Plant: a fresh interpreter that also imports scenarios reds the same check.
  C  the state of a key reads as it read at the base: the module key_state_reader answers EQUAL to the module prior_act_reader as it stood at the base commit, on every act of rd1's worlds (the readings, the values, the listed axes, the unread count, the roots, the keys' states);
     each function that moved is the base's text, byte for byte. Plant: a one-line mutant of the moved reading reds the equality.
  D  prior_act_reader.py holds no reading of the two older kinds (no require_prior, no live_present, none of their functions); the two older readings stand, unchanged, in old_prior_act_readings.py, which the product does not load. Plant: the base text of the file reds the same check.
  E  tools/probe/make-stick.sh takes the stick's segment only as a kept input file: it holds no run of mkseg.py and no cut branch, and is refused at once (exit 2, before any guest call) with no --segment, and (exit 6) with a segment whose sidecar is missing. Plant: the base text reds the same check.
  F  tests/suite_classes.py names this module once, with a literal that its own source holds.
The binding read for tests/suite_classes.py is the era reader this module calls: era_pin. The base commit is named once below; its file is read through tests/era_base.py (a checkout with no history skips, a path that is absent at it fails by name).
"""
import ast
import importlib
import os
import re
import subprocess
import sys
import tempfile
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
for _p in (HERE, REPO):
    if _p not in sys.path:
        sys.path.insert(0, _p)
sys.dont_write_bytecode = True
import era_base  # noqa: E402 -- tests/era_base.py
import era_pin  # noqa: E402 -- tests/era_pin.py

BASE = "fb074b4534134920412d09d14cd5e7570f22f5da"          # the commit this part's sitting 1 was made against (its 40-hex commit id)
PRODUCT = ("loop.py", "write_acts.py", "one_writer.py", "region_query.py", "derivation_reader.py", "words.py", "key_state_reader.py", "copy_reader.py", "grant_rows.py")          # tools/constitution/ (grant_rows.py: SW6E-CO, read for the old part like the others)
PRODUCT_MODULES = ("write_acts", "loop", "one_writer", "region_query", "derivation_reader", "words", "key_state_reader", "copy_reader")
PROOF_TOOLS = ("scenarios", "sw6e_comparison", "sw6e_recorder", "old_prior_act_readings", "prior_act_reader")          # tools/constitution/: tools of proof, and the two readings that only they call
PRODUCT_LOADS = ("births", "copy_reader", "derivation_reader", "grant_rows", "key_state_reader", "loop", "one_writer", "region_query", "region_store", "row_check", "vocab_world", "words", "write_acts")          # tools/constitution/: the whole of what the product loads (RE-CUT ON PURPOSE by SW6E-CO: the one writer imports grant_rows, the one function of a created operation's grants)
OLD_PART = re.compile(r"awigos[./]kernel|sw6e_comparison|sw6e_recorder")


def read(rel):
    with open(os.path.join(REPO, rel), encoding="utf-8") as fh:
        return fh.read()


def product_files():
    out = [os.path.join("tools", "constitution", f) for f in PRODUCT]
    top = os.path.join(REPO, "experiment", "shell")
    for dp, dn, fn in os.walk(top):
        dn[:] = sorted(d for d in dn if d not in ("tests", "__pycache__"))
        out += [os.path.relpath(os.path.join(dp, f), REPO) for f in sorted(fn) if f.endswith(".py")]
    return out


def reads_old_part(source):
    """-> [what]: each way a source reads the old part: an import of awigos.kernel, an import_module or __import__ of it, or its name in the text (a path, a citation)"""
    hits = []
    for n in ast.walk(ast.parse(source)):
        if isinstance(n, ast.ImportFrom) and ((n.module or "").startswith("awigos.kernel") or (n.module == "awigos" and any(a.name == "kernel" for a in n.names))):
            hits.append("from %s import ..." % n.module)
        elif isinstance(n, ast.Import):
            hits += ["import %s" % a.name for a in n.names if a.name.startswith("awigos.kernel")]
        elif isinstance(n, ast.Call) and getattr(n.func, "attr", getattr(n.func, "id", "")) in ("import_module", "__import__") and n.args and isinstance(n.args[0], ast.Constant) \
                and isinstance(n.args[0].value, str) and n.args[0].value.startswith("awigos.kernel"):
            hits.append("import_module(%r)" % n.args[0].value)
    hits += ["text: " + m.group(0) for m in OLD_PART.finditer(source)]
    return hits


FRESH = """import sys
sys.path.insert(0, %(repo)r)
%(pre)s
import importlib
for m in %(mods)r:
    importlib.import_module("tools.constitution." + m)
from tools.constitution import loop
loop._readers()          # the decider's two readers load on first use: the closure is the one after them
print(" ".join(sorted(k for k in sys.modules if k.startswith("tools") or k.startswith("awigos") or k.startswith("experiment"))))
"""


def loaded_in_a_fresh_interpreter(pre=""):
    cp = subprocess.run([sys.executable, "-I", "-B", "-c", FRESH % {"repo": REPO, "pre": pre, "mods": PRODUCT_MODULES}], capture_output=True, text=True, cwd=tempfile.gettempdir())
    assert cp.returncode == 0, cp.stderr[-600:]
    return cp.stdout.split()


def proof_loaded(names):
    """-> the proof tools among the loaded modules, and the modules of tools/constitution the product does not list"""
    proof = [n for n in names if n.rsplit(".", 1)[-1] in PROOF_TOOLS or n.startswith("awigos.kernel")]
    extra = [n for n in names if n.startswith("tools.constitution.") and n.rsplit(".", 1)[-1] not in PRODUCT_LOADS]
    return proof, extra


def base_module(path, name):
    """the file as it stood at the base commit, run as a module of the package tools.constitution under another name (its relative import holds)"""
    text = era_base.base_text(BASE, path)
    mod = types.ModuleType("tools.constitution." + name)
    mod.__package__ = "tools.constitution"
    mod.__file__ = "<%s at %s>" % (path, BASE[:12])
    sys.modules[mod.__name__] = mod
    exec(compile(text, mod.__file__, "exec"), mod.__dict__)
    return mod, text


def function_texts(source, names=None):
    tree = ast.parse(source)
    return dict((n.name, ast.get_source_segment(source, n)) for n in tree.body if isinstance(n, ast.FunctionDef) and (names is None or n.name in names))


MOVED_STATE = ("base", "axis_name", "_name", "roles", "_fits", "state_definitions", "_state_reading", "state_readings", "declared_roots", "canonical", "container_of", "_key", "state_fold", "unread_count", "key_state", "state_value", "rows_of", "targets_of")
MOVED_OLD = ("definitions", "readings", "_reading", "standing", "detail_value", "input_value", "field_values", "value_of")
OLD_READING_WORDS = re.compile(r"require_prior|live_present|\bdef (definitions|readings|_reading|standing|detail_value|input_value|field_values|value_of)\b")


class TestA_NoProductFileReadsTheOldPart(unittest.TestCase):
    def test_the_product_files_read_nothing_of_the_old_part(self):
        files = product_files()
        self.assertGreater(len(files), 20)          # the check is able to fail: the shell's own files are read too, not the eight alone
        for rel in files:
            self.assertEqual(reads_old_part(read(rel)), [], rel)

    def test_plant_a_product_file_that_imports_the_old_part_reds(self):
        src = read("tools/constitution/loop.py")
        self.assertEqual(reads_old_part(src), [])
        self.assertEqual(reads_old_part(src + "\nfrom awigos.kernel import gate\n"), ["from awigos.kernel import ...", "text: awigos.kernel"])
        self.assertTrue(reads_old_part(src + "\nimport awigos.kernel.opdefs\n"))
        self.assertTrue(reads_old_part(src + "\nimportlib.import_module('awigos.kernel.compose')\n"))
        self.assertTrue(reads_old_part(src + "\nfrom awigos import kernel\n"))
        self.assertTrue(reads_old_part(src + "\n# the old gate, src/awigos/kernel/views.py:1705\n"))
        self.assertTrue(reads_old_part(src + "\nfrom . import sw6e_comparison\n"))

    def test_write_acts_imports_no_scenario_run_and_no_tool_of_proof(self):
        imported = []
        for n in ast.walk(ast.parse(read("tools/constitution/write_acts.py"))):
            if isinstance(n, ast.ImportFrom):
                imported += [(n.module or "") + "." + a.name for a in n.names]
            elif isinstance(n, ast.Import):
                imported += [a.name for a in n.names]
        self.assertTrue(imported)
        self.assertEqual([i for i in imported if i.rsplit(".", 1)[-1] in PROOF_TOOLS], [])


class TestB_TheProductLoadsNoProofTool(unittest.TestCase):
    def test_a_fresh_interpreter_that_imports_the_product_loads_no_proof_tool(self):
        names = loaded_in_a_fresh_interpreter()
        self.assertTrue([n for n in names if n.endswith(".write_acts")] and [n for n in names if n.endswith(".key_state_reader")])
        proof, extra = proof_loaded(names)
        self.assertEqual((proof, extra), ([], []))
        self.assertEqual([n for n in names if n.startswith("tools.") and not n.startswith("tools.constitution") and n not in ("tools.refound", "tools.refound.line_form")], [])

    def test_plant_a_product_that_also_loads_the_scenario_run_reds(self):
        proof, extra = proof_loaded(loaded_in_a_fresh_interpreter("import tools.constitution.scenarios"))
        self.assertIn("tools.constitution.scenarios", proof)
        proof, extra = proof_loaded(loaded_in_a_fresh_interpreter("import tools.constitution.old_prior_act_readings"))
        self.assertIn("tools.constitution.old_prior_act_readings", proof)

    def test_the_scenario_run_keeps_the_two_names_it_gave_the_product(self):
        sc = importlib.import_module("tools.constitution.scenarios")
        cr = importlib.import_module("tools.constitution.copy_reader")
        self.assertIs(sc.read_copy, cr.read_copy)
        self.assertIs(sc.copy_table, cr.copy_table)
        wa = importlib.import_module("tools.constitution.write_acts")
        self.assertIs(wa.scn, cr)          # experiment/shell reads wa.scn.read_copy and wa.scn.copy_table


class TestC_TheStateOfAKeyReadsAsItReadAtTheBase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rd1 = importlib.import_module("test_awigos_sw6e_rd1_the_file_trees_state_at_the_acts_line")
        cls.new = importlib.import_module("tools.constitution.key_state_reader")
        cls.old = importlib.import_module("tools.constitution.old_prior_act_readings")
        cls.base, cls.base_src = base_module("tools/constitution/prior_act_reader.py", "prior_act_reader_at_the_base")

    def digest(self, mod, seeds):
        """-> a plain value for every act of the worlds of `seeds`: the axes read, the readings, the listed axes, the unread count, the roots, the state of the keys at the act's line"""
        rd1, out = self.rd1, []
        for seed in seeds:
            rec, acts = rd1.make_world(seed)
            readings = mod.state_readings(rec)
            out.append(("readings", seed, sorted((op, sorted((a, sorted((k, repr(v)) for k, v in r.items())) for a, r in d.items())) for op, d in readings.items())))
            out.append(("roots", seed, sorted((k, v) for k, v in mod.declared_roots(rec).items()), mod.unread_count(rec), sorted(mod.state_fold(rec)["hist"])))
            for op in sorted(rd1.OPS):
                own = set(readings.get(op, {}))
                out.append(("listed", seed, op, sorted((a, w) for a, w in mod.listed_axes(rec, op).items() if a in own)))
            for op, p, at in acts:
                out.append(("read", seed, op, at, sorted(rd1.read(rec, mod, op, p, at).items())))
                out.append(("keys", seed, at, [mod.key_state(rec, k, at) for k in rd1.KEYS], [mod.container_of(rec, k) for k in rd1.KEYS], [mod.canonical(rec, k) for k in rd1.KEYS]))
        return out

    def test_every_act_of_the_worlds_reads_as_the_base_read_it(self):
        seeds = self.rd1.SEEDS
        want, got = self.digest(self.base, seeds), self.digest(self.new, seeds)
        self.assertGreater(len([x for x in got if x[0] == "read" and x[4]]), 100)          # the check is able to fail: the worlds give values
        self.assertEqual(got, want)

    def test_each_function_that_moved_is_the_bases_text_byte_for_byte(self):
        base = function_texts(self.base_src)
        new = function_texts(read("tools/constitution/key_state_reader.py"), MOVED_STATE)
        old = function_texts(read("tools/constitution/old_prior_act_readings.py"), MOVED_OLD)
        self.assertEqual(sorted(new), sorted(MOVED_STATE))
        self.assertEqual(sorted(old), sorted(MOVED_OLD))
        for name, text in list(new.items()) + list(old.items()):
            self.assertEqual(text, base[name], name)
        # every function of the base is somewhere: the two moved lists, and read_axes and listed_axes split in two
        self.assertEqual(sorted(base), sorted(list(MOVED_STATE) + list(MOVED_OLD) + ["read_axes", "listed_axes"]))

    def test_the_split_read_axes_and_listed_axes_are_the_base_ones_halves(self):
        rd1 = self.rd1
        for seed in rd1.SEEDS[:15]:
            rec, acts = rd1.make_world(seed)
            for op, p, at in acts:
                d = rd1.OPS[op]
                obj, tgt = p[d["object_param"]], (p.get(d["target_param"]) if d.get("target_param") else None)
                both = self.base.read_axes(rec, op, obj, at, tgt)
                halves = dict(self.old.read_axes(rec, op, obj, at, tgt))
                halves.update(self.new.read_axes(rec, op, obj, at, tgt))
                self.assertEqual(halves, both, (seed, op, at))
                listed = dict(self.old.listed_axes(rec, op))
                listed.update(self.new.listed_axes(rec, op))
                self.assertEqual(listed, self.base.listed_axes(rec, op), (seed, op))

    def test_plant_a_mutant_of_the_moved_reading_reds_the_equality(self):
        text = read("tools/constitution/key_state_reader.py")
        one = 'return PASSES if key_state(record, key, at)[0] == (rd["require"] == BOUND) else FAILS'
        self.assertEqual(text.count(one), 1)
        mod = types.ModuleType("tools.constitution.key_state_reader_mutant")
        mod.__package__, mod.__file__ = "tools.constitution", "<mutant>"
        sys.modules[mod.__name__] = mod
        exec(compile(text.replace(one, one.replace("[0] == (", "[0] != (")), mod.__file__, "exec"), mod.__dict__)          # the bound-ness read the wrong way round
        self.assertNotEqual(self.digest(mod, self.rd1.SEEDS[:20]), self.digest(self.base, self.rd1.SEEDS[:20]))


class TestD_PriorActReaderHoldsNoReading(unittest.TestCase):
    def test_the_emptied_file_holds_no_reading_of_the_two_older_kinds(self):
        src = read("tools/constitution/prior_act_reader.py")
        self.assertEqual(OLD_READING_WORDS.findall(src), [])
        self.assertEqual(function_texts(src), {})
        self.assertNotIn("import loop", src)

    def test_the_two_older_readings_stand_in_their_own_module_which_the_product_does_not_load(self):
        src = read("tools/constitution/old_prior_act_readings.py")
        self.assertTrue(OLD_READING_WORDS.search(src))
        self.assertEqual(reads_old_part(src), [])
        for f in PRODUCT:
            imported = []
            for n in ast.walk(ast.parse(read(os.path.join("tools", "constitution", f)))):
                if isinstance(n, ast.ImportFrom):
                    imported += [(n.module or "") + "." + a.name for a in n.names]
                elif isinstance(n, ast.Import):
                    imported += [a.name for a in n.names]
            self.assertEqual([i for i in imported if "old_prior_act_readings" in i], [], f)

    def test_plant_the_file_as_it_stood_at_the_base_reds(self):
        self.assertTrue(OLD_READING_WORDS.search(era_base.base_text(BASE, "tools/constitution/prior_act_reader.py")))
        self.assertTrue(function_texts(era_base.base_text(BASE, "tools/constitution/prior_act_reader.py")))


class TestE_TheSticksSegmentIsAKeptInputOnly(unittest.TestCase):
    MAKE = os.path.join(REPO, "tools", "probe", "make-stick.sh")

    def run_make(self, *args):
        d = tempfile.mkdtemp(prefix="p6s1-")
        cp = subprocess.run(["bash", self.MAKE, os.path.join(d, "stick.img")] + list(args), capture_output=True, text=True, cwd=d, timeout=120,
                            env=dict(os.environ, HOME=d))
        return cp.returncode, cp.stderr

    def test_the_command_holds_no_cut_of_a_segment_and_no_read_of_the_old_part(self):
        text = read("tools/probe/make-stick.sh")
        steps = re.sub(r'^SHELL_TREE_LIST=".*?"\n', "", text, flags=re.S | re.M)          # the stick's tree list still names the proof tools that stand until sitting 2 (a list of files, no step of the making)
        self.assertEqual(OLD_PART.findall(steps), [])
        self.assertNotIn("mkseg.py", text)
        self.assertNotIn("KEEPSEG", text)
        self.assertNotIn("cut mode", text)

    def test_no_segment_is_refused_at_once_exit_two_before_any_guest_call(self):
        rc, err = self.run_make()
        self.assertEqual(rc, 2, err)
        self.assertIn("--segment <probeseg.img> is required", err)
        self.assertNotIn("ssh", err.lower())

    def test_a_segment_with_no_sidecar_is_refused_exit_six(self):
        d = tempfile.mkdtemp(prefix="p6s1-seg-")
        seg = os.path.join(d, "probeseg.img")
        with open(seg, "wb") as fh:
            fh.write(b"x")
        rc, err = self.run_make("--segment", seg)
        self.assertEqual(rc, 6, err)
        self.assertIn("sidecar not found", err)

    def test_plant_the_command_as_it_stood_at_the_base_reds(self):
        base = era_base.base_text(BASE, "tools/probe/make-stick.sh")
        self.assertIn("mkseg.py", base)
        self.assertIn("KEEPSEG", base)

    def test_the_stick_tree_list_names_the_two_product_readers_and_not_the_emptied_one(self):
        text = read("tools/probe/make-stick.sh")
        m = re.search(r'^SHELL_TREE_LIST="(.*?)"\n', text, re.S | re.M)
        names = m.group(1).replace("\\\n", " ").split()
        for want in ("tools/constitution/key_state_reader.py", "tools/constitution/copy_reader.py"):
            self.assertIn(want, names)
        self.assertNotIn("tools/constitution/prior_act_reader.py", names)
        for n in names:
            if n.startswith("tools/") and "*" not in n:
                self.assertTrue(os.path.isfile(os.path.join(REPO, n)), n)


class TestF_TheModuleIsNamedOnce(unittest.TestCase):
    def test_suite_classes_names_this_module_once_with_a_literal_its_source_holds(self):
        with open(os.path.join(HERE, "suite_classes.py"), encoding="utf-8") as fh:
            txt = fh.read()
        name = os.path.splitext(os.path.basename(__file__))[0]
        rows = [ln for ln in txt.splitlines() if '"%s"' % name in ln]
        self.assertEqual(len(rows), 1)
        literal = re.search(r"'([^']+)'\)", rows[0]).group(1)
        with open(__file__, encoding="utf-8") as fh:
            self.assertIn(literal, fh.read().replace(rows[0], ""))


if __name__ == "__main__":
    unittest.main()
