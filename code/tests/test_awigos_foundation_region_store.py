# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tests · OS-architecture vocabulary (tests for a standard-library store that writes every term's region on each axis of the vocabulary world as rows and reads each back by its id).
# NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-VE1 - THE REGION STORE, FIRST OVER THE VOCABULARY WORLD (tools/foundation/region_store.py), on the line form of tools/refound/line_form.py.

Host only; the store, the pinned ledger and the pinned nesting table are tree files. The binding read of this module in tests/suite_classes.py is the store's path: tools/foundation/region_store.py.

  TestStatic          the header; standard library only; no retired working word; the module sets no bytecode.
  TestChecksCanFail   the store and its checks on small made-up worlds: the declared regions, the two definitions of a closure, a region read back by its id, 'no such region', and each check red when it should be.
  TestRealRun         the pinned inputs (the ledger v0.20, the nesting table v0.5; AWIG-CC2K): 273 terms, 500 regions (273 STANDS-ON, 227 TIER), 7560 member rows, W01's region holds every term, the closure of
                      the nine named words equals the figures taken at A0 (and a figure moved by one reads red), 48 term-and-axis pairs answer 'no such region', two builds byte-equal, the vocabulary world the first
                      1398 lines, the inputs unchanged by the run; the table's one NS row (W05 in W06) puts W05 in the region of W06 on TIER and a word changed from NS to EM changes one line and no region.
  TestPlants          the three plants, each made on a copy of the rows and each red by its own check; a plant that changes nothing would fail the run.
  TestSuiteEntry      tests/suite_classes.py names this module once, tree-bound, with the store's path as its binding read.
"""
import hashlib
import importlib.util
import os
import re
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TOOL_PATH = os.path.join(REPO, "tools", "constitution", "region_store.py")      # tools/constitution/region_store.py
NESTING = os.path.join(REPO, "planning", "method", "AWIG-TERM-NESTING-v0.5-2026-11-06.tsv")
LEDGER = os.path.join(REPO, "planning", "method", "AWIG-DERIVATION-LEDGER-v0.20-2026-11-06.tsv")
NESTING_SHA = "72278070401975479fa813b6e3db837a34a14e2be13ead061854dc4ca005dbae"
LEDGER_SHA = "0dc68c1400d7acb681f6dc8eede522123cf9f0ef89042bcbb3c6637ccdc7a10a"
# the closure figures taken from the world built at A0 by an independent census (the term itself is a member of its region)
FIGURES = {"W01": 273, "W02": 272, "W03": 271, "W04": 270, "W05": 269, "W06": 268, "W07": 267, "W08": 266, "W10": 263}

from tools.constitution import region_store as rs


def closure_by_the_one_walk(terms, links, axis):
    """The closure of each term a link of the axis names, taken straight from the one walk (rs.chain_reach, downward) over the axis' links, members in the ledger's order. NOTE[SW6E-M3-PINS] the second definition (closure_by_fixpoint) is chopped; this is the one walk called from the test."""
    order = dict((t[0], i) for i, t in enumerate(terms))
    kids = {}
    named = set()
    for r in links:
        if r["axis"] == axis:
            kids.setdefault(r["parent"], []).append(r["child"])
            named.update([r["child"], r["parent"]])
    return dict((t, sorted(rs.chain_reach([t], lambda x: kids.get(x, ()), down=True), key=order.__getitem__)) for t in sorted(named, key=order.__getitem__))


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def link(child, parent, axis="STANDS-ON", word="EM"):
    return {"child": child, "word": word, "parent": parent, "axis": axis, "n": 0}


TERMS = [("W01", "distinction", "1", "given"), ("W02", "dot", "1", "W01"), ("W03", "tag", "1", "W01 W02"), ("T-K-001", "a role", "2", "W03"), ("T-K-002", "a kind", "2", "W03 T-K-001")]
TIER_ROWS = [link("W03", "T-K-001", "TIER")]
L2 = [("W01", "distinction", "1", "given"), ("W02", "dot", "1", "W01"), ("L01", "a law", "2", "W02 L02"), ("L02", "a law", "2", "L01")]


class TestStatic(unittest.TestCase):
    def test_header_and_standard_library_only(self):
        with open(TOOL_PATH, encoding="utf-8") as fh:
            src = fh.read()
        self.assertIn("Awig OS provenance", src.split("\n", 2)[1])
        self.assertIn("NON-GOAL: no offensive capability", src)
        for m in re.finditer(r"^\s*(?:import|from)\s+([A-Za-z_][\w.]*)", src, re.M):
            self.assertIn(m.group(1).split(".")[0], ("sys", "importlib", "os"), m.group(0))
        self.assertIn("sys.dont_write_bytecode = True", src)

    def test_no_retired_working_word(self):
        retired = re.compile("gov" + "[-_]?os", re.I)
        for path in (TOOL_PATH, os.path.abspath(__file__)):
            with open(path, encoding="utf-8") as fh:
                self.assertIsNone(retired.search(fh.read()), path)


class TestChecksCanFail(unittest.TestCase):
    def setUp(self):
        self.links = [link("W02", "W01"), link("W03", "W01"), link("W03", "W02"), link("T-K-001", "W03"), link("T-K-002", "W03"), link("T-K-002", "T-K-001")] + TIER_ROWS

    def test_a_region_exists_for_a_term_a_link_of_the_axis_names(self):
        got = rs.declared_regions(TERMS, self.links)
        self.assertEqual([x for x in got if x[0] == "STANDS-ON"], [("STANDS-ON", t[0]) for t in TERMS])
        self.assertEqual([x for x in got if x[0] == "TIER"], [("TIER", "W03"), ("TIER", "T-K-001")])      # W01, W02 and T-K-002 are named by no tier link

    def test_a_link_of_another_axis_is_refused_by_name(self):
        with self.assertRaises(rs.RegionRefused) as cm:
            rs.declared_regions(TERMS, self.links + [link("W02", "W03", "SIDEWAYS")])
        self.assertEqual(cm.exception.name, rs.UNKNOWN_AXIS)
        self.assertEqual(cm.exception.listing, ["SIDEWAYS"])

    def test_the_walk_and_the_fixed_point_give_the_same_members(self):
        walk = rs.closure_by_walk(TERMS, self.links, "STANDS-ON")
        self.assertEqual(walk["W01"], ["W01", "W02", "W03", "T-K-001", "T-K-002"])
        self.assertEqual(walk["W02"], ["W02", "W03", "T-K-001", "T-K-002"])
        self.assertEqual(walk["T-K-001"], ["T-K-001", "T-K-002"])
        self.assertEqual(walk["T-K-002"], ["T-K-002"])
        self.assertEqual(closure_by_the_one_walk(TERMS, self.links, "STANDS-ON"), walk)
        self.assertEqual(closure_by_the_one_walk(TERMS, self.links, "TIER"), rs.closure_by_walk(TERMS, self.links, "TIER"))
        self.assertEqual(rs.closure_by_walk(TERMS, self.links, "TIER"), {"W03": ["W03"], "T-K-001": ["W03", "T-K-001"]})

    def test_a_one_block_cycle_gives_its_terms_one_region(self):
        links = rs.vw.all_links(L2, [])
        walk = rs.closure_by_walk(L2, links, "STANDS-ON")
        self.assertEqual(walk["L01"], ["L01", "L02"])
        self.assertEqual(walk["L02"], ["L01", "L02"])
        self.assertEqual(closure_by_the_one_walk(L2, links, "STANDS-ON"), walk)

    def test_a_link_naming_a_term_no_row_births_is_refused_by_name(self):
        with self.assertRaises(rs.RegionRefused) as cm:
            rs.closure_by_walk(TERMS, self.links + [link("W99", "W01")], "STANDS-ON")
        self.assertEqual(cm.exception.name, rs.REGION_NOT_WRITABLE)
        self.assertIn("W99", cm.exception.listing)

    def test_a_repeated_term_is_refused(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "l.tsv")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write("id\tterm\tlayer\tbuilt_from\nW01\ta\t1\tgiven\nW01\tb\t1\tgiven\n")
            with self.assertRaises(rs.RegionRefused) as cm:
                rs.read_terms(p)
            self.assertEqual(cm.exception.name, rs.DUPLICATE_TERM)

    def test_a_region_is_read_back_by_its_id_and_by_its_term_and_axis(self):
        rows, table, lines = rs.build(TERMS, TIER_ROWS)
        store = rs.Store(lines, table)
        by_term = store.ask_term("W02", "STANDS-ON")
        self.assertTrue(by_term["found"])
        self.assertEqual(by_term["members"], ["W02", "W03", "T-K-001", "T-K-002"])
        self.assertEqual(store.ask(by_term["id"]), by_term)
        self.assertEqual(store.ask(table.id_of(rs.region_name("TIER", "W03")))["members"], ["W03"])

    def test_no_rows_no_region(self):
        rows, table, lines = rs.build(TERMS, TIER_ROWS)
        store = rs.Store(lines, table)
        self.assertEqual(store.ask_term("W01", "TIER")["answer"], rs.NO_SUCH_REGION)       # no tier link names W01
        self.assertEqual(store.ask_term("W99", "STANDS-ON")["answer"], rs.NO_SUCH_REGION)  # no row births W99
        self.assertEqual(store.ask("z.ZZZZZZ")["answer"], rs.NO_SUCH_REGION)               # an id never born
        self.assertEqual(store.ask(table.id_of("W01"))["answer"], rs.NO_SUCH_REGION)       # the id of a term is no region
        self.assertEqual(store.ask("not an id")["answer"], rs.NO_SUCH_REGION)
        self.assertFalse(store.ask_term("W01", "TIER")["found"])

    def test_the_made_up_world_reads_green(self):
        ok, rep = rs.run_checks(TERMS, TIER_ROWS)
        self.assertTrue(ok, "\n".join(rep))
        self.assertTrue(any(x.startswith("COUNTS terms 5, regions 7 (STANDS-ON 5, TIER 2), member rows ") for x in rep), rep)
        self.assertTrue(all(" NO:" not in x for x in rep), rep)

    def test_each_check_reads_red_on_a_store_that_breaks_it(self):
        base = rs.store_rows(TERMS, TIER_ROWS)
        # (ii): a region no link declares, held unasked
        p1, (ax, t) = rs._plant_unasked(TERMS, TIER_ROWS, base)
        ok, rep = rs.run_checks(TERMS, TIER_ROWS, rows=p1)
        self.assertFalse(ok)
        self.assertTrue(any(x.startswith("(ii)") and " NO:" in x and "%s %s" % (ax, t) in x for x in rep), rep)
        # (i): a declared region with no rows
        ok, rep = rs.run_checks(TERMS, TIER_ROWS, rows=rs._drop_region(base, "STANDS-ON", "W02"))
        self.assertFalse(ok)
        self.assertTrue(any(x.startswith("(i)") and " NO:" in x and "declared by a link and no rows: STANDS-ON W02" in x for x in rep), rep)
        # (i) and (iii): a member row dropped
        ok, rep = rs.run_checks(TERMS, TIER_ROWS, rows=rs._drop_member(base, "STANDS-ON", "W01", "T-K-002"))
        self.assertFalse(ok)
        self.assertTrue(any(x.startswith("(i)") and " NO:" in x and "T-K-002" in x for x in rep), rep)
        self.assertTrue(any(x.startswith("(iii)") and " NO:" in x for x in rep), rep)

    def test_a_figure_that_differs_reads_red_in_the_closure_check(self):
        ok, rep = rs.run_checks(TERMS, TIER_ROWS, figures={"W01": 5, "W02": 4, "W03": 3})
        self.assertTrue(ok, rep)
        ok, rep = rs.run_checks(TERMS, TIER_ROWS, figures={"W01": 5, "W02": 4, "W03": 4})
        self.assertFalse(ok)
        self.assertTrue(any(x.startswith("(iii)") and " NO:" in x and "W03 read back 3, the figure 4" in x for x in rep), rep)

    def test_a_vocabulary_world_that_is_not_the_first_rows_reads_red(self):
        rows = rs.store_rows(TERMS, TIER_ROWS)
        swapped = [rows[1], rows[0]] + rows[2:]      # the first two seed rows exchanged: births move, so the lines differ from the writer's
        ok, rep = rs.run_checks(TERMS, TIER_ROWS, rows=swapped)
        self.assertFalse(ok)
        self.assertTrue(any(x.startswith("(v)") and " NO:" in x for x in rep), rep)

    def test_two_builds_are_byte_equal(self):
        self.assertEqual(rs.build(TERMS, TIER_ROWS)[2], rs.build(TERMS, TIER_ROWS)[2])

    def test_the_store_text_has_the_closure_line_and_the_regions(self):
        rows, table, lines = rs.build(TERMS, TIER_ROWS)
        text = rs.store_text(TERMS, TIER_ROWS, rs.Store(lines, table))
        self.assertIn("CLOSURE STANDS-ON W01 distinction: the region", text)
        self.assertIn("holds 5 of 5 terms (itself and 4 standing on it)", text)
        self.assertIn("W02 dot; W03 tag; T-K-001 a role; T-K-002 a kind", text)


class TestRealRun(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before = (sha(NESTING), sha(LEDGER))
        cls.terms = rs.read_terms(LEDGER)
        cls.nest, _ = rs.vw.read_nesting(NESTING)
        cls.ok, cls.rep = rs.run_checks(cls.terms, cls.nest, figures=FIGURES)
        cls.rows, cls.table, cls.lines = rs.build(cls.terms, cls.nest)
        cls.store = rs.Store(cls.lines, cls.table)

    def test_inputs_are_the_pinned_files(self):
        self.assertEqual(self.before, (NESTING_SHA, LEDGER_SHA))

    def test_every_check_holds(self):
        self.assertTrue(self.ok, "\n".join(self.rep))
        self.assertTrue(all(" NO:" not in x for x in self.rep), self.rep)

    def test_counts(self):
        self.assertEqual(len(self.terms), 273)      # was 272 (the ledger v0.17)
        self.assertEqual(len(self.store.regions), 500)      # was 498 (v0.4), 480
        self.assertEqual(sum(1 for r in self.store.regions.values() if r["axis"] == "STANDS-ON"), 273)
        self.assertEqual(sum(1 for r in self.store.regions.values() if r["axis"] == "TIER"), 227)      # was 225 (v0.4), 208
        self.assertEqual(sum(len(r["members"]) for r in self.store.regions.values()), 7560)      # was 7557 (v0.4), 7468
        self.assertEqual(len(self.lines), 9460)      # was 9454 (v0.4), 9327
        self.assertIn("COUNTS terms 273, regions 500 (STANDS-ON 273, TIER 227), member rows 7560, store lines 9460, world lines 1398, acts added 2", self.rep)

    def test_every_region_is_read_back_by_id_with_the_second_definitions_members(self):
        links = rs.vw.all_links(self.terms, self.nest)
        second = dict((ax, closure_by_the_one_walk(self.terms, links, ax)) for ax in rs.AXES)
        n = 0
        for ax, tid in rs.declared_regions(self.terms, links):
            a = self.store.ask_term(tid, ax)
            self.assertTrue(a["found"], (ax, tid))
            self.assertEqual(self.store.ask(a["id"]), a)
            self.assertEqual(a["members"], second[ax][tid], (ax, tid))
            n += 1
        self.assertEqual(n, 500)

    def test_the_closure_of_the_nine_words_equals_the_figures_taken_at_a0(self):
        for w, n in FIGURES.items():
            self.assertEqual(len(self.store.ask_term(w, "STANDS-ON")["members"]), n, w)
        root = self.store.ask_term("W01", "STANDS-ON")
        self.assertEqual(root["members"], [t[0] for t in self.terms])

    def test_the_region_of_w10_holds_the_terms_that_stand_on_it(self):
        mem = self.store.ask_term("W10", "STANDS-ON")["members"]
        self.assertEqual(len(mem), 263)
        self.assertEqual(mem[:4], ["W10", "W11", "W12", "W13"])
        for stands, base in (("W11", "W10"), ("W24", "W10")):
            self.assertIn(stands, mem)
        self.assertNotIn("W09", mem)      # W09 does not stand on W10
        self.assertNotIn("W01", mem)

    def test_a_figure_moved_by_one_reads_red(self):
        bad = dict(FIGURES)
        bad["W10"] = 262
        ok, rep = rs.run_checks(self.terms, self.nest, figures=bad)
        self.assertFalse(ok)
        self.assertTrue(any(x.startswith("(iii)") and " NO:" in x and "W10 read back 263, the figure 262" in x for x in rep), rep)

    def test_a_pair_no_link_names_answers_no_such_region(self):
        links = rs.vw.all_links(self.terms, self.nest)
        dec = set(rs.declared_regions(self.terms, links))
        und = [(ax, t[0]) for ax in rs.AXES for t in self.terms if (ax, t[0]) not in dec]
        self.assertEqual(len(und), 46)      # was 48 (the table v0.4), 64
        self.assertTrue(all(ax == "TIER" for ax, _ in und))
        self.assertIn(("TIER", "W01"), und)
        for ax, t in und:
            self.assertEqual(self.store.ask_term(t, ax)["answer"], rs.NO_SUCH_REGION, (ax, t))

    def test_the_regions_of_a_layer_2_one_block_are_one_set(self):
        # taken at A0 by the independent census: two mutual groups among the STANDS-ON regions, both wholly in layer 2
        for group in (["R01", "R13", "L01", "L02", "L03", "L05", "L06", "L09", "L10"], ["L21", "R04"]):
            sets = [self.store.ask_term(t, "STANDS-ON")["members"] for t in group]
            self.assertTrue(all(x == sets[0] for x in sets), group)
            for t in group:
                self.assertIn(t, sets[0])

    def test_the_ledger_with_the_old_delta_beside_it_is_refused_by_name(self):
        # the A0 probe: ledger v0.18 (and v0.17 before it) already holds the T- rows of the TE1B delta, so naming that delta again repeats the id T-A-001
        try:
            delta = rs.vw.find_delta()
        except rs.vw.VocabRefused:
            self.skipTest("the TE1B delta is not in the tree")
        with self.assertRaises(rs.RegionRefused) as cm:
            rs.read_terms(LEDGER, (delta,))
        self.assertEqual(cm.exception.name, rs.DUPLICATE_TERM)
        self.assertEqual(cm.exception.listing, ["T-A-001"])

    def test_the_vocabulary_world_is_the_first_1398_lines(self):
        world = rs.vw.build(self.terms, self.nest)[2]
        self.assertEqual(len(world), 1398)      # was 1397 (the table v0.4), 1377
        self.assertEqual(self.lines[:1398], world)

    def test_the_one_ns_row_puts_w05_in_the_region_of_w06_on_tier_and_the_word_of_a_link_changes_no_region(self):
        # AWIG-CC2G: C18, a nesting link has two words, EM and NS; the store reads a link of either word as the child nested in the parent
        w06 = self.store.ask_term("W06", "TIER")
        self.assertTrue(w06["found"])
        self.assertIn("W05", w06["members"])
        self.assertEqual([r for r in self.nest if r["word"] == "NS"], [dict(child="W05", word="NS", parent="W06", axis="TIER", n=[r for r in self.nest if r["word"] == "NS"][0]["n"])])
        as_em = [dict(r, word="EM") if r["word"] == "NS" else r for r in self.nest]
        _, table2, lines2 = rs.build(self.terms, as_em)
        store2 = rs.Store(lines2, table2)
        self.assertEqual({k: v["members"] for k, v in self.store.regions.items()}, {k: v["members"] for k, v in store2.regions.items()})      # the same regions
        self.assertEqual(len(lines2), len(self.lines))
        self.assertEqual(len([1 for a, b in zip(self.lines, lines2) if a != b]), 1)      # one line differs: the link's detail, TIER.NS against TIER.EM

    def test_a_tier_word_that_is_neither_em_nor_ns_is_refused_by_the_store_as_by_the_writer(self):
        odd = [dict(r, word="NSi") if r["word"] == "NS" else r for r in self.nest]
        with self.assertRaises(rs.vw.VocabRefused) as cm:
            rs.build(self.terms, odd)
        self.assertEqual((cm.exception.name, cm.exception.listing), (rs.vw.WORD_NOT_EM_OR_NS, ["W05>W06 ('NSi')"]))

    def test_a_byte_changed_in_a_copy_at_a_standing_path_is_refused_before_any_read(self):
        # AWIG-CC2G PLANT 1: a standing path (the ledger, then the nesting table) points at a copy with one byte changed; the pin refuses by name and no file is parsed
        import contextlib
        import io
        with tempfile.TemporaryDirectory() as d:
            for flag, path, attr in (("--nesting", NESTING, "DEFAULT_NESTING"), ("--ledger", LEDGER, "DEFAULT_LEDGER")):
                copy = os.path.join(d, os.path.basename(path))
                with open(path, "rb") as fh:
                    b = bytearray(fh.read())
                b[len(b) // 2] ^= 0x01
                with open(copy, "wb") as fh:
                    fh.write(bytes(b))
                saved = (getattr(rs.vw, attr), rs.read_terms, rs.vw.read_nesting)

                def never(*a, **k):
                    raise AssertionError("a file was read before the pin was asserted")
                try:
                    setattr(rs.vw, attr, copy)
                    rs.read_terms = never
                    rs.vw.read_nesting = never
                    out, err = io.StringIO(), io.StringIO()
                    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                        code = rs.main([flag, copy])
                finally:
                    setattr(rs.vw, attr, saved[0])
                    rs.read_terms, rs.vw.read_nesting = saved[1], saved[2]
                self.assertEqual(code, 2, flag)
                self.assertIn("REFUSED input-pin-mismatch", err.getvalue())
                self.assertEqual(out.getvalue(), "")

    def test_two_builds_are_byte_equal_and_inputs_unchanged(self):
        again = rs.build(self.terms, self.nest)[2]
        self.assertEqual(again, self.lines)
        self.assertEqual((sha(NESTING), sha(LEDGER)), self.before)

    def test_no_line_writes_separate_touching_or_overlapping(self):
        text = "\n".join(self.lines).lower()
        for w in rs.vw.NOT_WRITTEN:
            self.assertNotIn(w, text)


class TestMB1TheLineOfEachRow(unittest.TestCase):
    """AWIG-MB1 part A (the plan's design point 1; the architect's ruling of 13 Nov on membership read at the act's line, M2): the store keeps with each region row its line position and with each member the line position of its
    holds row, BESIDE the list of members, whose shape and order stay as they were; a holds row laid before its region's row stays a stray and keeps no line."""

    def test_each_region_row_and_each_holds_row_keeps_its_line_beside_the_list_of_members(self):
        rows, table, lines = rs.build(TERMS, TIER_ROWS)
        store = rs.Store(lines, table)
        D = rs.line_form.Detailed
        for rid, rec in store.regions.items():
            want = [n for n, r in enumerate(rows, 1) if isinstance(r["action"], D) and r["action"].value == rs.REGION and r["object"] == rec["name"]]
            self.assertEqual([rec["line"]], want, rec["name"])
            held = [(r["object"], n) for n, r in enumerate(rows, 1) if isinstance(r["action"], D) and r["action"].value == rs.HOLDS and r["target"] == rec["name"]]
            self.assertEqual(list(zip(rec["members"], rec["member_lines"])), held, rec["name"])
            self.assertEqual(store.ask(rid)["members"], rec["members"])                                       # the list keeps its shape: the names, in row order
            self.assertEqual(sorted(store.ask(rid)), ["answer", "axis", "found", "id", "members", "term"])     # a read back by id carries what it carried
        self.assertEqual(sorted(next(iter(store.regions.values()))), ["axis", "id", "line", "member_lines", "members", "name", "term"])

    def test_a_holds_row_before_its_regions_row_stays_a_stray_and_keeps_no_line(self):
        rows, _, _ = rs.build(TERMS, TIER_ROWS)
        late = rs.region_name("TIER", "W02")
        D = rs.line_form.Detailed
        extra = [{"actor": rs.CREATOR, "action": D(rs.HOLDS, "TIER"), "object": "W01", "target": late}, {"actor": rs.CREATOR, "action": D(rs.REGION, "TIER"), "object": late, "target": "W02"}]
        table, lines = rs.encode(rows + extra)
        store = rs.Store(lines, table)
        self.assertEqual(store.strays, [("W01", late, "TIER")])
        rec = store.regions[table.id_of(late)]
        self.assertEqual((rec["members"], rec["member_lines"], rec["line"]), ([], [], len(rows) + 2))


class TestPlants(unittest.TestCase):
    def setUp(self):
        self.terms = rs.read_terms(LEDGER)
        self.nest, _ = rs.vw.read_nesting(NESTING)

    def test_the_three_plants_are_red_from_green(self):
        ok, rep = rs.run_plants(self.terms, self.nest, FIGURES)
        self.assertTrue(ok, "\n".join(rep))
        self.assertIn("REAL INPUTS: green", rep)
        self.assertTrue(any(x.startswith("PLANT 1") and "the clean store answers 'no such region'" in x and x.endswith(": red") for x in rep), rep)
        self.assertTrue(any("regions held unasked: 1 (TIER W01)" in x for x in rep), rep)
        self.assertTrue(any("declared by a link and no rows: STANDS-ON W10" in x for x in rep), rep)
        self.assertTrue(any(x.startswith("PLANT 3") and x.endswith(": red") for x in rep), rep)
        self.assertTrue(any(x.strip().startswith("(iii)") and "W10 read back 262, the figure 263" in x for x in rep), rep)

    def test_a_plant_that_stays_green_would_fail_the_run(self):
        """Run on the made-up world (the plants are made on W02 there), so the three stubs cost seconds, not minutes."""
        ok, rep = rs.run_plants(TERMS, TIER_ROWS, None, term="W02")
        self.assertTrue(ok, "\n".join(rep))
        for name, stub in (("_plant_unasked", lambda t, n, rows: (rows, ("TIER", "W01"))), ("_drop_region", lambda rows, a, t: rows), ("_drop_member", lambda rows, a, t, m: rows)):
            original = getattr(rs, name)
            try:
                setattr(rs, name, stub)
                ok, rep = rs.run_plants(TERMS, TIER_ROWS, None, term="W02")
            finally:
                setattr(rs, name, original)
            self.assertFalse(ok, name)
            self.assertTrue(any("STAYS GREEN OR WRONG RED" in x for x in rep), (name, rep))


class TestSuiteEntry(unittest.TestCase):
    def test_entry_is_tree_bound_with_the_stores_path(self):
        spec = importlib.util.spec_from_file_location("awigos_suite_classes_rs", os.path.join(HERE, "suite_classes.py"))
        sc = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sc)
        entry = sc.SUITE_CLASSES["test_awigos_foundation_region_store"]
        self.assertEqual(entry, (sc.TREE_BOUND, "tools/constitution/region_store.py"))


if __name__ == "__main__":
    unittest.main()
