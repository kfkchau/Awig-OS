# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the decider's Record is a kept view of the lines: rows laid at its end bring every reading it keeps to what a whole build of the longer lines gives; a row it cannot take is refused by name). HOST ONLY: crafted scratch records, no guest, no kernel work.
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-PD-1 - THE RECORD GROWS BY AN ACT's ROWS, EVERY ANSWER EQUAL TO A FULL BUILD: tools/constitution/loop.py (Record.grown, read_row, read_rules, table_reading, AxisQuery.grown, _Cow), tools/constitution/region_store.py (Store.read, Store.grown, GrowRefused),
tools/constitution/scenarios.py (Copy.lay calls Record.grown). (plan sha256 549581aa4b9b4191747b7a3e98eb90064b1edf4dbefbc9fc9bff12bd01a1c7b7.)
A1 (the one acceptance): for EVERY cut point k of a crafted world that holds every row kind the copy writes (births, regions, holds rows, links with a detailed target, scope rows, outcome rows, decision rows, a retire row with a detailed object, a run row, a founding definition and a founding row),
Record(lines[:k]) grown by lines[k:] (in one batch, and one row at a time) equals Record(lines): every reading it keeps (readings(), by comparison of their values, the order of the query's dictionaries too), the index of the acts, and the answer of every act asked of it.
A2 (its plants): a reading left as it was before the growth turns A1 red (one plant for each reading that the growth changes); a row skipped silently turns A1 red; a growth that does not refuse a name read from the table turns the refusal check red; a second way of laying rows in the scenario tool turns the one-way check red.
Each check is a function that asserts; each plant is a change that the same check must refuse (the check is run against it and must raise).
"""
import os
import random
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import loop, scenarios as sc

lf = loop.line_form
rs = loop.rs

LAZY = frozenset(("_values", "_sides", "_term_set", "_rule_writes", "_detailed_rows", "_acts_index", "_creating_cache", "_own_regions", "_things", "_sets_at", "_kinds", "_chains", "_own_chains", "_dim", "_thing_sets", "_ifr", "_scopes", "_marks", "_spans", "_chain_memo", "asked"))          # the readings the Record makes of itself later, a cache of the lines: not compared by value (the answers they serve are)
SEED = 20261130          # the recorded seed of the cut points drawn over a larger world


def norm(v):
    """a reading as a value that two records can be compared by, the order of the dictionaries of the query kept"""
    if isinstance(v, loop.AxisQuery):
        return ("query", v.ids, v.rules, v.default_word, [(a, list(d.items())) for a, d in v.sets.items()], [(a, list(d.items())) for a, d in v.lines.items()])
    if isinstance(v, rs.Store):
        return ("store", list(v.regions.items()), v.strays, list(v.by_name.items()))
    if isinstance(v, lf.NameTable):
        return ("table", v.births, v.spellings)
    return v


def source(module):
    with open(module.__file__.replace(".pyc", ".py"), encoding="utf-8") as fh:
        return fh.read()


def readings(rec):
    """{name: the reading's value} of every reading the Record keeps (its attributes but the lazy ones)"""
    return dict((k, norm(v)) for k, v in rec.__dict__.items() if k not in LAZY)


def readings_diff(a, b):
    """[the names of the readings that differ between two records], the names that only one holds listed too"""
    ra, rb = readings(a), readings(b)
    return sorted(k for k in set(ra) | set(rb) if k not in ra or k not in rb or ra[k] != rb[k])


def world():
    """-> (lines, table, rows): the scratch world of the scenario tool, then every row kind that a copy writes, in an order that interleaves them: births, a founding definition and a founding row, links (a nesting word, a kind link, with a detailed target), regions and holds rows, a rule's draft, scope, outcome and decision rows, a program's run row, a retire row"""
    rows = list(sc.scratch_rows())
    pre = ["draft-rule", "outcome", "cite", "narrows", "INCARNATION-LOAD", "INCARNATION-END", "CREATE-RELATIONSHIP", "CREATE-OP", "EM", "NS", "mints", "val", loop.MARK, "w-a", "w-b", "w-c", "w-k", "fo", "Rn", "Rm", "prog1", "w-late"]
    rows += [{"actor": sc.CREATOR, "action": sc.CREATE, "object": n} for n in pre]
    t0 = lf.names_to_ids(rows)
    rows += [{"actor": sc.CREATOR, "action": "CREATE-OP", "object": lf.Detailed("fo", "%s-%s" % (t0.id_of("mints"), t0.id_of("val")))},
             {"actor": "ann", "action": "fo", "object": "found-me", "target": "found-me"},
             {"actor": sc.CREATOR, "action": "CREATE-RELATIONSHIP", "object": "w-a", "target": lf.Detailed("w-b", "EM")},
             {"actor": sc.CREATOR, "action": "CREATE-RELATIONSHIP", "object": "w-b", "target": lf.Detailed("w-c", "NS")},
             {"actor": sc.CREATOR, "action": "CREATE-RELATIONSHIP", "object": "w-k", "target": lf.Detailed(loop.MARK, "EM")},
             {"actor": sc.CREATOR, "action": "CREATE-RELATIONSHIP", "object": "w-a", "target": lf.Detailed("w-k", "EM")},
             {"actor": sc.CREATOR, "action": lf.Detailed(rs.REGION, "object"), "object": rs.region_name("object", "w-a"), "target": "w-a"}]
    rows += [{"actor": sc.CREATOR, "action": lf.Detailed(rs.HOLDS, "object"), "object": m, "target": rs.region_name("object", "w-a")} for m in ("w-a", "w-b")]
    rows += [{"actor": sc.CREATOR, "action": "draft-rule", "object": "Rn", "target": "Rn"}]
    rows += [{"actor": sc.CREATOR, "action": lf.Detailed(loop.SCOPE, ax), "object": "Rn", "target": "w-a"} for ax in ("object", "target")]
    rows += [{"actor": sc.CREATOR, "action": "outcome", "object": "Rn", "target": "Rn"},
             {"actor": sc.CREATOR, "action": "INCARNATION-LOAD", "object": "prog1"},
             {"actor": sc.CREATOR, "action": loop.DECIDE, "object": "Rn", "target": "Rn"},
             {"actor": sc.CREATOR, "action": lf.Detailed(rs.REGION, "object"), "object": rs.region_name("object", "w-late"), "target": "w-late"},
             {"actor": sc.CREATOR, "action": lf.Detailed(rs.HOLDS, "object"), "object": "w-late", "target": rs.region_name("object", "w-late")},
             {"actor": sc.CREATOR, "action": lf.Detailed(rs.HOLDS, "object"), "object": "found-me", "target": rs.region_name("object", "w-late")},
             {"actor": sc.CREATOR, "action": loop.DECIDE, "object": lf.Detailed("Rn", loop.end_detail(rows)), "target": "Rn"},
             {"actor": sc.CREATOR, "action": "INCARNATION-END", "object": "prog1"}]
    table, lines = rs.encode(rows)
    return lines, table, rows


def acts_of(rec):
    """the acts asked of every record in the checks: the scratch cases' acts and an act of every thing the world adds, each at the next line and at a line in the middle of the record"""
    out = [a for _c, a, _w, _wc, _why in sc.scratch_cases(rec)]
    out += [{"actor": a, "operation": "read", "object": o, "target": o} for a in ("bob", "ann", "dan") for o in ("w-a", "w-b", "found-me", "w-late", "policy-document")]
    mid = len(rec.lines) // 2
    return out + [dict(a, at=mid) for a in out[:12]]


def answers(rec):
    return [loop.verdict_line(loop.decide(dict(a), rec)) for a in acts_of(rec)]


def check_grown_equals_whole(lines, table, k, step=None, built=True):
    """A1 at one cut point: Record(lines[:k]) grown by lines[k:], in one batch or `step` rows at a time, equals Record(lines): the readings, the index of the acts, the answers"""
    whole = loop.Record(lines, table)
    rec = loop.Record(lines[:k], table)
    if built:
        rec._acts()          # the index of the acts is built on the record before: the growth must carry it on, not read it from the first line again
    pos = k
    while pos < len(lines):
        end = len(lines) if step is None else min(len(lines), pos + step)
        grown = rec.grown(lines[pos:end], table)
        rec, pos = grown, end
    if rec is not None and k == len(lines):
        rec = rec.grown([], table)
    diff = readings_diff(rec, whole)
    assert not diff, "cut %d: the readings that differ from a whole build: %s" % (k, diff)
    assert answers(rec) == answers(whole), "cut %d: an answer differs from a whole build's" % k
    if built:
        assert rec.__dict__["_acts_index"] == whole._acts(), "cut %d: the index of the acts differs from a whole build's" % k


def check_the_record_grown_from_is_not_changed(lines, table):
    rec = loop.Record(lines[:60], table)
    rec._acts()
    snap, idx = readings(rec), dict((k, dict(v)) for k, v in rec._acts().items())
    rec.grown(lines[60:], table)
    assert readings(rec) == snap, "growing a record changed it: %s" % readings_diff(rec, loop.Record(lines[:60], table))
    assert dict((k, dict(v)) for k, v in rec._acts().items()) == idx, "growing changed the index of the acts of the record it grew from"


def check_a_name_read_from_the_table_is_refused_by_name(lines, table, rows):
    """a table that births a name the Record reads from it (the recording office) with the rows laid: refused by name"""
    k = 60
    rec = loop.Record(lines[:k], table)
    assert "recording-office" not in table.births
    ext = table.supplemented({"recording-office": len(lines) + 1})          # the cut: read from the names table by the Record
    try:
        rec.grown(lines[k:], ext)
    except loop.GrowRefused as e:
        assert e.name == "table-name-read", e.name
        return
    raise AssertionError("a growth over a table that births a name the Record reads from it was not refused")


def check_a_region_born_twice_is_refused_by_name(lines, table):
    first = next(p for p, ln in enumerate(lines) if isinstance(lf.decode_line(ln, table)[0]["action"], lf.Detailed) and lf.decode_line(ln, table)[0]["action"].value == rs.REGION)
    rec = loop.Record(lines, table)
    try:
        rec.grown([lines[first]], table)
    except loop.GrowRefused as e:
        assert e.name == "region-born-twice", e.name
        return
    raise AssertionError("a region row naming a region already born was not refused")


def check_one_way_of_laying_rows(scen_src, loop_src):
    """no second way: the scenario tool lays rows by Record.grown only (no found_from, no object.__new__ of a Record, no list of structural words), the Record has one growing method"""
    assert scen_src.count(".grown(") == 1, "the scenario tool lays rows by the one method of the Record, once"
    assert "found_from" not in scen_src and "object.__new__(loop.Record)" not in scen_src and "STRUCTURAL_WORDS" not in scen_src, "a second way of laying rows stands in the scenario tool"
    assert loop_src.count("    def grown(self, new_lines") == 1, "the Record has ONE growing method"


class TestTheRecordGrowsByRows(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lines, cls.table, cls.rows = world()

    def test_the_world_holds_every_row_kind_and_the_readings_are_not_empty(self):
        rec = loop.Record(self.lines, self.table)
        self.assertTrue(rec.links and rec.edges and rec.scope and rec.life and rec.runs and rec.founded and rec.rules and rec._kind_rows and rec.store.regions)
        self.assertGreater(len(self.lines), 100)
        self.assertTrue(any(isinstance(r.get("object"), lf.Detailed) for r in self.rows) and any(isinstance(r.get("target"), lf.Detailed) for r in self.rows))

    def test_a1_every_cut_point_in_one_batch_equals_a_whole_build(self):
        for k in range(len(self.lines) + 1):
            check_grown_equals_whole(self.lines, self.table, k)

    def test_a1_every_cut_point_row_by_row_equals_a_whole_build(self):
        for k in range(0, len(self.lines) + 1, 2):
            check_grown_equals_whole(self.lines, self.table, k, step=1)

    def test_a1_a_batch_of_several_rows_and_an_index_not_yet_built(self):
        rnd = random.Random(SEED)
        for _ in range(60):
            check_grown_equals_whole(self.lines, self.table, rnd.randrange(len(self.lines) + 1), step=rnd.choice((2, 3, 5, 8)), built=rnd.random() < 0.5)

    def test_the_record_grown_from_is_not_changed(self):
        check_the_record_grown_from_is_not_changed(self.lines, self.table)

    def test_a_name_read_from_the_table_is_refused_by_name(self):
        check_a_name_read_from_the_table_is_refused_by_name(self.lines, self.table, self.rows)

    def test_a_region_born_twice_is_refused_by_name(self):
        check_a_region_born_twice_is_refused_by_name(self.lines, self.table)

    def test_the_scenario_tool_lays_rows_by_the_one_method(self):
        scen, lp = source(sc), source(loop)
        check_one_way_of_laying_rows(scen, lp)

    def test_laid_from_is_read_as_found_from_reads_it(self):
        rec = loop.Record(self.lines[:90], self.table)
        a, b = rec.grown(self.lines[90:], self.table, laid=True), loop.Record(self.lines[:90], self.table)
        b.found_from(91)
        c = loop.Record(self.lines, self.table)
        self.assertEqual(a.laid_from, 91)
        self.assertEqual(a.laid_from, b.laid_from)
        self.assertEqual(readings_diff(a, c), ["laid_from"])


class TestPlantsEachTurnA1Red(unittest.TestCase):
    """A2: each plant is a change that the check of A1 must refuse"""

    @classmethod
    def setUpClass(cls):
        cls.lines, cls.table, cls.rows = world()
        cls.cut = 81          # the scratch world's own rows: the rows the world adds are the growth

    def red(self, change):
        """True when check_grown_equals_whole raises with `change` applied to Record.grown's result"""
        orig = loop.Record.grown

        def planted(rec, new_lines, table, laid=False):
            g = orig(rec, new_lines, table, laid)
            change(rec, g)
            return g
        loop.Record.grown = planted
        try:
            check_grown_equals_whole(self.lines, self.table, self.cut, built=False)
        except AssertionError:
            return True
        finally:
            loop.Record.grown = orig
        return False

    def test_each_reading_the_growth_changes_has_a_plant_that_turns_a1_red(self):
        pre, whole = loop.Record(self.lines[:self.cut], self.table), loop.Record(self.lines, self.table)
        changing = [k for k in readings(whole) if readings(pre).get(k) != readings(whole)[k]]
        self.assertGreaterEqual(len(changing), 20, changing)
        for name in changing:
            def left_as_it_was(rec, g, name=name):
                g.__dict__[name] = rec.__dict__[name]          # the reading left as it was before the growth
            self.assertTrue(self.red(left_as_it_was), "the reading %s left as it was before the growth did not turn A1 red" % name)

    def test_a_row_skipped_silently_turns_a1_red(self):
        read, grow = loop.Record.read_row, loop.Record.grown

        def skip(rec, pos, row):
            if row.get("action") != "CREATE-RELATIONSHIP":          # a row of the world that a reading is made of, skipped without a word
                read(rec, pos, row)

        def grown_skipping(rec, new_lines, table, laid=False):
            loop.Record.read_row = skip          # in the growth only: a whole build still reads every row
            try:
                return grow(rec, new_lines, table, laid)
            finally:
                loop.Record.read_row = read
        loop.Record.grown = grown_skipping
        try:
            with self.assertRaises(AssertionError):
                check_grown_equals_whole(self.lines, self.table, self.cut, built=False)
        finally:
            loop.Record.grown = grow

    def test_a_growth_that_reads_no_name_from_the_table_turns_the_refusal_check_red(self):
        orig = loop.Record.table_reading
        fixed = orig(self.table)
        loop.Record.table_reading = staticmethod(lambda table: fixed)          # a growth that asks the table again and always gets the first answer
        try:
            with self.assertRaises(AssertionError):
                check_a_name_read_from_the_table_is_refused_by_name(self.lines, self.table, self.rows)
        finally:
            loop.Record.table_reading = staticmethod(orig)

    def test_a_second_way_of_laying_rows_turns_the_one_way_check_red(self):
        scen, lp = source(sc), source(loop)
        check_one_way_of_laying_rows(scen, lp)
        for planted in (scen + "\n        laid.found_from(first)\n", scen + "\nSTRUCTURAL_WORDS = frozenset()\n", scen.replace("record.grown(out", "record.grown(out") + "\n    x.grown(a)\n"):
            with self.assertRaises(AssertionError):
                check_one_way_of_laying_rows(planted, lp)
        with self.assertRaises(AssertionError):
            check_one_way_of_laying_rows(scen, lp + "\n    def grown(self, new_lines, table):\n        pass\n")


if __name__ == "__main__":
    unittest.main()
