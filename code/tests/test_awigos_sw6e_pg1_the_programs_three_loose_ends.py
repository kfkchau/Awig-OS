# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a scratch tree of the shell's files, the shell's search over its own source, the stick's list of carried files). HOST ONLY: no guest, no boot, no stick built. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-PG-1 - THE PROGRAMS' THREE LOOSE ENDS BEFORE THE STICK.
(1) a scratch tree of the shell's files links experiment/base/ (the shell's engine imports it); (2) no .py file under experiment/shell names the record's typed word;
(3) the stick's list (tools/probe/make-stick.sh SHELL_TREE_LIST), expanded by the script's own expansion code, carries experiment/shell/colours.tsv.
Each check asserts; each plant is a change the same check must refuse."""
import fnmatch
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
SHELL_DIR = os.path.join(REPO, "experiment/shell")
STICK = os.path.join(REPO, "tools/probe/make-stick.sh")
WORD = "de" + "lete"            # the record's typed word of B17, held here in two halves (this file is under tests/, outside the shell's search)
COMMIT = "0" * 40


def scratch_tree(link_base):
    """-> the root of a scratch tree: the shell's .py files copied, tools/ linked, experiment/base/ linked only when asked."""
    root = tempfile.mkdtemp(prefix="pg1-")
    sd = os.path.join(root, "experiment/shell")
    os.makedirs(sd)
    for f in sorted(os.listdir(SHELL_DIR)):
        if f.endswith(".py") and os.path.isfile(os.path.join(SHELL_DIR, f)):
            shutil.copyfile(os.path.join(SHELL_DIR, f), os.path.join(sd, f))
    os.symlink(os.path.join(REPO, "tools"), os.path.join(root, "tools"))
    if link_base:
        os.symlink(os.path.join(REPO, "experiment/base"), os.path.join(root, "experiment/base"))
    return root


def import_engine(root):
    """-> (exit code, stderr) of an import of the copied engine in a fresh interpreter over the scratch tree."""
    r = subprocess.run([sys.executable, "-I", "-c", "import sys; sys.dont_write_bytecode = True; sys.path.insert(0, %r); import mr_engine" % os.path.join(root, "experiment/shell")],
                       capture_output=True, text=True, cwd=REPO)
    return r.returncode, r.stderr


def drop(root):
    for l in ("tools", "experiment/base"):
        p = os.path.join(root, l)
        if os.path.islink(p):
            os.unlink(p)                       # the link only: never through it
    shutil.rmtree(root, ignore_errors=True)


def files_naming(shell_dir, word):
    """-> the .py files under shell_dir that name the word, in any letter case (the guide's own search)."""
    found = []
    for base, _dirs, names in os.walk(shell_dir):
        for name in names:
            if name.endswith(".py") and word.lower() in open(os.path.join(base, name), encoding="utf-8").read().lower():
                found.append(os.path.join(base, name))
    return found


def stick_list_text():
    return re.search(r'^SHELL_TREE_LIST="(.*?)"\n', open(STICK, encoding="utf-8").read(), re.S | re.M).group(1).replace("\\\n", " ")


def expand(listing):
    """-> the set of paths the stick's own expansion code (SHELL_TREE_PY of make-stick.sh) carries for a list; its mkdisk is a stub that keeps the paths."""
    src = re.search(r"SHELL_TREE_PY='(.*?)'\n", open(STICK, encoding="utf-8").read(), re.S).group(1)
    tmp = tempfile.mkdtemp(prefix="pg1-stick-")
    try:
        os.makedirs(os.path.join(tmp, "stub/awigos/body"))
        for d in ("stub/awigos", "stub/awigos/body"):
            open(os.path.join(tmp, d, "__init__.py"), "w").close()
        with open(os.path.join(tmp, "stub/awigos/body/mkdisk.py"), "w") as fh:
            fh.write("def build_probe_tree_module(files, run):\n    return ('\\n'.join(p for p, _b in files)).encode()\n")
        with open(os.path.join(tmp, "expand.py"), "w") as fh:
            fh.write(src)
        out = os.path.join(tmp, "out.bin")
        boot = "import sys; sys.dont_write_bytecode = True; sys.path.insert(0, %r); sys.argv = %r; exec(compile(open(%r).read(), 'expand.py', 'exec'))" % (
            os.path.join(tmp, "stub"), ["expand.py", COMMIT, out, "STICK-STAMP", listing], os.path.join(tmp, "expand.py"))
        r = subprocess.run([sys.executable, "-I", "-c", boot], capture_output=True, text=True, cwd=REPO)
        assert r.returncode == 0, r.stderr
        return set(open(out, "rb").read().decode().split("\n"))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def named_beside(carried):
    """-> data files named in a quoted string of a carried shell or program .py that exist beside it and are not carried."""
    miss = set()
    for p in sorted(carried):
        if not p.endswith(".py") or not p.startswith("experiment/"):      # a shell or program file; the chain tools under tools/ name planning/ inputs of the chain, which the stick never loads
            continue
        text = open(os.path.join(REPO, p), encoding="utf-8").read()
        for n in set(re.findall(r"[\"']([\w./-]+\.(?:tsv|json|csv))[\"']", text)):
            for cand in (os.path.normpath(os.path.join(os.path.dirname(p), n)),):          # beside itself
                if os.path.isfile(os.path.join(REPO, cand)) and cand not in carried:
                    miss.add((p, cand))
    return miss


NOT_LOADED = set()


class TestLooseEnds(unittest.TestCase):
    def test_a_scratch_tree_that_links_base_imports_the_engine(self):
        root = scratch_tree(True)
        try:
            code, err = import_engine(root)
            self.assertEqual(code, 0, err[-400:])
        finally:
            drop(root)

    def test_plant_a_scratch_tree_without_base_reds_the_plant_run(self):
        root = scratch_tree(False)
        try:
            code, err = import_engine(root)
            self.assertNotEqual(code, 0)
            self.assertIn("base", err)
        finally:
            drop(root)

    def test_both_scratch_classes_of_the_shell_tests_link_base(self):
        for f in ("test_shell_parts.py", "test_shell_screens.py"):
            text = open(os.path.join(SHELL_DIR, "tests", f), encoding="utf-8").read()
            self.assertEqual(text.count('os.path.join(REPO, "experiment/base")'), 1, f)

    def test_no_py_file_under_the_shell_names_the_typed_word(self):
        self.assertEqual(files_naming(SHELL_DIR, WORD), [])

    def test_plant_the_word_put_back_in_a_py_file_reds_the_search(self):
        root = scratch_tree(True)
        try:
            sd = os.path.join(root, "experiment/shell")
            self.assertEqual(files_naming(sd, WORD), [])
            with open(os.path.join(sd, "mr_engine.py"), "a", encoding="utf-8") as fh:
                fh.write("\n# no %s\n" % WORD)
            self.assertEqual(len(files_naming(sd, WORD)), 1)
        finally:
            drop(root)

    def test_the_sticks_list_carries_the_colours_file_and_every_named_data_file(self):
        carried = expand(stick_list_text())
        self.assertIn("experiment/shell/colours.tsv", carried)
        self.assertEqual(sorted(named_beside(carried)), [])

    def test_plant_the_list_without_the_colours_file_reds_the_check(self):
        listing = stick_list_text()
        self.assertEqual(listing.count("experiment/shell/colours.tsv"), 1)
        carried = expand(listing.replace("experiment/shell/colours.tsv", ""))
        self.assertNotIn("experiment/shell/colours.tsv", carried)
        self.assertIn(("experiment/shell/mr_live.py", "experiment/shell/colours.tsv"), named_beside(carried))


if __name__ == "__main__":
    unittest.main()
