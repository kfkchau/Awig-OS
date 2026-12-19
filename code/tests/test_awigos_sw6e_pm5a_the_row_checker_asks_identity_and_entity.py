# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (tests of a host-only checker that reads a copy of the candidate and asks, for every row, the foundation module for word 24 identity (through the births view tools/constitution/births.py, tied to words.identity by its check mode) and for word 12 entity (words.entity, one call for each thing the rows are about); the copies are built in memory; it writes no row of the record). NON-GOAL: no offensive capability. Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""SW6E PART M5A (design/88 B6, plan planning/exec/AWIG-SW6E-PART-M5A-THE-ROW-CHECKER-ASKS-IDENTITY-AND-ENTITY.md): tests/test_awigos_sw6e_pm5a_the_row_checker_asks_identity_and_entity.py.

tools/constitution/row_check.py asks WORD 24 IDENTITY (the births view, tied by its check mode) and WORD 12 ENTITY (words.entity) of every row of the copy. The hand readings it replaces (the table of first rows by object, the alias read by line_form in the checker, the values and
the existence kept by hand in L25's tables) are gone. Every ask has a base copy that passes and a plant that is refused or stopped by name: an ask that cannot refuse is not a check.
The plants of the plan: a row whose family or rank the checker reads by hand beside the module turns red; a thing with two values of one dimension at one line passes no more; a value before its thing's birth passes no more.
"""
import os
import re
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
RC_PATH = os.path.join(REPO, "tools", "constitution", "row_check.py")


def load():
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        from tools.constitution import row_check as mod, births as bi
    finally:
        sys.dont_write_bytecode = keep
    return mod, bi


RC, BI = load()
LF = RC.LF
CODEC = LF.time_codec
T = CODEC.encode_ns(1700000000 * 10 ** 9)          # one time mark
EARLY = CODEC.encode_ns(1600000000 * 10 ** 9)      # a mark before T
LATE = CODEC.encode_ns(1800000000 * 10 ** 9)       # a mark after T
REL = "op:CREATE-RELATIONSHIP"
# a row: (actor, action, object, target, extras) with extras {"od": object detail, "td": target detail, "t": (record, submission, occurrence)}; a detail that starts with @ names a thing
BASE = [("_", "_", "op", "_"), ("_", "_", REL, "_"), ("_", "_", "alice", "_"), ("_", "_", "colour", "_"), ("_", "_", "thing", "_"),
        ("alice", "op", "thing", "_"), ("alice", REL, "thing", "colour", {"td": "red"}), ("alice", REL, "thing", "colour", {"td": "blue"})]
MEM = {}


def make(script, extra=()):
    """A copy in memory. -> (Candidate, {name: id})"""
    script = list(script) + list(extra)
    pos = {}
    for n, r in enumerate(script, 1):
        if r[2] != "_" and r[2] not in pos:
            pos[r[2]] = n
    idof = lambda nm: "_" if nm == "_" else LF.id_text(pos[nm])
    def detail(d):          # "@name" is the id of a thing; "@name|text" the id, a hyphen and the text (a parameter and its value)
        if not d.startswith("@"):
            return d
        nm, bar, rest = d[1:].partition("|")
        return idof(nm) + (("-" + rest) if bar else "")
    rows = []
    for n, r in enumerate(script, 1):
        actor, action, obj, tgt = r[:4]
        ex = r[4] if len(r) > 4 else {}
        o = idof(obj) + ((":" + detail(ex["od"])) if ex.get("od") else "")
        g = idof(tgt) + ((":" + detail(ex["td"])) if ex.get("td") else "")
        a = idof(action) + ((":" + detail(ex["ad"])) if ex.get("ad") else "")
        ts = ex.get("t", (T, T, T))
        rows.append(RC.Row(n, [idof(actor), a, o, g, "_"] + list(ts), None))
    names = dict((LF.id_text(p), nm) for nm, p in pos.items())
    return RC.Candidate(rows, names), dict((nm, LF.id_text(p)) for nm, p in pos.items())


def asked(cand, env=None, windows=None):
    keep = (os.environ.get(RC.TIE_ENV), os.environ.get(RC.TIE_ENV + "_WINDOWS"))
    for k in (RC.TIE_ENV, RC.TIE_ENV + "_WINDOWS"):
        os.environ.pop(k, None)
    if env is not None:
        os.environ[RC.TIE_ENV] = env
    if windows is not None:
        os.environ[RC.TIE_ENV + "_WINDOWS"] = str(windows)
    try:
        return RC.run_checks(cand, cases=False)
    finally:
        for k, v in zip((RC.TIE_ENV, RC.TIE_ENV + "_WINDOWS"), keep):
            os.environ.pop(k, None)
            if v is not None:
                os.environ[k] = v


def w12(rep):
    return [x for x in rep.asked.refused if x[1] == "w12"]


class Patch:
    """Replace one attribute for the length of a block (a plant), put back after."""

    def __init__(self, obj, name, value):
        self.obj, self.name, self.value = obj, name, value

    def __enter__(self):
        self.old = getattr(self.obj, self.name)
        setattr(self.obj, self.name, self.value)

    def __exit__(self, *a):
        setattr(self.obj, self.name, self.old)


class T1TheQuestionsAreAsked(unittest.TestCase):
    """B6: the checker asks word 24 and word 12 of every row, prints the count, and zero is red."""

    def test_every_row_is_asked_of_both_and_the_base_copy_passes(self):
        cand, ids = make(BASE)
        rep = asked(cand)
        self.assertEqual(w12(rep), [])
        self.assertGreaterEqual(rep.asked.q["W24"], len(cand.rows))          # the identity of each row, and of each thing a row is about
        self.assertEqual(rep.asked.q["W12"], len(cand.rows))          # every row of the copy is about a thing born in it
        lines = rep.asked.lines()
        self.assertEqual(len(lines), 2)
        self.assertIn("word 21 recording %d questions" % len(cand.rows), lines[0])          # the line of PART M5B is as it was
        self.assertIn("word 24 identity %d questions" % rep.asked.q["W24"], lines[1])
        self.assertIn("word 12 entity %d questions" % rep.asked.q["W12"], lines[1])

    def test_no_byte_of_an_existing_output_moves_when_the_copy_passes(self):
        cand, ids = make(BASE)
        rep = asked(cand)
        with tempfile.TemporaryDirectory() as d:
            RC.write_report(cand, rep, d)
            summary = open(os.path.join(d, "SUMMARY.txt"), encoding="utf-8").read()
            reds = open(os.path.join(d, "REDS.tsv"), encoding="utf-8").read()
        self.assertNotIn("ASKED", summary)
        self.assertNotIn("w12", reds)
        self.assertNotIn("w24", reds)

    def test_zero_questions_of_word_24_is_red(self):
        cand, ids = make(BASE)
        with Patch(RC.Asks, "row", lambda self, *a, **k: None):          # a checker that asks no row
            rep = asked(cand)
        self.assertEqual(rep.asked.q["W24"], 0)
        with tempfile.TemporaryDirectory() as d:
            reds, _ = RC.write_report(cand, rep, d)
        self.assertIn("w24", [r[1] for r in reds if r[0] == "questions"])
        self.assertIn("ZERO QUESTIONS ASKED OF WORD 24: RED", rep.asked.lines()[1])

    def test_zero_questions_of_word_12_is_red(self):
        cand, ids = make(BASE)
        with Patch(RC.Entities, "read", lambda self, *a, **k: None):          # a checker that builds no entity
            rep = asked(cand)
        self.assertEqual(rep.asked.q["W12"], 0)
        with tempfile.TemporaryDirectory() as d:
            reds, _ = RC.write_report(cand, rep, d)
        self.assertIn("w12", [r[1] for r in reds if r[0] == "questions"])
        self.assertIn("ZERO QUESTIONS ASKED OF WORD 12: RED", rep.asked.lines()[1])

    def test_the_answers_are_kept_by_pattern(self):
        cand, ids = make(BASE, extra=[("alice", "op", "n%d" % i, "_") for i in range(30)])
        rep = asked(cand)
        self.assertLessEqual(rep.asked.ents.calls, 6)          # 38 rows about many things of a few shapes: one call for each shape, never one for each thing
        self.assertGreater(rep.asked.ents.things, 30)


class T2WordTwentyFourIsTheViewTiedToTheFormula(unittest.TestCase):
    """The birth, the family and the rank are the births module's; its check mode asks words.identity the same questions; a difference stops the run by name."""

    SMALL = [("_", "_", "op", "_"), ("_", "_", REL, "_"), ("_", "_", "alice", "_"), ("alice", REL, "thing", "alice")]

    def test_the_tied_run_asks_the_formula_and_agrees(self):
        cand, ids = make(self.SMALL)
        rep = asked(cand, env="1", windows=1)
        self.assertGreater(rep.asked.tied24, 0)
        self.assertEqual(rep.asked.windows24, 1)
        self.assertIn("asked words.identity %d questions over 1 windows" % rep.asked.tied24, rep.asked.lines()[1])
        self.assertEqual(asked(make(self.SMALL)[0]).asked.tied24, 0)          # no check mode, no question of the formula

    def test_a_family_read_by_hand_beside_the_module_turns_red(self):
        cand, ids = make(self.SMALL)
        self.assertEqual([x for x in asked(cand).asked.refused if x[1] == "w24"], [])
        with Patch(BI, "family_of_act", lambda act: BI.ITEM):          # the plant: a hand reading that tells every thing an item, beside the module's
            rep = asked(cand)
        got = [x for x in rep.asked.refused if x[1] == "w24"]
        self.assertEqual([x[0] for x in got], [4], got)          # the thing born by the relationship act at row 4
        self.assertIn("the family 'i'", got[0][2])
        with tempfile.TemporaryDirectory() as d:
            reds, _ = RC.write_report(cand, rep, d)
        self.assertIn((4, "w24"), [(r[0], r[1]) for r in reds])

    def test_a_rank_read_by_hand_beside_the_module_turns_red(self):
        cand, ids = make(self.SMALL)
        # the plant: the rank of a thing is the line of its birth, never its count among its family's births
        with Patch(BI.Births, "identity", lambda self, thing: (self.family_of[thing], self.born[thing] + 1) if thing in self.born else None):
            with self.assertRaises(BI.BirthsTieStop):
                asked(cand, env="1", windows=1)

    def test_a_view_that_tells_no_two_rows_apart_turns_red(self):
        cand, ids = make(BASE + [("alice", REL, "thing", "colour", {"td": "red"})])          # the last row is equal in content to row 7
        with Patch(BI.Births, "row_identity", lambda self, k: ("z", 1)):
            rep = asked(cand)
        self.assertTrue([x for x in rep.asked.refused if x[1] == "l12"], rep.asked.refused)

    def test_the_row_identity_has_the_era_of_the_oath_row(self):
        cand, ids = make([("_", "_", "op", "_"), ("_", "_", "recording-office", "_"), ("_", "_", "alice", "_")])
        rep = asked(cand)
        B = rep.asked.births
        self.assertEqual([B.row_identity(k) for k in range(3)], [("z", 1), ("y", 1), ("y", 2)])
        self.assertEqual(B.oath, 1)

    def test_the_birth_is_the_modules(self):
        cand, ids = make(BASE)
        rep = asked(cand)
        B = rep.asked.births
        for nm in ("op", "alice", "thing", "colour"):
            self.assertEqual(B.birth_row(ids[nm]) + 1, LF.parse_id(ids[nm]), nm)          # the written alias is the position of the birth row (today's form)
        self.assertEqual(B.family(ids[REL]), BI.ITEM)
        self.assertEqual(B.identity(ids["thing"]), (BI.ITEM, 5))


class T3WordTwelveIsTheEntity(unittest.TestCase):
    """Every thing the rows are about is built by words.entity from its rows; one value per dimension at a tick; a value only where the existence reads 1."""

    def test_two_values_of_one_dimension_at_one_line_pass_no_more(self):
        two = BASE + [("alice", REL, "thing", "colour", {"od": "@colour|green", "td": "red"})]          # the row says the colour is green (object detail) and red (target detail)
        cand, ids = make(two)
        rep = asked(cand)
        got = w12(rep)
        self.assertEqual([x[0] for x in got], [9], got)
        self.assertIn("one value per dimension at a time", got[0][2])
        self.assertIn("thing", got[0][2])
        with tempfile.TemporaryDirectory() as d:
            reds, _ = RC.write_report(cand, rep, d)
        self.assertIn((9, "w12"), [(r[0], r[1]) for r in reds])
        same = BASE + [("alice", REL, "thing", "colour", {"od": "@colour|red", "td": "red"})]          # the same value twice is one value
        self.assertEqual(w12(asked(make(same)[0])), [])
        later = BASE + [("alice", REL, "thing", "colour", {"td": "green"})]          # a value that changes at a later line is a change
        self.assertEqual(w12(asked(make(later)[0])), [])

    def test_a_value_with_a_time_before_its_things_birth_is_no_refusal_the_tick_is_the_line(self):
        # PART SC-2 (board :12493): word 12's tick is the row's LINE; the occurrence time is a value, never an order. The row's line (7) is after the birth (5), so a time before the birth refuses nothing; the refusal by time lives in the SC-2 module's plant (the time-first key put back).
        early = [r if i != 6 else r[:4] + ({"td": "red", "t": (T, T, EARLY)},) for i, r in enumerate(BASE)]          # row 7 gives a value of `thing`, born at row 5, as of a time before its birth
        cand, ids = make(early)
        self.assertEqual(w12(asked(cand)), [])
        self.assertEqual(w12(asked(make(BASE)[0])), [])

    def test_a_value_after_the_things_removal_is_listed_and_a_placement_recreates_it(self):
        base = BASE[:5] + [("alice", REL, "thing", "thing", {"td": "@gone"})]
        base = [("_", "_", "gone", "_")] + base
        cand, ids = make(base)
        rep = asked(cand)
        self.assertEqual(w12(rep), [])
        ents = rep.asked.ents
        self.assertEqual(ents.exists_at(ids["thing"], 7), 0)          # the entity reads the thing removed at the gone row
        self.assertEqual(ents.exists_at(ids["thing"], 6), 1)
        self.assertEqual(ents.exists_at(ids["thing"], 1), None)          # a line that is no row of the thing

    def test_l25_reads_the_value_and_the_existence_from_the_entity(self):
        cand, ids = make(BASE)
        seen = []
        real = RC.Entities.value_at

        def spy(self, thing, dim, line, raw):
            got = real(self, thing, dim, line, raw)
            seen.append((line, got, raw))
            return got
        with Patch(RC.Entities, "value_at", spy):
            asked(cand)
        self.assertEqual([s[0] for s in seen], [7, 8])          # a call for each value row of the copy, none for a row that is no value row
        self.assertEqual([s[1] for s in seen], ["red", "blue"])

    def test_the_value_l25_judges_is_the_entitys(self):
        # plant: an entity that reads another value than the row wrote makes L25 judge the other value (the check follows the formula, not the written text)
        base = [("_", "_", "op", "_"), ("_", "_", REL, "_"), ("_", "_", "alice", "_"), ("_", "_", "colour", "_"), ("_", "_", "kind", "_"), ("_", "_", "NS", "_"), ("_", "_", "field-uniqueness-scope", "_"),
                ("_", "_", "gone", "_"), ("_", "_", "a1", "_"), ("_", "_", "a2", "_"),
                ("alice", REL, "kind", "colour", {"td": "@field-uniqueness-scope"}),
                ("alice", REL, "a1", "colour", {"td": "red"}), ("alice", REL, "a2", "colour", {"td": "blue"}),
                ("alice", REL, "a1", "kind", {"td": "@NS"}), ("alice", REL, "a2", "kind", {"td": "@NS"})]
        rep = asked(make(base)[0])
        self.assertEqual([k for (k, why) in rep.why if rep.cells[k][why] == RC.REFUSE and why == "l25"], [])
        with Patch(RC.Entities, "value_at", lambda self, thing, dim, line, raw: "red"):          # every value is read as red: the two things are equal on the scope
            rep = asked(make(base)[0])
        self.assertEqual([k for (k, why) in rep.why if rep.cells[k][why] == RC.REFUSE and why == "l25"], [15])


class T4TheHandReadingsAreGone(unittest.TestCase):
    """design/88 [L4]: code that says what a word means and is neither a call nor a tied view is chopped, in the part that lands the call."""

    @classmethod
    def setUpClass(cls):
        cls.src = open(RC_PATH, encoding="utf-8").read()

    def test_no_table_of_first_rows_is_built_by_hand(self):
        self.assertNotIn("first_obj = {}", self.src)
        self.assertNotIn("first_obj[r.obj] = r.n", self.src)
        self.assertIn("BI.first_births(things, 1)", self.src)
        self.assertIn("BI.Births(things", self.src)

    def test_the_birth_row_of_an_object_is_the_modules(self):
        self.assertNotIn("first_obj.get(r.obj) == n", self.src)
        self.assertNotIn("LF.parse_id(text)", self.src)
        self.assertIn("births.is_birth(n - 1)", self.src)
        self.assertIn("BI.alias_position(text)", self.src)

    def test_the_values_and_the_existence_are_not_kept_by_hand(self):
        self.assertLess(self.src.index("v = ents.value_at(x, dim, n, v)"), self.src.index("values.setdefault(x, {})[dim] = v"))          # the table takes the entity's value, never the written one
        self.assertIn("ents.exists_at(", self.src)
        self.assertNotIn("r.obj == r.tgt:\n            dead.add(r.obj)", self.src)          # the removal is no longer written by hand: the entity's existence is asked first
        self.assertNotIn("\n        dead.discard(x)\n", self.src)          # the re-creation at a placement is asked of the entity first

    def test_the_two_calls_are_present(self):
        self.assertIn("W.entity(ref, \"x\", dims, values)", self.src)
        self.assertEqual(len(re.findall(r"BI\.tie\(", self.src)), 1)


if __name__ == "__main__":
    unittest.main()
