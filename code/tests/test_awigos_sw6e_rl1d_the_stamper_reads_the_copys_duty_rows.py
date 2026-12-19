# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the stamper, the compliance gate at the view, reads the body's two duty rows - the record level and the stamp depth - from the rows of the shell's kept copy at a line: the rules in force there, by the classes their scope names). HOST ONLY: the shell's kept copy is read, never written; no guest, no boot. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-RL-1D - THE STAMPER READS THE DUTY ROWS OF THE COPY (planning/exec/AWIG-SW6E-PART-RL-1D-THE-STAMPER-READS-THE-COPYS-DUTY-ROWS.md, sha256 820a78ac...; evidence folder planning/evidence/AWIG-SW6E-PART-RL-1D-THE-STAMPER-READS-THE-COPY-2026-12-01/).

Today's fact (board :12312 (5)): the stamper read the body's duty rows from its own scratch fixture only. Each test states what it reads now over the made copy of the tree's seed (found in the one place, read only):
  A1 (i)   over the copy as laid: the two floor duty rows of the founding are in force; the depth reads the floor (0) and the record level reads the floor class; stamp.World over the copy is built with the copy's content store and no fixture row stands in.
  A1 (ii)  on a scratch record (the copy's lines and test duty rows decided after them, held in RAM): the depth and the level in force at each line EQUAL the rows (a level for one operation and for every act; a depth of one, two and the ceiling steps; the widest of two rows of one axis, never the newest; a lower setting as the retirement of the higher row; every duty row retired: the floor).
  A2       PLANTS (stamp.planted: one literal line of stamp.py replaced, the module loaded as its own): a level read from a typed figure, step-0 read as 'no step', a retired duty row still read in force: each turns the same checks red.
The oracle of each check is this module's own list of the rows it laid (the line each rule is decided and ended at), never the stamper's reading.
"""
import os
import sys
import tempfile
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import loop, stamp, write_acts as wa
from tools.constitution import one_writer as ow
from tools.constitution import reader as RD

lf = loop.line_form
rs = loop.rs
from tools.probe import stick_copy          # (BUILD 1B-2) the tree keeps no copy: the finder gives the made copy of the tree's seed (AWIG_SHELL_COPY wins where set)
COPY = stick_copy.copy_path()
D = lf.Detailed

FLOOR_DEPTH, FLOOR_LEVEL = "BODY-DUTY/STAMP-DEPTH-FLOOR", "BODY-DUTY/RECORD-LEVEL-FLOOR"
TWO_STEPS, TWO_REGION = "DEPTH.RL1D-two-steps", "RGN.sit.stamp-depth.DEPTH.RL1D-two-steps"
# the test duty rules: name -> (kind, outcome class, the depth it must read as (a count of steps), or None for a level row)
TEST_RULES = (
    ("RL1D/level-one-op", "level", "LEVEL.floor+FILE-WRITE", None),
    ("RL1D/depth-two", "depth", TWO_STEPS, 2),
    ("RL1D/depth-one", "depth", "DEPTH.one-step", 1),
    ("RL1D/level-every-act", "level", "LEVEL.ceiling", None),
    ("RL1D/depth-ceiling", "depth", "DEPTH.ceiling", 3),
    ("RL1D/depth-off", "depth", "DEPTH.off-climb", None),
)
META = dict((n, (k, c, d)) for n, k, c, d in TEST_RULES)
META[FLOOR_DEPTH] = ("depth", "DEPTH.floor", 0)
META[FLOOR_LEVEL] = ("level", "LEVEL.floor", None)
AXIS = {"depth": stamp.DEPTH_AXIS, "level": stamp.RECORD_AXIS}
# THE STORY: (what, rule) in line order, each one row laid after the declarations
STORY = (("decide", "RL1D/level-one-op"), ("decide", "RL1D/depth-two"), ("decide", "RL1D/depth-one"), ("decide", "RL1D/level-every-act"), ("decide", "RL1D/depth-ceiling"),
         ("end", "RL1D/depth-ceiling"), ("end", "RL1D/depth-two"), ("end", "RL1D/level-every-act"), ("end", "RL1D/depth-one"), ("end", "RL1D/level-one-op"),
         ("end", FLOOR_DEPTH), ("end", FLOOR_LEVEL), ("decide", "RL1D/depth-off"))


def namespace_world(rec):
    """the world the duty readings take: the loop's record, the body as the copy names it, the floor class of the record level, no declared view"""
    return types.SimpleNamespace(gl=rec, body=stamp.COPY_BODY, floor_class=stamp.LEVEL_FLOOR, decl={})


class Scratch(object):
    """the copy's lines, and after them the declarations of the test duty rules and the story's decision and end rows, laid in RAM"""

    def __init__(self, rec):
        self.base = rec
        n = len(rec.lines)
        tb = rec.table.births
        axid = lambda name: lf.id_text(tb[name])
        H = lambda ax, o, t: {"action": D(rs.HOLDS, axid(ax)), "object": o, "target": t}
        new = [r for r, _, _, _ in TEST_RULES] + [TWO_STEPS, TWO_REGION]
        rows = [{"action": ow.CREATE_OP, "object": x} for x in new]
        rows += [{"action": D(rs.REGION, axid(stamp.DEPTH_AXIS)), "object": TWO_REGION, "target": TWO_STEPS}]
        rows += [H(stamp.DEPTH_AXIS, m, TWO_REGION) for m in (TWO_STEPS, "step-0", "step-1", "step-2")]
        for rule, kind, cls, _ in TEST_RULES:
            ax = AXIS[kind]
            scope = (("actor", stamp.COPY_BODY), ("operation", "WRITE-ACTIVITY" if kind == "level" else stamp.STAMP_OP), ("object", "ACTIVITIES@system"), ("target", "TGT.activities"), (ax, cls))
            rows += [{"action": D(loop.SCOPE, axid(a)), "object": rule, "target": v} for a, v in scope]
        self.pos = {}                                  # (what, rule) -> the line the row stands at
        for what, rule in STORY:
            self.pos[(what, rule)] = n + len(rows) + 1
            rows.append({"action": loop.DECIDE, "object": D(rule, "%s-0" % rec.existence) if what == "end" else rule, "target": rule})
        births = {}
        for i, r in enumerate(rows):
            if r["action"] == ow.CREATE_OP:
                births[r["object"]] = n + i + 1
        table = rec.table.supplemented(births)
        lines = rec.lines + ow.encode_rows(rows, table, "CAP-IS-LAW", [ow.clock()] * 3)
        self.rec = loop.Record(lines, table, axis_ids=True)
        self.world = namespace_world(self.rec)
        self.last = len(lines)

    def in_force(self, rule, at):
        """THE ORACLE: the rule is in force at the line `at` when its decision stands below the line and its end row is not below the line (the end row's own line included); a founded floor rule has no decision row and is in force from the start"""
        decided = self.pos.get(("decide", rule))
        ended = self.pos.get(("end", rule))
        if rule in (FLOOR_DEPTH, FLOOR_LEVEL):
            return ended is None or at <= ended
        return decided is not None and decided + 1 <= at and (ended is None or at <= ended)

    def want_depth(self, at):
        rules = [r for r, (k, _c, d) in META.items() if k == "depth" and d is not None and self.in_force(r, at)]
        return (max([META[r][2] for r in rules]) if rules else 0), sorted(rules)

    def want_kinds(self, at):
        rules = [r for r, (k, _c, _d) in META.items() if k == "level" and self.in_force(r, at)]
        kinds = set()
        for r in rules:
            kinds |= set(self.rec.term_set(stamp.RECORD_AXIS, META[r][1])) - {META[r][1]}
        return kinds, sorted(rules)

    def lines_to_ask(self):
        """every story row's line and its neighbours, the first line after the copy and the last"""
        at = set([len(self.base.lines) + 1, self.last + 1])
        for p in self.pos.values():
            at |= set([p, p + 1, p + 2])
        return sorted(a for a in at if len(self.base.lines) < a <= self.last + 1)


def read_depth(mod, world, at):
    try:
        steps, used = mod.stamp_depth(world, at)
        return steps, sorted(r for r, _ in used)
    except mod.StampRefused as e:
        return "REFUSED " + e.name, None


def read_kinds(mod, world, at):
    kinds, used = mod.record_kinds(world, at)
    return kinds, sorted(used)


class TheCopysDutyRows(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rec = wa.load(COPY)
        cls.s = Scratch(cls.rec)
        cls.off_at = cls.s.pos[("decide", "RL1D/depth-off")] + 1

    # ---- A1 (i): over the copy as it stands
    def test_1_over_the_copy_the_floor_duty_rows_are_in_force_and_read_the_floor(self):
        w, at = namespace_world(self.rec), len(self.rec.lines) + 1
        self.assertEqual(stamp.duty_rules(w, at, stamp.DEPTH_AXIS)[0][0], FLOOR_DEPTH)
        self.assertEqual([r for r, _ in stamp.duty_rules(w, at, stamp.DEPTH_AXIS)], [FLOOR_DEPTH])
        self.assertEqual([r for r, _ in stamp.duty_rules(w, at, stamp.RECORD_AXIS)], [FLOOR_LEVEL])
        self.assertEqual(stamp.stamp_depth(w, at), (0, [(FLOOR_DEPTH, 0)]))                      # step-0 is the floor: listed in the floor class, counted as no step
        kinds, used = stamp.record_kinds(w, at)
        self.assertEqual((kinds, used), (set(self.rec.term_set(stamp.RECORD_AXIS, "LEVEL.floor")) - {"LEVEL.floor"}, [FLOOR_LEVEL]))
        self.assertEqual(kinds, {"RETIRE-RULE", "place", "DECIDE-DRAFT"})

    def test_2_the_stamper_world_over_the_copy_is_built_with_the_copys_store_and_stops_without_it(self):
        # RETIRED (BUILD 1B-2): the plant "no content store given stops at blob-missing" had the OLD KEPT COPY itself as its subject (its blob references stopped a read with no store); the found copy, made by the chain now, does not stop there.
        w = stamp.world_of_the_copy(COPY)
        at = w.next_position()
        self.assertEqual(stamp.stamp_depth(w, at), (0, [(FLOOR_DEPTH, 0)]))
        self.assertEqual(stamp.record_kinds(w, at)[0], {"RETIRE-RULE", "place", "DECIDE-DRAFT"})
        self.assertEqual(stamp.floor_kinds(w, at), ("DECIDE-DRAFT", "RETIRE-RULE", "place"))
        self.assertEqual(stamp.plain_steps(w, at), 0)                                              # the second route reads the same depth
        kept, _why = stamp.record_mark(w, stamp.make_act("owner", "DECIDE-DRAFT", "x"), at)
        self.assertTrue(kept)
        kept, _why = stamp.record_mark(w, stamp.make_act("owner", "FILE-WRITE", "x"), at)         # PLANT: a kind the floor does not name
        self.assertFalse(kept)

    # ---- A1 (ii): the scratch record
    def test_3_the_depth_in_force_at_each_line_equals_the_rows(self):
        n = 0
        for at in self.s.lines_to_ask():
            if at >= self.off_at:
                continue
            self.assertEqual(read_depth(stamp, self.s.world, at), self.s.want_depth(at), at)
            n += 1
        self.assertGreater(n, 10)

    def test_4_the_record_level_in_force_at_each_line_equals_the_rows(self):
        seen = set()
        for at in self.s.lines_to_ask():
            self.assertEqual(read_kinds(stamp, self.s.world, at), self.s.want_kinds(at), at)
            seen.add(len(self.s.want_kinds(at)[0]))
        self.assertGreater(len(seen), 3)                                                          # the check can fail: the level takes several different values

    def test_5_the_widest_of_two_rows_of_one_axis_is_read_never_the_newest(self):
        at = self.s.pos[("decide", "RL1D/depth-one")] + 1                                         # two-steps decided first, one-step decided after it
        got = read_depth(stamp, self.s.world, at)
        self.assertEqual(got, (2, sorted([FLOOR_DEPTH, "RL1D/depth-two", "RL1D/depth-one"])))
        self.assertEqual(self.s.want_depth(at)[0], 2)

    def test_6_a_lower_setting_is_the_retirement_of_the_higher_row_and_the_depth_falls(self):
        top = self.s.pos[("decide", "RL1D/depth-ceiling")] + 1
        after = self.s.pos[("end", "RL1D/depth-two")] + 1                                          # the ceiling and the two-step rows retired: the one-step row stands
        self.assertEqual(read_depth(stamp, self.s.world, top)[0], 3)
        self.assertEqual(read_depth(stamp, self.s.world, after), (1, sorted([FLOOR_DEPTH, "RL1D/depth-one"])))
        self.assertEqual(read_depth(stamp, self.s.world, self.s.pos[("end", "RL1D/depth-ceiling")])[0], 3)          # the end row's own line still reads the row in force

    def test_7_every_duty_row_retired_reads_the_floor_with_no_row_in_force(self):
        at = self.s.pos[("end", FLOOR_LEVEL)] + 1
        self.assertEqual(stamp.duty_rules(self.s.world, at, stamp.DEPTH_AXIS), [])
        self.assertEqual(stamp.duty_rules(self.s.world, at, stamp.RECORD_AXIS), [])
        self.assertEqual(stamp.stamp_depth(self.s.world, at), (stamp.FLOOR_STEPS, []))
        self.assertEqual(stamp.record_kinds(self.s.world, at), (set(), []))
        self.assertEqual(stamp.floor_kinds(self.s.world, at), ("DECIDE-DRAFT", "RETIRE-RULE", "place"))          # no row in force: the floor class of the record level

    def test_8_the_record_mark_follows_the_level_in_force(self):
        s = self.s
        kept = lambda kind, at: stamp.record_mark(s.world, stamp.make_act("owner", kind, "x"), at)[0]
        one_op = s.pos[("decide", "RL1D/level-one-op")] + 1
        every = s.pos[("decide", "RL1D/level-every-act")] + 1
        floor_only = s.pos[("end", "RL1D/level-one-op")] + 1
        self.assertEqual((kept("FILE-WRITE", one_op), kept("FILE-OPEN", one_op)), (True, False))
        self.assertEqual((kept("FILE-WRITE", every), kept("FILE-OPEN", every)), (True, True))
        self.assertEqual((kept("FILE-WRITE", floor_only), kept("DECIDE-DRAFT", floor_only)), (False, True))

    def test_9_a_class_that_lists_no_step_is_refused_by_name(self):
        with self.assertRaises(stamp.StampRefused) as cm:
            stamp.stamp_depth(self.s.world, self.off_at)                                           # the duty row naming DEPTH.off-climb: v-off is no step
        self.assertEqual(cm.exception.name, stamp.DEPTH_NOT_STEPS)

    # ---- A2: the plants
    def planted(self, old, new):
        wd = tempfile.TemporaryDirectory()
        self.addCleanup(wd.cleanup)
        return stamp.planted(old, new, wd.name)

    def test_10_plant_a_level_read_from_a_typed_figure_turns_the_level_check_red(self):
        old = "kinds |= set(outcome_members(world, RECORD_AXIS, scope[RECORD_AXIS], at))  # PLANT-RL1D-1-SITE"
        mod = self.planted(old, 'kinds |= set(("DECIDE-DRAFT", "RETIRE-RULE", "place"))  # planted: a typed figure')
        red = [at for at in self.s.lines_to_ask() if read_kinds(mod, self.s.world, at) != self.s.want_kinds(at)]
        self.assertTrue(red, "the plant is not seen")
        self.assertEqual([at for at in self.s.lines_to_ask() if read_kinds(stamp, self.s.world, at) != self.s.want_kinds(at)], [])          # the control

    def test_11_plant_step_zero_read_as_no_step_turns_the_depth_check_red(self):
        old = "odd = [m for m in members if step_number(m) is None]  # PLANT-RL1D-2-SITE"
        mod = self.planted(old, "odd = [m for m in members if not step_number(m)]  # planted: step-0 is no step")
        got = read_depth(mod, self.s.world, len(self.rec.lines) + 1)
        self.assertEqual(got, ("REFUSED " + stamp.DEPTH_NOT_STEPS, None))                         # the floor row's class lists step-0
        self.assertEqual(read_depth(stamp, self.s.world, len(self.rec.lines) + 1), (0, [FLOOR_DEPTH]))      # the control

    def test_12_plant_a_retired_duty_row_still_read_in_force_turns_the_depth_check_red(self):
        old = "scope = world.gl.scope_at(rule, at)  # PLANT-RL1D-3-SITE"
        mod = self.planted(old, "scope = next((dict(sc) for p, sc in reversed(world.gl.versions.get(rule, ())) if p < at), world.gl.scope_at(rule, at))  # planted: the end row is not read")
        at = self.s.pos[("end", "RL1D/depth-two")] + 1
        self.assertEqual(read_depth(stamp, self.s.world, at)[0], 1)
        self.assertEqual(read_depth(mod, self.s.world, at)[0], 3)                                  # the ceiling row retired at an earlier line, read as still in force
        self.assertNotEqual(read_depth(mod, self.s.world, at), self.s.want_depth(at))


if __name__ == "__main__":
    unittest.main()
