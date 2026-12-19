# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (tests of a host-only checker that asks the foundation module for the entity of every thing a row is about, a tick of the entity being the row's line and the occurrence time of the row a value carried at the tick; each ask is shown to refuse its plant on a crafted copy). NON-GOAL: no offensive capability. Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""SW6E PART SC-2 (plan planning/exec/AWIG-SW6E-PART-SC-2-WORD-12S-TICK-IS-THE-LINE.md; archi's ruling on board :12493; design/79 L9 and section 8 item 7).

tools/constitution/row_check.py builds the entity of every thing a row is about (word 12) with the row's LINE as the tick, the same for every row. The occurrence time of the row is carried
as a value of the entity at its tick (as reported) and is never compared as an order. A value row whose occurrence time runs against its line passes. Two values of one dimension at one line
are still refused by the module; a value given where the existence does not read 1 (after a removal) is still refused by the checker.
Plants: the ticks ordered by the time again turn the against-the-line case red (it is refused); the line order itself is a function of the line alone.
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
RC_PATH = os.path.join(REPO, "tools", "constitution", "row_check.py")


def load_rc():
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        from tools.constitution import row_check as mod
    finally:
        sys.dont_write_bytecode = keep
    return mod


RC = load_rc()
LF = RC.LF
CODEC = LF.time_codec
T = CODEC.encode_ns(1700000000 * 10 ** 9)
EARLY = CODEC.encode_ns(1600000000 * 10 ** 9)
LATE = CODEC.encode_ns(1800000000 * 10 ** 9)
REL = "op:CREATE-RELATIONSHIP"
# a row: (actor, action, object, target, extras) with extras {"od": object detail, "td": target detail, "t": (record, submission, occurrence)}; a detail that starts with @ names a thing
BASE = [("_", "_", "op", "_"), ("_", "_", REL, "_"), ("_", "_", "alice", "_"), ("_", "_", "colour", "_"), ("_", "_", "thing", "_"),
        ("alice", "op", "thing", "_"), ("alice", REL, "thing", "colour", {"td": "red"}), ("alice", REL, "thing", "colour", {"td": "blue"})]


def make(script, extra=()):
    """A copy in memory. -> (Candidate, {name: id})"""
    script = list(script) + list(extra)
    pos = {}
    for n, r in enumerate(script, 1):
        if r[2] != "_" and r[2] not in pos:
            pos[r[2]] = n
    idof = lambda nm: "_" if nm == "_" else LF.id_text(pos[nm])

    def detail(d):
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
        rows.append(RC.Row(n, [idof(actor), a, o, g, "_"] + list(ex.get("t", (T, T, T))), None))
    names = dict((LF.id_text(p), nm) for nm, p in pos.items())
    return RC.Candidate(rows, names), dict((nm, LF.id_text(p)) for nm, p in pos.items())


def asked(cand):
    keep = os.environ.pop(RC.TIE_ENV, None)
    try:
        return RC.run_checks(cand, cases=False)
    finally:
        if keep is not None:
            os.environ[RC.TIE_ENV] = keep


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


def against(times):
    """BASE with the first value row (line 7) given the three times `times`."""
    return [r if i != 6 else r[:4] + ({"td": "red", "t": times},) for i, r in enumerate(BASE)]


def rep_birth(cand, thing):
    """The line of the first row naming the thing as its object (its birth row)."""
    return min(r.n for r in cand.rows if r.obj == thing)


def tick_from_time(o):
    """The plant: the tick read from the time of the row first, the line then (the base's reading)."""
    return (o[0], o[1])


class T1TheTickIsTheLine(unittest.TestCase):
    def test_the_order_of_the_ticks_is_the_line_alone(self):
        self.assertEqual(sorted([(9, 3, "o", []), (1, 5, "o", []), (4, 4, "o", [])], key=RC.tick_order), [(9, 3, "o", []), (4, 4, "o", []), (1, 5, "o", [])])
        self.assertEqual(RC.tick_order((10 ** 9, 12, "o", [])), 12)

    def test_the_base_copy_is_asked_for_every_row_and_nothing_is_refused(self):
        cand, ids = make(BASE)
        rep = asked(cand)
        self.assertEqual(w12(rep), [])
        self.assertGreater(rep.asked.q["W12"], 0)          # zero is red (design/88 I3)

    def test_a_row_whose_occurrence_runs_against_its_line_passes(self):
        for times in ((T, T, EARLY), (T, T, LATE), (EARLY, LATE, EARLY)):
            cand, ids = make(against(times))
            self.assertEqual(w12(asked(cand)), [], times)

    def test_the_occurrence_time_is_carried_as_a_value_at_its_tick(self):
        cand, ids = make(against((T, T, EARLY)))
        rep = asked(cand)
        occ = rep.asked.ents.occ[ids["thing"]]
        self.assertEqual(sorted(occ), [5, 6, 7, 8])
        self.assertEqual(occ[7], rep.asked.number(EARLY))          # as reported, line 7 against line 6 and 8
        self.assertEqual(occ[6], occ[8])          # lines 6 and 8 carry the one time T
        self.assertLess(occ[7], occ[6])

    def test_the_source_reads_no_time_as_the_order_of_a_tick(self):
        with open(RC_PATH, encoding="utf-8") as fh:
            src = fh.read()
        body = src[src.index("    def read(self, cand, rows, rel, nest, f_scope, gone, births):"):src.index("    def ask(self, pattern):")]
        self.assertIn("sorted(ob, key=tick_order)", body)
        self.assertNotIn("o[0], o[1]", body)


class T2ThePlantTheTimeAsTheOrderTurnsRed(unittest.TestCase):
    def test_the_ticks_ordered_by_the_time_again_refuse_the_against_the_line_case(self):
        cand, ids = make(against((T, T, EARLY)))
        self.assertEqual(w12(asked(cand)), [])
        with Patch(RC, "tick_order", tick_from_time):
            got = w12(asked(cand))
        self.assertEqual([x[0] for x in got], [7], got)          # the plant: the row is read before the birth of its thing
        self.assertIn("existence reads None", got[0][2])
        self.assertEqual(w12(asked(cand)), [])          # put back

    def test_the_plant_does_not_move_a_copy_whose_times_follow_the_lines(self):
        cand, ids = make(BASE)
        with Patch(RC, "tick_order", tick_from_time):
            self.assertEqual(w12(asked(cand)), [])


class T3TheStillRefusedCases(unittest.TestCase):
    def test_two_values_of_one_dimension_at_one_line_are_still_refused(self):
        cand, ids = make(BASE + [("alice", REL, "thing", "colour", {"od": "@colour|green", "td": "red"})])
        got = w12(asked(cand))
        self.assertEqual([x[0] for x in got], [9], got)
        self.assertIn("one value per dimension at a time", got[0][2])
        # the same with the row's occurrence running against its line: the time changes no answer
        cand2, _ = make(BASE + [("alice", REL, "thing", "colour", {"od": "@colour|green", "td": "red", "t": (T, T, EARLY)})])
        self.assertEqual([x[0] for x in w12(asked(cand2))], [9])
        same, _ = make(BASE + [("alice", REL, "thing", "colour", {"od": "@colour|red", "td": "red"})])
        self.assertEqual(w12(asked(same)), [])

    def test_a_value_before_the_things_birth_line_is_still_refused_when_the_birth_is_read_later(self):
        """By the line a thing's first row naming it as the object IS its birth row, so no value row of the thing lies before its birth line. The refusal stays in the checker: the plant that reads the ticks by the time puts the row before the birth and it is refused (T2)."""
        cand, ids = make(against((T, T, EARLY)))
        with Patch(RC, "tick_order", tick_from_time):
            got = w12(asked(cand))
        self.assertEqual([x[0] for x in got], [7], got)
        self.assertEqual(rep_birth(cand, ids["thing"]), 5)

    def test_the_answers_after_a_removal_do_not_move_with_the_time_of_a_row(self):
        script = [("_", "_", "gone", "_")] + BASE[:5] + [("alice", "op", "thing", "_"), ("alice", REL, "thing", "thing", {"td": "@gone"}),
                  ("alice", REL, "thing", "colour", {"td": "red"})]
        cand, ids = make(script)
        rep = asked(cand)
        self.assertEqual(rep.asked.ents.exists_at(ids["thing"], 8), 0)          # removed at the gone row
        before = (w12(rep), [rep.asked.ents.exists_at(ids["thing"], n) for n in range(1, 10)])
        for k in (6, 8):
            moved = [r if i != k else r[:4] + (dict(r[4] if len(r) > 4 else {}, t=(T, T, EARLY)),) for i, r in enumerate(script)]
            rep2 = asked(make(moved)[0])
            self.assertEqual((w12(rep2), [rep2.asked.ents.exists_at(ids["thing"], n) for n in range(1, 10)]), before)

    def test_a_value_on_the_things_own_birth_line_and_after_it_is_read_at_existence_1(self):
        cand, ids = make(BASE)
        rep = asked(cand)
        ents = rep.asked.ents
        self.assertEqual(ents.exists_at(ids["thing"], 6), 1)
        self.assertEqual(ents.exists_at(ids["thing"], 7), 1)


if __name__ == "__main__":
    unittest.main()
