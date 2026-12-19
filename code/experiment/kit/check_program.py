# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a separate small program project on the constitution's math atoms, ordered by the owner on 13 Nov 2026 and widened by him on 21 Nov 2026. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""check_program.py - R-ATOMS as a check that walks syntax trees, for any program of experiment/ that follows the kit.

    python3 experiment/kit/check_program.py experiment/<name> [--readings PATH] [--meanings PATH] [--gaps PATH]

The folder holds readings.py, MEANINGS.tsv, local_readings.py (only for a gap), runs/GAPS.md and its other .py files (its logic files and run.py).
Reds (exit 1) when:
  - readings.py or a logic file holds a comparison or an arithmetic operator (only 'is None' and 'is not None' pass), an augmented assignment,
    a unary sign, or a call of a builtin that hides one (len, sum, min, max, abs, divmod, pow, round, sorted) or of .count/.index/.sort;
  - a reading named in MEANINGS.tsv is missing, or calls other atoms than its row names, or calls another reading;
  - a function of readings.py is named by no row;
  - a built_from names anything but an atom id of the words module (a meaning, an unknown id);
  - a logic file calls an atom itself instead of a reading;
  - a gap row of runs/GAPS.md names a local function that is missing or not marked GAP in the folder's local_readings.py.
Prints one line per reading and the count of gaps.
"""
import argparse
import ast
import glob
import os
import sys

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
EXPERIMENT = os.path.dirname(HERE)
sys.path.insert(0, EXPERIMENT)

from base import atoms, store

BAN_CALLS = ("len", "sum", "min", "max", "abs", "divmod", "pow", "round", "sorted")
BAN_METHODS = ("count", "index", "sort")
NOT_LOGIC = ("readings.py", "local_readings.py")


def operator_problems(path):
    with open(path, encoding="utf-8") as f:
        tree = ast.parse(f.read(), path)
    out = []
    name = os.path.basename(path)
    for node in ast.walk(tree):
        where = "%s:%d" % (name, getattr(node, "lineno", 0))
        if isinstance(node, ast.BinOp):
            out.append("%s arithmetic operator %s" % (where, type(node.op).__name__))
        elif isinstance(node, ast.AugAssign):
            out.append("%s augmented assignment" % where)
        elif isinstance(node, ast.UnaryOp) and not isinstance(node.op, ast.Not):
            out.append("%s unary sign %s" % (where, type(node.op).__name__))
        elif isinstance(node, ast.Compare):
            plain = all(isinstance(o, (ast.Is, ast.IsNot)) for o in node.ops) and all(
                isinstance(c, ast.Constant) and c.value is None for c in node.comparators)
            if not plain:
                out.append("%s comparison %s" % (where, ",".join(type(o).__name__ for o in node.ops)))
        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id in BAN_CALLS:
                out.append("%s hidden arithmetic or order: %s()" % (where, node.func.id))
            if isinstance(node.func, ast.Attribute) and node.func.attr in BAN_METHODS:
                out.append("%s hidden arithmetic or order: .%s()" % (where, node.func.attr))
    return out


def atom_calls(tree, alias):
    """The atoms (ids) a tree calls as alias.<atom>(...), the other calls of alias, and the plain-name calls."""
    atoms_called, others, names = set(), [], set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            f = node.func
            if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id == alias:
                if f.attr in atoms.ATOM_NAMES:
                    atoms_called.add(atoms.ATOM_NAMES[f.attr])
                else:
                    others.append(f.attr)
            elif isinstance(f, ast.Name):
                names.add(f.id)
            elif isinstance(f, ast.Subscript) and isinstance(f.slice, ast.Constant) and f.slice.value == "value":
                atoms_called.add("W10")      # the 'value' function of a dimension that W10 built: a call into W10
    return atoms_called, others, names


def atoms_aliases(tree):
    """The names under which a file imports base.atoms."""
    out = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module == "base":
            out.update(a.asname or a.name for a in node.names if a.name == "atoms")
    return out


def check(folder, readings_path=None, meanings_path=None, gaps_path=None):
    readings_path = readings_path or os.path.join(folder, "readings.py")
    meanings_path = meanings_path or os.path.join(folder, "MEANINGS.tsv")
    gaps_path = gaps_path or os.path.join(folder, "runs", "GAPS.md")
    logic = [p for p in sorted(glob.glob(os.path.join(folder, "*.py"))) if os.path.basename(p) not in NOT_LOGIC]
    problems, lines = [], []
    problems += operator_problems(readings_path)
    for path in logic:
        problems += operator_problems(path)
    meanings = store.read_table(meanings_path)["MEANINGS"]
    with open(readings_path, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    funcs = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    terms = {m[0] for m in meanings}
    named = set()
    for term, built_from, reading, _doc in meanings:
        want = set(built_from.split())
        for token in want:
            if token in terms or token in funcs:
                problems.append("%s: built_from names a meaning: %s" % (term, token))
            elif token not in atoms.ATOM_IDS:
                problems.append("%s: built_from names no atom of the words module: %s" % (term, token))
        named.add(reading)
        if reading not in funcs:
            problems.append("%s: reading %s does not exist in readings.py" % (term, reading))
            continue
        got, others, names = atom_calls(funcs[reading], "A")
        for other in others:
            problems.append("%s: calls A.%s, which is no atom" % (term, other))
        for n in names & set(funcs):
            problems.append("%s: calls another reading: %s" % (term, n))
        if got != want:
            problems.append("%s: calls %s, the row names %s (only calls: %s; only row: %s)" % (
                term, " ".join(sorted(got)), " ".join(sorted(want)), " ".join(sorted(got - want)) or "none", " ".join(sorted(want - got)) or "none"))
        words = ", ".join("%s %s:%d" % (i, atoms.ATOM_IDS[i], atoms.ATOM_LINES[i]) for i in sorted(got))
        lines.append("reading %-14s %-12s calls %s" % (term, reading, words or "nothing"))
    for name in funcs:
        if name not in named:
            problems.append("readings.py: the function %s is named by no row of MEANINGS.tsv" % name)
    for path in logic:
        with open(path, encoding="utf-8") as f:
            logic_tree = ast.parse(f.read())
        for alias in atoms_aliases(logic_tree):
            got, _others, _ = atom_calls(logic_tree, alias)
            if got:
                problems.append("%s calls an atom itself: %s" % (os.path.basename(path), " ".join(sorted(got))))
    gaps = 0
    local_path = os.path.join(folder, "local_readings.py")
    if os.path.exists(gaps_path):
        local = {}
        if os.path.exists(local_path):
            with open(local_path, encoding="utf-8") as f:
                local = {n.name: ast.get_docstring(n) or "" for n in ast.parse(f.read()).body if isinstance(n, ast.FunctionDef)}
        with open(gaps_path, encoding="utf-8") as f:
            for t in f.read().split("\n"):
                if t.startswith("GAP-"):
                    gaps += 1
                    stand_in = t.split("|")[-1].strip()
                    if not local.get(stand_in, "").startswith("GAP"):
                        problems.append("%s: the local function %r is missing or not marked GAP in %s" % (t.split()[0], stand_in, local_path))
    return problems, lines, gaps


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--readings")
    ap.add_argument("--meanings")
    ap.add_argument("--gaps")
    a = ap.parse_args(argv)
    problems, lines, gaps = check(a.folder, a.readings, a.meanings, a.gaps)
    for t in lines:
        print(t)
    for p in problems:
        print("RED", p)
    print("readings %d, problems %d, GAPS %d" % (len(lines), len(problems), gaps))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
