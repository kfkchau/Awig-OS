# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (tests that the decider's readers of a thing's birth, its place and its first row call the one module of births, tools/constitution/births.py, and give the answers they gave before: a differential against the files as they stood, a plain scan written apart, the plants that read red). NON-GOAL: no offensive capability. Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-PM1B - THE DECIDER'S IDENTITY SITES CALL THE BIRTHS MODULE (design/88 [L2], [L3], [L4]; the census's nine decider sites of word 24 in tools/constitution/loop.py, reader.py and region_store.py).

  TestAnswersDoNotMove    each reading that was changed answers as the file it was cut from answered (the three files at the commit named below, read from git, never typed): the root's birth, the names a write's own rows birth and those born below a line, the links among a
                          write's own rows (the answer or the refusal and its text), a reader's first row of each thing, a candidate's names table (a name held twice), the names a growth adds and their places, a region's id.
  TestTheSitesCall        the function of each site holds a call of the births module and no map of births written by hand; the census command (math_census.py) reads the nine as CALL or TIED VIEW over a copy of its table that names the view each site calls (the table's own cells are mgr's).
  TestPlants              PLANT 1 a map of births written again in a reader reads red (the files as they stood read red too); PLANT 2 one wrong rank planted in the module stops the check mode by name over the questions of a decider's record; PLANT 3 a call
                          that is removed (the reader's first_births) moves an answer and the differential reads it.
Each check is a function that asserts; each plant is a change that the same check must refuse. The binding read for tests/suite_classes.py is the decider's path: tools/constitution/loop.py.
"""
import ast
import importlib.util
import os
import random
import re
import subprocess
import sys
import tempfile
import types
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import births as B
from tools.constitution import loop, reader as rd, region_store as rst, scenarios as sc, math_census

lf = loop.line_form
BASE = "90ec115b8"          # the commit at which the three files stood as PART M1B found them (the part's base); read from git, never typed as text
PKG = "tools.constitution"
LOOP_PATH = os.path.join(REPO, "tools", "constitution", "loop.py")
READER_PATH = os.path.join(REPO, "tools", "constitution", "reader.py")
STORE_PATH = os.path.join(REPO, "tools", "constitution", "region_store.py")
SITE_FILES = {"loop": LOOP_PATH, "reader": READER_PATH, "region_store": STORE_PATH}


def source_at_base(name):
    return subprocess.run(["git", "show", "%s:tools/constitution/%s.py" % (BASE, name)], cwd=REPO, capture_output=True, check=True).stdout.decode("utf-8")


def base_module(name):
    """The file as it stood at the base commit, run as a module of the package (its relative imports read the package's own modules)."""
    mod = types.ModuleType("%s._m1b_base_%s" % (PKG, name))
    mod.__file__ = os.path.join(REPO, "tools", "constitution", name + ".py")
    mod.__package__ = PKG
    sys.modules[mod.__name__] = mod
    exec(compile(source_at_base(name), mod.__file__, "exec"), mod.__dict__)
    return mod


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


LOOP0 = base_module("loop")
READER0 = base_module("reader")
STORE0 = base_module("region_store")


def small_record(extra=()):
    """-> (table, lines): the scratch record and the births of a few things; extra: more rows (name form)."""
    rows = sc.scratch_rows()
    rows += [{"actor": sc.CREATOR, "action": sc.CREATE, "object": n} for n in ("CREATE-OP", "CREATE-INFO", "CREATE-RELATIONSHIP", "NS", "EM", "place-a")]
    rows += [{"actor": sc.CREATOR, "action": "CREATE-OP", "object": "op-a"}, {"actor": sc.CREATOR, "action": "CREATE-INFO", "object": "info-b"},
             {"actor": sc.CREATOR, "action": "CREATE-RELATIONSHIP", "object": "info-b", "target": lf.Detailed("place-a", "NS")}]
    rows += list(extra)
    return loop.rs.encode(rows)


def outcome(fn):
    try:
        return ("ok", fn())
    except Exception as e:          # an answer by refusal is an answer: its kind and its text are compared
        return ("raised", type(e).__name__, str(e))


class TestAnswersDoNotMove(unittest.TestCase):
    def test_root_birth(self):
        rng = random.Random(5)
        pool = ["root", "space:root", "x", "y", "root#z.5"]
        for _ in range(200):
            names = [rng.choice(pool) for _ in range(rng.randrange(0, 5))]
            for make in (list, lambda v: dict((n, i + 1) for i, n in enumerate(v)), set, frozenset, lambda v: (n for n in v)):
                self.assertEqual(LOOP0.root_birth(make(names)), loop.root_birth(make(names)), names)

    def test_births_a_write_brings_and_births_below_a_line(self):
        table, lines = small_record()
        old, new = LOOP0.Record(lines, table), loop.Record(lines, table)
        rng = random.Random(9)
        known = list(table.births)[:12] + ["op-a", "info-b"]
        for _ in range(300):
            rows = []
            for _k in range(rng.randrange(0, 5)):
                act = rng.choice(["CREATE-INFO", "CREATE-OP", "CREATE-RELATIONSHIP", "CREATE-ACTOR", "holds", loop.DRAFT])
                rows.append({"action": act, "object": rng.choice(known + ["fresh%d" % rng.randrange(0, 3)])})
            at = rng.choice([None, 1, 3, 20, len(lines), len(lines) + 1, len(lines) + 2])
            for fn in ("own_births", "own_born", "own_stands", "own_founded"):
                a = outcome(lambda: getattr(old, fn)(rows) if fn in ("own_births", "own_founded") else getattr(old, fn)(rows, at))
                b = outcome(lambda: getattr(new, fn)(rows) if fn in ("own_births", "own_founded") else getattr(new, fn)(rows, at))
                self.assertEqual(a, b, (fn, rows, at))
            name = rng.choice(known + ["fresh0"])
            self.assertEqual(old.born_below(name, at), new.born_below(name, at))

    def test_the_links_among_a_writes_own_rows(self):
        table, lines = small_record()
        old, new = LOOP0.Record(lines, table), loop.Record(lines, table)
        rng = random.Random(21)
        known = ["op-a", "info-b", "place-a", "NS", "EM"]
        words = ["NS", "EM", "NSi", "EMi", "other-word"]
        for _ in range(400):
            rows = []
            for _k in range(rng.randrange(1, 4)):
                if rng.random() < 0.5:
                    rows.append({"action": rng.choice(["CREATE-INFO", "CREATE-OP"]), "object": rng.choice(known + ["fresh0", "fresh1"])})
                else:
                    rows.append({"action": "CREATE-RELATIONSHIP", "object": rng.choice(known + ["fresh0", "fresh1"]), "target": lf.Detailed(rng.choice(known + ["fresh0", "fresh1"]), rng.choice(words))})
            at = rng.choice([None, 1, 20, len(lines), len(lines) + 1, len(lines) + 2])
            self.assertEqual(outcome(lambda: old.own_links(rows, at)), outcome(lambda: new.own_links(rows, at)), (rows, at))

    def test_a_readers_first_row_of_each_thing(self):
        table, lines = small_record([{"actor": sc.CREATOR, "action": "CREATE-INFO", "object": "info-b"}, {"actor": sc.CREATOR, "action": "holds", "object": "info-b", "target": "op-a"}])
        a, b = READER0.Record(lines, table), rd.Record(lines, table)
        self.assertEqual(a.first_pos, b.first_pos)
        self.assertEqual(list(a.first_pos), list(b.first_pos))          # the same things in the same order
        plain = {}
        for pos, ln in enumerate(lines, 1):
            row, _t, _x = rd.line_form.decode_line(ln, table)
            act, obj = row["action"], row.get("object")
            name = act.value if isinstance(act, rd.line_form.Detailed) else act
            thing = obj.value if isinstance(obj, rd.line_form.Detailed) else obj
            if isinstance(name, str) and isinstance(thing, str) and isinstance(row.get("actor"), str):
                plain.setdefault(thing, pos)
        self.assertEqual(b.first_pos, plain)          # the plain scan, written apart
        self.assertGreater(len(b.first_pos), 10)

    def test_a_candidates_names_table_and_a_name_held_twice(self):
        rng = random.Random(3)
        for _ in range(300):
            n = rng.randrange(0, 12)
            names = [("z.%d" % (k + 1), rng.choice("abcd") if rng.random() < 0.45 else "n%d" % k) for k in range(n)]
            a, b = READER0.candidate_table(list(names)), rd.candidate_table(iter(names))
            self.assertEqual((a.births, a.names, a.families), (b.births, b.names, b.families), names)
        held = rd.candidate_table([("z.1", "a"), ("z.2", "b"), ("z.3", "a")])
        self.assertEqual(sorted(held.births), ["a", "a#z.3", "b"])          # the second birth of a name is written name#id; the first keeps the name

    def test_the_names_a_growth_adds_and_their_places(self):
        table, lines = small_record()
        rows = [{"actor": sc.CREATOR, "action": "CREATE-INFO", "object": "fresh-1"}, {"actor": sc.CREATOR, "action": "holds", "object": "fresh-2", "target": "fresh-1"},
                {"actor": sc.CREATOR, "action": "holds", "object": "fresh-2", "target": "info-b"}]
        l0, t0 = READER0.extend_lines(lines, table, rows)
        l1, t1 = rd.extend_lines(lines, table, rows)
        self.assertEqual((l0, t0.births), (l1, t1.births))
        self.assertEqual([t1.births[n] for n in ("fresh-1", "fresh-2")], [len(lines) + 1, len(lines) + 2])          # born at the next places, in the rows' order

    def test_a_regions_id(self):
        table, lines = small_record()
        a, b = STORE0.Store(lines, table), rst.Store(lines, table)
        seen = 0
        for rec in list(b.regions.values()):
            self.assertEqual(a.id_of(rec["term"], rec["axis"]), b.id_of(rec["term"], rec["axis"]))
            self.assertEqual(b.id_of(rec["term"], rec["axis"]), rec["id"])
            seen += 1
        self.assertIsNone(b.id_of("no-such-term", "actor"))
        self.assertGreater(seen, 3)


# ---------------------------------------------------------------- the sites call the module
SITES = {          # site id -> (file key, functions the census table names for it, the births function the site calls)
    "S001": ("loop", "root_birth", "born_before"),
    "S004": ("loop", "Record.read_founding", "position"),
    "S006": ("loop", "Record.read_lines_and_classes", "position"),
    "S013": ("loop", "Record.own_links", "born_before"),
    "S014": ("loop", "Record.own_born", "born_before"),
    "S043": ("region_store", "Store.id_of", "position"),
    "S047": ("reader", "Record._life_row|Record.__init__", "first_births"),          # _life_row reads the thing of a row; the births module is called once, in __init__, over the rows' things
    "S061": ("reader", "candidate_table", "first_births"),
    "S062": ("reader", "extend_lines", "first_births"),
}


def qualified(tree):
    out = {}

    def walk(node, prefix):
        for ch in ast.iter_child_nodes(node):
            if isinstance(ch, ast.ClassDef):
                walk(ch, prefix + ch.name + ".")
            elif isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef)):
                out[prefix + ch.name] = ch
                walk(ch, prefix + ch.name + ".")
    walk(tree, "")
    return out


def calls_of_births(fn):
    return sorted({n.func.attr for n in ast.walk(fn) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name) and n.func.value.id == "BR"})


def second_maps(source):
    """The PLANT 1 check: lines of a source that build a map of births by hand (a first-assignment guarded by 'not in', a setdefault of a row place, a first-seen list, a membership test in the names table's births standing for 'is born')."""
    found = []
    lines = source.split("\n")
    for n, ln in enumerate(lines, 1):
        s = ln.strip()
        if re.match(r"^if .*\bnot in (born\w*|birth\w*|first\w*|stood\w*)\b.*:$", s) and "BR." not in s:
            nxt = lines[n].strip() if n < len(lines) else ""
            if re.match(r"^(born\w*|birth\w*|first\w*|stood\w*)\[[^\]]+\] = [a-z]\w*$", nxt):
                found.append((n, s))
        if re.match(r"^(self\.)?(born\w*|birth\w*|first\w*|stood\w*)\.setdefault\([^,]+, [a-z]\w*\)", s):
            found.append((n, s))
        if re.match(r"^key = n if n not in births else", s):
            found.append((n, s))
        if re.match(r"^if o not in out:$", s) and n < len(lines) and lines[n].strip() == "out.append(o)":
            found.append((n, s))
        if re.search(r"births\.get\(o\) == pos\b", s) or re.search(r"\bb is not None and \(at is None or b < at\)", s):
            found.append((n, s))
    return found


class TestTheSitesCall(unittest.TestCase):
    def test_each_site_function_calls_the_births_module(self):
        trees = dict((k, qualified(ast.parse(read(p)))) for k, p in SITE_FILES.items())
        for site, (key, fns, view) in SITES.items():
            got = set()
            for q in fns.split("|"):
                self.assertIn(q, trees[key], (site, q))
                got |= set(calls_of_births(trees[key][q]))
            self.assertIn(view, got, (site, fns, sorted(got)))

    def test_the_sources_hold_no_map_of_births_by_hand(self):
        for key, path in SITE_FILES.items():
            self.assertEqual(second_maps(read(path)), [], key)

    def test_the_census_reads_the_nine_as_call_or_tied_view(self):
        """M0's command over a copy of its table that names, for each of the nine, the one view that its function calls (the table's own cells are mgr's: the decider rows carry no view there today)."""
        with open(math_census.DEFAULT_SITES, encoding="utf-8") as fh:
            lines = fh.read().split("\n")
        cols = None
        out = []
        for ln in lines:
            if not ln.strip() or ln.startswith("#"):
                out.append(ln)
                continue
            cells = ln.split("\t")
            if cols is None:
                cols = cells
                out.append(ln)
                continue
            r = dict(zip(cols, cells))
            if r["site"] in SITES:
                key, fns, view = SITES[r["site"]]
                r["functions"], r["view"] = fns, "tools/constitution/births.py:" + view
                cells = [r[c] for c in cols]
            out.append("\t".join(cells))
        with tempfile.NamedTemporaryFile("w", suffix=".tsv", delete=False, encoding="utf-8") as fh:
            fh.write("\n".join(out))
            path = fh.name
        try:
            rows, red = math_census.census(path, REPO)
        finally:
            os.unlink(path)
        self.assertEqual(red, [])
        got = dict((s["site"], k) for s, k in rows)
        self.assertEqual(sorted(k for s, k in got.items() if s in SITES and k not in ("CALL", "TIED VIEW")), [])
        self.assertEqual(len([s for s in SITES if got[s] in ("CALL", "TIED VIEW")]), 9)
        w24 = [s["site"] for s, k in rows if s["tool_role"] == "decider" and s["formula"] == "W24" and s["file"].rsplit("/", 1)[1] in ("loop.py", "reader.py", "region_store.py")]
        self.assertEqual(sorted(w24), sorted(SITES))          # the nine ARE the W24 sites of the three files: none is left out of this check


class TestPlants(unittest.TestCase):
    def test_plant_1_a_map_of_births_written_again_reads_red(self):
        for key, path in SITE_FILES.items():
            self.assertEqual(second_maps(read(path)), [], key)
        plant = "def extra(rows):\n    born2 = {}\n    for k, p in enumerate(rows):\n        if p not in born2:\n            born2[p] = k\n    return born2\n"
        for key, path in SITE_FILES.items():
            self.assertNotEqual(second_maps(read(path) + "\n" + plant), [], key)
        self.assertNotEqual(second_maps("self.first_pos.setdefault(thing, pos)\n"), [])
        # the detector can fail on the real thing: the three files as they stood hold the hand maps
        for name in ("loop", "reader"):
            self.assertNotEqual(second_maps(source_at_base(name)), [], name)

    def test_plant_2_one_wrong_rank_stops_the_check_mode_by_name_over_a_deciders_record(self):
        table, lines = small_record()
        names = dict(table.names)
        built = B.Births.of_lines(lines[-7:], names)          # a window of the record's last rows: word 24 builds every row of what it is asked about (about a fifth of a second for each)
        words = B.words_module()
        asked = B.tie(built.things, built.acts, 3, words)
        self.assertGreater(asked, 0)          # zero questions asked is red (design/88 I3)
        Real = B.Births

        class WrongRank(Real):
            def __init__(self, *a, **k):
                Real.__init__(self, *a, **k)
                for t in self.rank_of:
                    self.rank_of[t] += 1
                    break

        with mock.patch.object(B, "Births", WrongRank):
            with self.assertRaises(B.BirthsTieStop) as cm:
                B.tie(built.things, built.acts, 3, words)
        self.assertIn("identity of the thing", str(cm.exception))
        self.assertIn("word 24 says", str(cm.exception))

    def test_plant_3_a_removed_call_moves_an_answer_and_the_differential_reads_it(self):
        table, lines = small_record()
        with mock.patch.object(rd.BR, "first_births", lambda things, start=0, extra=(), extra_at=-1: {}):
            self.assertNotEqual(READER0.Record(lines, table).first_pos, rd.Record(lines, table).first_pos)
        with mock.patch.object(loop.BR, "born_before", lambda born, thing, k: False):
            rec = loop.Record(lines, table)
            self.assertNotEqual(LOOP0.Record(lines, table).own_born([{"action": "CREATE-INFO", "object": "op-a"}], None), rec.own_born([{"action": "CREATE-INFO", "object": "op-a"}], None))


if __name__ == "__main__":
    unittest.main()
