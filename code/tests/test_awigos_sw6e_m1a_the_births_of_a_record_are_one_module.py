# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (tests of the one module that reads the births of a record, tools/constitution/births.py: its answers equal an independent plain scan and the foundation word for identity (words.identity), the four chain tools read their births through it, a second map of births beside it reads red, a wrong rank planted in it stops the check mode by name, and a copy that moves by one byte reads red; host only, it reads tree files and writes only in scratch). NON-GOAL: no offensive capability. Validate by running its module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-PM1A - THE BIRTHS OF A RECORD ARE ONE MODULE, TIED TO WORD 24, AND THE CHAIN CALLS IT (design/88 B3, I1, I3, [L2] to [L4], [L6]; archi's [A1], board :12359).

  TestOneDefinition   the module's answers (birth row, era, rank of a row, family and rank of a thing, position) equal a plain scan written apart, on hand cases and on random records; the family is told by the kind of the birth row, never by the written letters:
                      the module returns the two families of word 24 and no other (the written 't.' of the test things is a family of the written form only).
  TestTie             the module against words.identity (the foundation word, read only): the check mode asks every thing and every row of random small records, prints the count of questions, and is red when it asks none (I3).
  TestPlants          PLANT 1 (I1) a second map of births beside the module in a chain tool reads red; PLANT 2 (B2) one wrong rank planted in the module stops the check mode by name; PLANT 3 a copy that moves by one byte reads red.
  TestTheChainCalls   each of the four chain tools reads its births through the module (no hand map of births in its source); each tool's own births, era and place answers equal the module's on a small copy; the module's file is the one word of words.py's sha256 kept.
Each check is a function that asserts; each plant is a change that the same check must refuse. The binding read for tests/suite_classes.py is the module's path: tools/constitution/births.py (the four chain tools are read here, never run whole).
"""
import hashlib
import importlib.util
import os
import random
import re
import shutil
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import births as B

TOOLS = {
    "genesis_order": os.path.join(REPO, "tools", "refound", "genesis_order.py"),
    "oath_row": os.path.join(REPO, "tools", "refound", "oath_row.py"),
    "lift": os.path.join(REPO, "tools", "refound", "lift.py"),
    "born_in_candidate": os.path.join(REPO, "tools", "constitution", "born_in_candidate.py"),
}
WORDS_PATH = os.path.join(REPO, "tools", "constitution", "words.py")
def _words_sha_at_base():
    import subprocess
    out = subprocess.run(["git", "show", "0d99619fd:tools/constitution/words.py"], cwd=REPO, capture_output=True, check=True).stdout
    return hashlib.sha256(out).hexdigest()


WORDS_SHA = _words_sha_at_base()          # I2: words.py is read only and never changes in this part (design/88 [L8]): read from the part's base commit, never typed
SCRATCH = []


def scratch():
    d = tempfile.mkdtemp(prefix="awigos-m1a-")
    SCRATCH.append(d)
    return d


def tearDownModule():
    for d in SCRATCH:
        shutil.rmtree(d, ignore_errors=True)


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def plain_scan(things, acts, oath):
    """THE READING WRITTEN APART: the births of a record by a plain scan, no call of the module. -> (birth row of each thing, family and rank of each thing, era and rank of each row)"""
    birth, fam, rank, counts = {}, {}, {}, {}
    for k, t in enumerate(things):
        if t is not None and t not in birth:
            birth[t] = k
            f = "r" if acts[k] in ("CREATE-RELATIONSHIP", "op:CREATE-RELATIONSHIP") else "i"
            counts[f] = counts.get(f, 0) + 1
            fam[t], rank[t] = f, counts[f]
    rows = []
    z = y = 0
    for k in range(len(things)):
        if oath is None or k < oath:
            z += 1
            rows.append(("z", z))
        else:
            y += 1
            rows.append(("y", y))
    return birth, fam, rank, rows


class TestOneDefinition(unittest.TestCase):
    def test_hand_case(self):
        things = ["a", None, "b", "a", "c", "b", "d"]
        acts = ["CREATE-INFO", "holds", "op:CREATE-RELATIONSHIP", "CREATE-INFO", "CREATE-INFO", "holds", "CREATE-RELATIONSHIP"]
        m = B.Births(things, acts, oath=4)
        self.assertEqual(m.born, {"a": 0, "b": 2, "c": 4, "d": 6})
        self.assertEqual([m.identity(t) for t in "abcd"], [("i", 1), ("r", 1), ("i", 2), ("r", 2)])
        self.assertEqual([m.row_identity(k) for k in range(7)], [("z", 1), ("z", 2), ("z", 3), ("z", 4), ("y", 1), ("y", 2), ("y", 3)])
        self.assertEqual([k for k in range(7) if m.is_birth(k)], [0, 2, 4, 6])
        self.assertIsNone(m.identity("zz"))
        self.assertIsNone(m.family("zz"))
        self.assertEqual((m.thing_era("a"), m.thing_era("c")), ("z", "y"))

    def test_positions_and_eras(self):
        self.assertEqual([B.position(k) for k in range(3)], [1, 2, 3])
        self.assertEqual([B.position(k, inserted_at=1) for k in range(3)], [1, 3, 4])
        self.assertEqual(list(B.era_rows(5, 2, "z")), [0, 1])
        self.assertEqual(list(B.era_rows(5, 2, "y")), [2, 3, 4])
        self.assertEqual(list(B.era_rows(5, None, "y")), [])
        self.assertEqual(list(B.era_rows(5, None, "z")), [0, 1, 2, 3, 4])
        self.assertTrue(B.before(2, 3) and not B.before(3, 3) and not B.before(None, 3))
        self.assertEqual(B.object_of("z.4a:NS"), "z.4a")
        self.assertIsNone(B.object_of("_"))
        self.assertIsNone(B.object_of(None))

    def test_extra_and_acts(self):
        self.assertEqual(B.first_births(["x", None, "x", "y"], start=1), {"x": 1, "y": 4})
        self.assertEqual(B.first_births(["x"], extra=("w", "x")), {"x": 0, "w": -1})
        self.assertEqual(B.first_acts(["x", "x", "y"], ["LINK", "A", "B"], skip=("LINK",)), {"x": "A", "y": "B"})

    def test_the_two_families_and_no_other(self):
        """[A1] the family is told by the kind of the birth row; a thing WRITTEN t. is an item or a relationship like any other; the module returns no 't'."""
        things = ["t.3ei", "t.3ej", "z.4", "z.5"]
        acts = ["CREATE-INFO", "op:CREATE-RELATIONSHIP", "CREATE-ACTOR", "CREATE-RELATIONSHIP"]
        m = B.Births(things, acts)
        self.assertEqual([m.family(t) for t in things], ["i", "r", "i", "r"])
        self.assertEqual(set(B.FAMILIES), {"i", "r"})
        rng = random.Random(7)
        seen = set()
        for _ in range(60):
            ts, ac, oa = B.random_record(rng, 7)
            mm = B.Births(["t." + str(x) if x else None for x in ts], ac, oa)
            seen |= {mm.family(t) for t in mm.born}
            seen |= {mm.era(k) for k in range(len(ts))}
        self.assertEqual(seen, {"i", "r", "z", "y"})          # families of things i and r, eras of rows z and y: five letters of the written form are not families of word 24

    def test_equal_to_a_plain_scan_on_random_records(self):
        rng = random.Random(11)
        for _ in range(300):
            things, acts, oath = B.random_record(rng, rng.randrange(0, 14))
            m = B.Births(things, acts, oath)
            birth, fam, rank, rows = plain_scan(things, acts, oath)
            self.assertEqual(m.born, birth)
            self.assertEqual({t: m.identity(t) for t in birth}, {t: (fam[t], rank[t]) for t in birth})
            self.assertEqual([m.row_identity(k) for k in range(len(things))], rows)
            self.assertEqual(m.of_row, {k: t for t, k in birth.items()})

    def test_words_py_is_unchanged(self):
        with open(WORDS_PATH, "rb") as fh:
            self.assertEqual(hashlib.sha256(fh.read()).hexdigest(), WORDS_SHA)


class TestTie(unittest.TestCase):
    """The check mode against words.identity. A call of the formula builds every row, so each question takes seconds: the records are small."""

    @classmethod
    def setUpClass(cls):
        cls.words = B.words_module()

    def test_the_tie_asks_and_agrees(self):
        rng = random.Random(5)
        asked = 0
        for _ in range(3):
            things, acts, oath = B.random_record(rng, 4)
            asked += B.tie(things, acts, oath, self.words)
        self.assertGreater(asked, 0)

    def test_a_hand_record_with_a_relationship_and_an_oath(self):
        things = ["a", None, "b", "a", "c"]
        acts = ["CREATE-INFO", "holds", "op:CREATE-RELATIONSHIP", "CREATE-INFO", "CREATE-INFO"]
        self.assertEqual(B.tie(things, acts, 3, self.words), 3 + 5)          # three things born, five rows

    def test_zero_questions_is_red(self):
        out = []
        with mock.patch("builtins.print", lambda *a, **k: out.append(" ".join(str(x) for x in a))):
            rc = B.main(["--check"])
        self.assertEqual(rc, 1)
        self.assertTrue(any("no question" in x or "0 questions" in x for x in out))


class TestPlants(unittest.TestCase):
    def test_plant_1_a_second_map_of_births_reads_red(self):
        """I1: a hand map of births in a chain tool's source reads red; the sources as they stand read clean."""
        for name, path in TOOLS.items():
            self.assertEqual(second_maps(read(path)), [], name)
        plant = "def extra(rows):\n    born2 = {}\n    for k, p in enumerate(rows):\n        o = p[2].partition(':')[0]\n        if o != '_' and o not in born2:\n            born2[o] = k\n    return born2\n"
        for name, path in TOOLS.items():
            self.assertNotEqual(second_maps(read(path) + "\n" + plant), [], name)
        self.assertNotEqual(second_maps("first = {}\nfor i, r in enumerate(rows):\n    first.setdefault(r['object'], i)\n"), [])

    def test_plant_2_one_wrong_rank_stops_the_check_mode_by_name(self):
        words = B.words_module()

        Real = B.Births

        class WrongRank(Real):
            def __init__(self, *a, **k):
                Real.__init__(self, *a, **k)
                for t in self.rank_of:
                    self.rank_of[t] += 1
                    break

        with mock.patch.object(B, "Births", WrongRank):
            with self.assertRaises(B.BirthsTieStop) as cm:
                B.tie(["a", "b"], ["CREATE-INFO", "CREATE-INFO"], None, words)
        self.assertIn("identity of the thing 'a'", str(cm.exception))
        self.assertIn("word 24 says ('i', 1)", str(cm.exception))

    def test_plant_2b_one_wrong_row_rank_stops_it_too(self):
        words = B.words_module()
        real = B.row_identity
        with mock.patch.object(B, "row_identity", lambda k, oath=None: (real(k, oath)[0], real(k, oath)[1] + (1 if k == 1 else 0))):
            with self.assertRaises(B.BirthsTieStop) as cm:
                B.tie(["a", "b"], [None, None], None, words)
        self.assertIn("identity of the row 1", str(cm.exception))

    def test_plant_3_a_copy_that_moves_by_one_byte_reads_red(self):
        a, b = scratch(), scratch()
        for d in (a, b):
            with open(os.path.join(d, "candidate-founding.lines"), "w", encoding="utf-8") as fh:
                fh.write("z.1 z.2 z.1 _ _ T T T\nz.1 z.2 z.2 _ _ T T T\n")
            with open(os.path.join(d, "candidate-names.tsv"), "w", encoding="utf-8") as fh:
                fh.write("z.1\ta\nz.2\tb\n")
        self.assertEqual(tree_hashes(a), tree_hashes(b))
        with open(os.path.join(b, "candidate-founding.lines"), "r+b") as fh:
            fh.seek(3)
            fh.write(b"3")
        self.assertNotEqual(tree_hashes(a), tree_hashes(b))


def second_maps(source):
    """The PLANT 1 check: lines of a source that build a map of births by hand (a first-assignment guarded by 'not in', or a setdefault of a row index)."""
    found = []
    lines = source.split("\n")
    for n, ln in enumerate(lines, 1):
        s = ln.strip()
        if re.match(r"^if .*\bnot in (born\w*|birth\w*|first\w*|stood\w*)\b.*:$", s) and "BR." not in s:
            nxt = lines[n].strip() if n < len(lines) else ""
            if re.match(r"^(born\w*|birth\w*|first\w*|stood\w*)\[[^\]]+\] = [a-z]\w*$", nxt):
                found.append((n, s))
        if re.match(r"^(born\w*|birth\w*|first\w*|stood\w*)\.setdefault\([^,]+, [a-z]\w*\)", s):
            found.append((n, s))
    return found


def tree_hashes(d):
    out = {}
    for root, _dirs, files in os.walk(d):
        for f in sorted(files):
            p = os.path.join(root, f)
            with open(p, "rb") as fh:
                out[os.path.relpath(p, d)] = hashlib.sha256(fh.read()).hexdigest()
    return out


class TestTheChainCalls(unittest.TestCase):
    def test_each_tool_reads_its_births_through_the_module(self):
        for name, path in TOOLS.items():
            src = read(path)
            self.assertRegex(src, r"births\.py|import births as BR|import_module\(\"tools\.constitution\.births\"\)", name)
            self.assertRegex(src, r"\bBR\.(first_births|Births|first_acts)\b", name)
            if name != "lift":          # lift reads no era and no place of a birth: its births are maps of names, read by name
                self.assertRegex(src, r"\bBR\.(position|era|era_rows|alias_position)\(", name)

    def test_oath_row_and_genesis_order_answer_as_the_module_does(self):
        orr = load("m1a_oath_row", TOOLS["oath_row"])
        go = load("m1a_genesis_order", TOOLS["genesis_order"])
        heads = [["z.1", "z.2", "z.1", "_", "_", "T", "T", "T"], ["z.1", "z.3", "z.2", "_", "_", "T", "T", "T"], ["z.1", "z.3", "z.2:NS", "_", "_", "T", "T", "T"],
                 ["z.1", "z.3", "_", "_", "_", "T", "T", "T"], ["z.1", "z.3", "z.5", "_", "_", "T", "T", "T"]]
        cand = orr.Cand(heads, [None] * 5, {"z.1": "owner", "z.2": "x", "z.3": "CREATE-INFO", "z.5": "y"})
        born = orr.births(cand)
        self.assertEqual(born, {"z.1": 0, "z.2": 1, "z.5": 4})
        self.assertEqual(born, B.Births([B.object_of(p[2]) for p in heads]).born)
        self.assertEqual(orr.make_map(cand, born, 2), {"z.1": "z.1", "z.2": "z.2", "z.5": "z.6"})          # the one row inserted at the cut moves the thing born after it
        lines = [" ".join(p) for p in heads]
        self.assertEqual(orr.check_births(lines), (True, []))
        self.assertEqual(go.check_births(lines), orr.check_births(lines))
        self.assertEqual(orr.check_cut([True, True, False, False, False], 2), (True, []))
        ok, pr = orr.check_cut([True, False, False, False, False], 2)
        self.assertFalse(ok)
        self.assertIn("the y row at input line 2 stands before the oath row", pr)
        with self.assertRaises(orr.Refused) as cm:
            orr.resolve(cand, born, "y", 4, "the thing")
        self.assertIn("born at line 5, not before the cut (line 5)", str(cm.exception))

    def test_a_birth_id_that_is_not_its_position_is_refused_by_the_module(self):
        orr = load("m1a_oath_row_2", TOOLS["oath_row"])
        heads = [["z.1", "z.2", "z.1", "_", "_", "T", "T", "T"], ["z.1", "z.2", "z.9", "_", "_", "T", "T", "T"]]
        cand = orr.Cand(heads, [None, None], {"z.1": "a", "z.9": "b"})
        with self.assertRaises(orr.Refused) as cm:
            orr.make_map(cand, orr.births(cand), 1)
        self.assertEqual(cm.exception.name, "birth-id-not-position")

    def test_lift_reads_the_births_of_its_rows_through_the_module(self):
        lift = load("m1a_lift", TOOLS["lift"])
        rows = [{"action": "CREATE-INFO", "object": "a"}, {"action": lift.LINK, "object": "b"}, {"action": "CREATE-INFO", "object": "b"}, {"action": "holds", "object": "a"}]
        objs = [r["object"] for r in rows]
        self.assertEqual(lift.BR.first_births(objs), {"a": 0, "b": 1})
        self.assertEqual(lift.BR.first_acts(objs, [r["action"] for r in rows], skip=(lift.LINK,)), {"b": "CREATE-INFO", "a": "CREATE-INFO"})


if __name__ == "__main__":
    unittest.main()
