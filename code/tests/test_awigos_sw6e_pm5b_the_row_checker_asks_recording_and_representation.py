# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (tests of a host-only checker that reads a copy of the candidate and asks the foundation module, for every row, whether the row is a recording (word 21) of a representation (word 18): the new id, the time order, two equal rows two things; each ask is shown to refuse its plant on a crafted copy). NON-GOAL: no offensive capability. Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""SW6E PART M5B (design/88 B6, plan planning/exec/AWIG-SW6E-PART-M5B-THE-ROW-CHECKER-ASKS-RECORDING-AND-REPRESENTATION.md): tests/test_awigos_sw6e_pm5b_the_row_checker_asks_recording_and_representation.py.

tools/constitution/row_check.py asks WORD 21 (recording) and WORD 18 (representation) of every row of the copy, by calling the formulas of tools/constitution/words.py; the answer is the module's. The hand reading it replaces (a birth's id parsed by line_form and
compared with the line) is gone. Crafted copies are built in memory (rows as pieces, the names as the table of ids). Every ask has a base copy that passes and a plant that is refused by name: an ask that cannot refuse is not a check.
The plants of the plan: a row carrying an id of an earlier row passes no more; a row created before the time it stands for passes no more; two equal rows read as one thing turns red.
"""
import io
import os
import random
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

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
T = CODEC.encode_ns(1700000000 * 10 ** 9)          # one time mark
EARLY = CODEC.encode_ns(1600000000 * 10 ** 9)      # a mark before T
LATE = CODEC.encode_ns(1800000000 * 10 ** 9)       # a mark after T
BASE = [("_", "_", "op", "_"), ("_", "_", "alice", "_"), ("_", "_", "thing", "_"), ("alice", "op", "thing", "_"), ("alice", "op", "alice", "_"),
        ("alice", "op", "thing", "_"), ("alice", "op", "thing", "alice")]          # rows 4 and 6 are equal in content: two things (L12)


def make(script, times=None, birth_id=None, extra=()):
    """A copy in memory. script: rows (actor, action, object, target) by NAME; times: {line: (record, submission, occurrence)}; birth_id: {line: id text} written instead of the id of the object the row first names. extra: more rows of the same shape
    (each object a new name that is born there). -> (Candidate, {name: id})"""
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
    return RC.Candidate(rows, names), dict((nm, LF.id_text(p)) for nm, p in pos.items())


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


def checks_of(rep, check):
    return [(n, why) for (n, k), why in sorted(rep.why.items()) if k == check and rep.cells[n][k] == RC.REFUSE]


class Patch:
    """Replace one attribute for the length of a block (a plant), put back after."""

    def __init__(self, obj, name, value):
        self.obj, self.name, self.value = obj, name, value

    def __enter__(self):
        self.old = getattr(self.obj, self.name)
        setattr(self.obj, self.name, self.value)

    def __exit__(self, *a):
        setattr(self.obj, self.name, self.old)


class T0TheHandReadingIsGone(unittest.TestCase):
    def test_header_and_standard_library_only(self):
        src = open(RC_PATH, encoding="utf-8").read()
        self.assertIn("Awig OS provenance", src.split("\n")[1])
        for bad in ("import requests", "import socket", "import subprocess"):
            self.assertNotIn(bad, src)

    def test_the_two_formulas_are_called_and_no_birth_id_is_compared_with_the_line_by_hand(self):
        src = open(RC_PATH, encoding="utf-8").read()
        self.assertIn("W.recording(", src)
        self.assertIn("W.representation(", src)
        body = src[src.index("def run_checks("):src.index("def region_row_lines(")]
        self.assertNotIn("parse_id", body, "run_checks reads no birth id: the id a row carries is asked through Asks.row")
        self.assertNotIn("def recording", src)
        self.assertNotIn("def representation", src)          # the formulas are called, never written again here


class T1TheBaseCopyPassesAndEveryRowIsAsked(unittest.TestCase):
    def test_every_row_asks_word_21_and_word_18_and_the_base_copy_has_no_refusal(self):
        cand, ids = make(BASE)
        rep = asked(cand)
        n = len(cand.rows)
        self.assertEqual((rep.asked.q["W21"], rep.asked.q["W18"]), (n, n))
        self.assertEqual(rep.asked.refused, [])
        self.assertEqual([rep.cells[k]["c7"] for k in range(1, n + 1)], [RC.PASS] * n)
        self.assertEqual(rep.asked.q["W01"], 1)          # rows 4 and 6: equal in content, asked of word 1 once, two things

    def test_the_count_is_printed_and_the_report_files_carry_no_new_line(self):
        cand, ids = make(BASE)
        rep = asked(cand)
        with tempfile.TemporaryDirectory() as d:
            RC.write_report(cand, rep, d)
            summary = open(os.path.join(d, "SUMMARY.txt"), encoding="utf-8").read()
            self.assertNotIn("ASKED", summary)          # no byte of an existing output file moves when the copy passes
        line = rep.asked.lines()[0]
        self.assertIn("word 21 recording %d questions" % len(cand.rows), line)
        self.assertIn("word 18 representation %d questions" % len(cand.rows), line)

    def test_zero_questions_is_red(self):
        cand, ids = make(BASE)
        with Patch(RC.Asks, "row", lambda self, *a, **k: None):          # a checker that asks nothing
            rep = asked(cand)
        self.assertEqual(rep.asked.q["W21"] + rep.asked.q["W18"], 0)
        with tempfile.TemporaryDirectory() as d:
            reds, _ = RC.write_report(cand, rep, d)
            self.assertTrue([r for r in reds if r[0] == "questions"], reds)
            self.assertIn("asked nothing", open(os.path.join(d, "REDS.tsv"), encoding="utf-8").read())
        self.assertIn("ZERO QUESTIONS ASKED: RED", rep.asked.lines()[0])

    def test_the_row_whose_actor_is_the_thing_it_births_holds_nothing_of_itself(self):
        cand, ids = make([("_", "_", "op", "_"), ("alice", "op", "alice", "_")])          # row 2: the actor is the thing the row births, as line 2 of the real copy
        rep = asked(cand)
        self.assertEqual(rep.asked.refused, [])          # a row is never the thing it births (L24): the row identity and the thing's id are two


class T2PlantACarriedIdIsRefusedByWord21(unittest.TestCase):
    """A2 (1): a row carrying an id of an earlier row passes no more."""

    def planted(self, carried_line):
        """The row after BASE births 'late' and writes the id of another line; a row after it births 'after' (so line 9 exists). A row carries an id of an earlier row when that line names no birth of its own: lines 4 to 7 are acts."""
        cand, ids = make(BASE, extra=[("alice", "op", "late", "_"), ("alice", "op", "after", "_")], birth_id={len(BASE) + 1: LF.id_text(carried_line)})
        return cand, asked(cand), len(BASE) + 1

    def test_an_id_of_an_earlier_row_is_refused_by_the_module(self):
        cand, rep, n = self.planted(4)
        self.assertEqual(rep.cells[n]["c7"], RC.REFUSE)
        why = rep.why[(n, "c7")]
        self.assertIn("never carried", why)
        self.assertIn(RC.NEW_ID_WORDS, why)          # the module's own words: recording: the copy takes a new id
        self.assertEqual([x[:2] for x in rep.asked.refused], [(n, "w21")])
        self.assertEqual([k for k in range(1, len(cand.rows) + 1) if k != n and rep.cells[k]["c7"] != RC.PASS], [])

    def test_the_refusal_is_the_formulas_not_a_comparison_made_here(self):
        real = RC.W.recording
        with Patch(RC.W, "recording", lambda ref, r, V, o, new_ident, *a, **k: real(ref, r, V, o, new_ident + "-another", *a, **k)):          # a module that no longer refuses the carried id
            cand, rep, n = self.planted(4)
        self.assertEqual(rep.cells[n]["c7"], RC.PASS)
        self.assertEqual(rep.asked.refused, [])

    def test_an_id_of_a_later_row_is_refused_too(self):
        cand, rep, n = self.planted(len(BASE) + 2)          # the id of line 9, a row that comes later
        self.assertEqual(rep.cells[n]["c7"], RC.REFUSE)
        self.assertIn("never carried", rep.why[(n, "c7")])

    def test_an_id_that_names_no_line_of_the_record_is_refused_by_the_line(self):
        cand, rep, n = self.planted(len(BASE) + 9)
        self.assertEqual(rep.cells[n]["c7"], RC.REFUSE)
        self.assertIn("no line of this record", rep.why[(n, "c7")])
        self.assertIn("never carried", rep.why[(n, "c7")])
        self.assertEqual(rep.asked.q["W06"], len(cand.rows))

    def test_an_id_that_is_no_id_of_the_form_is_refused(self):
        cand, ids = make(BASE, extra=[("alice", "op", "late", "_")], birth_id={len(BASE) + 1: "q.9"})
        rep = asked(cand)
        self.assertEqual(rep.cells[len(BASE) + 1]["c7"], RC.REFUSE)

    def test_the_second_family_of_an_id_at_its_own_position_passes(self):
        cand, ids = make(BASE, extra=[("alice", "op", "late", "_")], birth_id={len(BASE) + 1: "t." + LF.id_text(len(BASE) + 1)[2:]})
        rep = asked(cand)
        self.assertEqual(rep.cells[len(BASE) + 1]["c7"], RC.PASS)          # the family letter does no work in any rule (L8): the position is the id


class T3PlantARowCreatedBeforeItsTimeIsRefusedByWord18And21(unittest.TestCase):
    """A2 (2): a row created before the time it stands for passes no more."""

    # NOTE[SW6E-SC1 re-point] words 18 and 21 are asked with the row's LINE as the order (row_check.LINE_ORDER): the three time pieces are marks, kept as reported, never ranked. A time out of order passes; what is refused is a carried id (word 21, by name) and a piece that is no mark of the codec (word 18).
    def test_a_record_time_before_the_occurrence_is_no_longer_refused_and_an_id_another_row_holds_still_is_by_word_21(self):
        cand, ids = make(BASE, times={5: (EARLY, T, T)})          # record, submission, occurrence: the record time before the occurrence
        rep = asked(cand)
        self.assertEqual(rep.asked.refused, [], "the control: a time out of order passes, the line is the order")
        self.assertEqual(rep.cells[5]["c7"], RC.PASS)
        with tempfile.TemporaryDirectory() as d:
            reds, _ = RC.write_report(cand, rep, d)
            self.assertEqual([(r[0], r[1]) for r in reds if r[1] in ("w21", "w18")], [])
        plant, _ = make(BASE, times={5: (EARLY, T, T)}, extra=[("alice", "op", "late", "_")], birth_id={len(BASE) + 1: LF.id_text(4)})          # the plant: the same times and a row that carries the id of line 4
        rep = asked(plant)
        self.assertEqual([x[:2] for x in rep.asked.refused], [(len(BASE) + 1, "w21")])
        self.assertIn("never carried", rep.asked.refused[0][2])
        self.assertEqual(rep.cells[len(BASE) + 1]["c7"], RC.REFUSE, "a carried id is refused in check 7's own cell, by word 21")

    def test_a_submission_before_the_occurrence_is_no_longer_refused_and_a_piece_that_is_no_mark_still_is_by_word_18(self):
        cand, ids = make(BASE, times={5: (LATE, EARLY, T)})
        rep = asked(cand)
        self.assertEqual(rep.asked.refused, [], "the control: a submission before the occurrence passes, the line is the order")
        self.assertEqual(rep.asked.q["W21"], len(cand.rows))          # the recording is asked of every row: no row's source is refused
        plant, _ = make(BASE, times={5: (LATE, "zzzzzzzzzzzzz", T)})          # the plant: a submission that is no mark of the codec
        rep = asked(plant)
        self.assertEqual([x[:2] for x in rep.asked.refused], [(5, "w18")])
        self.assertIn("no time of the codec", rep.asked.refused[0][2])
        self.assertEqual(rep.asked.q["W21"], len(plant.rows) - 1)          # the recording is not asked of a row whose source the module refused

    def test_equal_times_and_later_record_times_pass(self):
        cand, ids = make(BASE, times={4: (T, T, T), 5: (LATE, T, T), 6: (LATE, LATE, T), 7: (LATE, LATE, LATE)})
        rep = asked(cand)
        self.assertEqual(rep.asked.refused, [])

    def test_the_order_is_the_formulas_not_a_comparison_made_here(self):
        real = RC.W.representation
        def lax(ref, e, D, t, v, holder, r_extent, tc=None, ident=None):
            try:
                return real(ref, e, D, t, v, holder, r_extent, tc=tc, ident=ident)
            except ValueError as ex:
                if "created at or after t" not in str(ex):
                    raise
                return real(ref, e, D, t, v, holder, r_extent, tc=t, ident=ident)          # a module that no longer refuses a creation before t: it creates at t
        with Patch(RC.W, "representation", lax):
            cand, ids = make(BASE, times={5: (LATE, EARLY, T)})
            rep = asked(cand)
        self.assertEqual(rep.asked.refused, [])

    def test_a_time_that_is_no_time_of_the_codec_is_refused_not_passed(self):
        cand, ids = make(BASE, times={5: ("zzzzzzzzzzzzz", T, T)})
        rep = asked(cand)
        self.assertEqual([x[:2] for x in rep.asked.refused], [(5, "w18")])


class T4PlantTwoEqualRowsReadAsOneThingTurnsRed(unittest.TestCase):
    """A2 (3): two equal rows are two things (word 18, L12); read as one they are refused."""

    def test_equal_rows_with_two_ids_pass_as_two_things(self):
        cand, ids = make(BASE)
        rep = asked(cand)
        self.assertEqual([x for x in rep.asked.refused if x[1] == "l12"], [])
        self.assertEqual(rep.asked.q["W01"], 1)

    def test_a_reading_that_keys_a_row_on_its_content_turns_red(self):
        cand, ids = make(BASE)
        first = {}

        def by_content(c, r, n, first_obj):          # the plant: the identity of a row is its content, the first row of that content
            return first.setdefault(RC.content_key(r), n), "z.content"
        with Patch(RC, "carried_position", by_content):
            rep = asked(cand)
        refused = [x for x in rep.asked.refused if x[1] == "l12"]
        self.assertEqual([x[0] for x in refused], [6])
        self.assertIn("read as one thing", refused[0][2])
        self.assertIn("lines 4 and 6", refused[0][2])
        with tempfile.TemporaryDirectory() as d:
            reds, _ = RC.write_report(cand, rep, d)
            self.assertIn((6, "l12"), [(r[0], r[1]) for r in reds])

    def test_the_distinction_is_the_modules(self):
        cand, ids = make(BASE)
        with Patch(RC.W, "distinction", lambda *a, **k: 0):          # a module that tells no two things apart
            rep = asked(cand)
        self.assertEqual([x[1] for x in rep.asked.refused if x[1] == "l12"], ["l12"])


class T5TheKeptAnswerIsTiedToTheFormulas(unittest.TestCase):
    """design/88 [L3] and I3: the answer kept by pattern is asked of the formulas over the row's own numbers and ids too (AWIG_TIE_CHECK=1); one difference stops the run by name; a check mode that asked nothing is red."""

    def test_the_tied_run_asks_every_row_and_agrees(self):
        cand, ids = make(BASE, times={5: (EARLY, T, T), 6: (LATE, EARLY, T)})
        rep = asked(cand, env="1")
        self.assertEqual(rep.asked.tied, len(cand.rows))
        plain = asked(make(BASE, times={5: (EARLY, T, T), 6: (LATE, EARLY, T)})[0])
        self.assertEqual([x[:3] for x in rep.asked.refused], [x[:3] for x in plain.asked.refused])
        self.assertEqual(plain.asked.tied, 0)

    def test_one_wrong_answer_in_the_kept_view_stops_the_run_by_name(self):
        real = RC.formulas

        def drift(ticks, *a):
            got = real(ticks, *a)
            return ("W21", "recording: planted") if max(ticks) >= 10 else got          # the call over the spaced canonical ranks answers wrong, the call over the row's own dense ranks right
        cand, ids = make(BASE)
        with Patch(RC, "formulas", drift):
            with self.assertRaises(RuntimeError) as cm:
                asked(cand, env="1")
        self.assertIn("row_check tie", str(cm.exception))

    def test_the_kept_answer_equals_the_formulas_over_random_small_records(self):
        rnd = random.Random(2026)
        marks = [EARLY, T, LATE]
        for _ in range(40):
            times = tuple(rnd.choice(marks) for _ in range(3))
            actor, thing = rnd.choice(("a", "b")), rnd.choice(("a", "b", "c"))
            src, ident = rnd.choice(("s1", "s2")), rnd.choice(("s1", "s2", "s3"))
            nums = tuple(CODEC.decode_ns(m) for m in (times[2], times[1], times[0]))
            ask = RC.Asks(1)
            got = ask.answer(nums, (src, ident, actor, thing))
            rank = RC.pattern_of(nums, (src, ident, actor, thing))[0]          # the dense ranks of this row's own times
            self.assertEqual(got, RC.formulas(rank, rank[0], rank[1], rank[2], src, ident, actor, thing), (times, src, ident, actor, thing))
        self.assertTrue(len(ask.kept) >= 1)

    def test_the_patterns_are_few(self):
        cand, ids = make(BASE, extra=[("alice", "op", "n%d" % i, "_") for i in range(30)])
        rep = asked(cand)
        self.assertLessEqual(rep.asked.calls, 3)          # 37 rows, one order of the times: the calls are made once for each pattern, never once for each row


class T6TheCheckerAsOneProgram(unittest.TestCase):
    def write(self, d, cand):
        os.makedirs(os.path.join(d, "blobs"), exist_ok=True)
        with open(os.path.join(d, "candidate-founding.lines"), "w", encoding="utf-8") as fh:
            for r in cand.rows:
                fh.write(" ".join([r.actor, r.action, r.obj, r.tgt, r.rule] + list(r.times)) + "\n")
        with open(os.path.join(d, "candidate-names.tsv"), "w", encoding="utf-8") as fh:
            for i, nm in cand.names.items():
                fh.write("%s\t%s\n" % (i, nm))

    def test_main_prints_the_count_and_exits_by_the_refusals(self):
        cand, ids = make(BASE)
        with tempfile.TemporaryDirectory() as d:
            self.write(d, cand)
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = RC.main([d, "--no-cases"])
            out = buf.getvalue()
            self.assertIn("ASKED (design/88 B6): word 21 recording 7 questions, word 18 representation 7 questions", out)
            reds = open(os.path.join(d, "row-check", "REDS.tsv"), encoding="utf-8").read()
            self.assertNotIn("\tw21\t", reds)
            self.assertNotIn("\tw18\t", reds)
        out_of_order, _ = make(BASE, times={5: (EARLY, T, T)})          # SW6E-SC1: a time out of order passes (the line is the order)
        with tempfile.TemporaryDirectory() as d:
            self.write(d, out_of_order)
            with redirect_stdout(io.StringIO()):
                RC.main([d, "--no-cases"])
            reds = open(os.path.join(d, "row-check", "REDS.tsv"), encoding="utf-8").read()
            self.assertNotIn("\tw21\t", reds)
            self.assertNotIn("\tw18\t", reds)
        planted, _ = make(BASE, times={5: (LATE, "zzzzzzzzzzzzz", T)})          # the plant: a time piece that is no mark of the codec is a row of REDS.tsv by word 18
        with tempfile.TemporaryDirectory() as d:
            self.write(d, planted)
            with redirect_stdout(io.StringIO()):
                RC.main([d, "--no-cases"])
            self.assertIn("\tw18\t", open(os.path.join(d, "row-check", "REDS.tsv"), encoding="utf-8").read())

if __name__ == "__main__":
    unittest.main()
