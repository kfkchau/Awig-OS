# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (tests of a host-only checker that asks the foundation module, for every row, whether the row is a recording (word 21) of a representation (word 18), with the row's line as the order of creation and recording and the three time pieces kept as reported; each ask is shown to refuse its plant on a crafted copy). NON-GOAL: no offensive capability. Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""SW6E PART SC-1 (plan planning/exec/AWIG-SW6E-PART-SC-1-WORDS-18-AND-21-ARE-ASKED-WITH-THE-LINE-AS-THE-ORDER.md; archi's ruling on board :12457 (9); design/79 L9 and section 8 item 7).

tools/constitution/row_check.py asks WORD 18 and WORD 21 of every row with the row's LINE as the order of creation and recording. The three time pieces of the row are device reports: read as marks, kept as reported, never compared as an order. A record time before its
occurrence passes words 18 and 21 and check 7. A row whose id the line does not allow (an id another row holds, an id of a later line) is still refused by word 21, by name.
Plants: the order read from a time again turns the record-before-occurrence case red; the line read wrongly (the carried id ignored) turns the carried-id case green where it must be red.
"""
import os
import sys
import tempfile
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
BASE = [("_", "_", "op", "_"), ("_", "_", "alice", "_"), ("_", "_", "thing", "_"), ("alice", "op", "thing", "_"), ("alice", "op", "alice", "_"),
        ("alice", "op", "thing", "_"), ("alice", "op", "thing", "alice")]


def make(script, times=None, birth_id=None, extra=()):
    """A copy in memory. script: rows (actor, action, object, target) by NAME; times: {line: (record, submission, occurrence)}; birth_id: {line: id text written instead of the id of the object the row names}."""
    script = list(script) + list(extra)
    pos = {}
    for n, r in enumerate(script, 1):
        if r[2] != "_" and r[2] not in pos:
            pos[r[2]] = n
    idof = lambda nm: "_" if nm == "_" else LF.id_text(pos[nm])
    rows = []
    for n, (actor, action, obj, tgt) in enumerate(script, 1):
        o = (birth_id or {}).get(n) or idof(obj)
        ts = (times or {}).get(n, (T, T, T))
        rows.append(RC.Row(n, [idof(actor), idof(action), o, idof(tgt), "_"] + list(ts), None))
    names = dict((LF.id_text(p), nm) for nm, p in pos.items())
    return RC.Candidate(rows, names)


def asked(cand, env=None):
    keep = os.environ.get(RC.TIE_ENV)
    if env is None:
        os.environ.pop(RC.TIE_ENV, None)
    else:
        os.environ[RC.TIE_ENV] = env
    try:
        return RC.run_checks(cand, cases=False)
    finally:
        os.environ.pop(RC.TIE_ENV, None)
        if keep is not None:
            os.environ[RC.TIE_ENV] = keep


class Patch:
    """Replace one attribute for the length of a block (a plant), put back after."""

    def __init__(self, obj, name, value):
        self.obj, self.name, self.value = obj, name, value

    def __enter__(self):
        self.old = getattr(self.obj, self.name)
        setattr(self.obj, self.name, self.value)

    def __exit__(self, *a):
        setattr(self.obj, self.name, self.old)


def order_from_times(r, n):
    """The plant: the order read from the row's times again (occurrence, submission, record as the dense ranks of the three marks)."""
    nums = [CODEC.decode_ns(m) for m in (r.times[2], r.times[1], r.times[0])]
    return RC.pattern_of(tuple(nums), ("a", "b", "c", "d"))[0]


class T1EveryRowIsAskedWithTheLineAsTheOrder(unittest.TestCase):
    def test_the_base_copy_is_asked_of_both_words_and_nothing_is_refused(self):
        cand = make(BASE)
        rep = asked(cand)
        n = len(cand.rows)
        self.assertGreater(n, 0)
        self.assertEqual((rep.asked.q["W21"], rep.asked.q["W18"]), (n, n))          # zero is red (design/88 I3)
        self.assertEqual(rep.asked.refused, [])
        self.assertEqual([rep.cells[k]["c7"] for k in range(1, n + 1)], [RC.PASS] * n)

    def test_the_order_is_the_line_the_same_for_every_row(self):
        for times in ((T, T, T), (EARLY, LATE, T), (LATE, EARLY, T), (EARLY, T, LATE)):
            cand = make(BASE, times={k: times for k in range(1, 8)})
            self.assertEqual({RC.order_of(r, r.n) for r in cand.rows}, {RC.LINE_ORDER})
        self.assertEqual(RC.LINE_ORDER, (1, 2, 3))

    def test_the_time_pieces_are_no_argument_of_the_ask(self):
        src = open(RC_PATH, encoding="utf-8").read()
        body = src[src.index("    def row(self, cand, rep, r, n, births):"):src.index("    def lines(self):")]
        self.assertNotIn("self.number(m) for m in", body)          # no tuple of the times is built as the order
        self.assertIn("self.answer(order_of(r, n)", body)
        self.assertNotIn("times[", body.split("verdict = self.answer(")[1].split("key = content_key")[0])          # after the ask no time piece is read for a refusal text

    def test_one_kept_answer_for_every_row_whatever_the_times(self):
        cand = make(BASE, extra=[("alice", "op", "n%d" % i, "_") for i in range(20)], times={9: (EARLY, T, T), 10: (LATE, EARLY, T), 11: (EARLY, LATE, T)})
        rep = asked(cand)
        self.assertEqual(rep.asked.refused, [])
        self.assertLessEqual(rep.asked.calls, 3)

    def test_the_tied_run_over_the_line_order_agrees(self):
        cand = make(BASE, times={5: (EARLY, T, T), 6: (LATE, EARLY, T)})
        rep = asked(cand, env="1")
        self.assertEqual(rep.asked.tied, len(cand.rows))
        self.assertEqual(rep.asked.refused, [])


class T2ATimeBeforeAnotherTimeIsNoRefusal(unittest.TestCase):
    """A1 (ii): the times are reported, not ordered."""

    def test_a_record_time_before_the_occurrence_passes_words_18_and_21_and_check_7(self):
        cand = make(BASE, times={5: (EARLY, T, T)})          # record, submission, occurrence
        rep = asked(cand)
        self.assertEqual(rep.asked.refused, [])
        self.assertEqual(rep.cells[5]["c7"], RC.PASS)
        with tempfile.TemporaryDirectory() as d:
            reds, _ = RC.write_report(cand, rep, d)
            self.assertEqual([r for r in reds if r[1] in ("w21", "w18")], [])

    def test_a_submission_before_the_occurrence_and_a_record_before_the_submission_pass(self):
        cand = make(BASE, times={5: (LATE, EARLY, T), 6: (EARLY, LATE, T), 7: (EARLY, EARLY, LATE)})
        rep = asked(cand)
        self.assertEqual(rep.asked.refused, [])
        self.assertEqual(rep.asked.q["W21"], len(cand.rows))          # the recording is asked of every row

    def test_the_times_are_kept_as_reported_a_mark_that_is_no_mark_is_still_refused_by_word_18(self):
        cand = make(BASE, times={5: ("zzzzzzzzzzzzz", T, T)})
        rep = asked(cand)
        self.assertEqual([x[:2] for x in rep.asked.refused], [(5, "w18")])


class T3TheLineStillRefusesAnIdItDoesNotAllow(unittest.TestCase):
    """A1 (iii): the id a row carries is asked of the line."""

    def planted(self, carried_line):
        cand = make(BASE, extra=[("alice", "op", "late", "_"), ("alice", "op", "after", "_")], birth_id={len(BASE) + 1: LF.id_text(carried_line)})
        return cand, asked(cand), len(BASE) + 1

    def test_an_id_another_row_already_holds_is_refused_by_word_21_by_name(self):
        cand, rep, n = self.planted(4)
        self.assertEqual([x[:2] for x in rep.asked.refused], [(n, "w21")])
        self.assertIn(RC.NEW_ID_WORDS, rep.why[(n, "c7")])
        self.assertEqual(rep.cells[n]["c7"], RC.REFUSE)

    def test_the_id_of_a_later_line_is_refused(self):
        cand, rep, n = self.planted(len(BASE) + 2)
        self.assertEqual(rep.cells[n]["c7"], RC.REFUSE)
        self.assertIn("never carried", rep.why[(n, "c7")])

    def test_the_refusal_stands_with_a_record_time_before_the_occurrence_on_the_same_row(self):
        cand = make(BASE, extra=[("alice", "op", "late", "_"), ("alice", "op", "after", "_")], birth_id={len(BASE) + 1: LF.id_text(4)}, times={len(BASE) + 1: (EARLY, T, T)})
        rep = asked(cand)
        self.assertEqual([x[:2] for x in rep.asked.refused], [(len(BASE) + 1, "w21")])
        self.assertIn(RC.NEW_ID_WORDS, rep.asked.refused[0][2])


class T4Plants(unittest.TestCase):
    def test_plant_the_order_read_from_a_time_again_turns_the_record_before_the_occurrence_case_red(self):
        cand = make(BASE, times={5: (EARLY, T, T)})
        with Patch(RC, "order_of", order_from_times):
            rep = asked(cand)
        self.assertEqual([x[:2] for x in rep.asked.refused], [(5, "w21")])
        self.assertIn("created at or after t", rep.asked.refused[0][2])
        with tempfile.TemporaryDirectory() as d:
            reds, _ = RC.write_report(cand, rep, d)
            self.assertIn((5, "w21"), [(r[0], r[1]) for r in reds])
        self.assertEqual(asked(cand).asked.refused, [])          # the control: with the line as the order the same copy passes

    def test_plant_the_order_read_from_a_time_again_turns_a_submission_before_the_occurrence_red(self):
        cand = make(BASE, times={5: (LATE, EARLY, T)})
        with Patch(RC, "order_of", order_from_times):
            rep = asked(cand)
        self.assertEqual([x[:2] for x in rep.asked.refused], [(5, "w18")])

    def test_plant_the_line_read_wrongly_turns_the_carried_id_case_green_where_it_must_be_red(self):
        cand = make(BASE, extra=[("alice", "op", "late", "_"), ("alice", "op", "after", "_")], birth_id={len(BASE) + 1: LF.id_text(4)})
        n = len(BASE) + 1
        self.assertEqual(asked(cand).cells[n]["c7"], RC.REFUSE)          # the control: refused
        with Patch(RC, "carried_position", lambda c, r, k, births: (k, LF.id_text(k))):          # the line read wrongly: the row's own position whatever id it carries
            rep = asked(cand)
        self.assertEqual(rep.cells[n]["c7"], RC.PASS)
        self.assertEqual(rep.asked.refused, [])

    def test_plant_the_module_that_no_longer_refuses_the_carried_id_is_the_formulas_not_a_comparison_here(self):
        real = RC.W.recording
        cand = make(BASE, extra=[("alice", "op", "late", "_"), ("alice", "op", "after", "_")], birth_id={len(BASE) + 1: LF.id_text(4)})
        with Patch(RC.W, "recording", lambda ref, r, V, o, new_ident, *a, **k: real(ref, r, V, o, new_ident + "-another", *a, **k)):
            rep = asked(cand)
        self.assertEqual(rep.cells[len(BASE) + 1]["c7"], RC.PASS)


if __name__ == "__main__":
    unittest.main()
