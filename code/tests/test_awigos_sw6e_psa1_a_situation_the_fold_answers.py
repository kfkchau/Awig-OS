# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the measure's act carries no coordinate on a situation axis whose class follows the succession acts; the decider answers that axis by the fold at the act's line).
# HOST ONLY: crafted scratch records, no guest, no boot. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E PART SA-1 - A SITUATION THAT THE FOLD ANSWERS IS NEVER CARRIED BY THE ACT: tools/constitution/scenarios.py (situation_axes) read beside tools/constitution/loop.py (Record.chain_stands, decide). (plan sha256 37f9a1b0bb6849783b0035ff95f4f3cb9d647aadbc6d14e0988a4b4d0a008d3b; PART VIII [S2], archi :12048 (2)).
situation_axes carries, for every situation axis that a rule in force names, the class as the act's value, EXCEPT an axis whose class is a chain class of the record (Record._succ_classes, read, never a second list): there it carries nothing and the decider answers by the fold's list at the act's line.
Each check is a function that asserts; each plant is a change that the same check must refuse. The binding read for tests/suite_classes.py is the measure's path: tools/constitution/scenarios.py (loop.py is read here, never changed).
"""
import inspect
import os
import sys
import textwrap
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import loop, scenarios as sc
from tools.constitution import rules_as_regions as rar

lf = loop.line_form
rs = loop.rs
T3 = [sc.TIME] * 3
OPS = {"designate": "nominate", "accept": "accept-it", "clear": "withdraw", "move": "pass-on", "work": "work-it"}
START, SUCC = "ann", "eve"
CHAIN_AX, VALUED_AX = "sit.accepted", "sit.conflict-check"          # the chain class's situation axis, and an axis whose class is a plain valued one
POL = "policy-document"


def cell_rows(cls, word):
    out = []
    for role, nm in (("start", START),) + tuple((r, OPS[r]) for r in ("designate", "accept", "clear", "move")):
        out.append((rar.chain_aux(cls, word, role), "actor" if role == "start" else "operation", [nm]))
    return out


def make(seq=()):
    """-> (Record, at): HOLDERS (chain-end, start ann) and NEXT (chain-next) with their cells; R-WORK (actor HOLDERS, the work operation); R-PASS (the move operation) naming TWO situation axes: sit.accepted over NEXT (a chain class) and sit.conflict-check over VALS (a valued class);
    then the rows of `seq` (name form). at = the line after the last row."""
    rows = sc.scratch_rows(retire=False)
    classes = [("HOLDERS", "actor", [START]), ("NEXT", "actor", []), ("VALS", VALUED_AX, [])] + cell_rows("HOLDERS", loop.CHAIN_WORDS[0]) + cell_rows("NEXT", loop.CHAIN_WORDS[1])
    names = list(OPS.values()) + [c for c, _, _ in classes] + ["R-WORK", "R-PASS", CHAIN_AX, VALUED_AX]
    rows += [{"actor": sc.CREATOR, "action": sc.CREATE, "object": n} for n in names]
    for op in OPS.values():
        region = rs.region_name("operation", op)
        rows += [{"actor": sc.CREATOR, "action": lf.Detailed(rs.REGION, "operation"), "object": region, "target": op}, {"actor": sc.CREATOR, "action": lf.Detailed(rs.HOLDS, "operation"), "object": op, "target": region}]
    for cls, ax, mem in classes:
        region = rs.region_name(ax, cls)
        rows.append({"actor": sc.CREATOR, "action": lf.Detailed(rs.REGION, ax), "object": region, "target": cls})
        rows += [{"actor": sc.CREATOR, "action": lf.Detailed(rs.HOLDS, ax), "object": m, "target": region} for m in [cls] + mem]
    for rule, ops, sits in (("R-WORK", OPS["work"], ()), ("R-PASS", OPS["move"], ((CHAIN_AX, "NEXT"), (VALUED_AX, "VALS")))):
        scope = {"actor": "HOLDERS", "operation": ops, "object": POL, "target": POL}
        rows += [{"actor": sc.CREATOR, "action": lf.Detailed(loop.SCOPE, ax), "object": rule, "target": scope[ax]} for ax in ("actor", "operation", "object", "target")]
        rows += [{"actor": sc.CREATOR, "action": lf.Detailed(loop.SCOPE, ax), "object": rule, "target": cls} for ax, cls in sits]
        rows.append({"actor": sc.CREATOR, "action": loop.DECIDE, "object": rule, "target": rule})
    table, lines = rs.encode(rows)
    lines = lines + [lf.encode_row(r, table, T3) for r in seq]
    return loop.Record(lines, table), len(lines) + 1


def row(actor, op, obj):
    return {"actor": actor, "action": OPS[op], "object": obj}


NOMINATE, ACCEPT = row("ann", "designate", SUCC), row(SUCC, "accept", "ann")


def the_act(rec, at, op="move", actor=START):
    """the act as the measure builds it: the four coordinates and the situation axes situation_axes carries"""
    act = {"actor": actor, "operation": OPS[op], "object": POL, "target": POL, "at": at}
    act.update(sc.situation_axes(rec, OPS[op], at))
    return act


def check_a_chain_class_axis_is_carried_by_no_act():
    for seq in ((), (NOMINATE,), (NOMINATE, ACCEPT)):
        rec, at = make(seq)
        assert rec._succ_classes, "the scratch record reads no chain class"
        got = sc.situation_axes(rec, OPS["move"], at)
        assert CHAIN_AX not in got, "the chain class's axis is carried as a coordinate after %d rows: %r" % (len(seq), got)


def check_a_valued_situation_axis_is_carried_as_before():
    rec, at = make((NOMINATE, ACCEPT))
    got = sc.situation_axes(rec, OPS["move"], at)
    assert got.get(VALUED_AX) == "VALS", "the valued axis is not carried with its class: %r" % got
    assert sc.situation_axes(rec, OPS["work"], at) == {}, "an operation no rule names a situation for carries one"


def check_the_decider_answers_the_axis_by_the_fold_at_the_acts_line():
    for seq, want in (((), loop.REFUSE), ((NOMINATE,), loop.REFUSE), ((NOMINATE, ACCEPT), loop.ALLOW)):
        rec, at = make(seq)
        d = loop.decide(the_act(rec, at), rec)
        assert d["verdict"] == want, "the move by the holder after %d rows reads %s, not %s" % (len(seq), d["verdict"], want)
        assert "unattached" not in str(d.get("cite", "")) and "unattached" not in str(d.get("reason", "")), "refused by form, not by the rule: %r" % (d,)
    rec, at = make((NOMINATE, ACCEPT))
    n = len(rec.lines) - 2
    early = the_act(rec, n + 1)                                      # asked at the line before the nomination: the fold there holds none
    assert loop.decide(early, rec)["verdict"] == loop.REFUSE, "an act asked before the acceptance reads the later fold"


def plant(owner, method, old, new):
    src = textwrap.dedent(inspect.getsource(getattr(owner, method) if owner is not sc else getattr(sc, method)))
    assert old in src, "the plant's text is not in %s: %r" % (method, old)
    ns = dict(vars(sc if owner is sc else loop))
    exec(compile(src.replace(old, new, 1), "<plant>", "exec"), ns)
    return ns[method]


class TestTheMeasureCarriesNoCoordinateOnAChainClass(unittest.TestCase):
    def test_a_chain_class_axis_is_carried_by_no_act(self):
        check_a_chain_class_axis_is_carried_by_no_act()

    def test_a_valued_situation_axis_is_carried_as_before(self):
        check_a_valued_situation_axis_is_carried_as_before()

    def test_the_decider_answers_the_axis_by_the_fold_at_the_acts_line(self):
        check_the_decider_answers_the_axis_by_the_fold_at_the_acts_line()

    def test_the_chain_classes_are_read_from_the_record_never_listed_in_the_measure(self):
        src = inspect.getsource(sc.situation_axes)
        self.assertIn("record._succ_classes", src)
        for w in ("SUCCESSOR", "HANDOVER", "successor-accepted", "OWNERS"):
            self.assertNotIn(w, src, "the measure's function names %s" % w)

    def test_the_plant_a_chain_class_axis_carried_as_a_coordinate_again(self):
        with mock.patch.object(sc, "situation_axes", plant(sc, "situation_axes", "if cls in record._succ_classes:", "if False:")):
            with self.assertRaises(AssertionError):
                check_a_chain_class_axis_is_carried_by_no_act()

    def test_the_plant_a_valued_situation_axis_left_uncarried(self):
        with mock.patch.object(sc, "situation_axes", plant(sc, "situation_axes", "                out[ax] = cls", "                pass")):
            with self.assertRaises(AssertionError):
                check_a_valued_situation_axis_is_carried_as_before()

    def test_the_plant_the_fold_read_at_a_line_other_than_the_acts(self):
        with mock.patch.object(loop.Record, "chain_stands", plant(loop.Record, "chain_stands", "self.chain_set(cls, at)", "self.chain_set(cls, None)")):
            with self.assertRaises(AssertionError):
                check_the_decider_answers_the_axis_by_the_fold_at_the_acts_line()


if __name__ == "__main__":
    unittest.main()
