# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tests · OS-architecture vocabulary (tests for a standard-library query over the region store that reads two terms' regions on one axis as the words of venn2 (four on sets) and the reading 'one common member', and checks each answer against a plain scan written apart).
# NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-VE2 - THE QUERY TOOL, FIRST OVER THE VOCABULARY WORLD (tools/foundation/region_query.py), over the store of tools/foundation/region_store.py;
moved by AWIG-CC2G to the ledger v0.18 and the nesting table v0.4, by AWIG-CC2K to the ledger v0.20 and the nesting table v0.5, and its one-common-member answer named so in its RULES table (it was named by a word that needs an end dot).

Host only; the query, the store, the pinned ledger and the pinned nesting table are tree files. The binding read of this module in tests/suite_classes.py is the query's path: tools/foundation/region_query.py.
The one cross-check that reads tools/foundation/words.py takes the file named by the environment variable AWIGOS_VE2_WORDS (a scratch copy) when it is set, else the live file; it takes the sha256 of the file at the start
and again at the end of the module and fails when the two differ, so a words.py that moves under a run is a re-run and never a pass.

  TestStatic          the header; standard library only; no retired working word; the module sets no bytecode; the plain scan sits between exactly one begin line and one end line and names neither the store nor the query.
  TestRelation        the six readings of two member sets, and the cross-check: the same readings of the dots of every pair of small segments equal the word nested() of words.py gives (NS read as EM, NSi as EMi).
  TestSmallWorlds     a made-up world with a one-common-member, an overlap, a same, a holds, a held-by and a default: the query equals the plain scan, the six answers partition the other terms, the change list, and each plant red on it.
  TestRealRun         the pinned inputs (the ledger v0.20, the nesting table v0.5): 273 terms, every question on both axes equal to the scan, the dependency check of W10, the two mutual groups, W11 on both axes, the made-up counts of each answer, two runs byte-equal.
  TestPlants          the five plants on the real world, each red by check (i) with its own question among the questions that differ; a plant that changes nothing fails the run.
  TestSuiteEntry      tests/suite_classes.py names this module once, tree-bound, with the query's path as its binding read.
"""
import hashlib
import importlib.util
import os
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TOOL_PATH = os.path.join(REPO, "tools", "constitution", "region_query.py")      # tools/constitution/region_query.py
LIVE_WORDS = os.path.join(REPO, "tools", "constitution", "words.py")
NESTING = os.path.join(REPO, "planning", "method", "AWIG-TERM-NESTING-v0.5-2026-11-06.tsv")
LEDGER = os.path.join(REPO, "planning", "method", "AWIG-DERIVATION-LEDGER-v0.20-2026-11-06.tsv")
NESTING_SHA = "72278070401975479fa813b6e3db837a34a14e2be13ead061854dc4ca005dbae"
LEDGER_SHA = "0dc68c1400d7acb681f6dc8eede522123cf9f0ef89042bcbb3c6637ccdc7a10a"
ONE_COMMON = "one common member"      # the answer once named by a word that needs an end dot; archi :9229 (3)
HELD_BY_W11 = ["W01", "W02", "W03", "W04", "W05", "W06", "W07", "W08", "W10"]
FIGURES = {"W01": 273, "W02": 272, "W03": 271, "W04": 270, "W05": 269, "W06": 268, "W07": 267, "W08": 266, "W10": 263}

from tools.constitution import region_query as rq
rs = rq.rs


RETIRED_WORD = "retire" + "-rule"          # NOTE[RT1-S3] the retired word of a rule's end, written in two parts so that a search of tools/ and tests/ for it prints only history (ruling 6, L2)


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


# the made-up world: W01 holds all; W02 and W03 share two leaves (W04, W05), so they overlap; W06 and W07 share one leaf (W08), so they have one common member; L01 and L02 cite one another (one region);
# the tier axis has one link (W04 in W06), so every other term has no region there and reads separate by default
MADE_TERMS = [("W01", "root", "1", "given"), ("W02", "left", "1", "W01"), ("W03", "right", "1", "W01"), ("W04", "shared a", "1", "W02 W03"), ("W05", "shared b", "1", "W02 W03"),
              ("W06", "near", "1", "W01"), ("W07", "far", "1", "W01"), ("W08", "meeting", "1", "W06 W07"), ("L01", "law one", "2", "W02 L02"), ("L02", "law two", "2", "L01")]
MADE_TIER = [("W04", "W06")]


def made_world(terms=MADE_TERMS, tier=MADE_TIER):
    """-> (ids, words, store, scan answers, scan edges, ledger path, nesting path), the two files written to a scratch folder that the caller keeps open."""
    d = tempfile.TemporaryDirectory()
    lp, np = os.path.join(d.name, "ledger.tsv"), os.path.join(d.name, "nesting.tsv")
    with open(lp, "w", encoding="utf-8") as fh:
        fh.write("id\tterm\tlayer\tbuilt_from\n" + "".join("\t".join(t) + "\n" for t in terms))
    with open(np, "w", encoding="utf-8") as fh:
        fh.write("child\tchild_name\tword\tparent\tparent_name\taxis\treason\n" + "".join("%s\tx\tEM\t%s\ty\tTIER (C17)\tr\n" % (c, p) for c, p in tier))
    t = rs.read_terms(lp)
    nest, _ = rs.vw.read_nesting(np)
    _, table, lines = rs.build(t, nest)
    ids = [x[0] for x in t]
    words = dict((x[0], x[1]) for x in t)
    sids, swords, edges = rq.scan_links(lp, np)
    return d, ids, words, rs.Store(lines, table), rq.scan_answers(sids, edges), edges


class TestStatic(unittest.TestCase):
    def test_header_and_standard_library_only(self):
        import re
        src = read(TOOL_PATH)
        self.assertIn("Awig OS provenance", src.split("\n", 2)[1])
        self.assertIn("NON-GOAL: no offensive capability", src)
        for m in re.finditer(r"^\s*(?:import|from)\s+([A-Za-z_][\w.]*)", src, re.M):
            self.assertIn(m.group(1).split(".")[0], ("sys", "importlib", "os"), m.group(0))
        self.assertIn("sys.dont_write_bytecode = True", src)

    def test_no_retired_working_word(self):
        import re
        retired = re.compile("gov" + "[-_]?os", re.I)
        for path in (TOOL_PATH, os.path.abspath(__file__)):
            self.assertIsNone(retired.search(read(path)), path)

    def test_the_plain_scan_sits_between_two_marker_lines_and_names_neither_the_store_nor_the_query(self):
        src = read(TOOL_PATH)
        block = rq.scan_block(src)
        self.assertGreater(len(block), 60)
        self.assertEqual(rq.independence(src), [])
        # a grep as the plan names it: no import line, no store or query word, in any case, between the markers
        low = "\n".join(block).lower()
        for w in ("import", "store", "query", "region_store", "vw.", "line_form"):
            self.assertNotIn(w, low, w)

    def test_the_independence_check_can_fail(self):
        src = read(TOOL_PATH)
        bad = src.replace("def scan_rows(path):", "def scan_rows(path):\n    x = rs.read_terms(path)", 1)
        got = rq.independence(bad)
        self.assertEqual([g[1] for g in got], ["rs"])
        bad2 = src.replace("def scan_rows(path):", "def scan_rows(path):\n    return Query(path)", 1)
        self.assertEqual([g[1] for g in rq.independence(bad2)], ["query"])
        with self.assertRaises(rq.QueryRefused) as cm:
            rq.scan_block(src.replace(rq.SCAN_END + "\n", "", 1))
        self.assertEqual(cm.exception.name, "scan-markers")


class TestRelation(unittest.TestCase):
    def test_the_six_readings(self):
        f = frozenset
        self.assertEqual(rq.relation(f("ab"), f("ab")), "equal")
        self.assertEqual(rq.relation(f("abc"), f("ab")), "contains")
        self.assertEqual(rq.relation(f("ab"), f("abc")), "inside")
        self.assertEqual(rq.relation(f("ab"), f("cd")), "none")
        self.assertEqual(rq.relation(f("abc"), f("cde")), "one")
        self.assertEqual(rq.relation(f("abc"), f("bcd")), "many")
        self.assertEqual(rq.relation(f("a"), f("b")), "none")             # two one-dot sides: membership alone
        self.assertEqual(rq.relation(f("a"), f("abc")), "inside")

    def test_a_one_dot_side_is_never_read_one_common_member_or_overlap(self):
        f = frozenset
        allsets = [f(c) for c in "abcd"] + [f("ab"), f("bc"), f("abc"), f("abcd"), f("cd")]
        for x in allsets:
            for y in allsets:
                if len(x) == 1 or len(y) == 1:
                    self.assertNotIn(rq.relation(x, y), ("one", "many"), (x, y))

    def test_the_rules_table_names_five_words_of_venn2_and_the_reading_one_common_member_and_six_answers(self):
        # AWIG-CC2G (archi :9229 (3)): on sets the five words reduce to four (ONE, EM and EMi, UR, IN); AD needs an end dot, so exactly one common member is a reading of its own
        self.assertEqual(sorted(rq.RELATION_WORD.values()), sorted(["ONE", "EMi", "EM", "UR", ONE_COMMON, "IN"]))
        self.assertEqual(sorted(rq.WORD_ANSWER.values()), sorted(rq.PARTITION))
        self.assertEqual(rq.RELATION_WORD["one"], ONE_COMMON)           # exactly one shared dot
        self.assertEqual(rq.WORD_ANSWER[ONE_COMMON], ONE_COMMON)
        self.assertEqual(rq.RELATION_WORD["many"], "IN")
        self.assertNotIn("AD", list(rq.RELATION_WORD.values()) + list(rq.WORD_ANSWER))      # the word AD is not in the table

    def test_the_name_touch_is_nowhere_in_the_query_its_table_its_answers_or_its_plants(self):
        src = read(TOOL_PATH)
        self.assertNotIn("touch", src.lower())
        self.assertNotIn("TOUCH", dir(rq))
        for name in (list(rq.RELATION_WORD.values()) + list(rq.WORD_ANSWER) + list(rq.WORD_ANSWER.values()) + list(rq.QUESTIONS) + list(rq.SCAN_LISTS) + [p[0] for p in rq.PLANTS] + [p[1] for p in rq.PLANTS]):
            self.assertNotIn("touch", name.lower(), name)
        self.assertEqual(ONE_COMMON, rq.ONE_COMMON)
        self.assertEqual([q for q in rq.QUESTIONS if "common" in q], [ONE_COMMON])


class TestRelationAgainstTheWordsModule(unittest.TestCase):
    """The discrete reading, laid on the dots of small segments, equals nested() of tools/foundation/words.py for every pair of segments of two or more dots."""

    @classmethod
    def setUpClass(cls):
        cls.path = os.environ.get("AWIGOS_VE2_WORDS") or LIVE_WORDS
        cls.sha_start = sha(cls.path)
        spec = importlib.util.spec_from_file_location("awigos_words_for_ve2", cls.path)
        cls.words = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.words)
        cls.ref = cls.words.Ref("a", "b", lambda d: 1 if d == "a" else 0, measure=1, ticks=(0, 1, 2, 3), universe=("W",))

    @classmethod
    def tearDownClass(cls):
        assert sha(cls.path) == cls.sha_start, "words.py moved under the run (%s): a re-run, never a pass" % cls.path

    def test_every_pair_of_segments_of_two_or_more_dots_in_0_to_6(self):
        back = {"ONE": "equal", "NS": "inside", "EM": "inside", "NSi": "contains", "EMi": "contains", "UR": "none", "AD": "one", "IN": "many"}
        segs = [(a, b) for a in range(7) for b in range(a + 1, 7)]
        seen = set()
        for A in segs:
            for B in segs:
                w = self.words.nested(self.ref, A, B)
                got = rq.relation(frozenset(range(A[0], A[1] + 1)), frozenset(range(B[0], B[1] + 1)))
                self.assertEqual(got, back[w], (A, B, w))
                seen.add(w)
        self.assertEqual(seen, set(["ONE", "NS", "EM", "NSi", "EMi", "UR", "AD", "IN"]))

    def test_the_module_refuses_a_one_dot_side_and_the_query_reads_it_by_membership(self):
        with self.assertRaises(ValueError):
            self.words.nested(self.ref, (3, 3), (0, 10))
        self.assertEqual(rq.relation(frozenset([3]), frozenset(range(0, 11))), "inside")

    def test_the_words_file_read_is_the_one_the_environment_names(self):
        self.assertEqual(self.path, os.environ.get("AWIGOS_VE2_WORDS") or LIVE_WORDS)
        self.assertEqual(len(self.sha_start), 64)

    def test_words_py_has_not_moved_since_the_start_of_this_class(self):
        self.assertEqual(sha(self.path), self.sha_start)


class TestSmallWorlds(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d, cls.ids, cls.words, cls.store, cls.scan, cls.edges = made_world()
        cls.q = rq.Query(cls.store, cls.ids).answers()

    @classmethod
    def tearDownClass(cls):
        cls.d.cleanup()

    def test_the_answers_by_hand(self):
        so = lambda t: self.q["STANDS-ON"][t]
        self.assertEqual(so("W02")["overlap"], ["W03"])                  # two shared leaves
        self.assertEqual(so("W06")[ONE_COMMON], ["W07"])                 # one shared leaf
        self.assertEqual(so("W07")[ONE_COMMON], ["W06"])
        self.assertNotIn("touch", so("W06"))
        self.assertEqual(so("W01")["holds"], [t for t in self.ids if t != "W01"])
        self.assertEqual(so("W04")["held_by"], ["W01", "W02", "W03"])
        self.assertEqual(so("L01")["same"], ["L02"])
        self.assertEqual(so("L02")["same"], ["L01"])
        self.assertEqual(so("W08")["held_by"], ["W01", "W06", "W07"])
        self.assertEqual(so("W08")["separate"], ["W02", "W03", "W04", "W05", "L01", "L02"])
        self.assertEqual(so("W08")["default"], [])
        self.assertEqual(self.q["TIER"]["W06"]["holds"], ["W04"])
        self.assertEqual(self.q["TIER"]["W04"]["held_by"], ["W06"])
        self.assertFalse(self.q["TIER"]["W01"]["region"])
        self.assertEqual(self.q["TIER"]["W01"]["separate"], [t for t in self.ids if t != "W01"])
        self.assertEqual(self.q["TIER"]["W01"]["default"], self.q["TIER"]["W01"]["separate"])
        self.assertEqual(self.q["TIER"]["W06"]["separate"], [t for t in self.ids if t not in ("W06", "W04")])
        self.assertEqual(self.q["TIER"]["W06"]["default"], self.q["TIER"]["W06"]["separate"])        # the other term has no region either

    def test_the_query_equals_the_plain_scan_and_the_six_answers_partition_the_other_terms(self):
        diffs, faults = rq.differences(self.q, self.scan, self.ids)
        self.assertEqual((diffs, faults), ([], []))
        for ax in rq.AXES:
            for t in self.ids:
                flat = [x for name in rq.PARTITION for x in self.q[ax][t][name]]
                self.assertEqual(sorted(flat), sorted(x for x in self.ids if x != t))

    def test_the_change_list_is_the_region(self):
        self.assertEqual(rq.query_change(self.q, self.ids, "W02", "STANDS-ON"), ["W02", "W04", "W05", "L01", "L02"])
        self.assertEqual(rq.query_change(self.q, self.ids, "L02", "STANDS-ON"), ["L01", "L02"])
        self.assertEqual(rq.query_change(self.q, self.ids, "W01", "TIER"), [])
        self.assertEqual(rq.scan_standing_on(self.ids, self.edges["STANDS-ON"], "W02"), ["W04", "W05", "L01", "L02"])

    def test_the_checks_read_green_and_the_plants_red_on_the_made_up_world(self):
        ok, rep = rq.run_checks(self.ids, self.words, self.q, self.scan, self.edges, source=read(TOOL_PATH), term="W02")
        self.assertTrue(ok, "\n".join(rep))
        ok, rep = rq.run_plants(self.ids, self.words, self.store, self.scan, self.edges, source=read(TOOL_PATH), term="W02")
        self.assertTrue(ok, "\n".join(rep))
        for name, _, _, question in rq.PLANTS:
            self.assertTrue(any(x.startswith("PLANT %s " % name) and "red, by check (i)" in x for x in rep), (name, rep))

    def test_a_query_that_disagrees_with_the_scan_reads_red_by_name(self):
        wrong = rq.Query(self.store, self.ids, rules=dict(rq.RELATION_WORD, one="IN")).answers()
        diffs, _ = rq.differences(wrong, self.scan, self.ids)
        self.assertEqual(sorted(set(d[2] for d in diffs)), [ONE_COMMON, "overlap"])
        ok, rep = rq.run_checks(self.ids, self.words, wrong, self.scan, self.edges, term="W02")
        self.assertFalse(ok)
        self.assertTrue(any(x.startswith("(i)") and " NO:" in x and ONE_COMMON in x for x in rep), rep)

    def test_a_scan_that_disagrees_with_the_query_reads_red_too(self):
        bent = dict((ax, dict((t, dict(v)) for t, v in self.scan[ax].items())) for ax in rq.AXES)
        bent["STANDS-ON"]["W01"]["holds"] = bent["STANDS-ON"]["W01"]["holds"][1:]          # the scan loses a term
        diffs, faults = rq.differences(self.q, bent, self.ids)
        self.assertEqual([(d[0], d[1], d[2]) for d in diffs], [("STANDS-ON", "W01", "holds")])

    def test_a_query_whose_lists_do_not_partition_is_a_fault(self):
        broken = dict((ax, dict((t, dict(v)) for t, v in self.q[ax].items())) for ax in rq.AXES)
        broken["STANDS-ON"]["W02"]["overlap"] = []
        diffs, faults = rq.differences(broken, self.scan, self.ids)
        self.assertEqual(faults[0][:2], ("STANDS-ON", "W02"))

    def test_a_link_naming_an_unborn_term_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            lp, np = os.path.join(d, "l.tsv"), os.path.join(d, "n.tsv")
            with open(lp, "w", encoding="utf-8") as fh:
                fh.write("id\tterm\tlayer\tbuilt_from\nW01\ta\t1\tgiven\nW02\tb\t1\tW99\n")
            with open(np, "w", encoding="utf-8") as fh:
                fh.write("child\tparent\taxis\n")
            with self.assertRaises(ValueError):
                rq.scan_links(lp, np)

    def test_ask_and_change_lines(self):
        lines = rq.ask_lines(self.ids, self.words, self.q, "W06:STANDS-ON")
        self.assertTrue(lines[0].startswith("W06 near on STANDS-ON: region of 2 terms"))
        self.assertIn("  one common member: 1", lines)
        self.assertIn("      W07 far", lines)
        self.assertIn("no region", rq.ask_lines(self.ids, self.words, self.q, "W01:TIER")[0])
        self.assertTrue(rq.change_lines(self.ids, self.words, self.q, "W02:STANDS-ON")[0].startswith("a change of W02 left on STANDS-ON reaches 5 terms"))
        with self.assertRaises(rq.QueryRefused):
            rq.ask_lines(self.ids, self.words, self.q, "W99:STANDS-ON")
        with self.assertRaises(rq.QueryRefused):
            rq.change_lines(self.ids, self.words, self.q, "W01:SIDEWAYS")

    def test_answers_text_is_byte_equal_twice(self):
        a = rq.answers_text(self.ids, self.words, self.q)
        b = rq.answers_text(self.ids, self.words, rq.Query(self.store, self.ids).answers())
        self.assertEqual(a, b)
        self.assertEqual(a.count("\n"), 4 + len(self.ids) * 2 * 7)
        self.assertIn("W06\tnear\tSTANDS-ON\tone common member\t1\tW07 far", a)
        self.assertNotIn("touch", a.lower())
        self.assertIn("W01\troot\tTIER\tdefault\t9\t\n", a)


class TestRealRun(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before = (sha(NESTING), sha(LEDGER))
        cls.terms = rs.read_terms(LEDGER)
        cls.nest, _ = rs.vw.read_nesting(NESTING)
        _, cls.table, cls.lines = rs.build(cls.terms, cls.nest)
        cls.store = rs.Store(cls.lines, cls.table)
        cls.ids = [t[0] for t in cls.terms]
        cls.words = dict((t[0], t[1]) for t in cls.terms)
        cls.sids, _, cls.edges = rq.scan_links(LEDGER, NESTING)
        cls.scan = rq.scan_answers(cls.sids, cls.edges)
        cls.q = rq.Query(cls.store, cls.ids).answers()

    def test_inputs_are_the_pinned_files(self):
        self.assertEqual(self.before, (NESTING_SHA, LEDGER_SHA))

    def test_the_scan_reads_the_same_ids_and_the_link_rows_the_world_was_built_from(self):
        self.assertEqual(self.sids, self.ids)
        self.assertEqual(len(self.ids), 273)
        self.assertEqual((len(self.edges["STANDS-ON"]), len(self.edges["TIER"])), (872, 250))      # the NS row of the table is one of the 250 tier links
        links = rs.vw.all_links(self.terms, self.nest)
        self.assertEqual(sorted((r["child"], r["parent"]) for r in links if r["axis"] == "STANDS-ON"), sorted(self.edges["STANDS-ON"]))
        self.assertEqual(sorted((r["child"], r["parent"]) for r in links if r["axis"] == "TIER"), sorted(self.edges["TIER"]))

    def test_every_check_holds_and_every_question_equals_the_scan(self):
        ok, rep = rq.run_checks(self.ids, self.words, self.q, self.scan, self.edges, figures=FIGURES, source=read(TOOL_PATH))
        self.assertTrue(ok, "\n".join(rep))
        self.assertTrue(all(" NO:" not in x for x in rep), rep)
        diffs, faults = rq.differences(self.q, self.scan, self.ids)
        self.assertEqual((diffs, faults), ([], []))

    def test_the_counts_of_each_answer_on_both_axes(self):
        tot = dict((ax, dict((k, sum(len(self.q[ax][t][k]) for t in self.ids)) for k in rq.QUESTIONS)) for ax in rq.AXES)
        self.assertEqual(tot["STANDS-ON"], {"same": 74, "holds": 6667, "held_by": 6667, ONE_COMMON: 106, "overlap": 358, "separate": 60384, "default": 0})
        self.assertEqual(tot["TIER"], {"same": 0, "holds": 319, "held_by": 319, ONE_COMMON: 0, "overlap": 10, "separate": 73608, "default": 22954})      # the table v0.5 (v0.4: 318, 318, 73610, 23856)
        for ax in rq.AXES:
            self.assertEqual(sum(tot[ax][k] for k in rq.PARTITION), 273 * 272)

    def test_holds_and_held_by_are_converses_and_one_common_member_overlap_same_separate_are_symmetric(self):
        for ax in rq.AXES:
            for x in self.ids:
                for y in self.q[ax][x]["holds"]:
                    self.assertIn(x, self.q[ax][y]["held_by"])
                for k in ("same", ONE_COMMON, "overlap", "separate"):
                    for y in self.q[ax][x][k]:
                        self.assertIn(x, self.q[ax][y][k], (ax, x, k, y))

    def test_the_dependency_check_of_w10(self):
        region = rq.query_change(self.q, self.ids, "W10", "STANDS-ON")
        self.assertEqual(len(region), 263)
        self.assertEqual(region[:4], ["W10", "W11", "W12", "W13"])
        self.assertEqual(sorted(region[1:]), sorted(rq.scan_standing_on(self.ids, self.edges["STANDS-ON"], "W10")))
        self.assertEqual(region, self.store.ask_term("W10", "STANDS-ON")["members"])
        for w, n in FIGURES.items():
            self.assertEqual(len(rq.query_change(self.q, self.ids, w, "STANDS-ON")), n, w)
        self.assertNotIn("W09", region)
        self.assertEqual(self.q["STANDS-ON"]["W10"]["held_by"], ["W01", "W02", "W03", "W04", "W05", "W06", "W07", "W08"])

    def test_a_figure_moved_by_one_reads_red_in_the_dependency_check(self):
        bad = dict(FIGURES)
        bad["W10"] = 262
        ok, rep = rq.run_checks(self.ids, self.words, self.q, self.scan, self.edges, figures=bad)
        self.assertFalse(ok)
        self.assertTrue(any(x.startswith("(ii)") and " NO:" in x and "W10 lists 263, the figure 262" in x for x in rep), rep)

    def test_a_dependency_list_that_loses_a_term_reads_red(self):
        short = dict((ax, dict((t, dict(v)) for t, v in self.q[ax].items())) for ax in rq.AXES)
        short["STANDS-ON"]["W10"]["holds"] = short["STANDS-ON"]["W10"]["holds"][:-1]
        ok, rep = rq.run_checks(self.ids, self.words, short, self.scan, self.edges)
        self.assertFalse(ok)
        self.assertTrue(any(x.startswith("(ii)") and " NO:" in x for x in rep), rep)
        self.assertTrue(any(x.startswith("(i)") and " NO:" in x for x in rep), rep)

    def test_the_two_mutual_groups_are_the_same_term(self):
        for group in (["R01", "R13", "L01", "L02", "L03", "L05", "L06", "L09", "L10"], ["L21", "R04"]):
            for x in group:
                self.assertEqual(sorted(self.q["STANDS-ON"][x]["same"]), sorted(y for y in group if y != x), x)
        self.assertEqual(sum(1 for t in self.ids if self.q["TIER"][t]["same"]), 0)

    def test_w11_time_on_both_axes(self):
        a = self.q["STANDS-ON"]["W11"]
        self.assertEqual(a["size"], 243)      # was 242
        self.assertEqual(a["held_by"], HELD_BY_W11)
        self.assertEqual(len(a["holds"]), 242)
        self.assertIn("W10", a["held_by"])
        self.assertIn("W12", a["holds"])
        t = self.q["TIER"]["W11"]
        self.assertEqual((t["size"], t["holds"], t["held_by"]), (2, ["K05"], ["W06", "W10"]))      # the table v0.4 gives K05 W11 for a parent
        self.assertEqual(len(t["separate"]), 269)

    def test_the_ns_row_w05_in_w06_is_one_of_the_tier_links_and_the_query_reads_it_like_any_link_equal_to_the_scan(self):
        # AWIG-CC2G: C18, a nesting link has two words, EM and NS; the table v0.4 holds one NS row. The query does not read the word of a link: the child is a member of the parent's region.
        self.assertIn(("W05", "W06"), self.edges["TIER"])                       # the plain scan reads the row from the raw file
        self.assertIn("W05", self.q["TIER"]["W06"]["holds"])
        self.assertEqual(self.q["TIER"]["W05"]["held_by"], ["W02", "W06"])
        self.assertEqual(self.q["TIER"]["W05"]["held_by"], self.scan["TIER"]["W05"]["held_by"])
        self.assertEqual(self.q["TIER"]["W06"]["holds"], self.scan["TIER"]["W06"]["holds"])
        as_em = [dict(r, word="EM") if r["word"] == "NS" else r for r in self.nest]
        _, table2, lines2 = rs.build(self.terms, as_em)
        q2 = rq.Query(rs.Store(lines2, table2), self.ids).answers()
        self.assertEqual(q2, self.q)                                              # the word of the link changes no answer

    def test_a_term_with_no_region_reads_separate_by_default_from_every_term(self):
        a = self.q["TIER"]["W01"]
        self.assertFalse(a["region"])
        self.assertEqual(a["separate"], [t for t in self.ids if t != "W01"])
        self.assertEqual(a["default"], a["separate"])
        for k in ("same", "holds", "held_by", ONE_COMMON, "overlap"):
            self.assertEqual(a[k], [])
        self.assertEqual(sum(1 for ax in rq.AXES for t in self.ids if not self.q[ax][t]["region"]), 46)      # was 48 (the table v0.4), 64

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
                        code = rq.main([flag, copy])
                finally:
                    setattr(rs.vw, attr, saved[0])
                    rs.read_terms, rs.vw.read_nesting = saved[1], saved[2]
                self.assertEqual(code, 2, flag)
                self.assertIn("REFUSED input-pin-mismatch", err.getvalue())
                self.assertEqual(out.getvalue(), "")

    def test_two_runs_are_byte_equal_and_the_inputs_unchanged(self):
        a = rq.answers_text(self.ids, self.words, self.q, LEDGER, NESTING)
        b = rq.answers_text(self.ids, self.words, rq.Query(self.store, self.ids).answers(), LEDGER, NESTING)
        self.assertEqual(a, b)
        self.assertEqual(a.count("\n"), 4 + 273 * 2 * 7)
        self.assertEqual((sha(NESTING), sha(LEDGER)), self.before)

    def test_the_query_writes_no_row_and_no_line_writes_a_word_of_contact(self):
        again = rs.build(self.terms, self.nest)[2]
        self.assertEqual(again, self.lines)
        self.assertEqual(len(self.lines), 9460)      # was 9454 (v0.4), 9327


class TestPlants(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        terms = rs.read_terms(LEDGER)
        nest, _ = rs.vw.read_nesting(NESTING)
        _, table, lines = rs.build(terms, nest)
        cls.store = rs.Store(lines, table)
        cls.ids = [t[0] for t in terms]
        cls.words = dict((t[0], t[1]) for t in terms)
        sids, _, cls.edges = rq.scan_links(LEDGER, NESTING)
        cls.scan = rq.scan_answers(sids, cls.edges)

    def test_the_five_plants_are_red_from_green(self):
        ok, rep = rq.run_plants(self.ids, self.words, self.store, self.scan, self.edges, FIGURES, read(TOOL_PATH))
        self.assertTrue(ok, "\n".join(rep))
        self.assertEqual(rep[0], "REAL QUERY: green")
        for name, _, _, question in rq.PLANTS:
            self.assertTrue(any(x.startswith("PLANT %s " % name) and "red, by check (i), the question '%s' differs" % question in x for x in rep), (name, rep))
        self.assertEqual([p[0] for p in rq.PLANTS], ["holds", "held_by", ONE_COMMON, "overlap", "default"])

    def test_each_plant_is_red_alone_and_names_its_question(self):
        for name, _, _, question in rq.PLANTS:
            ok, rep = rq.run_plants(self.ids, self.words, self.store, self.scan, self.edges, None, None, only=name)
            self.assertTrue(ok, (name, rep))
            self.assertTrue(any(x.strip().startswith("%s differs on" % question) for x in rep), (name, rep))

    def test_a_plant_that_changes_nothing_fails_the_run(self):
        original = rq.PLANTS
        try:
            rq.PLANTS = tuple((n, w, {}, q) if n == ONE_COMMON else (n, w, c, q) for n, w, c, q in original)
            ok, rep = rq.run_plants(self.ids, self.words, self.store, self.scan, self.edges, None, None, only=ONE_COMMON)
        finally:
            rq.PLANTS = original
        self.assertFalse(ok)
        self.assertTrue(any(x.startswith("PLANT " + ONE_COMMON) and "STAYS GREEN OR WRONG RED" in x for x in rep), rep)

    def test_an_unknown_plant_is_refused_by_name(self):
        with self.assertRaises(rq.QueryRefused) as cm:
            rq.make_query(self.store, self.ids, "separate")
        self.assertEqual(cm.exception.name, "unknown-plant")


class TestTheOnePredicateRT1S0(unittest.TestCase):
    """AWIG-RT1 segment 0 (NOTE[RT1-S0]): region_query.holds(a, b), the one predicate for membership of a point in a region and containment of a box in a box, built on word 9 (nested) per axis and the box rule of C11.
    It is checked against the words module on small worlds (the runner's formula set for word 9 and C11 runs in its own module), against the reading the five tools each write, and by plants on copies."""

    @classmethod
    def setUpClass(cls):
        cls.path = os.environ.get("AWIGOS_VE2_WORDS") or LIVE_WORDS
        cls.sha_start = sha(cls.path)
        spec = importlib.util.spec_from_file_location("awigos_words_for_rt1_s0", cls.path)
        cls.words = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.words)
        cls.ref = cls.words.Ref("a", "b", lambda d: 1 if d == "a" else 0, measure=1, ticks=(0, 1, 2, 3), universe=("W",))
        ticks = (0, 1, 2, 3)
        cls.anchor = cls.words.entity(cls.ref, "W", {"position": tuple(range(0, 41)), "quality": (20,)},
                                      {"E": dict((t, 1) for t in ticks), "P": dict((t, 0) for t in ticks), "Q": dict((t, 20) for t in ticks), "X": dict((t, (0, 40)) for t in ticks)})

    @classmethod
    def tearDownClass(cls):
        assert sha(cls.path) == cls.sha_start, "words.py moved under the run (%s): a re-run, never a pass" % cls.path

    def test_the_predicate_is_the_one_definition_in_this_module_and_is_built_on_word_nine(self):
        import re
        src = read(TOOL_PATH)
        hits = re.findall(r"(?m)^\s*def (_*(?:is_)?(?:member|box|dot|inside|holds|contains|within|nested)\w*)", src)
        self.assertEqual(hits, ["holds"])                      # rule 11, the widened grep: this predicate is the one hit of the module
        body = src.split("def holds(a, b):", 1)[1].split("# ===== THE PLAIN SCAN: BEGIN =====", 1)[0]
        self.assertIn("calculus.nested(", body)
        self.assertIn("RELATION_WORD[relation(", body)
        self.assertEqual(rq.HOLDING, ("ONE", "EMi", "NSi"))

    def test_sets_every_pair_of_small_sets_holds_exactly_when_the_relation_reads_equal_or_contains(self):
        f = frozenset
        pool = [f(c) for c in "abcd"] + [f("ab"), f("bc"), f("abc"), f("abcd"), f("cd"), f("ac"), f()]
        seen = set()
        for x in pool:
            for y in pool:
                want = rq.relation(x, y) in ("equal", "contains")
                self.assertEqual(rq.holds(x, y), want, (x, y))
                seen.add(want)
                self.assertEqual(rq.holds(set(x), set(y)), want)
        self.assertEqual(seen, {True, False})                  # the check can fail: both answers occur

    def test_sets_it_is_the_reading_the_five_tools_each_write_on_the_made_up_world(self):
        d, ids, words_, store, scan, edges = made_world()
        q = rq.Query(store, ids)
        n = true = 0
        for ax in rq.AXES:
            for x in ids + ["no-such-term", None]:
                for y in ids + ["no-such-term", None]:
                    tools_say = rq.WORD_ANSWER[q.word(x, y, ax)] in (rq.SAME, rq.HOLDS)         # the line reader.py, stamp.py, loop.py, scenarios.py and rules_as_regions.py each wrote
                    got = rq.holds(q.sets[ax].get(x), q.sets[ax].get(y))
                    self.assertEqual(got, tools_say, (ax, x, y))
                    n += 1
                    true += 1 if got else 0
        self.assertGreater(true, 20)
        self.assertGreater(n - true, 20)
        d.cleanup() if hasattr(d, "cleanup") else None

    def test_segments_every_pair_in_0_to_6_and_the_rays_equal_word_nine(self):
        segs = [(a, b) for a in range(7) for b in range(a + 1, 7)] + [(a, None) for a in range(7)] + [(None, b) for b in range(1, 8)] + [(None, None)]
        seen = set()
        for A in segs:
            for B in segs:
                w = self.words.nested(self.ref, A, B)
                self.assertEqual(rq.holds(A, B), w in ("ONE", "EMi", "NSi"), (A, B, w))
                seen.add((rq.holds(A, B), w))
        self.assertEqual(set(w for h, w in seen if h), {"ONE", "EMi", "NSi"})
        self.assertEqual(set(w for h, w in seen if not h), {"NS", "EM", "UR", "AD", "IN"})        # every word that is not holding reads False

    def test_the_open_end_a_ray_is_admitted_by_word_nine_and_held_or_not_by_it(self):
        self.assertEqual(self.words.nested(self.ref, (5, None), (7, 12)), "EMi")
        self.assertTrue(rq.holds((5, None), (7, 12)))
        self.assertEqual(self.words.nested(self.ref, (5, None), (3, 9)), "IN")
        self.assertFalse(rq.holds((5, None), (3, 9)))
        self.assertTrue(rq.holds((5, None), (5, None)))
        self.assertTrue(rq.holds((5, None), (6, None)))            # a ray holds a ray inside it
        self.assertFalse(rq.holds((6, None), (5, None)))
        self.assertTrue(rq.holds((None, None), (0, 10)))
        self.assertFalse(rq.holds((0, 10), (None, None)))
        self.assertTrue(rq.holds((5, None), 5))                    # a point at the start of a ray, and far along it
        self.assertTrue(rq.holds((5, None), 10 ** 6))
        self.assertFalse(rq.holds((5, None), 4))
        self.assertTrue(rq.holds((None, 3), 3))
        self.assertFalse(rq.holds((None, 3), 4))

    def test_points_every_position_against_every_segment_and_ray_equals_the_plain_order_and_the_region_of_c11_where_it_reads(self):
        segs = [(a, b) for a in range(0, 6) for b in range(a + 1, 7)] + [(a, None) for a in range(0, 6)] + [(None, b) for b in range(1, 7)] + [(None, None)]
        n = 0
        for A in segs:
            for p in range(-3, 10):
                want = (A[0] is None or A[0] <= p) and (A[1] is None or p <= A[1])
                self.assertEqual(rq.holds(A, p), want, (A, p))
                self.assertEqual(rq.holds(A, (p, p)), want, (A, p))
                n += 1
                if None not in A:                                  # C11 reads a closed segment; the open end it does not read is the finding named in the notes, not pinned here
                    self.assertEqual(self.words.region(self.ref, {"p": {"seg": A}}, point={"p": p})["holds"], want, (A, p))
        self.assertGreater(n, 300)

    def test_one_dot_sides_are_read_by_membership_word_nine_refuses_them_and_holds_does_not(self):
        with self.assertRaises(ValueError):
            self.words.nested(self.ref, (5, 5), (3, 9))
        self.assertTrue(rq.holds((5, 5), 5))
        self.assertFalse(rq.holds((5, 5), 6))
        self.assertTrue(rq.holds((5, 5), (5, 5)))
        self.assertFalse(rq.holds((5, 5), (5, 6)))                 # one dot holds no segment of two or more dots
        self.assertFalse(rq.holds(5, (5, 6)))
        self.assertTrue(rq.holds(5, 5))
        self.assertTrue(rq.holds((3, 4), 3))                       # the two-dot segment holds both its dots
        self.assertTrue(rq.holds((3, 4), 4))
        self.assertFalse(rq.holds((3, 4), 5))

    def test_boxes_equal_the_box_rule_of_c11_on_a_grid_of_small_boxes(self):
        segs = [(0, 4), (0, 10), (2, 6), (6, 9), (4, 10), (0, 3), (3, 10)]
        n = holding = 0
        for ax in segs:
            for ay in segs:
                for bx in segs:
                    for by in segs:
                        A, B = {"x": ax, "y": ay}, {"x": bx, "y": by}
                        reading = self.words.region(self.ref, dict((k, {"seg": v}) for k, v in B.items()), other=dict((k, {"seg": v}) for k, v in A.items()), anchor=self.anchor, t=0)["reading"]
                        # region(scope=B, other=A) reads B against A by the box rule: NS or EM or ONE says B lies in A, so A holds B
                        want = reading in ("ONE", "NS", "EM")
                        self.assertEqual(rq.holds(A, B), want, (A, B, reading))
                        n += 1
                        holding += 1 if want else 0
        self.assertGreater(holding, 20)
        self.assertGreater(n - holding, 20)

    def test_a_box_holds_a_point_when_every_value_is_a_member_and_a_box_is_refused_nothing_smoothed(self):
        self.assertTrue(rq.holds({"x": (0, 9), "q": frozenset("ab")}, {"x": 5, "q": frozenset("a")}))
        self.assertFalse(rq.holds({"x": (0, 9), "q": frozenset("ab")}, {"x": 12, "q": frozenset("a")}))      # one axis outside
        self.assertFalse(rq.holds({"x": (0, 9), "q": frozenset("ab")}, {"x": 5, "q": frozenset("c")}))
        self.assertFalse(rq.holds({"x": (0, 9)}, {"y": 5}))        # B names no axis A names
        self.assertTrue(rq.holds({"x": (0, 9)}, {"x": 5, "y": 5}))   # A names fewer axes: every axis A names is held
        self.assertFalse(rq.holds({}, {}))                         # the box rule reads none of an empty side
        self.assertFalse(rq.holds({"x": (0, 9)}, {"x": None}))
        self.assertFalse(rq.holds(None, frozenset("a")))
        self.assertFalse(rq.holds(frozenset("a"), None))
        self.assertFalse(rq.holds(None, None))
        for bad in (({"x": (0, 9)}, (0, 9)), (frozenset("a"), (0, 9)), ((0, 9), frozenset("a")), (frozenset("a"), 5)):
            with self.assertRaises(rq.QueryRefused) as cm:
                rq.holds(*bad)
            self.assertEqual(cm.exception.name, "holds-kinds", bad)
        with self.assertRaises(ValueError):
            rq.holds((0, 9), True)                                 # a position is a whole number: refused by words.line, not smoothed
        with self.assertRaises(ValueError):
            rq.holds((0.5, 9), 3)
        with self.assertRaises(ValueError):
            rq.holds((9, 0), 3)

    def test_a_plant_the_predicate_given_a_wrong_word_reads_red_against_the_tools_reading_and_the_words_module(self):
        import re
        src = read(TOOL_PATH)
        self.assertIn('HOLDING = ("ONE", "EMi", "NSi")', src)
        f = frozenset
        pool = [f(c) for c in "abcd"] + [f("ab"), f("bc"), f("abc"), f("abcd"), f("cd"), f("ac"), f("bcd")]
        segs = [(a, b) for a in range(5) for b in range(a + 1, 6)]
        for wrong, name in ((('ONE", "EMi", "NSi", "IN'), "IN taken as holding (an overlap)"), (('ONE", "EMi", "NSi", "UR'), "UR taken as holding (separate)"), (('ONE", "EMi'), "NSi dropped (an edge)")):
            with tempfile.TemporaryDirectory() as d:
                copy = os.path.join(d, "region_query_plant.py")
                text = src.replace('HOLDING = ("ONE", "EMi", "NSi")', 'HOLDING = ("%s")' % wrong, 1).replace("REPO = os.path.dirname(os.path.dirname(HERE))", "REPO = %r" % REPO, 1)
                self.assertNotEqual(text, src)
                with open(copy, "w", encoding="utf-8") as fh:
                    fh.write(text)
                spec = importlib.util.spec_from_file_location("tools.constitution.rq_plant_%d" % len(wrong), copy)
                bad = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(bad)
                tools_read = lambda x, y: rq.WORD_ANSWER[rq.RELATION_WORD[rq.relation(x, y)]] in (rq.SAME, rq.HOLDS)
                red_sets = [(x, y) for x in pool for y in pool if bad.holds(x, y) != tools_read(x, y)]
                red_segs = [(A, B) for A in segs for B in segs if bad.holds(A, B) != (self.words.nested(self.ref, A, B) in ("ONE", "EMi", "NSi"))]
                self.assertTrue(red_sets or red_segs, name)       # the check can fail: the plant is caught on one of the two readings
                if "NSi dropped" in name:
                    self.assertTrue(red_segs, name)               # an edge reading exists only on segments
                else:
                    self.assertTrue(red_sets and red_segs, name)

    def test_the_predicate_reads_no_file_and_writes_none_and_two_calls_agree(self):
        before = sha(TOOL_PATH)
        a = [rq.holds((3, None), p) for p in range(0, 9)]
        b = [rq.holds((3, None), p) for p in range(0, 9)]
        self.assertEqual(a, b)
        self.assertEqual(sha(TOOL_PATH), before)


class TestTheOneInForceReadingRT1S2(unittest.TestCase):
    """AWIG-RT1 segment 2 (NOTE[RT1-S2]): region_query.in_force(rows, at, cut), the one 'in force' reading the checker and the loop both call (mtr :9728 (3), :9733 (2)). Cases from design/79 section 4 step 4, L3 and L10;
    an exhaustive grid against a plain oracle written apart; two plants (an undecided draft read as in force, a decision row before the region rows put those rows in force), each red on a copy."""

    R, D, A, X = "region", "draft", "decide", "retire"

    def oracle(self, rows, at, cut):
        """in force at `at` read a second way, by the last life row strictly before `at` (no segment is built): -> the in-force row or None."""
        life = [(p, k) for p, k in rows if k in (self.A, self.X)]
        region = [p for p, k in rows if k == self.R]
        if not any(k == self.A for _, k in life):          # NOTE[RT1-S3] ruling 5: an asserted rule (no decision row; an end row may stand) is in force from its last region row before the cut to its end row, that row included
            if any(k == self.D for _, k in rows):
                return None
            ok = [p for p in region if cut is None or p < cut]
            if not ok or at < ok[-1]:
                return None
            ends = [p for p, _ in life if p > ok[-1]]
            return ok[-1] if not ends or at <= ends[0] else None
        before = [(p, k) for p, k in sorted(life) if p < at]
        if not before:
            return None
        p, k = before[-1]
        return p if k == self.A and any(r < p for r in region) else None

    def grid(self):
        import itertools
        for n in range(0, 6):
            for kinds in itertools.product((self.R, self.D, self.A, self.X), repeat=n):
                rows = [(i + 1, k) for i, k in enumerate(kinds)]
                for cut in (None, 2, 4):
                    for at in range(0, 8):
                        yield rows, at, cut

    def test_cases_a_decided_rule_is_in_force_from_its_decision_row_and_an_asserted_one_from_its_last_region_row(self):
        f = rq.in_force
        self.assertEqual(f([(1, "region"), (2, "region"), (3, "decide")], 4), 3)
        self.assertIsNone(f([(1, "region"), (2, "region"), (3, "decide")], 3))           # the segment begins on the line after the decision row
        self.assertEqual(f([(1, "region"), (2, "region")], 2), 2)                          # an asserted rule: from its own last region row, that row included
        self.assertIsNone(f([(1, "region"), (2, "region")], 1))
        self.assertEqual(f([(1, "region"), (2, "region")], 99), 2)
        self.assertEqual(f([(1, "region"), (2, "region"), (3, "decide")]), 3)             # at None: the first in-force row
        self.assertIsNone(f([]))
        self.assertIsNone(f([(1, "decide")], 5))

    def test_cases_a_redecision_after_a_narrowing_begins_a_new_segment_and_a_retirement_ends_one(self):
        rows = [(1, "region"), (2, "decide"), (3, "region"), (4, "decide"), (7, "retire"), (9, "decide")]
        f = rq.in_force
        self.assertEqual([f(rows, at) for at in range(0, 12)], [None, None, None, 2, 2, 4, 4, 4, None, None, 9, 9])       # the segment's end row (4 -> 4, 7) is read with the old decision
        self.assertEqual(f(rows), 2)

    def test_cases_an_undecided_draft_is_never_in_force_and_a_decided_draft_is(self):
        f = rq.in_force
        self.assertIsNone(f([(1, "draft"), (2, "region"), (3, "region")], 50))             # DRAFT/wide-sight, the SURVIVAL draft: region rows and no decision row
        self.assertIsNone(f([(2, "region"), (3, "draft")], 50))
        self.assertEqual(f([(1, "draft"), (2, "region"), (3, "region"), (4, "decide")], 5), 4)

    def test_cases_a_decision_row_before_the_region_rows_puts_those_rows_in_force_never(self):
        f = rq.in_force
        self.assertIsNone(f([(1, "decide"), (2, "region"), (3, "region")], 50))            # EXTERNAL-TUNNEL before CC4's order fix: L3, L10
        self.assertEqual(f([(1, "decide"), (2, "region"), (5, "decide")], 50), 5)         # a later decision row that follows a region row decides
        self.assertIsNone(f([(1, "decide"), (2, "region")]))

    def test_cases_the_cut_an_asserted_rule_stands_before_it(self):
        f = rq.in_force
        self.assertEqual(f([(1, "region"), (5, "region")], 9, cut=3), 1)                  # a region row after the cut with no decision row is no assertion: the last row before the cut
        self.assertIsNone(f([(5, "region")], 9, cut=3))
        self.assertIsNone(f([(1, "region"), (5, "region")], 0, cut=3))                    # not in force before its own row
        self.assertEqual(f([(5, "region"), (6, "decide")], 9, cut=3), 6)                  # a decided rule is read by its decision row, after the cut or not
        self.assertEqual(f([(1, "region"), (2, "region")], 9, cut=None), 2)

    def test_a_kind_the_reading_does_not_take_is_refused_by_name(self):
        with self.assertRaises(rq.QueryRefused) as cm:
            rq.in_force([(1, "approve-rule")], 3)
        self.assertEqual(cm.exception.name, "in-force-kind")
        with self.assertRaises(ValueError):
            rq.in_force([(1, "region"), (2, "decide")], 2.5)                               # a position is a whole number: refused by words.line

    def test_grid_every_sequence_of_up_to_five_rows_at_every_position_equals_the_plain_oracle(self):
        n = seen_in = seen_out = 0
        for rows, at, cut in self.grid():
            got, want = rq.in_force(rows, at, cut), self.oracle(rows, at, cut)
            self.assertEqual(got, want, (rows, at, cut))
            n += 1
            seen_in += got is not None
            seen_out += got is None
        self.assertGreater(seen_in, 1000)                       # the check can fail: both answers occur many times
        self.assertGreater(seen_out, 1000)

    def test_it_is_the_one_in_force_reading_a_name_the_widened_grep_does_not_hit_and_it_is_built_on_holds(self):
        src = read(TOOL_PATH)
        body = src.split("def in_force(", 1)[1].split("# ===== THE PLAIN SCAN: BEGIN =====", 1)[0]
        self.assertIn("holds(seg, at)", body)
        import re
        self.assertEqual(re.findall(r"(?m)^\s*def (_*(?:is_)?(?:member|box|dot|inside|holds|contains|within|nested)\w*)", src), ["holds"])

    def planted(self, old, new, tag):
        src = read(TOOL_PATH)
        self.assertEqual(src.count(old), 1, old)
        with tempfile.TemporaryDirectory() as d:
            copy = os.path.join(d, "region_query_plant.py")
            text = src.replace(old, new, 1).replace("REPO = os.path.dirname(os.path.dirname(HERE))", "REPO = %r" % REPO, 1)
            with open(copy, "w", encoding="utf-8") as fh:
                fh.write(text)
            spec = importlib.util.spec_from_file_location("tools.constitution.rq_in_force_plant_" + tag, copy)
            bad = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(bad)
        return [(rows, at, cut) for rows, at, cut in self.grid() if bad.in_force(rows, at, cut) != self.oracle(rows, at, cut)]

    def test_plant_an_undecided_draft_read_as_in_force_is_red(self):
        red = self.planted("        if any(k == IF_DRAFT for _, k in rows):\n            return None\n", "", "draft")
        self.assertTrue(red)
        self.assertTrue(any(any(k == self.D for _, k in rows) for rows, _, _ in red))
        self.assertIsNone(rq.in_force([(1, "draft"), (2, "region")], 9))      # the live function refuses the same input the plant reads in force

    def test_plant_a_decision_row_before_the_region_rows_put_those_rows_in_force_is_red(self):
        red = self.planted("if k == IF_DECIDE and any(r < p for r in region):", "if k == IF_DECIDE:", "decision")
        self.assertTrue(red)
        self.assertTrue(any(rows[0][1] == self.A for rows, _, _ in red))
        self.assertIsNone(rq.in_force([(1, "decide"), (2, "region")], 9))

    def test_plant_the_cut_ignored_and_a_retirement_ignored_are_red(self):
        self.assertTrue(self.planted("before = [p for p in region if cut is None or p < cut]", "before = list(region)", "cut"))
        self.assertTrue(self.planted("                segments.append((begun, (begun + 1, p)))\n                begun = None\n", "                begun = None\n", "retire"))


class TestThePointBranchRT1S2(unittest.TestCase):
    """AWIG-RT1 segment 2 (NOTE[RT1-S2], archi :9746 (3), mtr :9748 (1)): holds's point branch reads a point BY THE LINE'S ORDER (W01 for the same dot, the comparison of the line for the bounds, a ray from its one bound), never through
    a two-dot segment around the point. AGREE-POINT.py (evidence folder) compared it with the old reading on 21 thousand inputs, 0 different; here the plain oracle, the static check and two plants."""

    def point_body(self, text):
        return text.split("    if dot_b:\n", 1)[1].split("    if dot_a:\n        return False", 1)[0]

    def oracle(self, A, p):
        lo, hi = (A, A) if not isinstance(A, tuple) else A
        if lo is not None and lo == hi:
            return lo == p
        return (lo is None or lo <= p) and (hi is None or p <= hi)

    def test_every_position_against_every_segment_ray_line_and_dot_equals_the_plain_order(self):
        pos = [None] + list(range(-3, 8))
        regions = [(lo, hi) for lo in pos for hi in pos if lo is None or hi is None or lo <= hi] + list(range(-3, 8))
        n = true = 0
        for A in regions:
            for p in range(-5, 10):
                for B in (p, (p, p)):
                    got = rq.holds(A, B)
                    self.assertEqual(got, self.oracle(A, p), (A, B))
                    n += 1
                    true += got
        self.assertGreater(true, 100)
        self.assertGreater(n - true, 100)

    def test_a_ray_with_one_bound_and_the_line_hold_the_points_of_their_side(self):
        self.assertTrue(rq.holds((4, None), 4))
        self.assertTrue(rq.holds((4, None), 10 ** 6))
        self.assertFalse(rq.holds((4, None), 3))
        self.assertTrue(rq.holds((None, 4), -10 ** 6))
        self.assertFalse(rq.holds((None, 4), 5))
        self.assertTrue(rq.holds((None, None), 0))
        self.assertTrue(rq.holds((3, 3), 3))                       # a one-dot A holds only the same dot (W01)
        self.assertFalse(rq.holds((3, 3), 4))

    CALL = 'return calculus.region(LINE_REF, {"x": {"seg": (sa["start"], sa["stop"])}}, point={"x": sb["start"]})["holds"]'          # NOTE[RT1-S3] item 7: the one call of the point branch

    def test_the_point_branch_holds_no_two_dot_segment_around_the_point(self):
        body = self.point_body(read(TOOL_PATH))
        for word in ("p + 1", "p - 1", "nested("):
            self.assertNotIn(word, body)
        self.assertIn("calculus.region(", body)                                           # NOTE[RT1-S3] the point reading is words.region's point branch, called here (it was calculus._cmp and distinction in RT1-S2)

    def test_plant_a_point_read_through_a_two_dot_segment_is_red_by_the_static_check(self):
        src = read(TOOL_PATH)
        self.assertEqual(src.count(self.CALL), 1)
        planted = src.replace(self.CALL, 'return calculus.nested(LINE_REF, (sa["start"], sa["stop"]), (sb["start"], sb["start"] + 1)) in HOLDING')
        body = self.point_body(planted)
        self.assertTrue([w for w in ("p + 1", "p - 1", "nested(") if w in body])           # the check names it
        self.assertEqual([w for w in ("p + 1", "p - 1", "nested(") if w in self.point_body(src)], [])

    def test_plant_a_ray_with_one_bound_read_as_a_segment_is_red_against_the_oracle(self):
        src = read(TOOL_PATH)
        old = self.CALL
        self.assertEqual(src.count(old), 1)
        with tempfile.TemporaryDirectory() as d:
            copy = os.path.join(d, "region_query_plant.py")
            text = src.replace(old, 'return sa["start"] is not None and sa["stop"] is not None and calculus.region(LINE_REF, {"x": {"seg": (sa["start"], sa["stop"])}}, point={"x": sb["start"]})["holds"]', 1).replace("REPO = os.path.dirname(os.path.dirname(HERE))", "REPO = %r" % REPO, 1)
            with open(copy, "w", encoding="utf-8") as fh:
                fh.write(text)
            spec = importlib.util.spec_from_file_location("tools.constitution.rq_point_plant", copy)
            bad = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(bad)
        red = [(A, p) for A in ((4, None), (None, 4), (None, None)) for p in range(-3, 9) if bad.holds(A, p) != self.oracle(A, p)]
        self.assertTrue(red)


class TestTheLifeNamesRT1S2(unittest.TestCase):
    """AWIG-RT1 segment 2 (mtr :9772, archi :9775, mtr's addendum 1 :9779): the words of a decision row are defined ONCE beside the in-force function and AN END IS ONE FORM, the decision row with the detail EXISTENCE 0 (there is no retirement word):
    region_query.life_kind reads a row to IF_DECIDE, IF_RETIRE or none, and the checker and the loop read kinds through it. The cases E1 to E4 of the addendum, each a test."""

    COPY = os.environ.get("AWIGOS_RT1_S2_COPY") or os.path.join(os.sep, "nonexistent", "or1i-copy")          # the OR1 copy is a scratch folder: the run names it in AWIGOS_RT1_S2_COPY, else the E4 case on it is skipped
    EX = "z.E1"          # the id of the existence parameter in these made-up records

    @classmethod
    def setUpClass(cls):
        from tools.constitution import row_check
        cls.rc = row_check

    def kinds(self, rows):
        """[(line position, kind)] of ONE rule from (position, action name, detail) triples, through the one life reading; a region row is ('region')."""
        out = []
        for p, a, d in rows:
            k = rq.IF_REGION if a == "scope" else (rq.IF_DRAFT if a == "draft-rule" else rq.life_kind(a, (d,), self.EX))
            if k is not None:
                out.append((p, k))
        return out

    def test_the_decision_word_is_defined_here_once_and_there_is_no_retirement_word(self):
        self.assertEqual(rq.DECIDE_NAMES, ("approve-rule",))
        self.assertFalse(hasattr(rq, "RETIRE_NAMES"))                              # archi :9775: RETIRE_NAMES is retired
        self.assertFalse(hasattr(self.rc, "RETIRE_NAMES"))
        src = read(os.path.join(REPO, "tools", "constitution", "row_check.py"))
        import re
        self.assertEqual(len(re.findall(r"(?m)^DECIDE_NAMES\b", src)), 1)
        self.assertIn("RQ.DECIDE_NAMES", src)
        self.assertEqual(self.rc.DECIDE_NAMES, rq.DECIDE_NAMES)
        self.assertEqual(self.rc.LIFECYCLE_ACTS, ("approve-rule", "decide", "retire"))        # the old record's own words stay in the checker's list of life rows, read by name as before
        loop_src = read(os.path.join(REPO, "tools", "constitution", "loop.py"))
        self.assertIn("rq.DECIDE_NAMES[0]", loop_src)

    def test_life_kind_a_decision_row_ends_the_thing_only_with_the_detail_existence_0(self):
        f = rq.life_kind
        self.assertEqual(f("approve-rule", (), self.EX), rq.IF_DECIDE)
        self.assertEqual(f("approve-rule", (None, None), self.EX), rq.IF_DECIDE)
        self.assertEqual(f("approve-rule", ("z.E1-0",), self.EX), rq.IF_RETIRE)
        self.assertEqual(f("approve-rule", ("z.E1-1",), self.EX), rq.IF_DECIDE)        # existence 1 puts it back
        self.assertEqual(f("approve-rule", ("z.E1-01",), self.EX), rq.IF_DECIDE)
        self.assertEqual(f("approve-rule", ("z.E2-0",), self.EX), rq.IF_DECIDE)        # another parameter's 0 is no end
        self.assertEqual(f("approve-rule", ("z.E1-0",), None), rq.IF_DECIDE)           # a record that births no existence parameter has no end row
        self.assertIsNone(f("cite", ("z.E1-0",), self.EX))
        self.assertIsNone(f(RETIRED_WORD, (), self.EX))                                # no retirement word

    def test_E1_a_rule_decided_at_50_and_ended_at_70_is_in_force_at_60_not_at_80_and_a_later_decision_puts_it_back(self):
        rows = self.kinds([(10, "scope", None), (50, "approve-rule", None), (70, "approve-rule", "z.E1-0")])
        self.assertEqual(rows, [(10, "region"), (50, "decide"), (70, "retire")])
        self.assertEqual(rq.in_force(rows, 60), 50)
        self.assertIsNone(rq.in_force(rows, 80))
        self.assertEqual(rq.in_force(rows, 70), 50)                                    # the end row itself closes the segment, as a retirement row did
        back = rows + self.kinds([(90, "approve-rule", "z.E1-1")])
        self.assertEqual(rq.in_force(back, 95), 90)                                    # the LATEST row decides, not the first
        back2 = rows + self.kinds([(90, "approve-rule", None)])
        self.assertEqual(rq.in_force(back2, 95), 90)
        self.assertIsNone(rq.in_force(back2, 80))

    def test_E3_an_end_over_a_draft_never_decided_is_recorded_and_nothing_in_force_moves(self):
        rows = self.kinds([(5, "draft-rule", None), (10, "scope", None), (20, "approve-rule", "z.E1-0")])
        self.assertIsNone(rq.in_force(rows, 30))
        self.assertIsNone(rq.in_force(rows, 15))
        self.assertIsNone(rq.in_force(self.kinds([(5, "draft-rule", None), (10, "scope", None)]), 30))      # an undecided draft is still never in force
        decided = self.kinds([(5, "draft-rule", None), (10, "scope", None), (20, "approve-rule", None)])
        self.assertEqual(rq.in_force(decided, 30), 20)

    def test_the_named_limit_of_segment_2_is_fixed_an_end_over_an_asserted_rule_ends_its_segment_F1(self):
        """RT1 segment 3, ruling 5 (mtr :9790 (5)): the limit segment 2 listed (an end row over a rule the creator ASSERTED read it in force at no line) was a defect of the function and is fixed: the rule is in force from its last region row to its end row."""
        rows = self.kinds([(1, "scope", None), (2, "scope", None), (9, "approve-rule", "z.E1-0")])
        self.assertIsNone(rq.in_force(rows, 1))
        self.assertEqual(rq.in_force(rows, 5), 2)
        self.assertEqual(rq.in_force(rows, 9), 2)                                      # the end row included
        self.assertIsNone(rq.in_force(rows, 20))

    def test_E2_a_grant_ended_by_an_existence_0_decision_refuses_its_holders_act_after_the_end(self):
        rows = self.kinds([(100, "scope", None), (150, "approve-rule", None), (200, "approve-rule", "z.E1-0")])
        self.assertEqual(rq.in_force(rows, 180), 150)
        self.assertIsNone(rq.in_force(rows, 250))                                      # the act at 250 finds no rule in force: the loop refuses it by L4 (tests/test_awigos_gl1_gate_loop.py reads the same case through loop.decide)

    def test_the_checker_reads_a_rows_kind_through_the_one_reading(self):
        cand = self.rc.Candidate([], {"z.A": "approve-rule", "z.E1": "existence", "z.X": "cite"})
        mk = lambda act, obj: self.rc.Row(1, ["z.O", act, obj, "_", "z.R", "t", "t", "t"], None)
        ex = cand.one(rq.EXISTENCE_NAME)
        self.assertEqual(ex, "z.E1")
        self.assertEqual(self.rc.life_of(cand, mk("z.A", "z.P"), ex), rq.IF_DECIDE)
        self.assertEqual(self.rc.life_of(cand, mk("z.A", "z.P:z.E1-0"), ex), rq.IF_RETIRE)
        self.assertEqual(self.rc.life_of(cand, mk("z.A", "z.P:z.E1-1"), ex), rq.IF_DECIDE)
        self.assertIsNone(self.rc.life_of(cand, mk("z.X", "z.P:z.E1-0"), ex))
        self.assertEqual(self.rc.life_of(cand, mk("z.A", "z.P:z.E1-0"), None), rq.IF_DECIDE)
        legacy = self.rc.Candidate([], {"z.L": RETIRED_WORD, "z.A": "approve-rule"})
        self.assertIsNone(self.rc.life_of(legacy, mk("z.L", "z.P"), None))                   # NOTE[RT1-S3] ruling 6: the legacy word is gone from the checker; the retired word reads as no life row
        self.assertFalse(hasattr(self.rc, "LEGACY_RETIRE_NAMES"))
        self.assertIsNone(rq.life_kind(RETIRED_WORD, (), None))                               # the one reading has no retirement word

    def test_E4_a_copy_of_steps_1_to_4_births_the_existence_parameter_and_writes_no_end_row_so_every_decision_still_reads_as_a_decision(self):
        """AWIG-SH1 P3f R1 (archi :10567): the founder's rows birth existence (it was none before), so the copy HAS the parameter; no end row is written by that part, so no decision of the copy carries a detail and each still reads as a decision."""
        if not os.path.exists(os.path.join(self.COPY, "candidate-names.tsv")):
            self.skipTest("the copy is a scratch folder (AWIGOS_RT1_S2_COPY names another)")
        cand = self.rc.read_candidate(self.COPY)
        ex = cand.one(rq.EXISTENCE_NAME)
        self.assertIsNotNone(ex)                                                       # the copy births the parameter: the founder's rows of the definitions step, before the class of classes
        decisions = [r for r in cand.rows if cand.name(r.action) in rq.DECIDE_NAMES]
        self.assertGreater(len(decisions), 500)                                        # 565 decision rows on the OR1 copy
        self.assertTrue(all(self.rc.life_of(cand, r, ex) == rq.IF_DECIDE for r in decisions))          # read with the parameter's own id: none is an end row
        self.assertTrue(all(r.act_det is None and r.obj_det is None and r.tgt_det is None for r in decisions))        # and no decision carries a detail
        self.assertEqual(cand.ids_named(RETIRED_WORD), [])                            # the retirement word the old checker looked up matches no name of the copy: it is gone, nothing mapped


class TestTheEndOfARuleOnTheCopySH1P3fR1(unittest.TestCase):
    """AWIG-SH1 P3f R1 (archi :10567, his cases and his plant): over the copy of steps 1 to 4 (named by AWIGOS_RT1_S2_COPY, loaded by scenarios.read_copy and copy_table and loop.Record(lines, table, axis_ids=True)) the record's existence is set; over a scratch
    extension of the copy a decision row with the detail '<id of existence>-0' after a rule's decision row ends the rule, and a later decision row with no such detail puts it in force again. Existence is observed only: its two choices are the values 0 and 1; the detail
    names the value by the digit. Nothing is written to the copy."""

    COPY = TestTheLifeNamesRT1S2.COPY

    @classmethod
    def setUpClass(cls):
        if not os.path.exists(os.path.join(cls.COPY, "candidate-names.tsv")):
            raise unittest.SkipTest("the copy is a scratch folder (AWIGOS_RT1_S2_COPY names another)")
        from tools.constitution import scenarios as sc
        cls.sc = sc
        cls.lf = sc.line_form
        cls.lines, cls.names = sc.read_copy(cls.COPY)
        cls.table = sc.copy_table(cls.names, cls.lines)
        cls.rec0 = sc.loop.Record(cls.lines, cls.table, axis_ids=True)
        cls.n = len(cls.lines)
        cls.maker = cls.lf.decode_line(cls.lines[0], cls.table)[0]["actor"]
        # a rule in force at the copy's last line, that a decision row began (a rule the record's own rows decided)
        cls.rule = next(r for r, ls in cls.rec0.life.items() if any(k == sc.loop.DECIDE for _, k in ls) and cls.rec0.in_force_row(r, cls.n + 1) is not None)

    def extended(self, details, names=None):
        """The Record over the copy's lines and, after them, one decision row of the rule for each detail text in DETAILS (None: no detail): the scratch extension, never written. NAMES: the names of the copy (default the copy's own)."""
        sc, lf = self.sc, self.lf
        table = self.table if names is None else sc.copy_table(names, self.lines)
        rows = []
        for d in details:
            obj = self.rule if d is None else lf.Detailed(self.rule, d)
            rows.append(lf.encode_row({"actor": self.maker, "action": sc.loop.DECIDE, "object": obj, "target": self.rule}, table, [sc.TIME, sc.TIME, sc.TIME]))
        return sc.loop.Record(list(self.lines) + rows, table, axis_ids=True)

    def ex_id(self):
        return self.table.id_of("existence")

    def case_answers(self, details, expect_in_force_after):
        """The rule's in-force row at each position after the copy: -> the list of (position, in force?)."""
        rec = self.extended(details)
        return [(self.n + k, rec.in_force_row(self.rule, self.n + k) is not None) for k in range(1, len(details) + 2)]

    def test_the_record_s_existence_is_set_on_the_copy_and_it_is_the_founders_born_parameter(self):
        self.assertIsNotNone(self.rec0.existence)
        self.assertEqual(self.rec0.existence, self.ex_id())
        self.assertEqual(self.table.names[self.lf.parse_id(self.ex_id())], "existence")
        for name in ("not-there", "there"):
            self.assertIn(name, self.table.births)
            self.assertGreater(self.table.births[name], self.table.births["existence"])          # the choices stand after the parameter, both before the class of classes (read on step 1's output in the driver's module)

    def test_case_1_a_decision_row_with_the_detail_existence_0_after_a_rules_decision_row_ends_it(self):
        ans = self.case_answers(["%s-0" % self.ex_id()], None)
        self.assertEqual(ans, [(self.n + 1, True), (self.n + 2, False)])          # in force at the end row itself (the end row is included), not after it

    def test_case_2_a_later_decision_row_with_no_detail_puts_the_rule_in_force_again(self):
        ans = self.case_answers(["%s-0" % self.ex_id(), None], None)
        self.assertEqual(ans, [(self.n + 1, True), (self.n + 2, False), (self.n + 3, True)])

    def test_the_end_row_is_read_by_its_digit_the_value_1_is_no_end(self):
        ans = self.case_answers(["%s-1" % self.ex_id()], None)
        self.assertEqual(ans, [(self.n + 1, True), (self.n + 2, True)])          # the value 1 (observed there) is no end: the row reads as a decision

    def test_the_plant_1_the_detail_written_with_a_choice_things_id_in_place_of_0_reads_as_a_decision_not_as_an_end_row(self):
        for choice in ("not-there", "there"):
            ans = self.case_answers(["%s-%s" % (self.ex_id(), self.table.id_of(choice))], None)
            self.assertEqual(ans, [(self.n + 1, True), (self.n + 2, True)], choice)          # a decision, so the rule stands in force after it: no end
        self.assertNotEqual(self.case_answers(["%s-%s" % (self.ex_id(), self.table.id_of("not-there"))], None), self.case_answers(["%s-0" % self.ex_id()], None))

    def test_the_plant_2_a_copy_without_the_birth_of_existence_reads_the_detail_0_as_a_decision(self):
        names = [(i, "existence-unborn" if n == "existence" else n) for i, n in self.names]          # the same id stands, the name 'existence' is not born
        rec = self.extended(["%s-0" % self.ex_id()], names)
        self.assertIsNone(rec.existence)
        self.assertIsNotNone(rec.in_force_row(self.rule, self.n + 2))          # a decision, not an end row: the rule stays in force

    def test_the_plant_3_one_expected_answer_flipped_reds(self):
        ans = self.case_answers(["%s-0" % self.ex_id()], None)
        flipped = [(self.n + 1, True), (self.n + 2, True)]
        with self.assertRaises(AssertionError):
            self.assertEqual(ans, flipped)

    def test_nothing_is_written_to_the_copy(self):
        import hashlib
        h = lambda f: hashlib.sha256(open(os.path.join(self.COPY, f), "rb").read()).hexdigest()
        before = (h("candidate-founding.lines"), h("candidate-names.tsv"))
        self.extended(["%s-0" % self.ex_id()])
        self.assertEqual(before, (h("candidate-founding.lines"), h("candidate-names.tsv")))


class TestTheRulingsOfSegment3(unittest.TestCase):
    """AWIG-RT1 segment 3 (mtr's rulings :9790, pre-flight part B; NOTE[RT1-S3]): the cases A2, B1, B2, C1, C2, F1, F2 on the one 'in force' reading and on DF1's region_inforce_first (which now calls it), the point branch of holds
    (item 7) and the plants. The cases A1, A3 (an act refused), T1, T2 (the tie-break) and L1 are in the loop's and the stamper's modules."""

    R, D, A, X = "region", "draft", "decide", "retire"

    @classmethod
    def setUpClass(cls):
        from tools.constitution import row_check
        cls.rc = row_check

    def candidate(self, rows, cut_at=None):
        """a made-up candidate from (action name, object) pairs, one row each in line order; the object is a rule id z.R unless it is the recording office (the cut)."""
        names = {"z.S": "scope", "z.C": "cite", "z.A": "approve-rule", "z.D": "draft-rule", "z.O": "outcome", "z.RO": "recording-office", "z.E": "existence"}
        built = [self.rc.Row(n, ["z.X", act, obj, "_", "_", "t", "t", "t"], None) for n, (act, obj) in enumerate(rows, 1)]
        return self.rc.Candidate(built, names)

    def test_A2_a_rule_with_region_rows_at_40_and_45_decided_at_50_is_in_force_from_51(self):
        rows = [(40, self.R), (45, self.R), (50, self.A)]
        self.assertIsNone(rq.in_force(rows, 50))
        self.assertEqual(rq.in_force(rows, 51), 50)
        self.assertEqual(rq.in_force(rows, 500), 50)

    def test_A1_a_decision_row_with_no_region_row_puts_nothing_in_force_in_the_function_and_in_the_checker(self):
        self.assertIsNone(rq.in_force([(50, self.A)], 60))
        self.assertIsNone(rq.in_force([(50, self.A)]))
        cand = self.candidate([("z.A", "z.R")])
        self.assertIsNone(self.rc.region_inforce_first(cand, [1]))                     # DF1: the decision row stands after no region row of the rule: the rule is in force from no line

    def test_B1_a_draft_with_region_rows_and_no_decision_is_in_force_at_no_line_in_the_function_and_in_the_checker(self):
        rows = [(5, self.D), (40, self.R), (41, self.R)]
        self.assertTrue(all(rq.in_force(rows, at) is None for at in (0, 40, 41, 99)))
        cand = self.candidate([("z.D", "z.R"), ("z.S", "z.R"), ("z.C", "z.R")])
        self.assertIsNone(self.rc.region_inforce_first(cand, [2, 3]))                  # DF1 read it in force before ruling 2

    def test_B2_the_same_draft_decided_at_70_is_in_force_from_71_in_the_function_and_in_the_checker(self):
        rows = [(5, self.D), (40, self.R), (70, self.A)]
        self.assertEqual(rq.in_force(rows, 71), 70)
        cand = self.candidate([("z.D", "z.R"), ("z.S", "z.R"), ("z.A", "z.R")])
        self.assertEqual(self.rc.region_inforce_first(cand, [2, 3]), 3)

    def test_C1_an_asserted_rule_with_a_cite_row_after_the_cut_is_in_force_from_its_last_region_row_before_it_in_both_readers(self):
        rows = [(5928, self.R), (15786, self.R)]
        self.assertEqual(rq.in_force(rows, None, 10403), 5928)
        self.assertEqual(rq.in_force(rows, 7000, 10403), 5928)
        self.assertEqual(rq.in_force(rows, 20000, 10403), 5928)
        cand = self.candidate([("z.S", "z.R"), ("z.S", "z.R"), ("z.O", "z.RO"), ("z.C", "z.R")])
        self.assertEqual(self.rc.region_inforce_first(cand, [1, 2, 4]), 2)             # the checker names the last region row before the oath row, not the cite row after it

    def test_C2_a_region_row_after_the_cut_with_no_decision_is_not_in_force(self):
        rows = [(10, self.R), (20, self.R)]
        self.assertEqual(rq.in_force(rows, 12, 15), 10)
        self.assertEqual(rq.in_force(rows, 25, 15), 10)                                # the row at 20 is never the in-force row
        self.assertIsNone(rq.in_force([(20, self.R)], 25, 15))                          # and with no region row before the cut nothing is asserted

    def test_F1_an_asserted_rule_with_its_last_region_row_at_100_and_an_end_row_at_200_is_in_force_from_100_to_200_and_not_at_250(self):
        rows = [(60, self.R), (100, self.R), (200, self.X)]
        self.assertIsNone(rq.in_force(rows, 99))
        self.assertEqual(rq.in_force(rows, 100), 100)
        self.assertEqual(rq.in_force(rows, 200), 100)                                  # the end row included
        self.assertIsNone(rq.in_force(rows, 201))
        self.assertIsNone(rq.in_force(rows, 250))
        self.assertEqual(rq.in_force(rows, None), 100)
        cand = self.candidate([("z.S", "z.R"), ("z.S", "z.R"), ("z.A", "z.R:z.E-0")])
        self.assertEqual(self.rc.region_inforce_first(cand, [1, 2, 3]), 2)             # the checker reads the same: an end over an asserted rule does not take the rule out of force before the end

    def test_F2_the_same_with_no_end_row_is_a_ray_from_100(self):
        rows = [(100, self.R)]
        self.assertEqual([rq.in_force(rows, at) for at in (99, 100, 101, 10 ** 6)], [None, 100, 100, 100])

    def test_F_an_end_row_before_the_in_force_row_does_not_end_it_and_a_draft_ended_is_never_in_force(self):
        self.assertEqual(rq.in_force([(5, self.X), (10, self.R)], 50), 10)             # NOTE[RT1-S3] the end stands before the assertion: the later assertion is read
        self.assertIsNone(rq.in_force([(5, self.D), (10, self.R), (20, self.X)], 15))

    def planted(self, old, new):
        src = read(TOOL_PATH)
        self.assertEqual(src.count(old), 1, old)
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "region_query_plant.py")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(src.replace(old, new, 1).replace("REPO = os.path.dirname(os.path.dirname(HERE))", "REPO = %r" % REPO, 1))
            spec = importlib.util.spec_from_file_location("tools.constitution.rq_s3_plant_%d" % abs(hash(new)), path)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
        return mod

    def test_plant_5_the_end_row_ignored_an_asserted_rule_ended_at_200_reads_in_force_at_250_red(self):
        bad = self.planted("segments.append((before[-1], (before[-1], ends[0] if ends else None)))", "segments.append((before[-1], (before[-1], None)))")
        rows = [(100, self.R), (200, self.X)]
        self.assertIsNone(rq.in_force(rows, 250))
        self.assertEqual(bad.in_force(rows, 250), 100)

    def test_plant_the_cut_ignored_a_region_row_after_the_cut_is_read_as_the_assertion_red(self):
        bad = self.planted("before = [p for p in region if cut is None or p < cut]\n        if before:\n            ends", "before = [p for p in region]\n        if before:\n            ends")
        self.assertEqual(rq.in_force([(10, self.R), (20, self.R)], 25, 15), 10)
        self.assertEqual(bad.in_force([(10, self.R), (20, self.R)], 25, 15), 20)

    # ---- item 7: the point branch of holds calls words.region
    def test_item_7_a_point_at_5_against_the_ray_5_none_is_a_member_in_both_readings_and_holds_returns_words_regions_answer(self):
        spec = importlib.util.spec_from_file_location("awigos_words_for_s3", LIVE_WORDS)
        w = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(w)
        ref = w.Ref("a", "b", lambda d: 1 if d == "a" else 0, measure=1)
        asked = lambda seg, p: w.region(ref, {"x": {"seg": seg}}, point={"x": p})["holds"]
        self.assertTrue(asked((5, None), 5))
        self.assertTrue(rq.holds((5, None), 5))
        n = 0
        for seg in [(lo, hi) for lo in (None, -2, 0, 3, 5) for hi in (None, 0, 3, 5, 8) if lo is None or hi is None or lo <= hi] + [(4, 4)]:
            for p in range(-4, 11):
                self.assertEqual(rq.holds(seg, p), asked(seg, p), (seg, p))
                n += 1
        self.assertGreater(n, 300)
        body = read(TOOL_PATH).split("    if dot_b:\n", 1)[1].split("    if dot_a:\n        return False", 1)[0]
        self.assertIn("calculus.region(", body)                                        # the point reading has ONE definition, called here
        self.assertNotIn("_cmp", body)
        self.assertNotIn("distinction", body)

    def test_plant_item_7_the_point_branch_reading_an_open_end_as_a_bound_red(self):
        bad = self.planted('point={"x": sb["start"]})["holds"]', 'point={"x": sb["start"]})["holds"] and sa["start"] is not None')
        self.assertTrue(rq.holds((None, None), 3))
        self.assertFalse(bad.holds((None, None), 3))


class TestSegmentsInForceVW2(unittest.TestCase):
    """AWIG-VW2 part 3a (mtr :9899 (3a), archi :9867): region_query.segments_in_force(rows, cut), the list in_force built inside itself, now given out; in_force calls it and every answer of in_force stays. A case for each of the four forms (decided, asserted, amended, ended),
    the grid of in_force's own oracle read through the segments, and the one-definition checks."""

    f = staticmethod(rq.segments_in_force)

    def test_decided_a_decision_after_a_region_row_begins_one_stretch_from_the_line_after_it_and_open(self):
        self.assertEqual(self.f([(1, "region"), (2, "region"), (3, "decide")]), [(3, (4, None))])

    def test_asserted_a_region_row_before_the_cut_is_in_force_from_its_own_row_to_its_end_row_included(self):
        self.assertEqual(self.f([(1, "region"), (2, "region")]), [(2, (2, None))])
        self.assertEqual(self.f([(1, "region"), (5, "retire")]), [(1, (1, 5))])
        self.assertEqual(self.f([(1, "region"), (5, "region")], cut=3), [(1, (1, None))])
        self.assertEqual(self.f([(5, "region")], cut=3), [])

    def test_amended_a_later_decision_on_the_same_rule_closes_the_open_stretch_and_begins_the_next(self):
        rows = [(1, "region"), (2, "decide"), (3, "region"), (4, "decide")]
        self.assertEqual(self.f(rows), [(2, (3, 4)), (4, (5, None))])
        self.assertEqual(self.f([(40, "draft"), (45, "region"), (46, "region"), (50, "decide"), (53, "draft"), (55, "region"), (56, "region"), (62, "decide")]), [(50, (51, 62)), (62, (63, None))])          # archi :9867: decided at 50, again at 62

    def test_ended_an_end_row_closes_the_stretch_and_a_later_decision_puts_the_rule_back(self):
        self.assertEqual(self.f([(1, "region"), (2, "decide"), (7, "retire")]), [(2, (3, 7))])
        self.assertEqual(self.f([(1, "region"), (2, "decide"), (4, "decide"), (7, "retire")]), [(2, (3, 4)), (4, (5, 7))])
        self.assertEqual(self.f([(1, "region"), (2, "decide"), (7, "retire"), (9, "decide")]), [(2, (3, 7)), (9, (10, None))])

    def test_no_stretch_for_an_undecided_draft_a_decision_before_the_region_rows_or_no_row(self):
        self.assertIsNone(self.f([(1, "draft"), (2, "region")]))
        self.assertIsNone(self.f([(2, "region"), (3, "draft")]))
        self.assertEqual(self.f([(1, "decide"), (2, "region")]), [])
        self.assertEqual(self.f([]), [])

    def test_the_rows_are_taken_in_line_order_and_a_kind_the_reading_does_not_take_is_refused_by_name(self):
        self.assertEqual(self.f([(4, "decide"), (1, "region"), (3, "region"), (2, "decide")]), self.f([(1, "region"), (2, "decide"), (3, "region"), (4, "decide")]))
        with self.assertRaises(rq.QueryRefused) as cm:
            self.f([(1, "approve-rule")])
        self.assertEqual(cm.exception.name, "in-force-kind")

    def test_grid_the_first_stretch_that_holds_the_line_is_the_answer_of_in_force_and_of_the_oracle(self):
        """Every sequence of up to five rows at every position and cut: the in-force row read from the segments (the first one that holds the line) equals in_force and the plain oracle written apart in TestTheOneInForceReadingRT1S2."""
        base = TestTheOneInForceReadingRT1S2("test_a_kind_the_reading_does_not_take_is_refused_by_name")
        n = seen = 0
        for rows, at, cut in base.grid():
            segs = self.f(rows, cut) or ()
            got = next((row for row, seg in segs if rq.holds(seg, at)), None)
            self.assertEqual(got, base.oracle(rows, at, cut), (rows, at, cut))
            self.assertEqual(got, rq.in_force(rows, at, cut), (rows, at, cut))
            n += 1
            seen += got is not None
        self.assertGreater(seen, 1000)          # the check can fail: both answers occur many times
        self.assertGreater(n - seen, 1000)

    def test_every_stretch_is_asked_by_the_one_holds_and_a_stretch_never_overlaps_the_next(self):
        base = TestTheOneInForceReadingRT1S2("test_a_kind_the_reading_does_not_take_is_refused_by_name")
        for rows, at, cut in base.grid():
            segs = self.f(rows, cut) or ()
            for (row_a, (first_a, last_a)), (row_b, (first_b, _)) in zip(segs, segs[1:]):
                self.assertIsNotNone(last_a, (rows, cut))          # only the last stretch can be open
                self.assertLess(last_a, first_b, (rows, cut))      # a closed stretch ends before the next begins

    def test_it_is_the_one_definition_in_force_calls_it_and_builds_no_segment_of_its_own(self):
        src = read(TOOL_PATH)
        body = src.split("def in_force(", 1)[1].split("# ===== THE PLAIN SCAN: BEGIN =====", 1)[0]
        self.assertIn("segments_in_force(rows, cut)", body)
        self.assertNotIn("segments.append", body)
        self.assertEqual(src.count("def segments_in_force("), 1)
        import re
        self.assertEqual(re.findall(r"(?m)^\s*def (_*(?:is_)?(?:member|box|dot|inside|holds|contains|within|nested)\w*)", src), ["holds"])


class TestARunIsASegmentSV1(unittest.TestCase):
    """AWIG-SV1 part 1 (archi :10370): a program is open at a line when its load row stands below the line with no end row and no shed row of it between. The reading takes the rows of ONE program, [(line position, act word)], and has its own kind set."""
    L, E, S = "INCARNATION-LOAD", "INCARNATION-END", "FUNCTION-SHED"

    def test_open_from_the_line_after_its_load_row_and_on_as_a_ray(self):
        rows = [(100, self.L)]
        self.assertEqual([rq.open_at(rows, at) for at in (99, 100, 101, 5000)], [False, False, True, True])

    def test_an_end_row_closes_the_run_and_a_shed_row_closes_it_too(self):
        for word in (self.E, self.S):
            rows = [(100, self.L), (200, word)]
            self.assertEqual([rq.open_at(rows, at) for at in (150, 200, 201, 250)], [True, True, False, False], word)

    def test_a_new_load_row_opens_a_new_run(self):
        rows = [(300, self.L), (100, self.L), (200, self.S)]          # given out of order: the reading sorts them
        self.assertEqual([rq.open_at(rows, at) for at in (150, 250, 301, 350)], [True, False, True, True])
        self.assertEqual(rq.segments_open(rows), [(100, (101, 200)), (300, (301, None))])

    def test_an_end_row_with_no_load_below_it_opens_nothing(self):
        self.assertFalse(any(rq.open_at([(50, self.E)], at) for at in (10, 50, 51, 99)))
        self.assertFalse(any(rq.open_at([], at) for at in (1, 100)))

    def test_a_word_outside_the_three_is_refused_by_name_never_read(self):
        with self.assertRaises(rq.QueryRefused) as cm:
            rq.open_at([(100, "decide")], 150)
        self.assertEqual(cm.exception.name, "run-kind")
        self.assertEqual(rq.RUN_KINDS, (self.L, self.E, self.S))

    def test_the_rows_of_another_program_are_never_read_because_the_caller_gives_one_programs_rows(self):
        rows_by_program = {"p1": [(100, self.L), (200, self.S)], "p2": [(150, self.L)]}
        self.assertTrue(rq.open_at(rows_by_program["p2"], 250))
        self.assertFalse(rq.open_at(rows_by_program["p1"], 250))


class TestSuiteEntry(unittest.TestCase):
    def test_entry_is_tree_bound_with_the_querys_path(self):
        spec = importlib.util.spec_from_file_location("awigos_suite_classes_rq", os.path.join(HERE, "suite_classes.py"))
        sc = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sc)
        entry = sc.SUITE_CLASSES["test_awigos_foundation_region_query"]
        self.assertEqual(entry, (sc.TREE_BOUND, "tools/constitution/region_query.py"))


if __name__ == "__main__":
    unittest.main()
