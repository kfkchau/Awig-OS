# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the decider's reading of a class by the recorded chain of membership, read over the made copy of the chain)
# NON-GOAL: no offensive capability. Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E BUILD 4 PART 4a-2 (THE ROWS LEAVE), re-cut by mtr's [M3] and :13142 to two items: (3) THE ALIAS ROWS LEAVE and (4) sit.perm-value LEAVES; and A0 - THE PREMISES THE PART STANDS ON, READ OVER THE MADE COPY THE FINDER ACCEPTS (a probe kept as a test; the builder's reading of 8 Dec 2026).

Each test states a fact of the base (part 4a-1 closed, kept (e)) that the plan's marked lines [M1] and [M2] count on, by the one reading the decider uses (Record.chain, Record.computed_by, Record.reaches_no_world). They are facts of the BASE: a part that
moves the side file or the copy on purpose re-cuts the figure it moves, in its own fence.
  TestTheAliasRowsLeave     the copy holds no alias row and no pending alias is kept; every viewer class still names every thing by the reading; an alias row met by the reader is read as no name; a plant puts one back and the count reds
  TestThePermValueLeaves    the generator writes no line that names the axis; the entry put back writes the lines again (the plant)
  TestTheLeftAxisFactsAreListedApart   the scenario applier lists a fact on a LEFT axis apart by name and never carries it; a fact on a never-axis is carried (the plant: the guard of the map tests still sees it)
  TestThePlacedMembers      5,940 of the 6,740 member lines of the 20 world classes are placed (their chain reaches their world; 4,516 before AWIG-SW6E BUILD 4A-3 (a)); 800 are not (kind classes 720, five named operations 80); the count does not move when every member row of a computed class is taken out of the chain
                            (placement stands on link rows alone: the premise of a member row leaving)
  TestTheNestingClasses     the nine member lines of the DEPTH classes are the ONLY recorded step to the class: with the rows out of the chain no member reaches its class (a premise a row cannot leave on without a recorded replacement)
  TestTheRegionRows         every region of the record is a term's own region row of the base: the regions stay the readers' things of an axis (a premise of the region births)
A test is skipped (named) where the tree's key has no made copy in the place."""
import collections
import os
import sys
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import scenarios as sc
from tools.constitution import declared_in_record as dr
from tools.constitution import reader as rd
from tools.constitution import rules_as_regions as rar
from tools.probe import stick_copy

SIDE = os.path.join(REPO, "planning", "method", "AWIG-RULES-AS-REGIONS-v0.1-2026-11-06.tsv")
_CACHE = {}


def world():
    """-> (the copy's Record, the line after its last row, {class: axis}, {class: [(axis, member)]}, {computed class: (kind, world)}); read once"""
    if "w" in _CACHE:
        return _CACHE["w"]
    try:
        folder = stick_copy.find()
    except stick_copy.CopyRefused as e:
        raise unittest.SkipTest("no made copy keyed to this tree: %s" % str(e)[:120])
    rec = sc.Copy(os.path.join(stick_copy.shell_dir(folder), "copy")).base
    cls_axis, members = {}, collections.defaultdict(list)
    with open(SIDE, encoding="utf-8") as fh:
        for ln in fh:
            if ln.startswith("#") or ln.startswith("kind\t"):
                continue
            f = ln.rstrip("\n").split("\t") + [""] * 5
            if f[0] == "class":
                cls_axis[f[1]] = f[2]
            elif f[0] == "member":
                members[f[1]].append((f[2], f[3]))
    at = len(rec.lines) + 1
    computed = {}
    for c, ax_ in cls_axis.items():          # RE-CUT ON PURPOSE by AWIG-SW6E BUILD 4A-3 (b): the 20 world classes list no member row, so a class is found by its class row, not by a member line
        told = rec.computed_by(c, members[c][0][0] if members.get(c) else ax_, at)
        if told is not None:
            computed[c] = told
    _CACHE["w"] = (rec, at, cls_axis, members, computed)
    return _CACHE["w"]


AXIS = "sit.perm-value"
ENTRY = ("FS-LAW-PERM", None, AXIS, "permits", "lacks-permission")


def made_copy_folder():
    try:
        return os.path.join(stick_copy.shell_dir(stick_copy.find()), "copy")
    except stick_copy.CopyRefused as e:
        raise unittest.SkipTest("no made copy keyed to this tree: %s" % str(e)[:120])


def count_alias_rows(rec, rows):
    """how many of the decoded `rows` are an alias row: a CREATE-VIEW row whose object detail is `<alias>-<value>` (the reader's own reading of the detail)"""
    n = 0
    for row in rows:
        obj = row.get("object")
        if row["action"] == rd.CREATE_VIEW and isinstance(obj, rd.line_form.Detailed) and not obj.extra.startswith(rd.HASH_PREFIX):
            try:
                if rec.declaration_detail(obj.extra)[0] == rd.ALIAS:
                    n += 1
            except rd.ViewRefused:
                pass
    return n


class TestTheAliasRowsLeave(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = made_copy_folder()
        cls.lines, cls.names, cls.table = dr.read_copy(cls.dir)
        cls.rec = dr.make_record(cls.lines, cls.table, os.path.join(cls.dir, "blobs"))
        cls.rows = [rd.line_form.decode_line(ln, cls.table)[0] for ln in cls.rec.lines]

    def test_the_copy_holds_no_alias_row(self):
        self.assertEqual(count_alias_rows(self.rec, self.rows), 0)

    def test_the_writer_and_the_keeper_are_gone(self):
        self.assertFalse(hasattr(dr, "add_alias_rows"))
        self.assertFalse(hasattr(self.rec, "pending_aliases"))

    def test_every_viewer_class_names_every_thing_by_the_reading_with_no_alias_row(self):
        self.assertTrue(self.rec.aliases)
        names = self.rec.names()
        self.assertTrue(names)
        for viewer, m in self.rec.aliases.items():
            self.assertEqual(m, names, viewer)

    def test_plant_one_alias_row_put_back_reds_the_count(self):
        """PLANT: the counter, given the copy's rows and one alias row of the declared form, reads one: the check can fail."""
        alias_word = self.table.id_of(rd.ALIAS) if rd.ALIAS in self.table.births else rd.ALIAS
        put_back = dict(self.rows[0], action=rd.CREATE_VIEW, object=rd.line_form.Detailed("x", "%s-%s" % (alias_word, "blob")))
        self.assertEqual(count_alias_rows(self.rec, self.rows + [put_back]), 1)


class TestTheAliasRowIsReadAsNoName(unittest.TestCase):
    def test_an_alias_row_kept_in_the_record_reads_every_name_as_before(self):
        D = rd.line_form.Detailed
        C = rd.CREATOR
        extra = [{"actor": C, "action": rd.CREATE, "object": "blob:t1"}, {"actor": C, "action": rd.CREATE, "object": rd.CREATE_VIEW},
                 {"actor": C, "action": rd.CREATE_VIEW, "object": D("ann", "alias-blob:t1"), "target": "workforce"}]
        base, kept = rd.scratch_record(), rd.scratch_record(extra=extra)
        self.assertEqual(count_alias_rows(kept, [rd.line_form.decode_line(ln, kept.table)[0] for ln in kept.lines]), 1)
        self.assertEqual(kept.aliases, base.aliases)
        self.assertEqual(kept.names(), base.names())
        self.assertFalse(hasattr(kept, "pending_aliases"))


class TestThePermValueLeaves(unittest.TestCase):
    def test_the_kept_side_file_names_the_axis_nowhere(self):
        with open(SIDE, encoding="utf-8") as fh:
            self.assertEqual([ln for ln in fh if AXIS in ln], [])

    def test_the_generator_has_no_entry_for_it(self):
        self.assertFalse(hasattr(rar, "LAW_SITUATIONS"))          # BUILD 5C: the typed list left the generator, so no entry (this axis' included) can stand in it
        self.assertNotIn(AXIS, rar.VALUES_BY_AXIS)
        self.assertEqual(rar.LEFT_AXES, (AXIS,))

    def test_the_generators_text_is_the_kept_file_and_names_the_axis_nowhere(self):
        text, _ = rar.generate()
        self.assertNotIn(AXIS, text)
        with open(SIDE, encoding="utf-8") as fh:
            self.assertEqual(text, fh.read())

    def test_plant_the_entry_put_back_writes_the_lines_that_name_the_axis_again(self):
        """PLANT: the entry and its value pair put back in the generator's two places write the lines that name the axis (the check can fail)."""
        with open(rar.LAW_TABLE_PATH, encoding="utf-8") as fh:          # BUILD 5C: the typed list is gone; the one input that still lays a scope pair is a law-table row's situation cell
            kept = fh.read()
        row = "RULE\tSETTINGS/DECIDE-DRAFT\tOWNERS\tDECIDE-DRAFT\tDRAFTS.setting-in-bounds\tTGT.record\t-\tpermit\t"
        assert kept.count(row) == 1
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".tsv", delete=False, encoding="utf-8") as tmp:
            tmp.write(kept.replace(row, row.replace("\t-\tpermit\t", "\t%s=permits\tpermit\t" % AXIS)))
        try:
            text, _ = rar.generate(None, tmp.name)
        finally:
            os.unlink(tmp.name)
        self.assertTrue([ln for ln in text.split("\n") if AXIS in ln])


class TestTheLeftAxisFactsAreListedApart(unittest.TestCase):
    ROW = ("act", "S1", "1", "actor=a;op=OPEN;object=x;target=y;situation=sit.perm-value=permits;sit.never-axis=zzz", "MAPPED", "-", "c")

    class Stub(object):
        table = None

        def next_position(self):
            return 5

        def term_set(self, *a, **k):
            return None

    def test_the_applier_imports_the_left_axes_and_never_copies_them(self):
        self.assertEqual(sc.left_axes(), tuple(rar.LEFT_AXES))
        with open(os.path.join(REPO, "tools", "constitution", "scenarios.py"), encoding="utf-8") as fh:
            self.assertNotIn(AXIS, fh.read())

    def test_a_fact_on_a_left_axis_is_listed_apart_by_its_scenario_step_and_axis(self):
        listed = sc.left_facts({("act", "S1", "1"): self.ROW})
        self.assertEqual(listed, [("act", "S1", "1", AXIS, "permits")])

    def test_the_act_never_carries_it_and_still_carries_a_never_axis(self):
        """PLANT: an axis that never existed is carried (the map tests' guard sees it and refuses); the left axis is not."""
        with mock.patch.object(sc, "read_prior_axes", lambda *a, **k: {}):
            status, act = sc.act_from_map({("act", "S1", "1"): self.ROW}, "S1", "1", self.Stub(), "FIRST")
        self.assertNotIn(AXIS, act)
        self.assertEqual(act["sit.never-axis"], "zzz")

    def test_the_real_maps_list_twelve_facts_on_the_left_axis(self):
        m = sc.overlay(*[open(p, encoding="utf-8").read() for p in sc.map_paths()])
        listed = sc.left_facts(m)
        self.assertEqual(sorted(collections.Counter(k[0] for k in listed).items()), [("act", 2), ("fact", 5), ("rule", 5)])


# ---- the A0 premises (read over the made copy; facts of the base)

class TestThePlacedMembers(unittest.TestCase):
    def test_the_side_file_is_the_one_the_counts_were_made_over(self):
        rec, at, cls_axis, members, computed = world()
        # AWIG-SW6E PART 4 SITTING 2c (named old to new): class rows 210 to 372 (+162: the new DRAFTS, ACTIVITIES@system meet, INSTRUCTIONS@owners meet and MADE-BY classes, less the seven DRAFTS draft classes that left); member rows 5264 to 2085 (-3179 by container group: DRAFTS.* -2959 (the seven DRAFTS draft classes left, sitting 2 (i)); OWNER-TIER-OPS, 3 containers, -348 (fact:tier-of:owner laid on all 118, sitting 2 (iv)); TGT.rules and RULES.* -250 (rule lists left, sitting 2 (iii)); ACTIVITIES@system -183; SIGHT.system +460 (the SIGHT form, ADDENDUM 43 (3)); TGT.rule, TGT.rule@owners, OBJ.rule +289; other containers -188). Counted by command over the side file at ca3b6be1a and at HEAD 8c9f55496.
        # AWIG-SW6E PART 4 SITTING 2d (named old to new): class rows 372 to 384 (+12: DRAFTS.not-duty and DRAFTS.of-a-setting, each with its target twin and its two small classes, the owner's own regions over a setting left out of the decide-rule region's class) and member rows 2085 to 2093 (+8: the four small classes of each of the two new fact-less classes list their ceilings); counted by command over the side file at 61d507b2e and after.
        self.assertEqual((len(cls_axis), sum(len(v) for v in members.values())), (384, 2093), "the side file moved: the figures of this module are re-cut by the part that moved it")          # RE-CUT BY mgr 10 Dec (named old to new: 6655 to 5266): PART KD-1 (side file 7e0e4911: the kind sets' member rows left) moved it and its close did not re-cut this pin; nothing loosened          # RE-CUT ON PURPOSE (4A-3 (b)): 13,380 member lines before, 6,740 of the world classes gone, 15 member rows of ACTIVITIES, TGT.activities and ACTIVITIES@system added for the five operations

    def test_twenty_world_classes_and_four_nesting_classes_are_computed(self):
        rec, at, _, _, computed = world()
        kinds = collections.Counter(k for k, _ in computed.values())
        self.assertEqual((kinds["world"], kinds["nest"]), (20, 4))

    def test_the_world_classes_list_no_member_row_and_the_nesting_classes_keep_theirs(self):
        rec, at, _, members, computed = world()
        self.assertEqual([c for c, (kind, _w) in computed.items() if kind == "world" and members.get(c)], [])
        self.assertEqual(sum(len(members[c]) for c, (kind, _w) in computed.items() if kind == "nest"), 9)

    def test_each_world_class_holds_the_things_whose_chain_reaches_its_world_and_no_kind_class(self):
        rec, at, _, members, computed = world()
        for c, (kind, w) in computed.items():
            if kind != "world":
                continue
            ax = "target" if c.split("@")[0].endswith(".target") else "object"
            held = [t for t in rec.things(ax) if rec.member(c, t, ax, at=at)]
            self.assertTrue(held, c)
            self.assertEqual(sorted(held), sorted(t for t in rec.things(ax) if w in rec.chain(t, ax, (), at)), c)
            self.assertEqual([t for t in held if t.startswith("class:")], [], "%s: a kind class lies in no place and is no member of a world's class" % c)

    def test_plant_the_check_can_fail_a_thing_with_no_link_reads_out_of_a_world_class(self):
        rec, at, _, members, computed = world()
        cls = next(c for c, (k, _w) in computed.items() if k == "world")
        out = next(t for t in rec.table.births if isinstance(t, str) and t.startswith("class:") and t != "class:kind")          # a kind class: held by step 1, no thing row of the axis
        self.assertFalse(rec.member(cls, out, "object", at=at))          # a kind class: its chain reaches no world, so no class of a world holds it


class TestTheNestingClasses(unittest.TestCase):
    def test_the_nine_depth_rows_are_the_only_recorded_step_to_their_class(self):
        rec, at, _, members, computed = world()
        depth = [c for c, (k, _) in computed.items() if k == "nest"]
        self.assertEqual(sum(len(members[c]) for c in depth), 9)
        saved = {ax: dict((m, list(v)) for m, v in by.items()) for ax, by in rec._lists.items()}
        try:
            for ax, by in rec._lists.items():
                for m in list(by):
                    by[m] = [(p, t) for p, t in by[m] if t not in depth or t == m]
            rec._chains.clear()
            rec._own_chains.clear()
            reached = [(c, m) for c in depth for ax, m in members[c] if c in rec.chain(m, ax, (), at)]
            self.assertEqual(reached, [], "a DEPTH member reaches its class by a link: its row can leave")
        finally:
            rec._lists.clear()
            rec._lists.update(saved)
            rec._chains.clear()
            rec._own_chains.clear()

    def test_with_the_rows_in_the_chain_every_depth_member_reaches_its_class(self):
        rec, at, _, members, computed = world()
        for c, (k, _) in computed.items():
            if k == "nest":
                for ax, m in members[c]:
                    self.assertIn(c, rec.chain(m, ax, (), at), (c, m))


class TestTheRegionRows(unittest.TestCase):
    def test_every_region_of_the_record_is_a_row_and_the_things_of_an_axis_are_read_from_them(self):
        rec, at, _, _, _ = world()
        self.assertGreaterEqual(len(rec.store.regions), 2355)          # BUILD 5C: 2500 before (the record held 2507); the strike took 152 regions out (the check axes' value things, the judged axes and their class)
        for rid, r in list(rec.store.regions.items())[:200]:
            self.assertIsNotNone(rec.term_set(rec.axis_name(r["axis"]), r["term"]), r["term"])
            self.assertTrue(rec.is_thing(rec.axis_name(r["axis"]), r["term"]), r["term"])


if __name__ == "__main__":
    unittest.main()
