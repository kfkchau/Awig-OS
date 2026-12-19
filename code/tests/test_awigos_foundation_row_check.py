# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (tests of a host-only checker that reads a copy of the candidate and gives, per row and per check, pass, refused by name or not checked,
# each by a call of the foundation module; every check is shown to refuse its plant on a crafted copy). NON-GOAL: no offensive capability. Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-DF1 (build b2): tests/test_awigos_foundation_row_check.py - tools/foundation/row_check.py.

Crafted copies are written by the helper below: a script of rows (actor, action, object, target, detail, rule, payload), the id of a name the position of the row that first has it as object (the candidate's rule), the names file, the blobs.
Every check has a base copy that passes and a plant that is refused by name: a check that cannot refuse is not a check.
"""
import hashlib
import importlib.util
import json
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
RC_PATH = os.path.join(REPO, "tools", "constitution", "row_check.py")      # tools/constitution/row_check.py


def load_rc():
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        from tools.constitution import row_check as mod
    finally:
        sys.dont_write_bytecode = keep
    return mod


RC = load_rc()
S = "event-store"
OPS = "CREATE-OP"
T = "1A72Ui0000000"
BASAL = [(OPS, OPS, OPS, "_", None, S), (OPS, OPS, "CREATE-INFO", "_", None, S), (OPS, OPS, "op:CREATE-RELATIONSHIP", "_", None, S), (OPS, "CREATE-INFO", "EM", "_", None, S), (OPS, "CREATE-INFO", "NS", "_", None, S),
         (OPS, "CREATE-INFO", "event-store", "_", None, S), (OPS, OPS, "approve-rule", "_", None, S), (OPS, "CREATE-INFO", "gone", "_", None, S), (OPS, "CREATE-INFO", "field-kind", "_", None, S),
         (OPS, "CREATE-INFO", "field-uniqueness-scope", "_", None, S), (OPS, "CREATE-INFO", "field-breakdown", "_", None, S), (OPS, "CREATE-INFO", "UR", "_", None, S)]
# the twelve names every crafted copy is born with: row 1 is the operation CREATE-OP born by itself; the seal is born at row 6, so rows 1 to 6 are the bootstrap block and rows 7 on cite the sealing row's form


class Copy:
    """A crafted copy: rows as tuples (actor, action, object, target, detail, rule, payload-dict-or-None); NAMES are written, ids follow the candidate's rule (the position of the row that first has the name as object)."""

    def __init__(self, rows):
        self.script = [tuple(r) + (None,) * (7 - len(r)) for r in rows]
        self.pos = {}
        for n, r in enumerate(self.script, 1):
            if r[2] not in self.pos and r[2] != "_":
                self.pos[r[2]] = n
        self.RC = RC

    def idof(self, name, at=None):
        return "_" if name == "_" else self.RC.LF.id_text(at or self.pos[name])

    def write(self, d, tamper=None):
        blobs = os.path.join(d, "blobs")
        os.makedirs(blobs, exist_ok=True)
        lines = []
        for n, (actor, action, obj, tgt, det, rule, pay) in enumerate(self.script, 1):
            ob = self.idof(obj) if not (tamper and tamper.get("birth_id") and tamper["birth_id"][0] == n) else tamper["birth_id"][1]
            piece_t = self.idof(tgt) + (":" + (self.idof(det) if det in self.pos else det) if det is not None else "")
            slot = ""
            if pay is not None:
                b = json.dumps(pay).encode("utf-8")
                h = hashlib.sha256(b).hexdigest()
                open(os.path.join(blobs, h), "wb").write(b)
                slot = "\tsha256:" + h
            times = [T] * 3
            if tamper and tamper.get("time") and tamper["time"][0] == n:
                times = [tamper["time"][1], T, T]
            act_piece = (self.idof(action[0]) + ":" + self.idof(action[1])) if isinstance(action, tuple) else self.idof(action)
            lines.append("%s %s %s %s %s %s%s\n" % (self.idof(actor), act_piece, ob, piece_t, self.idof(rule), " ".join(times), slot))
        open(os.path.join(d, "candidate-founding.lines"), "w", encoding="utf-8").write("".join(lines))
        open(os.path.join(d, "candidate-names.tsv"), "w", encoding="utf-8").write("".join("%s\t%s\n" % (self.RC.LF.id_text(p), nm) for nm, p in sorted(self.pos.items(), key=lambda kv: kv[1])))


def run_copy(rows, tamper=None, cases=False):
    d = tempfile.mkdtemp(prefix="awigos-rowcheck-")
    try:
        c = Copy(rows)
        c.write(d, tamper)
        cand = RC.read_candidate(d)
        rep = RC.run_checks(cand, cases=cases)
        return c, cand, rep
    finally:
        shutil.rmtree(d, ignore_errors=True)


def cell(rep, n, check):
    return rep.cells[n][check]


def reasons(rep, check):
    return [v for (n, k), v in sorted(rep.why.items()) if k == check and rep.cells[n][k] == RC.REFUSE]


def base_rows():
    """The twelve basal rows then a founder actor, an operation DO, a class staff, an actor alice placed in staff: the rows after 12 are acts that pass every check this copy can read."""
    r = list(BASAL)
    r += [(OPS, OPS, "founder", "_", None, S), (OPS, OPS, "DO", "_", None, S), ("founder", "CREATE-INFO", "staff", "_", None, S), ("founder", "CREATE-INFO", "alice", "_", None, S),
          ("founder", "op:CREATE-RELATIONSHIP", "alice", "staff", "EM", S), ("alice", "DO", "staff", "_", None, S)]
    return r


class T0Header(unittest.TestCase):
    def test_header_and_standard_library_only(self):
        src = open(RC_PATH, encoding="utf-8").read()
        self.assertIn("Awig OS provenance", src.split("\n")[1])
        for bad in ("import requests", "import numpy", "import socket", "import subprocess"):
            self.assertNotIn(bad, src)

    def test_the_checker_loads_the_words_module_by_path_and_copies_no_word(self):
        src = open(RC_PATH, encoding="utf-8").read()
        self.assertIn("from . import words as W", src)
        for fn in ("def distinction", "def dot(", "def nested(", "def mece_breakdown", "def dimension(", "def line("):
            self.assertNotIn(fn, src, "a word of the module is copied into the checker: " + fn)

    def test_the_candidate_copy_is_not_touched_and_two_runs_are_equal(self):
        d = tempfile.mkdtemp(prefix="awigos-rowcheck-")
        try:
            Copy(base_rows()).write(d)
            before = dict((f, hashlib.sha256(open(os.path.join(d, f), "rb").read()).hexdigest()) for f in ("candidate-founding.lines", "candidate-names.tsv"))
            outs = []
            for i in (1, 2):
                rep = RC.run_checks(RC.read_candidate(d))
                RC.write_report(RC.read_candidate(d), rep, os.path.join(d, "out%d" % i))
                outs.append(dict((f, open(os.path.join(d, "out%d" % i, f), "rb").read()) for f in sorted(os.listdir(os.path.join(d, "out%d" % i)))))
            self.assertEqual(outs[0], outs[1])
            after = dict((f, hashlib.sha256(open(os.path.join(d, f), "rb").read()).hexdigest()) for f in ("candidate-founding.lines", "candidate-names.tsv"))
            self.assertEqual(before, after)
        finally:
            shutil.rmtree(d, ignore_errors=True)


class T1Base(unittest.TestCase):
    def test_the_base_copy_has_no_refusal_and_reads_each_check(self):
        c, cand, rep = run_copy(base_rows())
        for n in range(1, len(c.script) + 1):
            for k in RC.CHECKS:
                self.assertNotEqual(cell(rep, n, k), RC.REFUSE, "line %d %s: %s" % (n, k, rep.why.get((n, k))))
        last = len(c.script)
        self.assertEqual(cell(rep, last, "c1"), RC.PASS)          # alice has a placement in staff, a class born earlier and not retired
        self.assertEqual(cell(rep, last, "c2"), RC.PASS)
        self.assertEqual(cell(rep, last, "c3"), RC.PASS)
        self.assertEqual(cell(rep, last, "c7"), RC.PASS)
        self.assertEqual(cell(rep, last, "c5cite"), RC.PASS)       # a creator's assertion cites the sealing row's form

    def test_check_5_region_half_a_gate_act_is_not_checked_with_the_missing_rows_named_and_no_row_passes_on_it(self):
        rows = base_rows() + [("founder", "CREATE-INFO", "R1", "_", None, S), ("founder", "approve-rule", "R1", "_", None, S), ("alice", "DO", "staff", "_", None, "R1")]
        c, cand, rep = run_copy(rows)
        n = len(rows)
        self.assertEqual(cell(rep, n, "c5region"), RC.NOTCHK)                 # an act citing a decided rule: no region rows in this copy
        self.assertIn("no region rows", rep.why[(n, "c5region")])
        self.assertEqual(cell(rep, 18, "c5region"), RC.NA)                     # a creator's assertion cites the sealing row's form: a z row, not under a region
        self.assertEqual(cell(rep, 1, "c5region"), RC.NA)                      # a bootstrap row
        self.assertEqual(cell(rep, n - 1, "c5region"), RC.NA)                  # a decision row is a row of a rule's lifecycle, not a gate act
        self.assertFalse([k for k in range(1, n + 1) if cell(rep, k, "c5region") == RC.PASS])

    def test_check_5_region_half_the_worked_cases_of_build_c1_read_over_the_side_file_c15b_and_c16b_are_refused(self):
        c, cand, rep = run_copy(base_rows())
        reg = RC.region_cases(cand, None)
        self.assertEqual(len(reg["side_sha"]), 64)
        rows = dict((r[0], r) for r in reg["rows"])
        for case in ("C15b", "C16b"):                                          # L23 (a protected pack is not amendable through the gate) and L07 (power passes to a human only)
            self.assertEqual((rows[case][1], rows[case][2], rows[case][3], rows[case][5]), ("REFUSED", "REFUSE", "no region rows", "yes"), case)
        self.assertEqual(reg["red"], [])
        self.assertIn("no region rows in the candidate", reg["note"])

    def test_an_actor_with_no_placement_is_reported_no_placement_yet_never_passed(self):
        c, cand, rep = run_copy(base_rows())
        self.assertEqual(cell(rep, 13, "c1"), RC.NOTCHK)
        self.assertIn("no placement yet", rep.why[(13, "c1")])


class T2PlantsOfTheSevenChecks(unittest.TestCase):
    def test_check_1_an_actor_whose_class_is_retired_is_refused(self):
        rows = base_rows() + [("founder", "op:CREATE-RELATIONSHIP", "staff", "staff", "gone", S), ("alice", "DO", "alice", "_", None, S)]
        c, cand, rep = run_copy(rows)
        n = len(rows)
        self.assertEqual(cell(rep, n, "c1"), RC.REFUSE)
        self.assertIn("no class in force", rep.why[(n, "c1")])
        self.assertEqual(cell(rep, 18, "c1"), RC.PASS)      # the act before the retirement is read in its own time (the tables hold only earlier rows)

    def test_check_2_an_action_that_is_no_operation_is_refused_by_name(self):
        rows = base_rows() + [("alice", "staff", "alice", "_", None, S)]
        c, cand, rep = run_copy(rows)
        n = len(rows)
        self.assertEqual(cell(rep, n, "c2"), RC.REFUSE)
        self.assertIn("the action staff is no operation", rep.why[(n, "c2")])

    def test_check_3_a_target_born_later_is_refused_a_birth_rows_own_object_and_target_pass(self):
        rows = base_rows() + [("alice", "DO", "alice", "later", None, S), ("founder", "CREATE-INFO", "later", "_", None, S), ("founder", "CREATE-INFO", "child", "child", None, S)]
        c, cand, rep = run_copy(rows)
        n = len(base_rows()) + 1
        self.assertEqual(cell(rep, n, "c3"), RC.REFUSE)
        self.assertIn("was created at line %d" % (n + 1), rep.why[(n, "c3")])
        self.assertEqual(cell(rep, n + 1, "c3"), RC.PASS)            # the birth row of 'later'
        self.assertEqual(cell(rep, n + 2, "c3"), RC.PASS)            # a birth row's own object appearing as its target is exempt

    def test_check_3_a_name_with_no_birth_row_is_refused(self):
        c = Copy(base_rows() + [("alice", "DO", "alice", "ghost", None, S)])
        c.pos["ghost"] = 999                                         # an id no row has as object
        d = tempfile.mkdtemp(prefix="awigos-rowcheck-")
        try:
            c.write(d)
            rep = RC.run_checks(RC.read_candidate(d))
        finally:
            shutil.rmtree(d, ignore_errors=True)
        self.assertEqual(rep.cells[len(c.script)]["c3"], RC.REFUSE)
        self.assertIn("has no birth row", rep.why[(len(c.script), "c3")])

    def with_detail(self, rows, detail_of):
        """The rows then one act of alice whose target piece carries the detail detail_of(copy) -> (rep, its line)."""
        cc = Copy(rows + [("alice", "DO", "alice", "staff", None, S)])
        d = tempfile.mkdtemp(prefix="awigos-rowcheck-")
        try:
            cc.write(d)
            lines = open(os.path.join(d, "candidate-founding.lines"), encoding="utf-8").read().split("\n")
            parts = lines[-2].split(" ")
            parts[3] = parts[3] + ":" + detail_of(cc)
            lines[-2] = " ".join(parts)
            open(os.path.join(d, "candidate-founding.lines"), "w", encoding="utf-8").write("\n".join(lines))
            return RC.run_checks(RC.read_candidate(d)), len(cc.script)
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def colour_rows(self, nest_red=True, nest_green=True, choices=True):
        r = base_rows() + [("founder", "CREATE-INFO", "colour", "_", None, S), ("founder", "CREATE-INFO", "injective values", "_", None, S), ("founder", "op:CREATE-RELATIONSHIP", "colour", "injective values", "field-kind", S),
                           ("founder", "CREATE-INFO", "red", "_", None, S), ("founder", "CREATE-INFO", "green", "_", None, S), ("founder", "CREATE-INFO", "blue", "_", None, S)]
        if choices and nest_red:
            r.append(("founder", "op:CREATE-RELATIONSHIP", "red", "colour", "EM", S))
        if choices and nest_green:
            r.append(("founder", "op:CREATE-RELATIONSHIP", "green", "colour", "EM", S))
        return r

    def test_check_4_a_value_outside_its_definition_is_refused_a_choice_of_it_passes(self):
        rep, n = self.with_detail(self.colour_rows(), lambda cc: "%s-%s" % (cc.idof("colour"), cc.idof("red")))
        self.assertEqual(rep.cells[n]["c4"], RC.PASS, rep.why.get((n, "c4")))
        rep, n = self.with_detail(self.colour_rows(), lambda cc: "%s-%s" % (cc.idof("colour"), cc.idof("blue")))          # blue is born and is no choice nested in colour
        self.assertEqual(rep.cells[n]["c4"], RC.REFUSE)
        self.assertIn("not a thing of the line", rep.why[(n, "c4")])

    def test_check_4_a_value_in_a_dimension_not_attached_is_refused_at_the_attachment_by_name(self):
        rep, n = self.with_detail(self.colour_rows(choices=False), lambda cc: "%s-%s" % (cc.idof("colour"), cc.idof("red")))
        self.assertEqual(rep.cells[n]["c4"], RC.REFUSE)
        self.assertIn("is not attached", rep.why[(n, "c4")])             # the range is not stated, so the module's dimension holds no value

    def test_check_4_a_class_whose_nesting_link_is_dropped_loses_its_choice(self):
        rep, n = self.with_detail(self.colour_rows(nest_red=False), lambda cc: "%s-%s" % (cc.idof("colour"), cc.idof("red")))
        self.assertEqual(rep.cells[n]["c4"], RC.REFUSE)                   # red has no nesting link in colour (dropped): it is no choice of the definition
        rep, n = self.with_detail(self.colour_rows(nest_red=True), lambda cc: "%s-%s" % (cc.idof("colour"), cc.idof("red")))
        self.assertEqual(rep.cells[n]["c4"], RC.PASS)

    def test_check_4_a_detail_naming_a_thing_born_later_is_refused(self):
        rep, n = self.with_detail(self.colour_rows(), lambda cc: "%s-%s" % (cc.idof("colour"), RC.LF.id_text(len(cc.script) + 5)))
        self.assertEqual(rep.cells[n]["c4"], RC.REFUSE)

    def test_check_4_a_parameter_with_no_definition_rows_is_not_checked_never_passed(self):
        c, cand, rep = run_copy(base_rows())
        self.assertIn(cell(rep, 17, "c4"), (RC.NOTCHK, RC.NA))
        self.assertNotEqual(cell(rep, 17, "c4"), RC.PASS)

    def test_check_5_a_rule_decided_after_the_act_is_refused_one_decided_before_passes_one_never_decided_is_not_checked(self):
        rows = base_rows() + [("founder", "CREATE-INFO", "R1", "_", None, S), ("alice", "DO", "staff", "_", None, "R1"), ("founder", "approve-rule", "R1", "_", None, S), ("alice", "DO", "staff", "_", None, "R1")]
        c, cand, rep = run_copy(rows)
        before, after = len(base_rows()) + 2, len(base_rows()) + 4
        self.assertEqual(cell(rep, before, "c5cite"), RC.REFUSE)
        self.assertIn("decided only at line %d" % (len(base_rows()) + 3), rep.why[(before, "c5cite")])
        self.assertEqual(cell(rep, after, "c5cite"), RC.PASS)
        c, cand, rep = run_copy(base_rows() + [("founder", "CREATE-INFO", "R9", "_", None, S), ("alice", "DO", "staff", "_", None, "R9")])
        n = len(c.script)
        self.assertEqual(cell(rep, n, "c5cite"), RC.NOTCHK)
        self.assertIn("no decision row", rep.why[(n, "c5cite")])

    def test_check_5_a_z_row_citing_the_sealing_rows_form_passes_a_row_citing_nothing_is_refused_whoever_its_actor_is(self):
        # mtr :9667 (3) (a): the exemption by the actor NAME PC_RUNTIME is retired, not re-keyed. L3: a creator's assertion cites the sealing row's written form and nothing else.
        rows = base_rows() + [("founder", "CREATE-INFO", "PC_RUNTIME", "_", None, S), ("founder", "CREATE-INFO", "z-ok", "_", None, S), ("founder", "CREATE-INFO", "z-none", "_", None, "_"),
                              ("PC_RUNTIME", "CREATE-INFO", "z-old-actor", "_", None, "_"), ("CREATE-OP", "CREATE-INFO", "z-op-actor", "_", None, "_")]
        c, cand, rep = run_copy(rows)
        n = len(rows)
        self.assertEqual(cell(rep, n - 3, "c5cite"), RC.PASS)                                                # cites the seal
        for k in (n - 2, n - 1, n):                                                                          # cite nothing: refused, the old bootstrap names (a founder, PC_RUNTIME, CREATE-OP) buy no exemption
            self.assertEqual(cell(rep, k, "c5cite"), RC.REFUSE, k)
            self.assertIn("cites the sealing row's written form and nothing else", rep.why[(k, "c5cite")])
        self.assertEqual(RC.owner_of(rep.why[(n, "c5cite")]), "OR1 (the cite map, mtr :9667 (2))")

    def test_check_5_the_bootstrap_names_are_gone_from_the_checker(self):
        self.assertFalse(hasattr(RC, "BOOTSTRAP_ACTORS"))
        self.assertFalse(hasattr(RC, "BOOTSTRAP_ACTS"))

    def test_check_5_a_row_citing_no_rule_after_the_sealing_row_is_refused(self):
        c, cand, rep = run_copy(base_rows() + [("alice", "DO", "alice", "_", None, "_")])
        self.assertEqual(cell(rep, len(c.script), "c5cite"), RC.REFUSE)

    def test_check_6_a_venn2_word_against_the_ends_extents(self):
        base = base_rows() + [("founder", "CREATE-INFO", "A", "_", None, S, {"extent": {"x": [2, 5]}}), ("founder", "CREATE-INFO", "B", "_", None, S, {"extent": {"x": [1, 10]}})]
        right = base + [("founder", "op:CREATE-RELATIONSHIP", "A", "B", "NS", S)]
        c, cand, rep = run_copy(right)
        self.assertEqual(cell(rep, len(c.script), "c6"), RC.REFUSE)          # A is inside B and no end is shared: the module reads EM, so the word NS disagrees
        self.assertIn("the module reads EM", rep.why[(len(c.script), "c6")])
        em = base + [("founder", "op:CREATE-RELATIONSHIP", "A", "B", "EM", S)]
        c, cand, rep = run_copy(em)
        self.assertEqual(cell(rep, len(c.script), "c6"), RC.PASS)
        ur = base_rows() + [("founder", "CREATE-INFO", "A", "_", None, S), ("founder", "CREATE-INFO", "B", "_", None, S), ("founder", "op:CREATE-RELATIONSHIP", "A", "B", "NS", S)]
        c, cand, rep = run_copy(ur)
        self.assertEqual(cell(rep, len(c.script), "c6"), RC.NOTCHK)           # no extent rows on the ends: not checked, never passed
        self.assertIn("carry no extent", rep.why[(len(c.script), "c6")])

    def test_check_7_a_birth_that_carries_another_line_position_and_a_malformed_time_are_refused(self):
        rows = base_rows() + [("founder", "CREATE-INFO", "late", "_", None, S)]
        n = len(rows)
        c, cand, rep = run_copy(rows, tamper={"birth_id": (n, RC.LF.id_text(n + 7))})
        self.assertEqual(cell(rep, n, "c7"), RC.REFUSE)
        self.assertIn("never carried", rep.why[(n, "c7")])
        c, cand, rep = run_copy(rows, tamper={"time": (n, "short")})
        self.assertEqual(cell(rep, n, "c7"), RC.REFUSE)

    def test_times_are_not_an_order_two_rows_with_one_time_and_times_against_line_order_both_pass_check_7(self):
        rows = base_rows() + [("founder", "CREATE-INFO", "x1", "_", None, S), ("founder", "CREATE-INFO", "x2", "_", None, S)]
        c, cand, rep = run_copy(rows, tamper={"time": (len(rows), "0000000000000")})
        self.assertEqual(cell(rep, len(rows), "c7"), RC.PASS)                   # an earlier time on a later line is kept as reported
        self.assertEqual(cell(rep, len(rows) - 1, "c7"), RC.PASS)               # two rows may repeat one time


class T2bKinds(unittest.TestCase):
    """mtr :9544 (1a): check 2 reads a row's KIND first; the order reasons are CC4's."""

    def kind_rows(self):
        return base_rows() + [("founder", "CREATE-INFO", "refuse", "_", None, S), ("founder", "CREATE-INFO", "draft-rule", "_", None, S), ("founder", "CREATE-INFO", "any-action", "_", None, S),
                              ("founder", "CREATE-INFO", "append_op", "_", None, S), ("founder", "CREATE-INFO", "stray", "_", None, S),
                              ("alice", "refuse", "alice", "_", None, S), ("alice", "draft-rule", "alice", "_", None, S), ("alice", "any-action", "alice", "_", None, S), ("alice", "append_op", "alice", "_", None, S),
                              ("alice", "stray", "alice", "_", None, S)]

    def test_decision_and_drafted_rows_need_no_operation_the_listed_words_are_listed_a_stray_word_is_still_refused(self):
        c, cand, rep = run_copy(self.kind_rows())
        n = len(self.kind_rows())
        self.assertEqual([cell(rep, n - 4, "c2"), cell(rep, n - 3, "c2")], [RC.NA, RC.NA])          # refuse is a decision row, draft-rule a drafted rule
        self.assertIn("decision row", rep.why[(n - 4, "c2")])
        self.assertEqual([cell(rep, n - 2, "c2"), cell(rep, n - 1, "c2")], [RC.NOTCHK, RC.NOTCHK])   # any-action and append_op: LISTED
        self.assertIn("FORM of the old writing", rep.why[(n - 2, "c2")])
        self.assertEqual(cell(rep, n, "c2"), RC.REFUSE)                                                 # a word of no kind that no CREATE-OP row created
        self.assertEqual([x[1] for x in rep.listed], ["any-action", "append_op"])
        self.assertEqual(sorted(k[0] for k in rep.kinds), ["decision row", "drafted rule", "listed", "listed"])

    def test_a_refusal_of_the_order_is_owned_by_cc4_any_other_has_no_owner_yet(self):
        self.assertEqual(RC.owner_of("the rule BOOT-INT is decided only at line 449, after this line"), "CC4 (the genesis order)")
        self.assertEqual(RC.owner_of("the action FOUND-STORE is created at line 7, after this line"), "CC4 (the genesis order)")
        self.assertEqual(RC.owner_of("the action staff is no operation: no CREATE-OP row created it (declaration row missing)"), "UNOWNED")

    def test_a_worked_case_the_side_file_answers_as_written_and_the_candidate_rows_do_not_is_rg1s_inferred(self):
        self.assertTrue(RC.case_owner(("C03b", "REFUSED", "REFUSE", "ALLOW", "DRAFT/wide-sight", "NO")).startswith("RG1"))
        self.assertEqual(RC.case_owner(("C99", "ALLOWED", "REFUSE", "REFUSE", "L4", "NO")), "UNOWNED")          # the side file itself differs from the written answer: nobody yet

    def test_the_report_writes_the_owner_the_listed_rows_and_the_kinds(self):
        d = tempfile.mkdtemp(prefix="awigos-rowcheck-")
        try:
            Copy(self.kind_rows()).write(d)
            self.assertEqual(RC.main([d, "--no-cases"]), 1)
            names = sorted(os.listdir(os.path.join(d, "row-check")))
            self.assertIn("LISTED.tsv", names)
            self.assertIn("ACT-KINDS.tsv", names)
            reds = open(os.path.join(d, "row-check", "REDS.tsv"), encoding="utf-8").read().splitlines()
            self.assertEqual(reds[0].split("\t")[-1], "owner")
            self.assertEqual(reds[1].split("\t")[-1], "UNOWNED")
        finally:
            shutil.rmtree(d, ignore_errors=True)


class T2cRegionByAct(unittest.TestCase):
    """mtr :9578 (5b): the region rows are read BY ACT, not as one block from the first region row."""

    def rows(self):
        S_ = S
        return base_rows() + [("founder", "approve-rule", "rule-one", "_", None, S_),                               # the old record's own decision row of the rule: BEFORE the store's scope row, not the store's
                              ("founder", "CREATE-INFO", "region", "_", None, S_), ("founder", "CREATE-INFO", "holds", "_", None, S_), ("founder", "CREATE-INFO", "scope", "_", None, S_),
                              ("founder", "CREATE-INFO", "axis-a", "_", None, S_), ("founder", "CREATE-INFO", "cls", "_", None, S_),
                              ("founder", "region", "cls", "axis-a", None, S_), ("alice", "DO", "alice", "_", None, S_),                         # a gate act BETWEEN region rows
                              ("founder", "holds", "cls", "alice", None, S_), ("alice", "DO", "staff", "_", None, S_),
                              ("founder", "scope", "rule-one", "cls", None, S_), ("alice", "DO", "alice", "_", None, S_),
                              ("founder", "approve-rule", "rule-one", "_", None, S_), ("founder", "approve-rule", "other-rule", "_", None, S_)]

    def test_the_region_store_rows_are_found_by_act_wherever_they_stand_and_a_decision_row_only_after_its_rules_scope_row(self):
        c, cand, rep = run_copy(self.rows())
        idx = RC.region_row_lines(cand)
        names = [(n, cand.name(cand.rows[n - 1].action), cand.name(cand.rows[n - 1].obj)) for n in idx]
        self.assertEqual([x[1] for x in names], ["region", "holds", "scope", "approve-rule"])               # no gate act between them is taken in, the old approve-rule of rule-one (before the scope row) is not, other-rule has no scope row
        self.assertEqual(names[-1][2], "rule-one")
        first_decide = idx[-1]
        c2, cand2, rep2 = run_copy(self.rows())
        before = [n for n in range(1, len(c2.script) + 1) if cand2.name(cand2.rows[n - 1].action) == "DO"]
        self.assertTrue(all(rep2.cells[n]["c5region"] == RC.NA for n in before))                         # these acts cite the sealing row's form: creator's assertions, not applicable

    def test_a_copy_with_no_region_row_has_no_region_lines(self):
        c, cand, rep = run_copy(base_rows())
        self.assertEqual(RC.region_row_lines(cand), [])


class T2dAssertedRuleInForce(unittest.TestCase):
    """mtr :9667 (3) (b): an asserted rule (no decide row, section 4 step 4) is IN FORCE FROM ITS OWN ASSERTION ROW, the last row of its region rows; every gate act from there on is read as passing or refused."""

    def store(self):
        r = base_rows()
        for nm in ("region", "holds", "scope", "outcome", "cite", "actor", "operation", "object", "target", "OUT.permit", "LAW1", "C-actor", "C-op", "C-obj", "C-tgt", "o1", "o2", "t1", "R-ast"):
            r.append(("founder", "CREATE-INFO", nm, "_", None, S))
        r.append(("CREATE-OP", "CREATE-OP", "OPX", "_", None, S))
        for axis, cls, members in (("actor", "C-actor", ["alice"]), ("operation", "C-op", ["OPX"]), ("object", "C-obj", ["o1"]), ("target", "C-tgt", ["t1"])):
            r.append(("founder", ("region", axis), "RGN.%s.%s" % (axis, cls), cls, None, S))
            for m in members:
                r.append(("founder", ("holds", axis), m, "RGN.%s.%s" % (axis, cls), None, S))
                r.append(("founder", ("region", axis), "RGN.%s.%s" % (axis, m), m, None, S))
                r.append(("founder", ("holds", axis), m, "RGN.%s.%s" % (axis, m), None, S))
        for t in ("o2",):
            r.append(("founder", ("region", "object"), "RGN.object.%s" % t, t, None, S))
            r.append(("founder", ("holds", "object"), t, "RGN.object.%s" % t, None, S))
        return r

    def rule_rows(self):
        r = [("founder", ("scope", axis), "R-ast", cls, None, S) for axis, cls in (("actor", "C-actor"), ("operation", "C-op"), ("object", "C-obj"), ("target", "C-tgt"))]
        r.append(("founder", "outcome", "R-ast", "OUT.permit", None, S))
        r.append(("founder", "cite", "R-ast", "LAW1", None, S))              # the LAST row of the rule's region rows: its own assertion, no decide row
        return r

    def act(self, obj, tgt):
        return ("alice", "OPX", obj, tgt, None, "R-ast")

    def test_an_asserted_rule_is_in_force_from_its_last_region_row_the_owners_act_in_its_region_passes_outside_is_refused(self):
        rows = self.store() + [self.act("o1", "t1")] + self.rule_rows()[:-1] + [self.act("o1", "t1")] + self.rule_rows()[-1:] + [self.act("o1", "t1"), self.act("o2", "t1")]
        c, cand, rep = run_copy(rows, cases=True)
        n = len(c.script)
        before, mid, inside, outside = n - 9, n - 3, n - 1, n          # the first act, the act between the outcome row and the assertion row, the act after it, the act outside
        # the scope and outcome rows are there but the assertion row (cite) is not yet: no rule in force at the line position
        self.assertEqual(cell(rep, before, "c5region"), RC.NOTCHK)
        self.assertIn("no rule is in force at this line position", rep.why[(before, "c5region")])
        self.assertEqual(cell(rep, mid, "c5region"), RC.NOTCHK)
        self.assertEqual(RC.region_inforce_first(cand, RC.region_row_lines(cand)), n - 2)         # in force from the cite row's own line, not from a decide row (there is none)
        self.assertEqual(cell(rep, inside, "c5region"), RC.PASS)
        self.assertIn("ALLOW citing R-ast", rep.why[(inside, "c5region")])
        self.assertEqual(cell(rep, outside, "c5region"), RC.REFUSE)
        self.assertIn("the act is refused by the regions: L4 by membership", rep.why[(outside, "c5region")])
        self.assertEqual(RC.owner_of(rep.why[(outside, "c5region")]), "LISTED for mtr's word (:9630 (3)), never re-attributed")
        self.assertEqual((rep.acts["passed"], rep.acts["refused"]), (1, 1))

    def test_an_act_whose_object_is_no_thing_of_its_axis_is_refused_by_form_and_listed(self):
        rows = self.store() + self.rule_rows() + [("alice", "OPX", "stranger", "t1", None, "R-ast")]
        rows.insert(self.store().__len__(), ("founder", "CREATE-INFO", "stranger", "_", None, S))
        c, cand, rep = run_copy(rows, cases=True)
        n = len(c.script)
        self.assertEqual(cell(rep, n, "c5region"), RC.REFUSE)
        self.assertIn("form:not-a-thing-of-the-axis by form on the axis object", rep.why[(n, "c5region")])
        self.assertIn(("form", "form:not-a-thing-of-the-axis", "object"), rep.acts["kinds"])

    def test_the_owner_acts_after_the_cut_are_counted_by_state(self):
        rows = self.store() + self.rule_rows() + [("founder", "CREATE-INFO", "owner", "_", None, S), ("founder", "CREATE-INFO", "recording-office", "_", None, S), ("alice", "OPX", "o1", "t1", None, "R-ast")]
        c, cand, rep = run_copy(rows, cases=True)
        self.assertEqual(rep.acts["cut"], len(c.script) - 1)
        self.assertEqual(rep.acts["owner"].get("passed", 0), 0)               # alice is not named 'owner'; the count follows the actor named owner only
        rows[-1] = ("owner", "OPX", "o1", "t1", None, "R-ast")
        c, cand, rep = run_copy(rows, cases=True)
        self.assertEqual(rep.acts["owner"]["refused"] + rep.acts["owner"].get("passed", 0), 1)


class T2eTheLoopIsTheDecider(unittest.TestCase):
    """AWIG-BLOCK1 part 1 (segment 3B, mtr :9818): check 5's region half decides each gate act by THE LOOP'S decide (tools/gate_loop/loop.py) over the candidate's own rows; the generator's rule book (rules_as_regions Record.decide) is no longer called per row.
    The nesting links of the record (NS and EM) are read by the loop: a thing born without a region and placed in a thing of the axis lies in its region."""

    def store(self):
        return T2dAssertedRuleInForce().store() + [("founder", "CREATE-INFO", "o3", "_", None, S)]

    def rules(self):
        return T2dAssertedRuleInForce().rule_rows()

    def test_the_per_row_gate_act_is_decided_by_the_loop_and_the_rule_book_is_not_called(self):
        import inspect
        src = inspect.getsource(RC.region_acts)
        self.assertIn("loop.decide(act, lrec, w[\"rows\"] if w is not None else None, told[\"form\"] if told is not None and lrec.lists_a_member_at(n) else None)", src)          # AWIG-MB1 part C: the call re-pointed; a creating row is given the rows of its write found by the one function, every other row None; AWIG-FR1 part 1C: the told form of a member row is passed as the ONE new argument
        self.assertIn("told = lrec.act_of_write(n,", src)          # FR1 part 1E: the checker reads the ONE telling (act_of_write), which tells the write of a creating row, a repeat creating row inside its birth write and the owner's creating write of a thing born before the cut
        self.assertIn("w = {\"rows\": told[\"rows\"]} if told is not None and told[\"rows\"] is not None else None", src)
        self.assertNotIn("write_told_of(n)", src)          # no telling of its own in the checker
        self.assertNotIn(".decide(point", src)
        self.assertNotIn("rec.decide", src)
        self.assertNotIn("rar.", src)
        self.assertNotIn("def scratch_positions", open(RC_PATH, encoding="utf-8").read())

    def test_a_thing_born_with_no_region_is_refused_by_form_and_placed_in_a_thing_of_the_axis_it_lies_in_its_region(self):
        base = self.store() + self.rules()
        c, cand, rep = run_copy(base + [("alice", "OPX", "o3", "t1", None, "R-ast")], cases=True)
        n = len(c.script)
        self.assertEqual(cell(rep, n, "c5region"), RC.REFUSE)
        self.assertIn("form:not-a-thing-of-the-axis by form on the axis object", rep.why[(n, "c5region")])          # as before: o3 is born and has no region
        placed = base + [("founder", "op:CREATE-RELATIONSHIP", "o3", "o1", "EM", S), ("alice", "OPX", "o3", "t1", None, "R-ast")]
        c2, cand2, rep2 = run_copy(placed, cases=True)
        n2 = len(c2.script)
        self.assertEqual(cell(rep2, n2, "c5region"), RC.PASS)
        self.assertIn("ALLOW citing R-ast", rep2.why[(n2, "c5region")])          # o3 EM o1, and the rule's object class holds o1
        ns = base + [("founder", "op:CREATE-RELATIONSHIP", "o3", "o1", "NS", S), ("alice", "OPX", "o3", "t1", None, "R-ast")]
        self.assertEqual(cell(run_copy(ns, cases=True)[2], len(ns) , "c5region"), RC.PASS)                      # NS reads the same
        beside = base + [("founder", "CREATE-INFO", "AD", "_", None, S), ("founder", "op:CREATE-RELATIONSHIP", "o3", "o1", "AD", S), ("alice", "OPX", "o3", "t1", None, "R-ast")]
        self.assertEqual(cell(run_copy(beside, cases=True)[2], len(beside), "c5region"), RC.REFUSE)              # AD is not nesting: refused by form as before

    def test_plant_a_checker_that_ignores_the_placement_refuses_the_placed_thing_red(self):
        placed = self.store() + self.rules() + [("founder", "op:CREATE-RELATIONSHIP", "o3", "o1", "EM", S), ("alice", "OPX", "o3", "t1", None, "R-ast")]
        src = open(os.path.join(REPO, "tools", "constitution", "loop.py"), encoding="utf-8").read()
        old = 'NEST_IN, NEST_OUT = ("NS", "EM"), ("NSi", "EMi")'
        self.assertEqual(src.count(old), 1)
        with tempfile.TemporaryDirectory() as w:                                    # a copy of the whole package under another package name, whose loop reads no nesting; the checker under test is imported from it
            root = os.path.join(w, "tree")
            pkg = os.path.join(root, "tools", "planted_constitution")
            shutil.copytree(os.path.join(REPO, "tools", "constitution"), pkg, ignore=shutil.ignore_patterns("__pycache__"))
            for sub in ("src", "planning"):
                os.symlink(os.path.join(REPO, sub), os.path.join(root, sub))
            open(os.path.join(pkg, "loop.py"), "w", encoding="utf-8").write(src.replace(old, 'NEST_IN, NEST_OUT = (), ()'))
            spec = importlib.util.spec_from_file_location("planted_constitution_nest", os.path.join(pkg, "__init__.py"), submodule_search_locations=[pkg])
            package = importlib.util.module_from_spec(spec)
            sys.modules[spec.name] = package
            keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True
            try:
                spec.loader.exec_module(package)
                planted = importlib.import_module(spec.name + ".row_check")
                d = tempfile.mkdtemp(prefix="awigos-rowcheck-")
                try:
                    c = Copy(placed)
                    c.write(d)
                    rep = planted.run_checks(planted.read_candidate(d), cases=True)
                finally:
                    shutil.rmtree(d, ignore_errors=True)
            finally:
                sys.dont_write_bytecode = keep
                for name in [n for n in sys.modules if n == spec.name or n.startswith(spec.name + ".")]:
                    del sys.modules[name]
        self.assertEqual(rep.cells[len(placed)]["c5region"], RC.REFUSE)          # the planted loop reads no link: the placed thing is refused by form, so the test above is red against it


class T2fTheRegionHalfReadsAMemberAtTheRowsOwnLine(unittest.TestCase):
    """AWIG-MB1 part A (the architect's ruling of 13 Nov on membership read at the act's line, case 1, through the checker): each gate act is decided at its OWN line, so a holds row laid after an act leaves that act's cell as it
    was; the same act after the row passes. o5 has a region of its own; the rule's object class C-obj holds o5 only from the later row."""

    def test_a_holds_row_after_an_act_leaves_its_cell_refused_and_the_act_after_the_row_passes(self):
        t = T2dAssertedRuleInForce()
        rows = t.store() + [("founder", "CREATE-INFO", "o5", "_", None, S), ("founder", ("region", "object"), "RGN.object.o5", "o5", None, S), ("founder", ("holds", "object"), "o5", "RGN.object.o5", None, S)]
        rows += t.rule_rows() + [t.act("o5", "t1"), ("founder", ("holds", "object"), "o5", "RGN.object.C-obj", None, S), t.act("o5", "t1")]
        c, cand, rep = run_copy(rows, cases=True)
        n = len(c.script)
        self.assertEqual(cell(rep, n - 2, "c5region"), RC.REFUSE)
        self.assertIn("the act is refused by the regions: L4 by membership", rep.why[(n - 2, "c5region")])
        self.assertEqual(cell(rep, n, "c5region"), RC.PASS)
        self.assertIn("ALLOW citing R-ast", rep.why[(n, "c5region")])


class T2gTheRegionHalfGivesACreatingRowTheLinksOfItsWrite(unittest.TestCase):
    """AWIG-MB1 part C (design point 3; the architect's ruling of 13 Nov on membership, M2 item 2: a row of the act's own write counts at its line): the region half decides a CREATING ROW (a CREATE- act whose line is the birth line of its
    object) with the links of its birth write, found by the loop's one function of the write; every other row is asked as before. The asserted rule R-ast of T2d with CREATE-INFO added to its operation class: alice's creating act of n1
    with target t1 is allowed where its object lies in o1, which the rule's object class holds."""

    def store(self):
        r = T2dAssertedRuleInForce().store()
        r += [("founder", ("holds", "operation"), "CREATE-INFO", "RGN.operation.C-op", None, S), ("founder", ("region", "operation"), "RGN.operation.CREATE-INFO", "CREATE-INFO", None, S),
              ("founder", ("holds", "operation"), "CREATE-INFO", "RGN.operation.CREATE-INFO", None, S)]
        return r + T2dAssertedRuleInForce().rule_rows()

    def test_a_creating_act_placed_only_by_its_own_writes_link_after_its_line_is_allowed_and_without_the_write_it_was_refused_by_form(self):
        rows = self.store() + [("alice", "CREATE-INFO", "n1", "t1", None, "R-ast"), ("founder", "op:CREATE-RELATIONSHIP", "n1", "o1", "EM", S)]
        c, cand, rep = run_copy(rows, cases=True)
        n = len(c.script) - 1          # the creating row; its placement stands at the next line
        self.assertEqual(cell(rep, n, "c5region"), RC.PASS)
        self.assertIn("ALLOW citing R-ast", rep.why[(n, "c5region")])          # before this part: refused by form on the axis object (no own rows were given)

    def test_a_link_to_an_end_born_after_the_act_is_left_out_and_the_cell_is_decided_never_not_checked(self):
        rows = self.store() + [("alice", "CREATE-INFO", "n2", "t1", None, "R-ast"), ("founder", "op:CREATE-RELATIONSHIP", "n2", "o1", "EM", S), ("founder", "CREATE-INFO", "late", "_", None, S),
                               ("founder", "op:CREATE-RELATIONSHIP", "n2", "late", "EM", S)]
        c, cand, rep = run_copy(rows, cases=True)
        n = len(c.script) - 3
        self.assertEqual(cell(rep, n, "c5region"), RC.PASS)          # the link into late (born after the act) belongs to late's write: given, it would raise and the cell would read not checked
        self.assertNotIn((n, "c5region"), [(k, ck) for (k, ck), v in rep.why.items() if "cannot read" in v])

    def test_a_create_row_that_is_no_birth_of_its_object_is_asked_as_before_with_no_write(self):
        """A control: n3 is born by founder with no placement below the second CREATE-INFO row on it, by alice, whose line is no birth line of n3; its placement after that row is n3's birth write's, never this row's: refused by form as before."""
        rows = self.store() + [("founder", "CREATE-INFO", "n3", "_", None, S), ("alice", "CREATE-INFO", "n3", "t1", None, "R-ast"), ("founder", "op:CREATE-RELATIONSHIP", "n3", "o1", "EM", S)]
        c, cand, rep = run_copy(rows, cases=True)
        n = len(c.script) - 1
        self.assertEqual(cell(rep, n, "c5region"), RC.REFUSE)
        self.assertIn("form:not-a-thing-of-the-axis by form on the axis object", rep.why[(n, "c5region")])

    def kind_rows(self):
        """A kind class kc: the mark class:kind, and kc nested in it (the loop reads a kind class as a thing with a link of a nesting word into the mark)."""
        return [("founder", "CREATE-INFO", "class:kind", "_", None, S), ("founder", "CREATE-INFO", "kc", "_", None, S), ("founder", "op:CREATE-RELATIONSHIP", "kc", "class:kind", "NS", S)]

    def test_a_repeat_creating_row_inside_its_birth_write_is_decided_with_the_rows_of_that_write(self):
        """AWIG-WD2: alice births n4 and repeats the creating row; the placement of n4 into o1 and its kind link into kc stand after, in the same write: the repeat row is decided with the write's rows (read without them it was refused by form)."""
        rows = self.store() + self.kind_rows() + [("alice", "CREATE-INFO", "n4", "t1", None, "R-ast"), ("alice", "CREATE-INFO", "n4", "t1", None, "R-ast"), ("founder", "op:CREATE-RELATIONSHIP", "n4", "o1", "EM", S),
                                                  ("founder", "op:CREATE-RELATIONSHIP", "n4", "kc", "EM", S)]
        c, cand, rep = run_copy(rows, cases=True)
        n = len(c.script) - 2          # the repeat row; the birth row stands before it, the placement and the kind link after
        self.assertEqual(cell(rep, n - 1, "c5region"), RC.PASS)          # the birth row, as before
        self.assertEqual(cell(rep, n, "c5region"), RC.PASS)
        self.assertIn("ALLOW citing R-ast", rep.why[(n, "c5region")])          # before this part: refused by form on the axis object (a creating row on a born thing carried no rows)

    def test_a_repeat_creating_row_by_another_hand_inside_the_span_is_asked_as_before(self):
        rows = self.store() + self.kind_rows() + [("founder", "CREATE-INFO", "n6", "_", None, S), ("alice", "CREATE-INFO", "n6", "t1", None, "R-ast"), ("founder", "op:CREATE-RELATIONSHIP", "n6", "o1", "EM", S),
                                                  ("founder", "op:CREATE-RELATIONSHIP", "n6", "kc", "EM", S)]
        c, cand, rep = run_copy(rows, cases=True)
        n = len(c.script) - 2
        self.assertEqual(cell(rep, n, "c5region"), RC.REFUSE)          # alice's row inside founder's write: by another hand, an act of its own: refused by form as before
        self.assertIn("form:not-a-thing-of-the-axis by form on the axis object", rep.why[(n, "c5region")])

    def test_a_repeat_creating_row_past_the_kind_link_is_asked_as_before(self):
        rows = self.store() + self.kind_rows() + [("alice", "CREATE-INFO", "n7", "t1", None, "R-ast"), ("founder", "op:CREATE-RELATIONSHIP", "n7", "o1", "EM", S), ("founder", "op:CREATE-RELATIONSHIP", "n7", "kc", "EM", S),
                                                  ("alice", "CREATE-INFO", "n7", "t1", None, "R-ast")]
        c, cand, rep = run_copy(rows, cases=True)
        n = len(c.script)          # the repeat row stands after the kind link: placed by the record's own rows below it, decided as before with no rows
        self.assertEqual(cell(rep, n, "c5region"), RC.PASS)


class T2hTheRegionHalfAsksARulesWriteOnceAtItsFirstRow(unittest.TestCase):
    """AWIG-FR1 part 1C R3 (archi :10334 (1), :10474 T6): check 5's region half asks a rule's WRITE ONCE, at the rule's first row (its draft-rule row), the write told by the loop's one function (loop.Record.rule_write); the rule's other rows are no gate acts here and stay not applicable. The founding rule R-ast (actor alice, operation CREATE-RULE,
    object class C-obj, target class C-tgt, both sets by condition, each a value link to set-by-condition) is asserted; alice drafts the rule RW, which holds itself into C-obj and C-tgt by member lines AFTER its draft row. THE PLANT: the rule without its member line into C-obj is refused at its draft row; the control passes."""

    def rows(self, member_object=True, member_target=True, value=True):
        r = base_rows()
        for nm in ("region", "holds", "scope", "outcome", "cite", "draft-rule", "actor", "operation", "object", "target", "OUT.permit", "LAW1", "members-told-by", "set-by-condition", "set-by-listing", "C-actor", "C-op", "C-obj", "C-tgt", "R-ast", "CREATE-RULE"):
            r.append(("founder", "CREATE-INFO", nm, "_", None, S))
        r += [("founder", "op:CREATE-RELATIONSHIP", "set-by-condition", "members-told-by", "EM", S), ("founder", "op:CREATE-RELATIONSHIP", "set-by-listing", "members-told-by", "EM", S)]
        if value:
            r += [("founder", "op:CREATE-RELATIONSHIP", "C-obj", "set-by-condition", "members-told-by", S), ("founder", "op:CREATE-RELATIONSHIP", "C-tgt", "set-by-condition", "members-told-by", S)]
        for axis, cls, members in (("actor", "C-actor", ["alice"]), ("operation", "C-op", ["CREATE-RULE"]), ("object", "C-obj", []), ("target", "C-tgt", [])):
            r.append(("founder", ("region", axis), "RGN.%s.%s" % (axis, cls), cls, None, S))
            r.append(("founder", ("holds", axis), cls, "RGN.%s.%s" % (axis, cls), None, S))
            for m in members:
                r.append(("founder", ("holds", axis), m, "RGN.%s.%s" % (axis, cls), None, S))
                r.append(("founder", ("region", axis), "RGN.%s.%s" % (axis, m), m, None, S))
                r.append(("founder", ("holds", axis), m, "RGN.%s.%s" % (axis, m), None, S))
        r += [("founder", ("scope", axis), "R-ast", cls, None, S) for axis, cls in (("actor", "C-actor"), ("operation", "C-op"), ("object", "C-obj"), ("target", "C-tgt"))]
        r += [("founder", "outcome", "R-ast", "OUT.permit", None, S), ("founder", "cite", "R-ast", "LAW1", None, S)]
        r.append(("alice", "draft-rule", "RW", "_", None, "R-ast"))
        r += [("founder", ("region", "object"), "RGN.object.RW", "RW", None, S), ("founder", ("holds", "object"), "RW", "RGN.object.RW", None, S),
              ("founder", ("region", "target"), "RGN.target.RW", "RW", None, S), ("founder", ("holds", "target"), "RW", "RGN.target.RW", None, S)]
        if member_object:
            r.append(("founder", ("holds", "object"), "RW", "RGN.object.C-obj", None, S))
        if member_target:
            r.append(("founder", ("holds", "target"), "RW", "RGN.target.C-tgt", None, S))
        return r

    def test_the_draft_row_is_asked_once_with_the_write_and_the_rules_other_rows_are_not_gate_acts(self):
        rows = self.rows()
        c, cand, rep = run_copy(rows, cases=True)
        n = c.pos["RW"]
        self.assertEqual(cell(rep, n, "c5region"), RC.PASS)
        self.assertIn("ALLOW citing R-ast", rep.why[(n, "c5region")])          # the draft row, read as its write: the member lines stand after it
        for k in range(n + 1, len(c.script) + 1):
            self.assertEqual(cell(rep, k, "c5region"), RC.NA, k)          # the region rows and member lines of the write: no second decision

    def test_the_plant_a_rule_without_a_member_line_or_a_set_with_no_value_is_refused_at_its_draft_row(self):
        for kw in ({"member_object": False}, {"member_target": False}, {"value": False}):
            c, cand, rep = run_copy(self.rows(**kw), cases=True)
            n = c.pos["RW"]
            self.assertEqual(cell(rep, n, "c5region"), RC.REFUSE, kw)
            self.assertIn("the act is refused by the regions", rep.why[(n, "c5region")], kw)


class T3L25(unittest.TestCase):
    def kind_rows(self):
        r = base_rows()
        r += [("founder", "CREATE-INFO", "config", "_", None, S), ("founder", "CREATE-INFO", "program", "_", None, S), ("founder", "CREATE-INFO", "wiring", "_", None, S),
              ("founder", "op:CREATE-RELATIONSHIP", "config", "wiring", "field-uniqueness-scope", S)]            # the kind 'config' has a scope: its wiring position
        return r

    def join(self, rows, thing, wire, kind="config"):
        rows = rows + [("founder", "CREATE-INFO", thing, "_", None, S)]
        if wire is not None:
            rows += [("founder", "op:CREATE-RELATIONSHIP", thing, "wiring", wire, S)]
        return rows + [("founder", "op:CREATE-RELATIONSHIP", thing, kind, "EM", S)]

    def test_a_scope_row_is_read_and_a_second_equal_living_birth_is_refused_with_the_first_named(self):
        rows = self.join(self.join(self.kind_rows(), "cfgA", "program", "config"), "cfgB", "program")
        c, cand, rep = run_copy(rows)
        n = len(rows)
        self.assertEqual(cell(rep, n, "l25"), RC.REFUSE)
        self.assertIn("equal on the scope of config to the living cfgA", rep.why[(n, "l25")])

    def test_a_wiring_placement_that_makes_two_living_things_equal_is_refused(self):
        rows = self.join(self.kind_rows(), "cfgA", "program")
        rows = self.join(rows, "cfgB", "wiring")                                                 # an unwired copy: different on the wiring position, two things
        c, cand, rep = run_copy(rows)
        self.assertEqual(cell(rep, len(rows), "l25"), RC.PASS)
        rows = rows + [("founder", "op:CREATE-RELATIONSHIP", "cfgB", "wiring", "program", S)]        # wiring it to the same program is a clash
        c, cand, rep = run_copy(rows)
        n = len(rows)
        self.assertEqual(cell(rep, n, "l25"), RC.REFUSE)
        self.assertIn("this act makes cfgB and the living cfgA equal", rep.why[(n, "l25")])

    def test_a_birth_with_a_scope_dimension_unvalued_is_refused_by_name(self):
        rows = self.join(self.kind_rows(), "cfgX", None)
        c, cand, rep = run_copy(rows)
        self.assertEqual(cell(rep, len(rows), "l25"), RC.REFUSE)
        self.assertIn("has no value: unknown is not equal", rep.why[(len(rows), "l25")])

    def test_a_birth_equal_to_one_dead_thing_passes_as_its_re_creation_and_to_two_dead_things_is_refused_as_ambiguous(self):
        rows = self.join(self.kind_rows(), "cfgA", "program")
        rows += [("founder", "op:CREATE-RELATIONSHIP", "cfgA", "cfgA", "gone", S)]
        one = self.join(rows, "cfgB", "program")
        c, cand, rep = run_copy(one)
        self.assertEqual(cell(rep, len(one), "l25"), RC.PASS)
        self.assertIn("re-creation", rep.why[(len(one), "l25")])
        two = self.join(rows, "cfgC", "program")
        two += [("founder", "op:CREATE-RELATIONSHIP", "cfgC", "cfgC", "gone", S)]
        two = self.join(two, "cfgD", "program")
        c, cand, rep = run_copy(two)
        self.assertEqual(cell(rep, len(two), "l25"), RC.REFUSE)
        self.assertIn("ambiguous", rep.why[(len(two), "l25")])

    def test_a_scope_row_on_the_row_kind_is_refused_l12(self):
        rows = base_rows() + [("founder", "CREATE-INFO", "row", "_", None, S), ("founder", "CREATE-INFO", "wiring", "_", None, S), ("founder", "op:CREATE-RELATIONSHIP", "row", "wiring", "field-uniqueness-scope", S)]
        c, cand, rep = run_copy(rows)
        self.assertEqual(cell(rep, len(rows), "l25"), RC.REFUSE)
        self.assertIn("L12", rep.why[(len(rows), "l25")])

    def test_an_equality_with_no_act_is_listed_open_never_refused_or_passed(self):
        r = base_rows() + [("founder", "CREATE-INFO", "config", "_", None, S), ("founder", "CREATE-INFO", "wiring", "_", None, S), ("founder", "CREATE-INFO", "program", "_", None, S)]
        r += [("founder", "CREATE-INFO", "cfgA", "_", None, S), ("founder", "op:CREATE-RELATIONSHIP", "cfgA", "wiring", "program", S), ("founder", "op:CREATE-RELATIONSHIP", "cfgA", "config", "EM", S),
              ("founder", "CREATE-INFO", "cfgB", "_", None, S), ("founder", "op:CREATE-RELATIONSHIP", "cfgB", "wiring", "program", S), ("founder", "op:CREATE-RELATIONSHIP", "cfgB", "config", "EM", S)]
        r += [("founder", "op:CREATE-RELATIONSHIP", "config", "wiring", "field-uniqueness-scope", S)]            # the scope arrives after both: no act made them equal
        c, cand, rep = run_copy(r)
        self.assertEqual(len(rep.l25_open), 1)
        self.assertIn("cfgA,cfgB", rep.l25_open[0][2])
        self.assertNotEqual(cell(rep, len(r), "l25"), RC.REFUSE)

    def test_a_kind_with_no_scope_row_is_counted_and_listed_never_merged(self):
        c, cand, rep = run_copy(base_rows())
        self.assertTrue(rep.l25_counted)
        self.assertTrue(all(x[2] == "no scope row: counted, never merged" for x in rep.l25_counted))


class T4Breakdown(unittest.TestCase):
    def rows(self, parent, children):
        return base_rows() + [("founder", "CREATE-INFO", "whole", "_", None, S), ("founder", "op:CREATE-RELATIONSHIP", "whole", "whole", "field-breakdown", S,
                                                                                {"dimensions": {"x": 1}, "parent": parent, "children": children})]

    def test_a_breakdown_with_a_hole_and_one_with_a_shared_cell_are_refused_by_name(self):
        c, cand, rep = run_copy(self.rows({"x": [0, 10]}, [{"x": [0, 4]}, {"x": [6, 10]}]))
        n = len(c.script)
        self.assertEqual(cell(rep, n, "c06"), RC.REFUSE)
        self.assertIn("in no child, a hole", rep.why[(n, "c06")])
        c, cand, rep = run_copy(self.rows({"x": [0, 10]}, [{"x": [0, 5]}, {"x": [5, 10]}]))
        self.assertEqual(cell(rep, len(c.script), "c06"), RC.REFUSE)
        self.assertIn("ME at the cell", rep.why[(len(c.script), "c06")])

    def test_a_child_one_cell_wide_passes_and_a_whole_breakdown_passes(self):
        c, cand, rep = run_copy(self.rows({"x": [0, 10]}, [{"x": [0, 4]}, {"x": [5, 5]}, {"x": [6, 10]}]))
        self.assertEqual(cell(rep, len(c.script), "c06"), RC.PASS, rep.why.get((len(c.script), "c06")))
        self.assertEqual(rep.breakdowns[0][2], "PASS")

    def test_a_dimension_with_no_measure_is_not_attached_and_refused_by_name(self):
        rows = base_rows() + [("founder", "CREATE-INFO", "whole", "_", None, S), ("founder", "op:CREATE-RELATIONSHIP", "whole", "whole", "field-breakdown", S,
                                                                                {"dimensions": {"x": None}, "parent": {"x": [0, 10]}, "children": [{"x": [0, 10]}]})]
        c, cand, rep = run_copy(rows)
        self.assertEqual(cell(rep, len(c.script), "c06"), RC.REFUSE)


class T7Check4ReadsShapeRangeClassesAndDefaults(unittest.TestCase):
    """AWIG-CK5 version 2 PART 3: check 4 reads the definition rows field-shape and field-range beside field-kind and the choices. A value outside a STATED range is refused by name; the range 'not stated' is a written value that refuses
    nothing (mtr :9949 (1)); the kind CLASSES takes the declared choices as dots (archi :9846); the shape 'one dot' refuses a value of two dots; 'tuple' and 'line of numbers' are not checked, listed; a default row is read as a piece against its
    parameter's definition, a default that reads the act's own value on a field is read at the act (archi part 2). Every case is written to fail on the old reading."""

    WORDS = ("field-shape", "field-range", "field-default", "one dot", "tuple", "not stated", "stated-range", "classes", "line of numbers", "injective values", "actor", "two choices")

    def definition(self, kind="injective values", shape=None, rng=None, choices=("red", "green"), param="colour"):
        r = base_rows()
        for w in self.WORDS:
            r.append(("founder", "CREATE-INFO", w, "_", None, S))
        r.append(("founder", "CREATE-INFO", param, "_", None, S))
        r.append(("founder", "op:CREATE-RELATIONSHIP", param, kind, "field-kind", S))
        for c in ("red", "green", "blue"):
            r.append(("founder", "CREATE-INFO", c, "_", None, S))
        if shape:
            r.append(("founder", "op:CREATE-RELATIONSHIP", param, shape, "field-shape", S))
        if rng:
            r.append(("founder", "op:CREATE-RELATIONSHIP", param, rng, "field-range", S))
        for c in choices:
            r.append(("founder", "op:CREATE-RELATIONSHIP", c, param, "EM", S))
        return r

    def detail_on(self, rows, piece, detail_of, last=("alice", "DO", "alice", "staff", None, S)):
        """The rows then one row whose piece number `piece` (2 the object, 3 the target) carries the detail detail_of(copy) -> (report, its line)."""
        cc = Copy(rows + [last])
        d = tempfile.mkdtemp(prefix="awigos-rowcheck-")
        try:
            cc.write(d)
            lines = open(os.path.join(d, "candidate-founding.lines"), encoding="utf-8").read().split("\n")
            parts = lines[-2].split(" ")
            parts[piece] = parts[piece] + ":" + detail_of(cc)
            lines[-2] = " ".join(parts)
            open(os.path.join(d, "candidate-founding.lines"), "w", encoding="utf-8").write("\n".join(lines))
            self.cand = RC.read_candidate(d)
            return RC.run_checks(self.cand), len(cc.script)
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def value(self, rows, *values, piece=3, param="colour"):
        return self.detail_on(rows, piece, lambda cc: "-".join([cc.idof(param)] + [cc.idof(v) for v in values]))

    # ---- AWIG-FR1 part 1C R1 (archi :10460 (2)): a definition of kind 'two choices' holds EXACTLY TWO choices, counted AT THE COLLECTION (the row that nests a third choice is red); a kind with more choices (injective values) is not counted
    def test_a_definition_of_two_choices_holds_exactly_two_and_a_third_choice_is_red_at_its_row(self):
        def line_of(rows, choice):
            return next(i for i, r in enumerate(rows, 1) if r[0] == "founder" and r[1] == "op:CREATE-RELATIONSHIP" and r[2] == choice and r[4] == "EM")
        two = self.definition(kind="two choices", choices=("red", "green"))
        rep, n = self.value(two, "red")
        self.assertNotEqual(rep.cells[line_of(two, "green")]["c4"], RC.REFUSE)
        three = self.definition(kind="two choices", choices=("red", "green", "blue"))
        rep, n = self.value(three, "red")
        k = line_of(three, "blue")
        self.assertEqual(rep.cells[k]["c4"], RC.REFUSE, rep.why.get((k, "c4")))
        self.assertIn("third choice blue", rep.why[(k, "c4")])
        self.assertNotEqual(rep.cells[line_of(three, "green")]["c4"], RC.REFUSE)          # the second choice passes: only the third is red
        many = self.definition(kind="injective values", choices=("red", "green", "blue"))
        rep, n = self.value(many, "red")
        self.assertNotEqual(rep.cells[line_of(many, "blue")]["c4"], RC.REFUSE)          # the control: another kind holds as many choices as it is given

    # ---- the shape
    def test_the_shape_one_dot_refuses_a_value_of_two_dots_and_passes_one_dot(self):
        rows = self.definition(shape="one dot", rng="stated-range")
        rep, n = self.value(rows, "red")
        self.assertEqual(rep.cells[n]["c4"], RC.PASS, rep.why.get((n, "c4")))
        rep, n = self.value(rows, "red", "green")
        self.assertEqual(rep.cells[n]["c4"], RC.REFUSE)
        self.assertIn("shape is one dot", rep.why[(n, "c4")])
        self.assertIn("2 dots", rep.why[(n, "c4")])
        rep, n = self.value(self.definition(shape="one dot", rng="not stated"), "red", "green")          # the shape is read under 'not stated' too
        self.assertEqual(rep.cells[n]["c4"], RC.REFUSE)

    def test_value_dots_counts_the_ids_joined_by_hyphens_and_a_mark_is_one_dot(self):
        self.assertEqual([RC.value_dots(v) for v in ("z.A", "z.A-z.B", "z.A-z.B-z.C", "1", "-1", "12.5", "prot:rw")], [1, 2, 3, 1, 1, 1, 1])

    def test_the_shape_tuple_and_the_kind_line_of_numbers_are_not_checked_and_listed(self):
        rep, n = self.value(self.definition(shape="tuple", rng="stated-range"), "blue")
        self.assertEqual(rep.cells[n]["c4"], RC.NOTCHK)
        self.assertIn("shape of colour is tuple", rep.why[(n, "c4")])
        rep, n = self.value(self.definition(kind="line of numbers", shape="one dot", rng="stated-range"), "blue")
        self.assertEqual(rep.cells[n]["c4"], RC.NOTCHK)
        self.assertIn("line of numbers", rep.why[(n, "c4")])
        rep, n = self.value(self.definition(shape="tuple", rng="stated-range"), "blue")
        d = tempfile.mkdtemp(prefix="awigos-rowcheck-")
        try:
            RC.write_report(self.cand, rep, d)
            listed = open(os.path.join(d, "NOT-CHECKED.tsv"), encoding="utf-8").read()
            self.assertIn("the shape of colour is tuple", listed)          # listed: the not-checked cell is in NOT-CHECKED.tsv with its reason
        finally:
            shutil.rmtree(d, ignore_errors=True)

    # ---- the range
    def test_a_value_outside_a_stated_range_is_refused_by_name_and_a_declared_dot_passes(self):
        rows = self.definition(rng="stated-range")
        rep, n = self.value(rows, "green")
        self.assertEqual(rep.cells[n]["c4"], RC.PASS, rep.why.get((n, "c4")))
        rep, n = self.value(rows, "blue")
        self.assertEqual(rep.cells[n]["c4"], RC.REFUSE)
        self.assertIn("outside the stated range stated-range", rep.why[(n, "c4")])
        self.assertIn("not a thing of the line", rep.why[(n, "c4")])

    def test_the_case_of_9590_under_the_range_not_stated_no_value_is_refused_and_the_cell_reads_not_stated(self):
        none_listed = self.definition(rng="not stated", choices=())
        rep, n = self.value(none_listed, "red")                                       # (a) no choice listed
        self.assertEqual(rep.cells[n]["c4"], RC.NOTCHK, rep.why.get((n, "c4")))
        self.assertIn("range is not stated", rep.why[(n, "c4")])
        listed = self.definition(rng="not stated")
        rep, n = self.value(listed, "blue")                                           # (b) choices listed, a value that is none of them
        self.assertEqual(rep.cells[n]["c4"], RC.NOTCHK, rep.why.get((n, "c4")))
        self.assertIn("range is not stated", rep.why[(n, "c4")])
        rep, n = self.value(listed, "red")                                            # a listed choice still passes
        self.assertEqual(rep.cells[n]["c4"], RC.PASS, rep.why.get((n, "c4")))

    def test_no_range_row_keeps_the_reading_of_before_a_value_outside_the_choices_is_refused(self):
        rep, n = self.value(self.definition(), "blue")
        self.assertEqual(rep.cells[n]["c4"], RC.REFUSE)
        self.assertIn("not a thing of the line", rep.why[(n, "c4")])
        rep, n = self.value(self.definition(choices=()), "red")
        self.assertEqual(rep.cells[n]["c4"], RC.REFUSE)
        self.assertIn("is not attached", rep.why[(n, "c4")])

    # ---- the kind classes
    def test_the_kind_classes_takes_the_declared_choices_as_dots_a_value_outside_is_refused_by_name(self):
        rows = self.definition(kind="classes", shape="one dot")
        rep, n = self.value(rows, "green")
        self.assertEqual(rep.cells[n]["c4"], RC.PASS, rep.why.get((n, "c4")))
        rep, n = self.value(rows, "blue")
        self.assertEqual(rep.cells[n]["c4"], RC.REFUSE)
        self.assertIn("refused by name", rep.why[(n, "c4")])
        self.assertIn("outside the range of the declared dots", rep.why[(n, "c4")])
        rep, n = self.value(self.definition(kind="classes", rng="not stated"), "blue")
        self.assertEqual(rep.cells[n]["c4"], RC.NOTCHK)
        rep, n = self.value(self.definition(kind="classes", choices=()), "red")
        self.assertEqual(rep.cells[n]["c4"], RC.REFUSE)
        self.assertIn("is not attached", rep.why[(n, "c4")])

    # ---- the default rows
    def default_row(self):
        return ("founder", OPS, "DO", "field-default", None, S)

    def test_a_default_row_is_read_as_a_piece_against_its_parameters_definition(self):
        rows = self.definition(rng="stated-range")
        rep, n = self.detail_on(rows, 2, lambda cc: "%s-%s" % (cc.idof("colour"), cc.idof("green")), last=self.default_row())
        self.assertEqual(rep.cells[n]["c4"], RC.PASS, rep.why.get((n, "c4")))
        rep, n = self.detail_on(rows, 2, lambda cc: "%s-%s" % (cc.idof("colour"), cc.idof("blue")), last=self.default_row())
        self.assertEqual(rep.cells[n]["c4"], RC.REFUSE)
        self.assertIn("outside the stated range", rep.why[(n, "c4")])
        rows = self.definition(rng="not stated")
        rep, n = self.detail_on(rows, 2, lambda cc: "%s-%s" % (cc.idof("colour"), cc.idof("blue")), last=self.default_row())
        self.assertEqual(rep.cells[n]["c4"], RC.NOTCHK)

    def test_a_default_that_reads_the_acts_own_value_on_a_field_is_read_at_the_act_not_as_a_dot_of_the_range(self):
        rows = self.definition(rng="stated-range")
        rep, n = self.detail_on(rows, 2, lambda cc: "%s-%s" % (cc.idof("colour"), cc.idof("actor")), last=self.default_row())          # the axis word actor
        self.assertEqual(rep.cells[n]["c4"], RC.NOTCHK)
        self.assertIn("the act's own value on the field actor", rep.why[(n, "c4")])
        rows = self.definition(rng="stated-range") + [("founder", "CREATE-INFO", "size", "_", None, S), ("founder", "op:CREATE-RELATIONSHIP", "size", "injective values", "field-kind", S)]
        rep, n = self.detail_on(rows, 2, lambda cc: "%s-%s" % (cc.idof("colour"), cc.idof("size")), last=self.default_row())          # another input's parameter
        self.assertEqual(rep.cells[n]["c4"], RC.NOTCHK)
        self.assertIn("the act's own value on the field size", rep.why[(n, "c4")])
        rep, n = self.detail_on(rows, 3, lambda cc: "%s-%s" % (cc.idof("colour"), cc.idof("actor")))              # the same value on a row that is no default row is a value like any other
        self.assertEqual(rep.cells[n]["c4"], RC.REFUSE)

    def test_a_detail_naming_a_parameter_with_only_a_range_row_has_no_kind_to_read(self):
        r = base_rows() + [("founder", "CREATE-INFO", w, "_", None, S) for w in ("field-range", "stated-range", "colour")] + [("founder", "op:CREATE-RELATIONSHIP", "colour", "stated-range", "field-range", S)]
        rep, n = self.value(r, "stated-range")
        self.assertEqual(rep.cells[n]["c4"], RC.NOTCHK)
        self.assertIn("definition rows but no kind row", rep.why[(n, "c4")])
        r = base_rows() + [("founder", "CREATE-INFO", w, "_", None, S) for w in ("field-shape", "one dot", "colour", "red", "green")] + [("founder", "op:CREATE-RELATIONSHIP", "colour", "one dot", "field-shape", S)]
        rep, n = self.value(r, "red", "green")                                         # a shape row alone is read: two dots refused by the shape
        self.assertEqual(rep.cells[n]["c4"], RC.REFUSE)
        self.assertIn("shape is one dot", rep.why[(n, "c4")])
        rep, n = self.value(r, "red")
        self.assertEqual(rep.cells[n]["c4"], RC.NOTCHK)

    # ---- the plant
    def test_plant_3_the_range_and_the_shape_ignored_go_red(self):
        saved = RC.c4_value
        RC.c4_value = lambda cand, ref, d, p, v: saved(cand, ref, dict((k, x) for k, x in d.items() if k not in ("range", "shape")), p, v)
        try:
            rep, n = self.value(self.definition(rng="not stated"), "blue")
            self.assertEqual(rep.cells[n]["c4"], RC.REFUSE)                              # the plant: with the range ignored the 'not stated' case refuses, which the plan forbids: the guard test above is red on it
            r = base_rows() + [("founder", "CREATE-INFO", w, "_", None, S) for w in ("field-shape", "one dot", "colour", "red", "green")] + [("founder", "op:CREATE-RELATIONSHIP", "colour", "one dot", "field-shape", S)]
            rep, n = self.value(r, "red", "green")
            self.assertEqual(rep.cells[n]["c4"], RC.NOTCHK)                              # the plant: with the shape ignored two dots are no longer refused by the shape; the guard test above is red on it
        finally:
            RC.c4_value = saved
        rep, n = self.value(self.definition(rng="not stated"), "blue")
        self.assertEqual(rep.cells[n]["c4"], RC.NOTCHK)                                  # the control


class T6CiteReadsInForce(unittest.TestCase):
    """AWIG-CK5 version 2 PART 2: the cite check's last branch (a rule born at or before the line, not retired, with no decision row) is decided by the ONE in-force reading (region_query.in_force) AFTER the end seal (the oath row, the first row of
    the recording office): in force -> pass; in force at no line -> refused by name; before the seal, or in a record with no cut, the exemptions stand (not checked). Every case is written to fail on the old branch."""

    def births(self):
        r = T2dAssertedRuleInForce().store()
        for nm in ("R-st", "R-none", "R-late", "R-dec", "draft-rule"):
            r.append(("founder", "CREATE-INFO", nm, "_", None, S))
        return r

    def rule_rows(self, rule):
        r = [("founder", ("scope", axis), rule, cls, None, S) for axis, cls in (("actor", "C-actor"), ("operation", "C-op"), ("object", "C-obj"), ("target", "C-tgt"))]
        return r + [("founder", "outcome", rule, "OUT.permit", None, S), ("founder", "cite", rule, "LAW1", None, S)]

    def act(self, rule):
        return ("alice", "OPX", "o1", "t1", None, rule)

    def script(self, with_cut=True):
        """before the seal: one act citing the statement; then the rules' rows; then the cut; after it one act citing each rule; R-late's rows come after the cut. -> (rows, {label: line})"""
        rows = self.births()
        at = {}
        rows += self.rule_rows("R-ast")
        rows += self.rule_rows("R-st") + [("founder", "draft-rule", "R-st", "_", None, S)]
        rows += self.rule_rows("R-dec") + [("founder", "draft-rule", "R-dec", "_", None, S), ("founder", "approve-rule", "R-dec", "_", None, S)]
        rows.append(self.act("R-st"))
        at["before_cut"] = len(rows)
        if with_cut:
            rows.append(("founder", "CREATE-INFO", "recording-office", "_", None, S))          # the oath row: the first row of the recording office, the cut
        for label, rule in (("asserted", "R-ast"), ("statement", "R-st"), ("no_rows", "R-none"), ("decided", "R-dec")):
            rows.append(self.act(rule))
            at[label] = len(rows)
        rows += self.rule_rows("R-late")
        rows.append(self.act("R-late"))
        at["late"] = len(rows)
        return rows, at

    def read(self, with_cut=True):
        rows, at = self.script(with_cut)
        return run_copy(rows), at

    def test_after_the_seal_an_asserted_rule_passes_a_statement_a_rule_with_no_rows_and_a_rule_asserted_only_after_the_cut_are_refused_by_name(self):
        (c, cand, rep), at = self.read()
        self.assertEqual(cell(rep, at["asserted"], "c5cite"), RC.PASS)
        self.assertIn("in force at this line", rep.why[(at["asserted"], "c5cite")])
        self.assertEqual(cell(rep, at["decided"], "c5cite"), RC.PASS)                       # the decided branch is unchanged
        for label in ("statement", "no_rows", "late"):
            n = at[label]
            self.assertEqual(cell(rep, n, "c5cite"), RC.REFUSE, label)
            self.assertIn("is in force at no line", rep.why[(n, "c5cite")], label)
        self.assertIn("a draft-rule row and no decision row", rep.why[(at["statement"], "c5cite")])
        self.assertIn("no region row and no decision row", rep.why[(at["no_rows"], "c5cite")])
        self.assertIn("region rows only after the cut", rep.why[(at["late"], "c5cite")])
        self.assertIn("R-st", rep.why[(at["statement"], "c5cite")])

    def test_before_the_seal_the_exemptions_stand_and_so_in_a_record_with_no_cut(self):
        (c, cand, rep), at = self.read()
        self.assertEqual(cell(rep, at["before_cut"], "c5cite"), RC.NOTCHK)                   # the same statement cited before the cut: not checked, as before
        self.assertIn("no decision row", rep.why[(at["before_cut"], "c5cite")])
        (c, cand, rep), at = self.read(with_cut=False)
        for label in ("statement", "no_rows", "late"):
            self.assertEqual(cell(rep, at[label], "c5cite"), RC.NOTCHK, label)             # a record with no cut is not one the gate is asked about (archi part 5)

    def test_the_refusal_is_owned_by_rh2_and_is_a_red_in_the_report(self):
        (c, cand, rep), at = self.read()
        why = rep.why[(at["statement"], "c5cite")]
        self.assertTrue(RC.owner_of(why).startswith("RH2"))
        d = tempfile.mkdtemp(prefix="awigos-rowcheck-")
        try:
            rows, _ = self.script()
            Copy(rows).write(d)
            self.assertEqual(RC.main([d, "--no-cases"]), 1)
            reds = open(os.path.join(d, "row-check", "REDS.tsv"), encoding="utf-8").read().splitlines()
            hit = [x for x in reds if "is in force at no line" in x]
            self.assertEqual(len(hit), 3)
            self.assertTrue(all(x.split("\t")[1] == "c5cite" and x.split("\t")[-1].startswith("RH2") for x in hit))
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_plant_2_the_old_branch_restored_passes_the_statement_silently_and_the_guard_goes_red(self):
        def old_branch(cand, ru, n, cut, by_rule):
            return RC.NOTCHK, "no decision row for the rule %s in the candidate (the rule lifecycle is not rows here)" % cand.name(ru), None
        saved = RC.cite_in_force
        RC.cite_in_force = old_branch
        try:
            (c, cand, rep), at = self.read()
        finally:
            RC.cite_in_force = saved
        self.assertNotEqual(cell(rep, at["statement"], "c5cite"), RC.REFUSE)                   # the plant: the statement is no longer refused; test_after_the_seal... would be red on it
        (c, cand, rep), at = self.read()
        self.assertEqual(cell(rep, at["statement"], "c5cite"), RC.REFUSE)                      # the control: the real branch refuses it


class T5OnTheRealShape(unittest.TestCase):
    def test_the_report_files_are_written_and_the_exit_code_follows_the_refusals(self):
        d = tempfile.mkdtemp(prefix="awigos-rowcheck-")
        try:
            Copy(base_rows() + [("alice", "staff", "alice", "_", None, S)]).write(d)
            self.assertEqual(RC.main([d]), 1)
            names = sorted(os.listdir(os.path.join(d, "row-check")))
            self.assertEqual(names, ["ACT-KINDS.tsv", "BREAKDOWNS.tsv", "CHECKS.tsv", "L25-COUNTED.tsv", "L25-OPEN.tsv", "LISTED.tsv", "NOT-CHECKED.tsv", "REDS.tsv", "REGION-ACTS.tsv", "REGION-CASES.tsv", "SUMMARY.txt"])
            reds = open(os.path.join(d, "row-check", "REDS.tsv"), encoding="utf-8").read().splitlines()
            self.assertEqual(len(reds), 2)
            self.assertIn("c2", reds[1])
            shutil.rmtree(os.path.join(d, "row-check"))
            Copy(base_rows()).write(d)
            self.assertEqual(RC.main([d]), 0)
            summary = open(os.path.join(d, "row-check", "SUMMARY.txt"), encoding="utf-8").read()
            self.assertIn("C15b (L23 AMEND-PACK of dual-audit-actions): answer written REFUSED, side file REFUSE", summary)
            self.assertIn("C16b (L07 HANDOVER to a non-human successor): answer written REFUSED, side file REFUSE", summary)
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_a_missing_folder_exits_2_and_no_argument_exits_3(self):
        self.assertEqual(RC.main(["/nonexistent-awigos-dir"]), 2)
        self.assertEqual(RC.main([]), 3)


class T8TheSecondFamilyOfAnId(unittest.TestCase):
    """TF1 part A1: the checker takes the families of an id from the written form's module: a t id in a piece is found as an id, a value of t ids joined by hyphens is read as dots, a detail written with t ids is read as a
    parameter and a value; a stranger family is none of these."""

    def test_the_ids_of_a_piece_and_the_dots_of_a_value_take_z_and_t_and_no_stranger(self):
        self.assertEqual(RC.ids_in("z.A", "x t.B", "q.C", None, "t.D-z.E"), ["z.A", "t.B", "t.D", "z.E"])
        self.assertEqual([RC.value_dots(v) for v in ("t.A", "t.A-z.B", "t.A-t.B-t.C", "q.A-t.B", "q.A", "t.")], [1, 2, 3, 1, 1, 1])

    def test_a_detail_of_t_ids_is_read_as_a_parameter_and_a_value_and_a_detail_of_a_stranger_family_is_not(self):
        h = T7Check4ReadsShapeRangeClassesAndDefaults("definition")
        rows = h.definition(shape="one dot", rng="stated-range")
        rep, n = h.value(rows, "red")
        self.assertEqual(rep.cells[n]["c4"], RC.PASS, rep.why.get((n, "c4")))
        for family, as_value in (("t.", True), ("q.", False)):
            rep, n = h.detail_on(rows, 3, lambda cc: "-".join([cc.idof("colour"), cc.idof("red")]).replace("z.", family))
            why = rep.why[(n, "c4")]
            self.assertEqual("the detail is not written as a parameter and a value" in why, not as_value, (family, why))


if __name__ == "__main__":
    unittest.main()
