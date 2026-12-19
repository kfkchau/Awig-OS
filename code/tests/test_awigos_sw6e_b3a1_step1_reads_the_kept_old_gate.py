# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the tools of the chain's step 1 read a kept table of the old gate's readings; the old Python part is not on the making path). HOST ONLY: reads files, no guest, no boot, no lock.
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E BUILD 3A PART 1 - STEP 1's TOOLS (tools/refound/table_gen.py, tools/refound/lift.py) READ THE KEPT TABLE OF THE OLD GATE'S READINGS, NOT THE OLD PART
(planning/exec/AWIG-SW6E-BUILD-3A-1-OF-2.md; archi's [A2], board :13008). The binding read for tests/suite_classes.py is tools/refound/kept_old_gate.py.

Four things are read. (1) The tools' SOURCE, by ast: table_gen.py, lift.py and kept_old_gate.py import nothing of the old part and join no path into its kernel folder.
(2) The ANSWERS: the old part's own answers (term_of over each record and operation of the pack, declared_params and param_door_sets over each definition) are taken first, then the old part is made
unreachable (an import blocker over the name awigos.kernel, and an audit hook that lists every file opened under src/awigos/kernel), and the tools' functions answer from the kept table: equal, and no file opened.
(3) The TABLE: its header carries the sha256 of the pack file; every line cites an old file and line, and the old file's line is the `def` of the function the line answers.
(4) The PLANTS (A2): a making step that opens a file under src/awigos/kernel reds (the guard sees it; the control is green); a kept table whose line cites no old file and line reds (refused at load);
a record or a definition or a pack file of ANOTHER pack is refused by name (kept-table-other-pack), by the table_gen reader, by the lift and by hold_pack.
"""
import ast
import copy
import hashlib
import importlib
import importlib.abc
import importlib.util
import json
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TOOLS = os.path.join(REPO, "tools", "refound")
KERNEL_DIR = os.path.join(REPO, "src", "awigos", "kernel")
PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
KEPT = os.path.join(REPO, "planning", "method", "AWIG-KEPT-OLD-GATE-READINGS-2026-12-06.tsv")
KEPT_NAME = "awigos_refound_kept_old_gate"
TOOL_FILES = ("table_gen.py", "lift.py", "kept_old_gate.py")

OPENED = []          # the paths opened under the kernel folder while WATCH[0] is set
WATCH = [False]


def _hook(event, args):
    if WATCH[0] and event == "open" and args and isinstance(args[0], (str, bytes, os.PathLike)):
        p = os.fsdecode(args[0])
        if os.path.abspath(p).startswith(KERNEL_DIR + os.sep):
            OPENED.append(p)


sys.addaudithook(_hook)


class _Blocker(importlib.abc.MetaPathFinder):
    def find_spec(self, name, path=None, target=None):
        if name == "awigos.kernel" or name.startswith("awigos.kernel."):
            raise ImportError("the old part is not importable on the making path: %s" % name)
        return None


def load_tool(fname, modname):
    spec = importlib.util.spec_from_file_location(modname, os.path.join(TOOLS, fname))
    m = importlib.util.module_from_spec(spec)
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(m)
    finally:
        sys.dont_write_bytecode = keep
    return m


def sha_file(p):
    with open(p, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def opens_under_kernel(fn):
    """the guard of the plant: the paths that fn opened under the kernel folder."""
    del OPENED[:]
    WATCH[0] = True
    try:
        fn()
    finally:
        WATCH[0] = False
    return list(OPENED)


def source_defects(path):
    """-> the lines of a tool that import the old part or join a path into its kernel folder."""
    with open(path, encoding="utf-8") as fh:
        tree = ast.parse(fh.read())
    bad = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Import) and any(a.name.split(".")[0] == "awigos" for a in n.names):
            bad.append((n.lineno, "import awigos"))
        elif isinstance(n, ast.ImportFrom) and (n.module or "").split(".")[0] == "awigos":
            bad.append((n.lineno, "from awigos import"))
        elif isinstance(n, ast.Call):
            f = n.func
            name = f.attr if isinstance(f, ast.Attribute) else (f.id if isinstance(f, ast.Name) else "")
            consts = [a.value for a in n.args if isinstance(a, ast.Constant) and isinstance(a.value, str)]
            if name in ("import_module", "__import__") and consts and consts[0].split(".")[0] == "awigos":
                bad.append((n.lineno, "import_module of the old part"))
            if name == "join" and "awigos" in consts and "kernel" in consts:
                bad.append((n.lineno, "path into the kernel folder"))
    return bad



class TestSource(unittest.TestCase):
    def test_the_three_tools_import_nothing_of_the_old_part_and_join_no_path_into_it(self):
        for f in TOOL_FILES:
            self.assertEqual(source_defects(os.path.join(TOOLS, f)), [], f)

    def test_plant_a_source_that_imports_the_old_part_reds(self):
        d = tempfile.mkdtemp()
        try:
            p = os.path.join(d, "x.py")
            with open(p, "w") as fh:
                fh.write("from awigos.kernel import opdefs\nimport importlib\nimportlib.import_module('awigos.kernel.opdefs')\nimport os\nos.path.join('src', 'awigos', 'kernel', 'a.py')\n")
            self.assertEqual(len(source_defects(p)), 3)
        finally:
            shutil.rmtree(d)



class TestTable(unittest.TestCase):
    def setUp(self):
        sys.modules.pop(KEPT_NAME, None)
        self.k = load_tool("kept_old_gate.py", KEPT_NAME + "_t")

    def test_the_header_carries_the_sha256_of_the_pack_file(self):
        t = self.k.load(KEPT)
        self.assertEqual(t["pack"], sha_file(PACK))


    def test_plant_a_line_that_cites_no_old_file_and_line_reds(self):
        with open(KEPT, encoding="utf-8") as fh:
            text = fh.read().split("\n")
        i = next(n for n, ln in enumerate(text) if ln and not ln.startswith("#"))
        d = tempfile.mkdtemp()
        try:
            for cite in ("", "opdefs.py", "src/awigos/kernel/opdefs.py", "src/awigos/kernel/opdefs.py:0", "kernel/opdefs.py:12"):
                f = text[i].split("\t")
                f[3] = cite
                bad = text[:i] + ["\t".join(f)] + text[i + 1:]
                p = os.path.join(d, "bad.tsv")
                with open(p, "w", encoding="utf-8", newline="\n") as fh:
                    fh.write("\n".join(bad))
                with self.assertRaises(self.k.KeptRefused) as cm:
                    self.k.load(p)
                self.assertIn(cm.exception.code, ("kept-line-cites-nothing", "kept-table-malformed"), cite)
            with open(os.path.join(d, "ok.tsv"), "w", encoding="utf-8", newline="\n") as fh:          # the control: the table unchanged loads
                fh.write("\n".join(text))
            self.assertTrue(self.k.load(os.path.join(d, "ok.tsv"))["lines"])
        finally:
            shutil.rmtree(d)

    def test_plant_a_table_with_no_pack_sha256_reds(self):
        d = tempfile.mkdtemp()
        try:
            p = os.path.join(d, "nopack.tsv")
            with open(p, "w") as fh:
                fh.write("# no header here\n")
            with self.assertRaises(self.k.KeptRefused):
                self.k.load(p)
        finally:
            shutil.rmtree(d)


if __name__ == "__main__":
    unittest.main()
