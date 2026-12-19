# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the tool of the measure that lays a recorded act as rows: here, the founding row of an act laid with the place it names as its object's one detail). HOST ONLY: scratch copies, no guest, no boot, no lock; the real pack and the held world are only read. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-PIV-C - THE MEASURE LAYS THE PLACE AS THE OBJECT's ONE DETAIL: tools/constitution/sw6e_comparison.py (place_rows, place_of, with_place, attach_places, lay_place, and lay). (plan sha256 10e4953af6061b18c4ed5e6f4618f075daae97f1a04c894f378e293a6c09931a, archi's ruling :12047, his stop :12059.
The binding read for tests/suite_classes.py is the tool's path: tools/constitution/sw6e_comparison.py.)

HOST ONLY. One real input: the chain's driver (tools/refound/new_founding.py, loaded as a program and never edited) runs once over COPIES of the founding pack and the held world; its step-1 final folder (actor-classes/) holds the definitions with PART IV-B's place rows. The comparison tool's functions are
asked of that folder: the place rows are READ from it (never listed), a founding row is laid with the act's place as its object's one detail, and the lines written are decoded again. Each plant turns one reading red: a founding row laid without its act's place; a place laid on the target and not on the object;
a place taken from an input that the place row does not name; the place's input named in the code. The probes of the build are kept as tests: a detail on the object of the row that the decider is ASKED (loop.decide's own rows) turns the birth read, so the ask carries none (until PART IV-D reads one);
an object that already holds a detail is a collision and raises; a place that the table does not hold is listed and the row laid with none.
"""
import ast
import inspect
import json
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from tools.constitution import sw6e_comparison as C          # noqa: E402

PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
HELD = os.path.join(REPO, "planning", "method", "AWIG-HELD-WORLD-COPY-govos-w4-rec-2026-09-10.jsonl")
STREAM = os.path.join(REPO, "planning", "evidence", "C9-P5c0-THE-COPIER-WALK-SPIKE", "Q1-hash-acts.txt")
FLAGS = ["--round", "--by-reference", "--held-world-candidate", "--skip-own-checks", "--ledger-rows", "--definitions", "--actor-classes"]
PLACE_FUNCTIONS = ("place_rows", "place_of", "with_place", "attach_places", "lay_place")          # the functions that must name no input word
FIELD = "space"          # the key of a payload that the pack gives the founded thing: where it lies (the pack's own word)


def pack_inputs(doc):
    """THE SET AGAIN, FROM THE PACK'S OWN ROWS, by this module's own reading (not the tool's): {operation: the input that gives the founded thing its 'space'} (PART IV-B's reading)"""
    got = {}
    for s in doc["steps"]:
        for r in s["records"]:
            if r.get("action") != "CREATE-OP":
                continue
            d = r["payload"]["definition"]
            pd = d.get("payload_derive") or {}
            if isinstance(pd.get(FIELD), dict) and "copy" in pd[FIELD]:
                got[r["object"]] = pd[FIELD]["copy"]
            elif FIELD in (d.get("payload_from") or []):
                got[r["object"]] = FIELD
    return got


class FakeCopy(object):
    pass


def check_no_input_word_in_code(sources, words):
    """no string constant of the place functions (their docstrings left out) equals an input word that a place row names"""
    for name, src in sources.items():
        fn = ast.parse(textwrap.dedent(src)).body[0]
        doc = ast.get_docstring(fn, clean=False)
        for n in ast.walk(fn):
            if isinstance(n, ast.Constant) and isinstance(n.value, str) and n.value in words and n.value != doc:
                raise AssertionError("%s names the input word %r in code" % (name, n.value))


class TestThePlaceLaid(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(PACK, encoding="utf-8") as fh:
            cls.want = dict((k.replace("op:", ""), v) for k, v in pack_inputs(json.load(fh)).items())
        cls.tmp = tempfile.mkdtemp(prefix="awigos-sw6e-ivc-")
        d = os.path.join(cls.tmp, "D")
        os.makedirs(d)
        shutil.copy(PACK, os.path.join(d, "pack-copy.json"))
        shutil.copy(HELD, os.path.join(d, "held-copy.jsonl"))
        shutil.copy(STREAM, os.path.join(d, "stream-copy.txt"))
        run = os.path.join(cls.tmp, "run")
        args = ["--pack", d + "/pack-copy.json", "--held-world", d + "/held-copy.jsonl", "--obs-stream", d + "/stream-copy.txt", "--out", run] + FLAGS
        p = subprocess.run([sys.executable, "-I", os.path.join(REPO, "tools", "refound", "new_founding.py")] + args, cwd=REPO, capture_output=True, text=True)
        assert p.returncode in (0, 3), p.stderr[-2000:]
        C._load()
        cls.sc, cls.lf, cls.loop = C.sc, C.lf, C.loop
        lines, names = cls.sc.read_copy(os.path.join(run, "actor-classes"))
        cls.lines, cls.table = lines, cls.sc.copy_table(names, lines)
        cls.maker = cls.lf.decode_line(lines[0], cls.table)[0]["actor"]
        cls.record = cls.loop.Record(list(lines), cls.table, axis_ids=True)
        fc = FakeCopy()
        fc.lines, fc.table = cls.lines, cls.table
        cls.fc = fc

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def setUp(self):
        C.S["copy"] = self.fc
        C.S.pop("places", None)
        del C.PLACE_LOG[:]

    def tearDown(self):
        C.S.pop("copy", None)
        C.S.pop("places", None)

    # ---- helpers
    def lay(self, rows, record=None):
        rows, _mp = C.fix_rows(self.table, rows)
        res = C.lay(self.lines, self.table, self.maker, rows, build=False, record=record or self.record)
        return res[1][len(self.lines):], res[2]

    def decode(self, out, table):
        return [self.lf.decode_line(ln, table)[0] for ln in out]

    def detail_of(self, row):
        o = row.get("object")
        return o.extra if isinstance(o, self.lf.Detailed) else None

    def check_the_place_is_the_objects_one_detail(self, lay_rows=None):
        """the three founding rows of the three operations, each with its act's place, laid after the copy: each carries <the place word's id>-<the place's id> on its object, and no other row and no other column does"""
        rows = [{"actor": "owner", "action": "CREATE-SPACE", "object": "space:Z", "_place": "space:root"},
                {"actor": "owner", "action": "CREATE-ROLE", "object": "role:R", "_place": "space:Z"},
                {"actor": "owner", "action": "GRANT", "object": "grant:G1", "_place": "space:Z"},
                {"actor": "owner", "action": "CREATE-RELATIONSHIP", "object": "space:Z", "target": self.lf.Detailed("space:root", "NS")}]
        out, table = (lay_rows or self.lay)(rows)
        dec = self.decode(out, table)
        word = table.id_of("lies_in")
        placed = [(r["action"], r["object"].extra) for r in dec if isinstance(r.get("object"), self.lf.Detailed) and r["object"].extra.startswith(word + "-")]
        z = table.id_of("Z")          # fix_rows spells the born thing space:Z as Z (no other birth holds the name)
        want = [("CREATE-SPACE", "%s-%s" % (word, table.id_of("space:root"))), ("CREATE-ROLE", "%s-%s" % (word, z)), ("GRANT", "%s-%s" % (word, z))]
        if placed != want:
            raise AssertionError("the places laid on the objects are %r, not %r" % (placed, want))
        for r in dec:
            t = r.get("target")
            if isinstance(t, self.lf.Detailed) and t.extra.startswith(word + "-"):
                raise AssertionError("a place is laid on a target: %r" % (r,))
        return placed

    # ---- A1: the place is laid
    def test_the_place_rows_are_read_from_the_copy_and_equal_the_packs(self):
        got = dict((op, w) for op, (w, _d) in C.place_rows().items())
        self.assertEqual(got, self.want)
        self.assertEqual(dict((op, d) for op, (_w, d) in C.place_rows().items()), {"CREATE-SPACE": None, "CREATE-ROLE": "space:root", "GRANT": None})

    def test_the_founding_rows_carry_the_place_as_the_objects_one_detail_and_no_other_row_does(self):
        placed = self.check_the_place_is_the_objects_one_detail()
        self.assertEqual(len(placed), 3)
        self.assertEqual([e[:2] for e in C.PLACE_LOG], [("laid", "CREATE-SPACE"), ("laid", "CREATE-ROLE"), ("laid", "GRANT")])

    def test_the_place_is_the_value_of_the_input_the_place_row_names(self):
        for op, word in self.want.items():
            other = [k for k in self.want.values() if k != word] + ["name"]
            params = {word: "space:S", other[0]: "space:WRONG", "name": "x"}
            self.assertEqual(C.place_of(op, params), ("space:S", ""), op)

    def test_the_default_of_the_definition_is_laid_where_the_act_names_none(self):
        self.assertEqual(C.place_of("CREATE-ROLE", {"name": "r"}), ("space:root", ""))
        self.assertEqual(C.place_of("CREATE-ROLE", {"name": "r", "space": None}), ("space:root", ""))
        self.assertEqual(C.place_of("op:CREATE-ROLE", {"space": ""}), ("space:root", ""))

    def test_an_act_that_names_no_place_lays_none(self):
        # RE-CUT, PART PL-1N (ADDENDUM 23 (2)(c)): BEFORE (None, "") for CREATE-SPACE {"name"} and GRANT {}; AFTER ("space:root", "") for both: an act on an operation WITH a place row that names no place lies in the mother space. CREATE-INFO (no place row) stays (None, "").
        self.assertEqual(C.place_of("CREATE-SPACE", {"name": "x"}), ("space:root", ""))
        self.assertEqual(C.place_of("GRANT", {}), ("space:root", ""))
        self.assertEqual(C.place_of("CREATE-INFO", {"parent": "space:S"}), (None, ""))          # an operation with no place row has no place
        out, table = self.lay([{"actor": "owner", "action": "CREATE-SPACE", "object": "space:Q"}])
        self.assertIsNone(self.detail_of(self.decode(out, table)[-1]))

    def test_a_value_that_is_no_one_name_is_listed_with_its_reason(self):
        v, why = C.place_of("GRANT", {"space": ["space:A", "space:B"]})
        self.assertIsNone(v)
        self.assertIn("not one name", why)
        row = C.with_place({"actor": "owner", "action": "GRANT", "object": "grant:G"}, "GRANT", {"space": ["a", "b"]})
        self.assertNotIn(C.PLACE_KEY, row)
        self.assertEqual([e[:2] for e in C.PLACE_LOG], [("listed", "GRANT")])

    def test_a_place_the_table_does_not_hold_is_listed_and_the_row_is_laid_with_none(self):
        out, table = self.lay([{"actor": "owner", "action": "CREATE-SPACE", "object": "space:Q", "_place": "space:nowhere-born"}])
        row = self.decode(out, table)[-1]
        self.assertIsNone(self.detail_of(row))
        self.assertEqual([e[:3] for e in C.PLACE_LOG], [("listed", "CREATE-SPACE", "space:nowhere-born")])
        self.assertNotIn(C.PLACE_KEY, row)

    def test_an_object_that_already_holds_a_detail_is_a_collision_never_a_second_detail(self):
        row = {"actor": "owner", "action": "CREATE-SPACE", "object": self.lf.Detailed("space:Q", "NS"), C.PLACE_KEY: "space:root"}
        with self.assertRaises(C.PlaceCollision):
            C.lay_place(self.table, row)
        self.assertEqual([e[0] for e in C.PLACE_LOG], ["collision"])

    def test_no_row_leaves_the_lay_with_the_private_key_and_the_row_count_is_the_rows(self):
        out, table = self.lay([{"actor": "owner", "action": "CREATE-SPACE", "object": "space:Z", "_place": "space:root"},
                               {"actor": "owner", "action": "CREATE-SPACE", "object": "space:Y", "_place": "space:Z"}])
        self.assertEqual(len(out), 2)          # the places are born already: no scaffold row, and no row of their own for a place
        dec = self.decode(out, table)
        self.assertEqual([self.detail_of(r) is not None for r in dec], [True, True])

    def test_attach_places_carries_each_act_s_place_on_its_own_founding_row(self):
        lrows = [{"action": "CREATE-SPACE", "object": "A"}, {"action": "CREATE-RELATIONSHIP", "object": "A"}, {"action": "GRANT", "object": "G"}, {"action": "CREATE-ROLE", "object": "R"}]
        olds = [1, None, 2, 3]
        acts = [([1], "CREATE-SPACE", {"parent": "space:root"}, True), ([1], "GRANT", {"space": "space:A"}, True)]
        out = C.attach_places(lrows, olds, acts, ("CREATE-ROLE", {}))
        self.assertEqual([r.get(C.PLACE_KEY) for r in out], ["space:root", None, "space:A", "space:root"])
        self.assertEqual(C.PLACE_LOG, [])
        acts[0] = ([1], "CREATE-SPACE", {"parent": "space:root"}, False)          # a refused act's row is no founding row
        self.assertIsNone(C.attach_places(lrows, olds, acts, None)[0].get(C.PLACE_KEY))
        self.assertNotIn(C.PLACE_KEY, lrows[0])          # the rows given are not changed

    def test_a_row_of_another_action_than_the_acts_carries_no_place_and_an_allowed_act_is_listed(self):
        row = C.with_place({"action": "op-refused", "object": "x"}, "CREATE-SPACE", {"parent": "space:S"}, note=False)
        self.assertNotIn(C.PLACE_KEY, row)
        self.assertEqual(C.PLACE_LOG, [])
        row = C.with_place({"action": "draft-rule", "object": "grant:G"}, "GRANT", {"space": "space:S"})          # GRANT's grant is laid as a rule's draft row
        self.assertNotIn(C.PLACE_KEY, row)
        self.assertEqual([e[:3] for e in C.PLACE_LOG], [("listed", "GRANT", "space:S")])
        self.assertIn("draft-rule", C.PLACE_LOG[0][3])

    # ---- the ask: the row the decider is asked carries no detail (a probe of the build, kept)
    def test_the_asked_founding_row_holds_a_plain_name(self):
        rows = C.birth_scaffold(self.maker, "CREATE-INFO", ["space:Q"], (), ("CREATE-SPACE", "space:Q"))
        self.assertEqual(rows[0]["object"], "space:Q")
        self.assertIsInstance(rows[0]["object"], str)

    def test_a_detail_on_the_object_of_an_asked_row_is_read_by_the_decider_since_part_iv_d(self):
        plain_row = {"actor": "owner", "action": "CREATE-SPACE", "object": "space:Q9"}
        detailed = dict(plain_row, object=self.lf.Detailed("space:Q9", "%s-%s" % (self.table.id_of("lies_in"), self.table.id_of("space:root"))))
        self.assertEqual(self.record.own_founded([plain_row]), ("space:Q9",))
        self.assertEqual(self.record.own_founded([detailed]), ("space:Q9",))          # NOTE[IV-D] mgr: PART IV-D's decider reads the detailed object as the thing it names (it was () before: the old reading turned the birth read)

    # ---- A2: the plants (each turns a reading red)
    def test_plant_a_founding_row_laid_without_its_acts_place(self):
        keep = C.lay_place
        C.lay_place = lambda table, r: dict((k, v) for k, v in r.items() if k != C.PLACE_KEY)
        try:
            with self.assertRaises(AssertionError):
                self.check_the_place_is_the_objects_one_detail()
        finally:
            C.lay_place = keep

    def test_plant_a_place_laid_on_the_target_and_not_on_the_object(self):
        keep, lf = C.lay_place, self.lf

        def on_target(table, r):
            if C.PLACE_KEY not in r:
                return r
            v = r[C.PLACE_KEY]
            r = dict((k, x) for k, x in r.items() if k != C.PLACE_KEY)
            return dict(r, target=lf.Detailed(r.get("target") or r["object"], "%s-%s" % (table.id_of("lies_in"), table.id_of(table.names[table.resolve("object", v)]))))
        C.lay_place = on_target
        try:
            with self.assertRaises(AssertionError):
                self.check_the_place_is_the_objects_one_detail()
        finally:
            C.lay_place = keep

    def test_plant_a_place_taken_from_an_input_that_the_place_row_does_not_name(self):
        keep = C.place_rows
        C.place_rows = lambda: dict((op, ("name", None)) for op in self.want)          # every place read from the input 'name'
        try:
            with self.assertRaises(AssertionError):
                self.test_the_place_is_the_value_of_the_input_the_place_row_names()
        finally:
            C.place_rows = keep

    def test_the_place_functions_name_no_input_word(self):
        sources = dict((n, inspect.getsource(getattr(C, n))) for n in PLACE_FUNCTIONS)
        check_no_input_word_in_code(sources, set(self.want.values()))

    def test_plant_the_places_input_named_in_the_code(self):
        # RE-CUT, PART PL-1N: BEFORE the plant swapped the read in place_of's own code ("v = (params or {}).get(word)" -> .get("parent")); AFTER the one reading stands in tools/refound/lift.py place_reading ("v = values.get(word)"), so the plant swaps THAT line and is checked against place_reading's source.
        from tools.refound import lift as L
        src = inspect.getsource(L.place_reading).replace("v = values.get(word)", 'v = values.get("parent")')
        self.assertIn('"parent"', src)
        sources = dict((n, inspect.getsource(getattr(C, n))) for n in PLACE_FUNCTIONS)
        sources["place_reading"] = src
        with self.assertRaises(AssertionError):
            check_no_input_word_in_code(sources, set(self.want.values()))
        sources["place_reading"] = inspect.getsource(L.place_reading)
        check_no_input_word_in_code(sources, set(self.want.values()))          # the real reading names no input word

    def test_the_place_functions_are_the_only_readers_of_the_word(self):
        src = inspect.getsource(C)
        self.assertEqual(src.count('PLACE_WORD = "lies_in"'), 1)
        self.assertNotIn('"lies_in"', src.replace('PLACE_WORD = "lies_in"', ""))


if __name__ == "__main__":
    unittest.main()
