# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the one decider answers a written draft of a duty row by the listing rows that the draft carries; the stamper reads the body's duty rows from its own scratch world). HOST ONLY: the shell's kept copy is read, never written; no guest, no boot. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-RL-1 - THE PROBES OF A0 (planning/exec/AWIG-SW6E-PART-RL-1-THE-ONE-WRITER-WRITES-THE-OWNERS-SETTING-AS-A-DUTY-ROW.md, sha256 37a9a7ab...; evidence folder planning/evidence/AWIG-SW6E-PART-RL-1-THE-OWNERS-SETTING-AS-A-DUTY-ROW-2026-11-30/).

The part stopped at its A0 (plan stop (d) and (b)): no edit was made to tools/constitution/one_writer.py or stamp.py. Every probe that A0 ran lands here as a test, so the finding stays readable by command.
Each test states a fact of the law as laid, read over the made copy of the tree's seed (found in the one place, read only):
  1. THE LAID DUTY DRAFTS: the owner's decision on an in-bounds duty draft is ALLOWED citing RULE-MAKING/DECIDE-DRAFT/SETTINGS; above the ceiling and off the climb it is REFUSED (L4); the body (SYSTEM) is REFUSED; a draft below the floor is ALLOWED (obligations only add).
  2. A NEW DRAFT WRITTEN IN THE FIXTURE SHAPE: its CREATE-RULE is REFUSED (L4): the object and target classes of the creating region list named rules, and a new name is in none.
  3. THE LISTING DECIDES: where the draft's own rows list it into those two classes, CREATE-RULE is ALLOWED; and its DECIDE-DRAFT answer follows ONE row, the listing into DRAFTS.duty-in-bounds. Listed above the ceiling or off the climb, the decider ALLOWS the owner's decision; unlisted, it REFUSES. No row of the law reads the setting's value at the write.
  4. THE STAMPER'S WORLD: the copy holds none of the names that stamp.py reads a duty row by (the body's actor class, the nesting rows, step-1..step-3 as the whole dimension), so stamp.py reads no duty row of the copy.
Each check is a function that asserts; the plants of the probes are the cases that must answer the other way (the unlisted draft, the SYSTEM actor, the ceiling).
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import loop, stamp, write_acts as wa
from tools.constitution import scenarios as scenario_run          # PART 6 sitting 1: write_acts no longer carries the scenario run as wa.scn; this probe asks it by name
from tools.constitution import one_writer as ow

lf = loop.line_form
rs = loop.rs
from tools.probe import stick_copy          # (BUILD 1B-2) the tree keeps no copy: the finder gives the made copy of the tree's seed (AWIG_SHELL_COPY wins where set)
COPY = stick_copy.copy_path()
OWNER, BODY = "owner", "SYSTEM"
CREATING_LISTS = ("object:RULES.ordinary@owners", "target:TGT.rules")          # the two classes that the creating region names
DRAFT_CLASSES = ()          # AWIG-SW6E PART 4 SITTING 2d, RE-CUT named old to new: was ("DRAFTS.sight", "DRAFTS.sight+sop", "DRAFTS.sight+sop+l07", "DRAFTS.sight+sop+l07+pack"): the four classes of drafts that carried a bound LEFT (sitting 2: the bounds are CHECK rows of DECIDE-DRAFT, read at the form), so a draft lists itself in none of them; the decide-rule region's class (DRAFTS.decidable) lists no member, it is told by the table
LISTED_IN_BOUNDS = ()          # RE-CUT, named old to new: was (IN_BOUNDS,) with IN_BOUNDS = "DRAFTS.duty-in-bounds": that class LEFT with no row (archi's draft 2, gap (c)): the duty drafts are told by their own scope rows and read inside the ceilings of the two boxes of DRAFTS.setting-in-bounds, never by a listing


def ask_with_the_axes(rec, told, at):
    """EN-1 re-cut: the ask carries only the values a reading gave (wa.ask), so an act with an unread axis is REFUSED by the decider's own default (L4). These probes are about the rows of the draft, not about the unread axes: the act here carries every axis the rules name, a value a reading gave (the prior-act reader) or else the inside value (scn.situation_axes), as before EN-1."""
    act = {"actor": told["actor"], "operation": told["operation"], "object": told["object"], "target": told["target"], "at": at}
    act.update(scenario_run.situation_axes(rec, told["operation"], at, obj=told["object"] if isinstance(told["object"], str) else None))
    return loop.decide(act, rec, told["rows"], told["form"] if rec.lists_a_member_at(told["line"]) else None)


def decide(rec, rule, actor):
    at = len(rec.lines) + 1
    told = {"actor": actor, "operation": "DECIDE-DRAFT", "object": rule, "target": rule, "rows": [], "form": loop.FORM_ACT, "line": at}
    v = ask_with_the_axes(rec, told, at)
    return v["verdict"], v["cite"]


class Probes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rec = wa.load(COPY)
        cls.sw, cls.lw = wa.words()

    def axid(self, name):
        return lf.id_text(self.rec.table.births[name])

    def block(self, rule, cls, axis, listed, extra=(), placed=False):
        """the rows of a duty draft in the shape of the laid drafts (DRAFT/duty-record): its own regions, the listing rows, its scope, outcome and cite. listed: the draft classes it lists itself in beyond the four sight classes; extra: 'axis:class' listings."""
        D = lambda w, ax: lf.Detailed(w, self.axid(ax))
        H = lambda ax, o, t: {"action": D(rs.HOLDS, ax), "object": o, "target": t}
        record_axis = axis == "sit.record-level"
        ro, rt = "RGN.object." + rule, "RGN.target." + rule
        rows = [{"action": loop.DRAFT, "object": rule},
                {"action": ow.KIND_LINK, "object": rule, "target": lf.Detailed("class:rule", ow.NS)},          # AWIG-SW6E PART 4 SITTING 2d, RE-CUT named old to new: the one writer lays the thing's kind link at its birth (KD-1): a draft is of the kind rule, and the class of the rules that rule-making names (RULES.ordinary@owners, a class the decider computes) holds a rule by its kind, not by a listing
                {"action": D(rs.REGION, "object"), "object": ro, "target": rule}, H("object", rule, ro),
                {"action": D(rs.REGION, "target"), "object": rt, "target": rule}, H("target", rule, rt), H("target", rule, "RGN.target.TGT.record")]
        if placed:          # RE-CUT, named old to new: a draft placed in the root (the one writer's place link) lies in the owners' sight; one that is not placed lies in no view
            rows.insert(2, ow.place_link(rule, self.rec.root))
        rows += [H("object", rule, "RGN.object." + c) for c in DRAFT_CLASSES + tuple(listed)]
        rows += [H(e.split(":")[0], rule, "RGN.%s.%s" % tuple(e.split(":", 1))) for e in extra]
        rows += [{"action": D(loop.SCOPE, ax), "object": rule, "target": t} for ax, t in
                 (("actor", BODY), ("operation", "WRITE-ACTIVITY" if record_axis else "stamp-climb"), ("object", "ACTIVITIES@system"), ("target", "TGT.activities"), (axis, cls))]
        rows += [{"action": "outcome", "object": rule, "target": "OUT.recorded" if record_axis else "OUT.stamped"}, {"action": "cite", "object": rule, "target": "RECORD-LEVEL" if record_axis else "STAMP-DEPTH"}]
        return rows

    def written(self, rule, cls, axis, listed, extra=(), placed=False):
        """-> (the decider's answer to CREATE-RULE asked on the rows as the writer would ask it, the record with the rows laid)"""
        at = len(self.rec.lines) + 1
        rows = self.block(rule, cls, axis, listed, extra, placed)
        births = {}
        for i, r in enumerate(rows):
            o = r["object"]
            if o in (rule, "RGN.object." + rule, "RGN.target." + rule) and o not in births:
                births[o] = at + i
        table = self.rec.table.supplemented(births)
        lines = ow.encode_rows(rows, table, "CAP-IS-LAW", [ow.clock()] * 3)
        after = loop.Record(self.rec.lines + lines, table, axis_ids=True)
        told = after.act_of_write(at, self.sw, self.lw)
        self.assertEqual((told["form"], told["operation"], told["object"]), (loop.FORM_RULE, "CREATE-RULE", rule))
        v = ask_with_the_axes(self.rec, told, at)
        return (v["verdict"], v["cite"]), after

    def test_1_the_laid_duty_drafts_are_decided_by_the_owner_alone_inside_the_ceiling(self):
        for rule in ("DRAFT/duty-record", "DRAFT/duty-depth", "DRAFT/duty-record-w1", "DRAFT/duty-below-floor"):
            self.assertEqual(decide(self.rec, rule, OWNER), ("ALLOW", "RULE-MAKING/DECIDE-DRAFT/SETTINGS"), rule)
            self.assertEqual(decide(self.rec, rule, BODY), ("REFUSE", "L4"), rule + " by the body")                  # PLANT: the other actor
        for rule in ("DRAFT/duty-below-the-gate", "DRAFT/duty-depth-off-climb"):
            self.assertEqual(decide(self.rec, rule, OWNER), ("REFUSE", "L4"), rule + " beyond the ceiling or off the climb")  # PLANT: the ceiling

    def test_2_a_new_draft_in_the_fixture_shape_is_refused_at_its_creation(self):
        got, _after = self.written("RL1-PROBE-FIXTURE", "LEVEL.floor+FILE-WRITE", "sit.record-level", LISTED_IN_BOUNDS)
        self.assertEqual(got, ("REFUSE", "L4"))

    def test_3_the_listing_of_the_draft_decides_and_no_row_reads_the_setting_value(self):
        inside, after_in = self.written("RL1-PROBE-IN", "LEVEL.floor+FILE-WRITE", "sit.record-level", LISTED_IN_BOUNDS, CREATING_LISTS, placed=True)
        self.assertEqual(inside, ("ALLOW", "RULE-MAKING/CREATE-RULE"))
        self.assertEqual(decide(after_in, "RL1-PROBE-IN", OWNER), ("ALLOW", "RULE-MAKING/DECIDE-DRAFT/SETTINGS"))
        for rule, cls, axis in (("RL1-PROBE-ABOVE", "LEVEL.floor+below-the-gate", "sit.record-level"), ("RL1-PROBE-OFF", "DEPTH.off-climb", "sit.stamp-depth")):
            got, after = self.written(rule, cls, axis, LISTED_IN_BOUNDS, CREATING_LISTS, placed=True)
            self.assertEqual(got, ("ALLOW", "RULE-MAKING/CREATE-RULE"), rule)
            self.assertEqual(decide(after, rule, OWNER), ("ALLOW", "RULE-MAKING/DECIDE-DRAFT/SETTINGS"), rule + ": listed, so allowed whatever its setting names")
        unlisted, after = self.written("RL1-PROBE-UNLISTED", "LEVEL.floor+below-the-gate", "sit.record-level", (), CREATING_LISTS, placed=True)          # PLANT: the same setting, not listed
        self.assertEqual(unlisted, ("ALLOW", "RULE-MAKING/CREATE-RULE"))
        self.assertEqual(decide(after, "RL1-PROBE-UNLISTED", OWNER), ("REFUSE", "L4"))

    def test_4_the_stamper_reads_no_duty_row_of_the_copy(self):
        births = self.rec.table.births
        for name in (stamp.RD.OS_VIEWER, stamp.BODY_CLASS, stamp.VNESTS):
            self.assertNotIn(name, births, name)
        steps = self.rec.term_set("sit.stamp-depth", "DEPTH.floor")
        self.assertIn("step-0", steps)
        self.assertNotIn("step-0", stamp.STEPS)                                                                       # the floor class of the copy names step-0; the stamper's whole dimension starts at step-1


if __name__ == "__main__":
    unittest.main()
