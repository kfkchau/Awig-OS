#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · A read-only tool of the measure (PART M0 of design/88): it reads the sites table tools/constitution/MATH-SITES.tsv and the syntax tree of each named tool, and prints for each site whether its function CALLS the formula of tools/constitution/words.py, calls its one TIED VIEW, belongs to a tool whose OUTPUT is tied by a named check (TOOL-ONLY), or is UNTIED. It writes nothing and changes no tool it reads. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""math_census.py - THE MATH CENSUS AS A COMMAND (design/88 B1, plan M0).

    python3 tools/constitution/math_census.py [--sites PATH] [--root DIR] [--quiet]

One line per site: id, tool role, file, function, formula, class. Then the counts of each class for each tool, then one last line
'UNTIED decider=N generator=N'. Output depends on the tree and the table alone (no clock, no order from a dict of unseen keys).

CLASSES (first that holds, per site, over the union of the site's functions):
  CALL       a function of the site calls the site's formula of words.py (an attribute of the words module, or a name imported from it).
  TIED VIEW  a function of the site calls the one named view of that formula (the table's view column, 'module-path:function'), and that view
             is defined in exactly one module.
  TOOL-ONLY  the site's tool role is chain or measure (design/88 [L5]) and the table names its tie check, and that check file exists.
  UNTIED     none of these. A decider or generator site that calls neither is UNTIED; so is a chain or measure site whose tie file is missing.

RED (exit 1): a view function defined by two modules (design/88 I1), or named by the table at two modules.
REFUSED (exit 2): a site naming a file or a function that does not exist, a formula words.py has no function for (a mark W01..W24, C06..C11, or the own name of a top-level function of words.py that no mark names, as tuple_slots: PART MS-1), or a malformed row.

CAPS. A call is found in the function's own syntax tree, nested functions included; a call made one step down, by a helper the function calls, is not followed. A site counts once, by its first formula. The classes are read from the code at --root (default the repository); the table's functions are names, never line numbers.
"""
import ast
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
DEFAULT_SITES = os.path.join(HERE, "MATH-SITES.tsv")
ROLES = ("decider", "chain", "generator", "measure")
CLASSES = ("CALL", "TIED VIEW", "TOOL-ONLY", "UNTIED")
COLS = ("site", "tool_role", "file", "functions", "formula", "other_formulas", "view", "tie", "sure", "census_range")


class Refused(Exception):
    pass


def _parse(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return ast.parse(fh.read(), filename=path)
    except (OSError, SyntaxError) as exc:
        raise Refused("file %s cannot be read as Python: %s" % (path, exc))


def formula_functions(root):
    """-> {'W06': 'line', ...} read from the @word / @construction decorators of words.py at root"""
    tree = _parse(os.path.join(root, "tools/constitution/words.py"))
    out = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            for dec in node.decorator_list:
                if isinstance(dec, ast.Call) and getattr(dec.func, "id", None) in ("word", "construction") and dec.args \
                        and isinstance(dec.args[0], ast.Constant):
                    out[dec.args[0].value] = node.name
    return out


def plain_functions(root):
    """-> {name: name} of the top-level functions of words.py that NO @word or @construction mark names (tuple_slots is one): a sites-table row may name such a function by its own name (PART MS-1)"""
    tree = _parse(os.path.join(root, "tools/constitution/words.py"))
    marked = set(formula_functions(root).values())
    return {n.name: n.name for n in tree.body if isinstance(n, ast.FunctionDef) and n.name not in marked and not n.name.startswith("_")}


def qualified_defs(tree):
    """-> {qualified name: node} for every function, methods as 'Class.method', nested as 'outer.inner'"""
    out = {}

    def walk(node, prefix):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                q = prefix + child.name
                if not isinstance(child, ast.ClassDef):
                    out[q] = child
                walk(child, q + ".")
            else:
                walk(child, prefix)
    walk(tree, "")
    return out


def words_aliases(tree):
    """-> (names bound to the words module, names imported out of words)"""
    mods, names = set(), set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                if a.name.split(".")[-1] == "words":
                    mods.add(a.asname or a.name.split(".")[-1])
        elif isinstance(node, ast.ImportFrom):
            src = (node.module or "").split(".")[-1]
            for a in node.names:
                if a.name == "words":
                    mods.add(a.asname or "words")
                elif src == "words":
                    names.add((a.asname or a.name, a.name))
    return mods, names


def calls_of(node):
    """-> list of (base name or None, attribute or name) for every call under node"""
    out = []
    for n in ast.walk(node):
        if isinstance(n, ast.Call):
            f = n.func
            if isinstance(f, ast.Attribute):
                out.append((f.value.id if isinstance(f.value, ast.Name) else None, f.attr))
            elif isinstance(f, ast.Name):
                out.append((None, f.id))
    return out


def read_sites(path):
    rows = []
    with open(path, encoding="utf-8") as fh:
        lines = [l.rstrip("\n") for l in fh if l.strip() and not l.startswith("#")]
    if not lines or tuple(lines[0].split("\t")) != COLS:
        raise Refused("sites table %s: header is not %s" % (path, "/".join(COLS)))
    for n, l in enumerate(lines[1:], 1):
        cells = l.split("\t")
        if len(cells) != len(COLS):
            raise Refused("sites table row %d: %d cells, %d wanted" % (n, len(cells), len(COLS)))
        r = dict(zip(COLS, cells))
        if r["tool_role"] not in ROLES:
            raise Refused("site %s: tool_role %r is none of %s" % (r["site"], r["tool_role"], "/".join(ROLES)))
        rows.append(r)
    return rows


def view_defs(root, view_specs, scanned_files):
    """-> {view function name: sorted list of module paths that define it} over the view modules and every scanned file"""
    names = {spec.split(":", 1)[1] for spec in view_specs}
    found = {n: set() for n in names}
    for rel in sorted(set(scanned_files) | {spec.split(":", 1)[0] for spec in view_specs}):
        p = os.path.join(root, rel)
        if not os.path.isfile(p):
            continue
        for q, node in qualified_defs(_parse(p)).items():
            if "." not in q and q in names:
                found[q].add(rel)
    return {n: sorted(v) for n, v in found.items()}


def census(sites_path=DEFAULT_SITES, root=REPO):
    """-> (rows, red) where each row is (site dict, class) and red is a list of red lines"""
    ffun = formula_functions(root)
    ffun.update({k: v for k, v in plain_functions(root).items() if k not in ffun})
    sites = read_sites(sites_path)
    trees, defs, al = {}, {}, {}
    for s in sites:
        rel = s["file"]
        if rel not in trees:
            if not os.path.isfile(os.path.join(root, rel)):
                raise Refused("site %s: file %s does not exist" % (s["site"], rel))
            trees[rel] = _parse(os.path.join(root, rel))
            defs[rel] = qualified_defs(trees[rel])
            al[rel] = words_aliases(trees[rel])
    specs = sorted({s["view"] for s in sites if s["view"] != "-"})
    for spec in specs:
        if ":" not in spec:
            raise Refused("view %r is not module-path:function" % spec)
    red = []
    vd = view_defs(root, specs, list(trees)) if specs else {}
    for name, mods in sorted(vd.items()):
        if len(mods) > 1:
            red.append("RED view %s is coded in %d modules (%s): one module for each view (design/88 I1)" % (name, len(mods), ", ".join(mods)))
    by_name = {}
    for spec in specs:
        m, f = spec.split(":", 1)
        by_name.setdefault(f, set()).add(m)
    for f, ms in sorted(by_name.items()):
        if len(ms) > 1:
            red.append("RED view %s is named at %d modules in the table (%s)" % (f, len(ms), ", ".join(sorted(ms))))
    out = []
    for s in sites:
        rel, fid = s["file"], s["formula"]
        if fid not in ffun:
            raise Refused("site %s: formula %s has no function in words.py" % (s["site"], fid))
        fns = [x for x in s["functions"].split("|") if x]
        if not fns:
            raise Refused("site %s: no function named" % s["site"])
        calls = []
        for q in fns:
            if q not in defs[rel]:
                raise Refused("site %s: function %s does not exist in %s" % (s["site"], q, rel))
            calls += calls_of(defs[rel][q])
        mods, names = al[rel]
        target = ffun[fid]
        is_call = any((b in mods and a == target) for b, a in calls) or any((b is None and a == local and orig == target) for local, orig in names for b, a in calls)
        cls = "UNTIED"
        if is_call:
            cls = "CALL"
        elif s["view"] != "-":
            vmod, vfn = s["view"].split(":", 1)
            if len(vd.get(vfn, [])) == 1 and any(a == vfn for b, a in calls):
                cls = "TIED VIEW"
        if cls == "UNTIED" and s["tool_role"] in ("chain", "measure") and s["tie"] != "-" and os.path.isfile(os.path.join(root, s["tie"])):
            cls = "TOOL-ONLY"
        out.append((s, cls))
    return out, red


def render(rows, red):
    lines = []
    for s, cls in rows:
        lines.append("%s\t%s\t%s\t%s\t%s\t%s" % (s["site"], s["tool_role"], s["file"], s["functions"], s["formula"], cls))
    lines.append("")
    lines.append("COUNTS PER TOOL (file: " + " / ".join(CLASSES) + ")")
    files = sorted({s["file"] for s, _ in rows})
    for f in files:
        c = [sum(1 for s, k in rows if s["file"] == f and k == cl) for cl in CLASSES]
        lines.append("%s: %d / %d / %d / %d (sites %d)" % (f, c[0], c[1], c[2], c[3], sum(c)))
    lines.append("COUNTS PER ROLE (role: " + " / ".join(CLASSES) + ")")
    for r in ROLES:
        c = [sum(1 for s, k in rows if s["tool_role"] == r and k == cl) for cl in CLASSES]
        lines.append("%s: %d / %d / %d / %d (sites %d)" % (r, c[0], c[1], c[2], c[3], sum(c)))
    tot = [sum(1 for _, k in rows if k == cl) for cl in CLASSES]
    lines.append("ALL: %d / %d / %d / %d (sites %d)" % (tot[0], tot[1], tot[2], tot[3], sum(tot)))
    lines.extend(red)
    u = lambda r: sum(1 for s, k in rows if s["tool_role"] == r and k == "UNTIED")
    lines.append("UNTIED decider=%d generator=%d" % (u("decider"), u("generator")))
    return "\n".join(lines) + "\n"


def main(argv):
    sites, root = DEFAULT_SITES, REPO
    i = 0
    while i < len(argv):
        if argv[i] == "--sites":
            sites = argv[i + 1]
            i += 2
        elif argv[i] == "--root":
            root = argv[i + 1]
            i += 2
        else:
            print("usage: math_census.py [--sites PATH] [--root DIR]", file=sys.stderr)
            return 2
    try:
        rows, red = census(sites, root)
    except Refused as exc:
        print("REFUSED: %s" % exc)
        return 2
    sys.stdout.write(render(rows, red))
    return 1 if red else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
