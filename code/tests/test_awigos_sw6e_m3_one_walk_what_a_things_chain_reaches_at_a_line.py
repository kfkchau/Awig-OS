# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (tests that what a thing's chain reaches is ONE walk, the view of word 13's Nested, in tools/constitution/region_store.py, and that the loop, the reader, the store and the generator call it). NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""AWIG-SW6E-PM3 - ONE WALK: WHAT A THING'S CHAIN REACHES AT A LINE IS THE VIEW OF WORD 13's NESTED (design/88 [L2], [L3], [L4], I1, I3, B2).

  TestTheViewAnswers      the one walk (region_store.chain_reach) answers as the hand walk it replaced (the loop's worklist closure, written out here for the comparison), up and down, a diamond once, a ring without looping, the starts included; the loop's placed-in and
                          chain, the store's closure, the reader's union of views and the generator's things under a world answer as the files at the base commit answered (read from git, never typed).
  TestTheSitesCall        the function of each walk site holds a call of the view and no worklist or fixed point of its own (the base files read red by the same detector); the second definition is gone; the census command (math_census.py) reads the walk sites as TIED VIEW over a
                          copy of its table that names the view.
  TestTheCheckMode        in check mode every question put to the walk is asked of words.world and the answers are equal (over random small records, the count printed); a ring is refused by the formula and counted apart; zero questions is red.
  TestPlants              PLANT 1 a second walk beside the one reads red (the census, I1); PLANT 2 one wrong answer planted in the walk (a thing that is not reached; a reached thing left out) stops the check mode by name; PLANT 3 a check mode that asks nothing reads red.
Each check is a function that asserts; each plant is a change that the same check must refuse. The binding read for tests/suite_classes.py is the decider's path: tools/constitution/loop.py.
"""
import ast
import importlib.util
import os
import subprocess
import sys
import tempfile
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import loop, reader as rd, region_store as rst, rules_as_regions as rar, scenarios as sc, math_census

PKG = "tools.constitution"
BASE = "726b796ff"          # the commit at which the four files stood as PART M3 found them (the part's base); read from git, never typed as text
VIEW = "tools/constitution/region_store.py:chain_reach"
CON = os.path.join(REPO, "tools", "constitution")
PATHS = dict((n, os.path.join(CON, n + ".py")) for n in ("loop", "reader", "region_store", "rules_as_regions"))
# the function of each walk site (the census table's own names) and the file it stands in
WALK_FUNCTIONS = {"loop": ("Record.walk",), "reader": ("union_walk",), "region_store": ("closure_by_walk",), "rules_as_regions": ("Links.under",)}
WALK_SITES = ("S010", "S011", "S012", "S040", "S054", "S123")          # the sites of the census table that are a walk, read by function (A0-census.txt of this part)
SITES_TABLE = os.path.join(CON, "MATH-SITES.tsv")
OUR_FILES = tuple("tools/constitution/%s.py" % n for n in ("loop", "reader", "region_store", "rules_as_regions", "region_query"))


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def source_at_base(name):
    return subprocess.run(["git", "show", "%s:tools/constitution/%s.py" % (BASE, name)], cwd=REPO, capture_output=True, check=True).stdout.decode("utf-8")


def base_module(name):
    """The file as it stood at the base commit, run as a module of the package (its relative imports read the package's own modules)."""
    mod = types.ModuleType("%s._m3_base_%s" % (PKG, name))
    mod.__file__ = os.path.join(CON, name + ".py")
    mod.__package__ = PKG
    sys.modules[mod.__name__] = mod
    exec(compile(source_at_base(name), mod.__file__, "exec"), mod.__dict__)
    return mod


def hand_walk(starts, step):
    """The loop's walk as it stood, written out for the comparison: a worklist closure."""
    reach, todo = set(starts), list(starts)
    while todo:
        y = todo.pop()
        for t in step(y):
            if t not in reach:
                reach.add(t)
                todo.append(t)
    return reach


def defs_of(tree):
    out = {}

    def walk(node, prefix):
        for c in ast.iter_child_nodes(node):
            if isinstance(c, (ast.FunctionDef, ast.ClassDef)):
                q = prefix + c.name
                if isinstance(c, ast.FunctionDef):
                    out[q] = c
                walk(c, q + ".")
            else:
                walk(c, prefix)
    walk(tree, "")
    return out


def hand_closures(src, qualified):
    """The walk functions among `qualified` (qualified names) that hold a worklist closure of their own (a while loop that pops) or a recursion that keeps a path, and the second definitions by fixed point: -> sorted list of names."""
    tree = ast.parse(src)
    defs = defs_of(tree)
    bad = []
    for q in qualified:
        node = defs.get(q)
        if node is None:
            continue
        pops = any(isinstance(n, ast.While) for n in ast.walk(node)) or any(isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "pop" for n in ast.walk(node))
        selfcall = any(isinstance(f, ast.FunctionDef) and any(isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == f.name for n in ast.walk(f)) for f in ast.walk(node))          # a function, or one nested in it, that calls itself
        if pops or selfcall:
            bad.append(q)
    for q, node in defs.items():
        if node.name == "closure_by_fixpoint":
            bad.append(q)
    return sorted(set(bad))


def calls_the_view(src, qualified):
    defs = defs_of(ast.parse(src))
    for q in qualified:
        if q not in defs:
            return False
        if not any(isinstance(n, ast.Call) and getattr(n.func, "attr", getattr(n.func, "id", None)) == "chain_reach" for n in ast.walk(defs[q])):
            return False
    return True


def table_with_view(dst_dir, view=VIEW, drop=("S041",)):
    """A copy of the sites table that names the view for the walk sites (the table's own cells are mgr's); the row of the function that is gone (S041) left out."""
    with open(SITES_TABLE, encoding="utf-8") as fh:
        lines = fh.read().split("\n")
    out = []
    head = None
    for ln in lines:
        if not ln.strip() or ln.startswith("#"):
            out.append(ln)
            continue
        cells = ln.split("\t")
        if head is None:
            head = cells
            out.append(ln)
            continue
        if cells[0] in drop or cells[head.index("file")] not in OUR_FILES:
            continue
        if cells[0] in WALK_SITES:
            cells[head.index("view")] = view
        if cells[0] == "S054":
            cells[head.index("functions")] = "union_walk"          # the nested function union_walk.walk is gone: the table's cell names the function that stands
        if cells[0] in ("S011", "S012"):
            cells[head.index("functions")] += "|Record.walk"          # the census follows no call one step down through a helper (its cap): chain and placed_in call Record.walk, which calls the view; the cell names both
        out.append("\t".join(cells))
    p = os.path.join(dst_dir, "MATH-SITES-WITH-THE-WALK-VIEW-CELLS.tsv")
    with open(p, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out))
    return p


def classes(table, root=REPO):
    rows, red = math_census.census(table, root)
    return dict((s["site"], c) for s, c in rows), red


def load_planted(src, tag):
    """A scratch copy of region_store.py with its text changed, imported as a module of the package (its relative imports read the package's own modules)."""
    d = tempfile.mkdtemp(prefix="m3plant")
    p = os.path.join(d, "region_store_%s.py" % tag)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(src)
    spec = importlib.util.spec_from_file_location("%s.region_store_m3_%s" % (PKG, tag), p)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


class TestTheViewAnswers(unittest.TestCase):
    def test_the_walk_equals_the_hand_walk_on_random_graphs_up_and_down(self):
        state = [12345]

        def rnd(n):
            state[0] = (state[0] * 48271) % 2147483647
            return state[0] % n
        for _ in range(300):
            n = 1 + rnd(9)
            up = {}
            for i in range(n):
                for j in range(n):
                    if i != j and rnd(100) < 22:
                        up.setdefault("t%d" % i, []).append("t%d" % j)          # rings are allowed: the walk never loops
            starts = ["t%d" % rnd(n) for _ in range(1 + rnd(2))]
            self.assertEqual(rst.chain_reach(starts, lambda y: up.get(y, ())), hand_walk(starts, lambda y: up.get(y, ())), (starts, up))
            kids = {}
            for a, bs in up.items():
                for b in bs:
                    kids.setdefault(b, []).append(a)
            self.assertEqual(rst.chain_reach(starts, lambda y: kids.get(y, ()), down=True), hand_walk(starts, lambda y: kids.get(y, ())), (starts, kids))

    def test_the_starts_are_in_the_answer_a_diamond_is_read_once_and_a_ring_does_not_loop(self):
        up = {"a": ["b", "c"], "b": ["d"], "c": ["d"], "d": []}
        self.assertEqual(rst.chain_reach(["a"], lambda y: up.get(y, ())), {"a", "b", "c", "d"})
        self.assertEqual(rst.chain_reach(["d"], lambda y: up.get(y, ())), {"d"})
        self.assertEqual(rst.chain_reach([], lambda y: up.get(y, ())), set())
        ring = {"a": ["b"], "b": ["c"], "c": ["a"]}
        self.assertEqual(rst.chain_reach(["a"], lambda y: ring.get(y, ())), {"a", "b", "c"})
        via = {}
        rst.chain_reach(["a"], lambda y: up.get(y, ()), via=via)
        self.assertEqual(sorted(via), ["b", "c", "d"])          # the things reached beyond the starts, each by the thing that first reached it

    def test_the_closure_of_a_term_is_the_walks_and_the_second_definition_is_gone(self):
        terms = [("W01", "a", "1", ""), ("W02", "b", "1", ""), ("W03", "c", "1", ""), ("W04", "d", "1", "")]
        links = [{"child": "W02", "word": "EM", "parent": "W01", "axis": "STANDS-ON", "n": 0}, {"child": "W03", "word": "EM", "parent": "W02", "axis": "STANDS-ON", "n": 0},
                 {"child": "W04", "word": "EM", "parent": "W01", "axis": "STANDS-ON", "n": 0}]
        self.assertEqual(rst.closure_by_walk(terms, links, "STANDS-ON"), {"W01": ["W01", "W02", "W03", "W04"], "W02": ["W02", "W03"], "W03": ["W03"], "W04": ["W04"]})
        self.assertFalse(hasattr(rst, "closure_by_fixpoint"))

    def test_the_loops_placed_in_and_chain_answer_as_they_did_at_the_base(self):
        old = base_module("loop")
        rows = sc.scratch_rows()
        rows += [{"actor": sc.CREATOR, "action": sc.CREATE, "object": n} for n in ("CREATE-INFO", "CREATE-RELATIONSHIP", "NS", "EM")]
        rows += [{"actor": sc.CREATOR, "action": "CREATE-INFO", "object": n} for n in ("a", "b", "c", "d", "e")]
        links = [("a", "NS", "b"), ("b", "EM", "c"), ("a", "NS", "d"), ("d", "NS", "c"), ("e", "EM", "e2")]
        for child, word, parent in links[:4]:
            rows.append({"actor": sc.CREATOR, "action": "CREATE-RELATIONSHIP", "object": child, "target": loop.line_form.Detailed(parent, word)})
        table, lines = loop.rs.encode(rows)
        a, b = old.Record(lines, table), loop.Record(lines, table)
        n = 0
        for thing in ("a", "b", "c", "d", "e"):
            for at in (None, 1, len(lines) // 2, len(lines), len(lines) + 1):
                for own in ((), (("e", "a"),), (("c", "e"), ("b", "e"))):
                    self.assertEqual(a.placed_in(thing, own, at), b.placed_in(thing, own, at), (thing, at, own))
                    for axis in (None, "object", "actor"):
                        self.assertEqual(a.chain(thing, axis, own, at), b.chain(thing, axis, own, at), (thing, axis, at, own))
                    n += 1
        self.assertEqual(b.placed_in("a"), frozenset(["b", "c", "d"]))          # a lies in b and d, and through them in c: nesting is transitive
        self.assertGreater(n, 40)

    def test_the_readers_union_of_views_refuses_as_it_did_and_a_diamond_is_no_cycle(self):
        def rec(raw):
            return types.SimpleNamespace(raw=dict((k, {"kind": v[0], "unions": v[1]}) for k, v in raw.items()))
        union_walk = rd.union_walk
        union_walk(rec({"D": ("filter", ["L", "R"]), "L": ("filter", ["S"]), "R": ("filter", ["S"]), "S": ("filter", [])}), "D", ["L", "R"])          # a diamond
        for raw, name in (({"A": ("filter", ["B"]), "B": ("filter", ["A"])}, "A"), ({"A": ("filter", ["A"])}, "A"), ({"A": ("filter", ["B"]), "B": ("filter", ["C"]), "C": ("filter", ["A"])}, "B"),
                          ({"R": ("filter", ["B"]), "B": ("filter", ["C"]), "C": ("filter", ["B"])}, "R")):          # a ring through the view, through itself, of three, and one below the view
            with self.assertRaises(rd.ViewRefused) as cm:
                union_walk(rec(raw), name, raw[name][1])
            self.assertEqual(cm.exception.name, rd.UNION_CYCLE, raw)
            self.assertIn("already on the path", str(cm.exception))
        with self.assertRaises(rd.ViewRefused) as cm:
            union_walk(rec({"A": ("filter", ["NOPE"])}), "A", ["NOPE"])
        self.assertEqual((cm.exception.name, cm.exception.listing), (rd.NO_SUCH_VIEW, ["NOPE"]))
        with self.assertRaises(rd.ViewRefused) as cm:
            union_walk(rec({"A": ("filter", ["T"]), "T": ("table", [])}), "A", ["T"])
        self.assertEqual(cm.exception.name, rd.UNION_NO_ROWS)
        old = base_module("reader")
        for raw, name in (({"A": ("filter", ["B"]), "B": ("filter", ["A"])}, "A"), ({"A": ("filter", ["B", "C"]), "B": ("filter", []), "C": ("filter", ["B"])}, "A"), ({"A": ("filter", ["Z"])}, "A")):
            def run(fn):
                try:
                    fn(rec(raw), name, raw[name][1])
                    return "ok"
                except Exception as e:
                    return (type(e).__name__, e.name)
            self.assertEqual(run(old.union_walk), run(union_walk), raw)

    def test_the_generators_things_under_a_world_are_the_old_scans(self):
        old = base_module("rules_as_regions")
        nest = {"a": ["w1"], "b": ["w1", "w2"], "w1": ["root"], "w2": ["root"], "c": ["a"], "z": ["z2"], "z2": ["z"]}          # a ring z, z2 is inside the table: the walk does not loop
        new_l, old_l = rar.Links(dict((k, list(v)) for k, v in nest.items())), old.Links(dict((k, list(v)) for k, v in nest.items()))
        for world in ("root", "w1", "w2", "a", "c", "z", "none"):
            self.assertEqual(new_l.under(world), old_l.under(world), world)
        self.assertEqual(new_l.under("root"), frozenset(["a", "b", "w1", "w2", "c"]))
        new_l.add(rar.NESTING_LINK, "q", "w2")          # a link added later reaches the next question
        self.assertIn("q", new_l.under("root"))
        self.assertNotIn("q", old_l.under("root"))


class TestTheSitesCall(unittest.TestCase):
    def test_each_walk_function_calls_the_view_and_holds_no_walk_of_its_own(self):
        for key, path in PATHS.items():
            src = read(path)
            qualified = WALK_FUNCTIONS[key]
            self.assertTrue(calls_the_view(src, qualified), key)
            self.assertEqual(hand_closures(src, qualified), [], key)
        # the detector can fail on the real thing: the files as they stood hold the hand walks (the generator called region_query.scan_below, which is no code of its own)
        for key in ("loop", "reader", "region_store"):
            self.assertNotEqual(hand_closures(source_at_base(key), WALK_FUNCTIONS[key]), [], key)
        self.assertFalse(calls_the_view(source_at_base("loop"), WALK_FUNCTIONS["loop"]))
        self.assertIn("scan_below", source_at_base("rules_as_regions"))

    def test_the_view_is_defined_once_in_the_store(self):
        found = []
        for fn in sorted(os.listdir(CON)):
            if fn.endswith(".py") and "def chain_reach(" in read(os.path.join(CON, fn)):
                found.append(fn)
        self.assertEqual(found, ["region_store.py"])

    def test_the_census_reads_the_walk_sites_as_tied_view(self):
        with tempfile.TemporaryDirectory() as d:
            got, red = classes(table_with_view(d))
        self.assertEqual(red, [])
        for site in WALK_SITES:
            self.assertEqual(got[site], "TIED VIEW", site)
        # the three sites the census put under W13 that hold no walk (read by function) stay as they are: listed for the table's owner, not forced
        for site in ("S027", "S051", "S060"):
            self.assertEqual(got[site], "UNTIED", site)

    def test_the_second_definitions_row_names_a_function_that_is_gone(self):
        with tempfile.TemporaryDirectory() as d:
            path = table_with_view(d, drop=())
            with open(path) as fh:
                lines = fh.read().rstrip("\n").split("\n")
            row = next(l for l in lines if l.startswith("S040\t")).split("\t")
            row[0], row[3] = "S9999", "closure_by_fixpoint"            # a row that names a function no module holds any more
            with open(path, "w") as fh:
                fh.write("\n".join(lines + ["\t".join(row)]) + "\n")
            with self.assertRaises(math_census.Refused):
                classes(path)


class TestTheCheckMode(unittest.TestCase):
    def tearDown(self):
        rst.tie_off()

    def test_over_random_small_records_every_answer_is_equal_and_the_count_is_printed(self):
        ok, rep = rst.walk_check(24, 1)
        self.assertTrue(ok, rep)
        self.assertIn("TIE W13 (region_store.chain_reach, words.world)", rep[0])
        self.assertIn("0 differences", rep[0])
        self.assertIn("every answer of the walk equal to word 13's", rep[-1])
        counts = rst.CHECK
        self.assertIsNone(counts)          # walk_check puts the caller's own check mode back
        ok2, rep2 = rst.walk_check(24, 2)
        self.assertTrue(ok2, rep2)
        self.assertNotEqual(rep[0], rep2[0])          # another seed asks other questions

    def test_a_ring_is_refused_by_the_formula_and_counted_apart(self):
        rst.tie_on()
        ring = {"a": ["b"], "b": ["a"]}
        rst.chain_reach(["a"], lambda y: ring.get(y, ()))
        self.assertEqual((rst.CHECK["refused"], rst.CHECK["broken"], rst.CHECK["asked"]), (1, 0, 1))
        line = {"a": ["b"], "b": ["c"]}
        rst.chain_reach(["a"], lambda y: line.get(y, ()))
        self.assertEqual((rst.CHECK["refused"], rst.CHECK["broken"], rst.CHECK["asked"], rst.CHECK["put"]), (1, 0, 2, 2))
        rst.chain_reach(["a"], lambda y: line.get(y, ()))          # the same question again is put to the view and not asked again
        self.assertEqual((rst.CHECK["asked"], rst.CHECK["put"]), (2, 3))

    def test_a_step_from_a_thing_to_itself_is_left_out_of_the_question_and_counted(self):
        rst.tie_on()
        own = {"a": ["a", "b"], "b": ["b"]}          # a set that lists itself: the walk reads it as a thing already reached
        self.assertEqual(rst.chain_reach(["a"], lambda y: own.get(y, ())), {"a", "b"})
        self.assertEqual((rst.CHECK["asked"], rst.CHECK["refused"], rst.CHECK["selfsteps"], rst.CHECK["broken"]), (1, 0, 2, 0))

    def test_the_loop_and_the_generator_put_their_questions_to_the_formula_in_check_mode(self):
        rst.tie_on()
        rows = sc.scratch_rows() + [{"actor": sc.CREATOR, "action": sc.CREATE, "object": n} for n in ("CREATE-INFO", "CREATE-RELATIONSHIP", "NS")]
        rows += [{"actor": sc.CREATOR, "action": "CREATE-INFO", "object": n} for n in ("a", "b", "c")]
        rows += [{"actor": sc.CREATOR, "action": "CREATE-RELATIONSHIP", "object": "a", "target": loop.line_form.Detailed("b", "NS")},
                 {"actor": sc.CREATOR, "action": "CREATE-RELATIONSHIP", "object": "b", "target": loop.line_form.Detailed("c", "NS")}]
        table, lines = loop.rs.encode(rows)
        self.assertEqual(loop.Record(lines, table).placed_in("a"), frozenset(["b", "c"]))
        self.assertEqual(rar.Links({"x": ["y"], "y": ["z"]}).under("z"), frozenset(["x", "y"]))
        self.assertGreaterEqual(rst.CHECK["asked"], 2)
        self.assertEqual(rst.CHECK["broken"], 0)

    def test_the_stores_own_checks_ask_the_tie_and_print_its_count(self):
        terms = [("W01", "a", "1", "given"), ("W02", "b", "1", "W01"), ("W03", "c", "1", "W01 W02")]
        nest = []
        links = rst.vw.all_links(terms, nest)
        closures, tie = rst._tied_closures(terms, links)
        self.assertGreater(tie["asked"], 0)
        self.assertEqual(tie["broken"], 0)
        self.assertEqual(closures["STANDS-ON"]["W01"], ["W01", "W02", "W03"])
        self.assertIsNone(rst.CHECK)          # the caller's check mode (off) is put back


class TestPlants(unittest.TestCase):
    def tearDown(self):
        rst.tie_off()

    def test_plant_1_a_second_walk_beside_the_one_reads_red(self):
        src = read(PATHS["reader"]) + "\n\ndef chain_reach(starts, step):\n    reach, todo = set(starts), list(starts)\n    while todo:\n        y = todo.pop()\n        for t in step(y):\n            if t not in reach:\n                reach.add(t)\n                todo.append(t)\n    return reach\n"
        self.assertNotEqual(hand_closures(src, ["chain_reach"]), [])          # the detector reads the planted walk
        with tempfile.TemporaryDirectory() as d:
            root = os.path.join(d, "root")
            os.makedirs(os.path.join(root, "tools", "constitution"))
            for fn in os.listdir(CON):
                if fn.endswith((".py", ".tsv")):
                    with open(os.path.join(CON, fn), "rb") as fh, open(os.path.join(root, "tools", "constitution", fn), "wb") as out:
                        out.write(fh.read())
            table = table_with_view(d)
            got, red = classes(table, root)
            self.assertEqual(red, [])
            with open(os.path.join(root, "tools", "constitution", "reader.py"), "w", encoding="utf-8") as fh:
                fh.write(src)
            got, red = classes(table, root)
            self.assertTrue(any("chain_reach is coded in 2 modules" in x for x in red), red)          # design/88 I1: one module for each view
            self.assertEqual(math_census.main(["--sites", table, "--root", root]), 1)
        # the files as they stood read red by the census too: the loop's walk is no call of the view
        with tempfile.TemporaryDirectory() as d:
            root = os.path.join(d, "root")
            os.makedirs(os.path.join(root, "tools", "constitution"))
            for fn in os.listdir(CON):
                if fn.endswith((".py", ".tsv")):
                    with open(os.path.join(CON, fn), "rb") as fh, open(os.path.join(root, "tools", "constitution", fn), "wb") as out:
                        out.write(fh.read())
            for key in ("loop", "reader", "rules_as_regions"):
                with open(os.path.join(root, "tools", "constitution", key + ".py"), "w", encoding="utf-8") as fh:
                    fh.write(source_at_base(key))
            got, red = classes(table_with_view(d), root)
            for site in ("S010", "S011", "S012", "S054", "S123"):
                self.assertEqual(got[site], "UNTIED", site)

    def test_plant_2_a_wrong_answer_in_the_walk_stops_the_check_mode_by_name(self):
        src = read(PATHS["region_store"])
        want = "    if taken is not None:\n        _tie_walk(starts, taken, reach, down)\n    return reach\n"
        self.assertEqual(src.count(want), 1)
        ghost = load_planted(src.replace(want, "    reach.add(\"t-not-reached\")\n" + want), "ghost")
        ok, rep = ghost.walk_check(24, 1)
        self.assertFalse(ok)
        self.assertTrue(any("STOPPED BY NAME" in x and "TIE BROKEN W13" in x for x in rep), rep)
        with self.assertRaises(ghost.WalkTieBroken) as cm:
            ghost.tie_on()
            ghost.chain_reach(["a"], lambda y: {"a": ["b"]}.get(y, ()))
        self.assertEqual(cm.exception.name, "W13")
        # a reached thing left out of the answer
        left = load_planted(src.replace(want, "    if len(reach) > len(set(starts)):\n        reach.discard(sorted(reach - set(starts))[0])\n" + want), "left")
        ok, rep = left.walk_check(24, 1)
        self.assertFalse(ok)
        self.assertTrue(any("STOPPED BY NAME" in x for x in rep), rep)
        # control: the unchanged copy is green
        same = load_planted(src, "same")
        ok, rep = same.walk_check(24, 1)
        self.assertTrue(ok, rep)

    def test_plant_3_a_check_mode_that_asked_no_question_is_red(self):
        ok, rep = rst.walk_check(0, 1)
        self.assertFalse(ok)
        self.assertIn("RED", rep[-1])


if __name__ == "__main__":
    unittest.main()
