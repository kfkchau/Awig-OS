# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tests · OS-architecture vocabulary (tests for a standard-library writer that writes the terms of the vocabulary as birth lines and the pairs of the nesting table as nesting-link lines in the written form, and checks them for a cycle, a root, a parent that is no row and a word the table never writes; every probe is a check that can fail). NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-TN1 - THE NESTING ROWS OF THE TERMS (tools/foundation/vocab_world.py), on the line form of tools/refound/line_form.py.

Host only; the writer, the pinned table, the ledger and the delta are tree files. The binding read of this module in tests/suite_classes.py is the writer's path: tools/foundation/vocab_world.py.

  TestStatic         the header; standard library only; no retired working word; the module sets no bytecode.
  TestChecksCanFail  the checks on small made-up inputs: a cycle, two roots, a parent that is no row, a child that is no row, a word that is neither EM nor NS, a repeated term, an unknown axis.
  TestRealRun        the standing inputs (the ledger v0.20 alone, the nesting table v0.5; AWIG-CC2K): 273 terms, 872 computed stands-on links and 250 tier links (249 EM, one NS: W05 bound in W06 line), one root W01 that every
                     term reaches, no cycle, no stale-pairs report (retired: the table stores no stands-on row), no field with a tier parent missing (the table v0.5 placed T-B-031 under R08; v0.4 listed it), computed and listed OPEN if one were, two builds byte-equal, the stands-on links of R15, the inputs unchanged by the run.
  TestStandingInputs (AWIG-TN2) the defaults and their hashes, the pin refused before any read, the old delta refused by name and never found by default, check (v) computed from the rows, check (viii).
  TestPlants         the four plants, each made on a copy and each red by its own name; the real inputs green first (plant 4, AWIG-CC2G: a tier word that is neither EM nor NS).
  TestSuiteEntry     tests/suite_classes.py names this module once, tree-bound, with the writer's path as its binding read.
"""
import collections
import contextlib
import hashlib
import importlib.util
import io
import os
import re
import shutil
import tempfile
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TOOL_PATH = os.path.join(REPO, "tools", "constitution", "vocab_world.py")      # tools/constitution/vocab_world.py
NESTING = os.path.join(REPO, "planning", "method", "AWIG-TERM-NESTING-v0.5-2026-11-06.tsv")
LEDGER = os.path.join(REPO, "planning", "method", "AWIG-DERIVATION-LEDGER-v0.20-2026-11-06.tsv")
NESTING_SHA = "72278070401975479fa813b6e3db837a34a14e2be13ead061854dc4ca005dbae"
LEDGER_SHA = "0dc68c1400d7acb681f6dc8eede522123cf9f0ef89042bcbb3c6637ccdc7a10a"
OPEN_FIELDS = []      # taken at AWIG-CC2K A0, by the rows (the table v0.5 places T-B-031 ROOT-NEG-6 under R08 and splits T-B-014: no field-map term is left without a tier parent; v0.4 listed T-B-031)

from tools.constitution import vocab_world as vw


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def link(child, parent, axis="STANDS-ON", word="EM"):
    return {"child": child, "word": word, "parent": parent, "axis": axis, "n": 0}


TERMS = [("W01", "distinction", "1", "given"), ("W02", "dot", "1", "W01"), ("W03", "tag", "1", "W01 W02"), ("T-K-001", "a role", "2", "W03")]
TIER_ROWS = [link("W03", "T-K-001", "TIER")]
L2 = [("W01", "distinction", "1", "given"), ("W02", "dot", "1", "W01"), ("L01", "a law", "2", "W02 L02"), ("L02", "a law", "2", "L01")]


class TestStatic(unittest.TestCase):
    def test_header_and_standard_library_only(self):
        with open(TOOL_PATH, encoding="utf-8") as fh:
            src = fh.read()
        self.assertIn("Awig OS provenance", src.split("\n", 2)[1])
        self.assertIn("NON-GOAL: no offensive capability", src)
        for m in re.finditer(r"^\s*(?:import|from)\s+([A-Za-z_][\w.]*)", src, re.M):
            self.assertIn(m.group(1).split(".")[0], ("sys", "hashlib", "importlib", "os", "tools"), m.group(0))          # "tools": the one estate module, tools.refound.line_form, read by import
        self.assertIn("sys.dont_write_bytecode = True", src)

    def test_no_retired_working_word(self):
        retired = re.compile("gov" + "[-_]?os", re.I)
        for path in (TOOL_PATH, os.path.abspath(__file__)):
            with open(path, encoding="utf-8") as fh:
                self.assertIsNone(retired.search(fh.read()), path)


class TestChecksCanFail(unittest.TestCase):
    def test_made_up_world_with_no_field_map_term_reads_green_and_lists_no_open_field(self):
        # AWIG-TN2: before, (v) wanted six UNMAPPED lines and read red on a world that listed none; now (v) is computed from the rows and a world with no field-map term has none to list
        ok, rep = vw.run_checks(TERMS, TIER_ROWS)
        self.assertTrue(ok, rep)
        self.assertTrue(any(x.startswith("(v)") and " yes: 0 of 0 field-map terms" in x for x in rep), rep)
        self.assertTrue(all(" NO:" not in x for x in rep), rep)

    def test_the_stands_on_links_are_computed_from_built_from(self):
        got = [(r["child"], r["parent"]) for r in vw.computed_stands_on(TERMS)]
        self.assertEqual(got, [("W02", "W01"), ("W03", "W01"), ("W03", "W02"), ("T-K-001", "W03")])

    def test_a_cycle_is_found_and_named(self):
        self.assertEqual(vw.find_cycle([("A", "B"), ("B", "A")]), ["A", "B", "A"])
        self.assertIsNone(vw.find_cycle([("A", "B"), ("B", "C"), ("A", "C")]))
        terms = [("W01", "d", "1", "given W02")] + TERMS[1:]
        ok, rep = vw.run_checks(terms, TIER_ROWS)
        self.assertTrue(any(x.startswith("(ii) no cycle on STANDS-ON") and " NO:" in x for x in rep), rep)

    def test_a_cycle_wholly_in_layer_2_is_lawful_and_listed(self):
        ok, rep = vw.run_checks(L2, [])
        self.assertTrue(any(x.startswith("(ii) no cycle on STANDS-ON") and " yes:" in x and "listed: 1" in x for x in rep), rep)
        self.assertIn("L1\tlayer 2 one block (lawful)\tL01 L02", vw.cycles_text(L2, [(r["child"], r["parent"]) for r in vw.computed_stands_on(L2)]))

    def test_a_cycle_through_another_layer_is_a_stop_and_listed(self):
        terms = [("W01", "d", "1", "given"), ("W02", "dot", "1", "W01 L01"), ("L01", "a law", "2", "W02")]
        edges = [(r["child"], r["parent"]) for r in vw.computed_stands_on(terms)]
        lawful, stop = vw.layer2_cycles(terms, edges)
        self.assertEqual((lawful, stop), ([], [["L01", "W02"]]))
        self.assertIn("S1\tSTOP: through another layer\tL01 W02", vw.cycles_text(terms, edges))

    def test_two_roots_and_a_term_that_does_not_reach_read_red(self):
        terms = TERMS[:2] + [("W03", "tag", "1", ""), TERMS[3]]
        ok, rep = vw.run_checks(terms, TIER_ROWS)
        self.assertTrue(any(x.startswith("(iii) one root") and " NO:" in x and "W01, W03" in x for x in rep), rep)
        self.assertTrue(any(x.startswith("(iii) every born term") and " NO:" in x and "not reaching: W03 T-K-001" in x for x in rep), rep)

    def test_the_stale_pairs_report_is_retired_no_function_no_constant_no_report_line_no_file_option(self):
        # AWIG-CC2G: the table stores no stands-on row (TN2 R2), so the report had nothing to compare; it was the writer's line (iii-b), stale_pairs, stale_text and --write-stale
        for gone in ("stale_pairs", "stale_text", "ONLY_COMPUTED", "ONLY_TABLE"):
            self.assertFalse(hasattr(vw, gone), gone)
        ok, rep = vw.run_checks(TERMS, TIER_ROWS + [link("W02", "W01")])      # even a table that DOES hold a stands-on row prints no stale line: run_checks takes rows already read, and the reading refuses a stored stands-on row by name (test_a_stands_on_row_in_a_table_is_refused_by_name_*)
        self.assertTrue(ok, rep)
        self.assertEqual([x for x in rep if "stale" in x.lower() or x.startswith("(iii-b)")], [])
        with open(TOOL_PATH, encoding="utf-8") as fh:
            src = fh.read()
        self.assertNotIn("--write-stale", src.replace("NO STALE REPORT", ""))
        err = io.StringIO()
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(vw.main(["--write-stale", os.devnull]), 3)      # the option is gone: bad arguments

    def test_a_built_from_id_that_is_no_row_is_refused_by_name(self):
        terms = TERMS[:2] + [("W03", "tag", "1", "W01 W99")] + TERMS[3:]
        with self.assertRaises(vw.VocabRefused) as cm:
            vw.build(terms, TIER_ROWS)
        self.assertEqual(cm.exception.name, vw.PARENT_NOT_A_ROW)
        self.assertEqual(cm.exception.listing, ["W99"])

    def test_a_tier_parent_that_is_no_row_is_refused_by_name(self):
        with self.assertRaises(vw.VocabRefused) as cm:
            vw.build(TERMS, TIER_ROWS + [link("W02", "W99", "TIER")])
        self.assertEqual(cm.exception.name, vw.PARENT_NOT_A_ROW)

    def test_a_tier_child_that_is_no_row_is_refused_by_name(self):
        with self.assertRaises(vw.VocabRefused) as cm:
            vw.build(TERMS, TIER_ROWS + [link("W98", "W01", "TIER")])
        self.assertEqual(cm.exception.name, vw.CHILD_NOT_A_ROW)

    def test_a_tier_word_that_is_neither_em_nor_ns_is_refused_by_name_with_the_word_listed(self):
        for odd in ("NSi", "EMi", "AD", "IN", "UR", "ONE", "ns", "em", ""):
            with self.assertRaises(vw.VocabRefused, msg=repr(odd)) as cm:
                vw.build(TERMS, TIER_ROWS + [link("W02", "W03", "TIER", word=odd)])
            self.assertEqual(cm.exception.name, vw.WORD_NOT_EM_OR_NS, odd)
            self.assertEqual(cm.exception.listing, ["W02>W03 (%r)" % odd], odd)
        self.assertFalse(hasattr(vw, "WORD_NOT_EM"), "the old one-word refusal is gone: a link has two words")

    def test_a_tier_word_ns_is_admitted_and_written_as_a_link_whose_detail_names_ns_and_em_stays_the_default(self):
        rows = TIER_ROWS + [link("W02", "W03", "TIER", word="NS")]
        ok, rep = vw.run_checks(TERMS, rows)
        self.assertTrue(ok, rep)
        _, table, lines = vw.build(TERMS, rows)
        back = [r for r in vw.read_back(lines, table) if isinstance(r["action"], vw.line_form.Detailed)]
        extras = [(r["object"], r["target"], r["action"].extra) for r in back if r["action"].extra.startswith("TIER.")]
        self.assertEqual(extras, [("W03", "T-K-001", "TIER.EM"), ("W02", "W03", "TIER.NS")])
        self.assertTrue(any(x.startswith("(vi)") and " yes:" in x and "NS links 1 (W02>W03)" in x for x in rep), rep)
        self.assertEqual([r["action"].extra for r in back if r["action"].extra.startswith("STANDS-ON.")], ["STANDS-ON.EM"] * 4)      # the four computed stands-on links of TERMS, every one EM

    def test_a_repeated_term_is_refused(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "l.tsv")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write("id\tterm\tlayer\tbuilt_from\nW01\ta\t1\tgiven\nW01\tb\t1\tgiven\n")
            with self.assertRaises(vw.VocabRefused) as cm:
                vw.read_terms(p, p)
            self.assertEqual(cm.exception.name, vw.DUPLICATE_TERM)

    def test_an_unknown_axis_is_refused(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "n.tsv")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write("child\tchild_name\tword\tparent\tparent_name\taxis\treason\nW02\tdot\tEM\tW01\td\tSIDEWAYS\tx\n")
            with self.assertRaises(vw.VocabRefused) as cm:
                vw.read_nesting(p)
            self.assertEqual(cm.exception.name, vw.UNKNOWN_AXIS)

    def test_a_stands_on_row_in_a_table_is_refused_by_name_the_row_and_the_table_named(self):
        # AWIG-CC2K, archi :9312 (a), mtr :9274 (b): a stored stands-on row is the copy that went stale before (TN1); the writer computes the links, so it REFUSES such a row, never ignores it
        import tempfile
        head = "child\tchild_name\tword\tparent\tparent_name\taxis\treason\n"
        tier = "W02\tdot\tEM\tW01\tdistinction\tTIER (C17: a kind of)\tx\n"
        for axis in ("STANDS-ON", "STANDS-ON (C17: a term stands on each id its built_from names)"):
            with tempfile.TemporaryDirectory() as d:
                p = os.path.join(d, "nest-with-a-stored-row.tsv")
                with open(p, "w", encoding="utf-8") as fh:
                    fh.write(head + tier + "W08\tdistance\tEM\tW07\tunit\t" + axis + "\tx\n")
                with self.assertRaises(vw.VocabRefused) as cm:
                    vw.read_nesting(p)
                self.assertEqual(cm.exception.name, vw.STANDS_ON_ROW)
                self.assertEqual(cm.exception.name, "stands-on-row-in-table")
                msg = str(cm.exception)
                self.assertIn("row 2", msg)                                      # the row (its number in the table) ...
                self.assertIn("child W08, parent W07", msg)                      # ... its child and parent ...
                self.assertIn("nest-with-a-stored-row.tsv", msg)                 # ... and the table named
                self.assertEqual(cm.exception.listing, ["W08>W07"])
                self.assertEqual(len(vw.read_nesting(NESTING)[0]), 250)          # CONTROL: the standing table holds no such row and reads
                with open(p, "w", encoding="utf-8") as fh:
                    fh.write(head + tier)                                       # CONTROL: the same table without the row reads
                self.assertEqual(len(vw.read_nesting(p)[0]), 1)

    def test_plant_2_cc2k_a_stands_on_row_put_into_a_copy_of_the_standing_table_is_refused_by_the_writer_the_store_and_the_query(self):
        import subprocess, sys, tempfile
        with open(NESTING, encoding="utf-8") as fh:
            lines = [ln for ln in fh.read().split("\n") if ln]
        lines.append("\t".join(["W08", "distance, count, sum, difference", "EM", "W07", "unit", "STANDS-ON (C17: a term stands on each id its built_from names)", "a planted stored stands-on row"]))
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "plant2.tsv")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write("\n".join(lines) + "\n")
            for tool in ("vocab_world", "region_store", "region_query"):
                cp = subprocess.run([sys.executable, os.path.join(REPO, "tools", "constitution", tool + ".py"), "--nesting", p], capture_output=True, text=True)
                out = cp.stdout + cp.stderr
                self.assertNotEqual(cp.returncode, 0, tool)
                self.assertIn("REFUSED stands-on-row-in-table", out, tool)
                self.assertIn("row 251 of the nesting table plant2.tsv", out, tool)
                self.assertIn("child W08, parent W07", out, tool)
            cp = subprocess.run([sys.executable, os.path.join(REPO, "tools", "constitution", "vocab_world.py"), "--nesting", NESTING], capture_output=True, text=True)
            self.assertEqual(cp.returncode, 0, cp.stdout + cp.stderr)             # CONTROL: the standing table, with no such row, builds


class TestRealRun(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before = (sha(NESTING), sha(LEDGER))
        cls.terms = vw.read_terms(LEDGER)
        cls.nest, cls.unmapped = vw.read_nesting(NESTING)
        cls.ok, cls.rep = vw.run_checks(cls.terms, cls.nest)

    def test_inputs_are_the_pinned_files(self):
        self.assertEqual(self.before, (NESTING_SHA, LEDGER_SHA))

    def test_every_check_holds(self):
        self.assertTrue(self.ok, "\n".join(self.rep))
        self.assertTrue(all(" NO:" not in x for x in self.rep), self.rep)

    def test_counts(self):
        self.assertEqual(len(self.terms), 273)      # was 272 (the ledger v0.17); 269 before (the ledger v0.16 and the old delta)
        comp = vw.computed_stands_on(self.terms)
        self.assertEqual(len(comp), 872)      # was 868
        self.assertEqual(len(vw.tier_links(self.nest)), 250)      # was 234 (the table v0.4 gives the twelve terms parents and adds the words' tier rows)
        self.assertEqual(len(self.unmapped), 0)      # the table holds no UNMAPPED line and no check reads one
        self.assertEqual(sorted(collections.Counter(r["word"] for r in self.nest).items()), [("EM", 249), ("NS", 1)])      # C18: two words; the first NS row of the vocabulary
        self.assertIn("COUNTS terms 273, links 1122 (STANDS-ON 872, TIER 250), seeds 3, fields without a tier parent 0, root W01, layer 2 cycle groups 2", self.rep)

    def test_one_root_every_term_reaches_it_and_no_cycle(self):
        so = [(r["child"], r["parent"]) for r in vw.computed_stands_on(self.terms)]
        ids = [t[0] for t in self.terms]
        self.assertEqual(vw.roots(so, ids), ["W01"])
        self.assertEqual(vw.unreached(so, ids, "W01"), [])
        # was: no cycle group on stands-on (the ledger v0.16 had none). The ledger v0.17 holds two layer 2 one-block groups (design/79 section 2: the laws cite one another in any order): lawful and listed, none through another layer.
        self.assertEqual(vw.cycle_groups(so), [["L01", "L02", "L03", "L05", "L06", "L09", "L10", "R01", "R13"], ["L21", "R04"]])
        lawful, stop = vw.layer2_cycles(self.terms, so)
        self.assertEqual((len(lawful), stop), (2, []))
        self.assertIsNone(vw.find_cycle([(r["child"], r["parent"]) for r in vw.tier_links(self.nest)]))

    def test_the_table_stores_no_stands_on_row_the_report_is_gone_and_the_computed_links_of_r15_and_r16_stand(self):
        # was: a stale-pairs report (868 only computed): retired by AWIG-CC2G, the table stores no stands-on row (TN2 R2). What it once showed stays checked here.
        self.assertTrue(self.ok, "\n".join(self.rep))      # the report is the full checks' report, not a refusal that has no such line for want of a build
        self.assertEqual([r for r in self.nest if r["axis"] == vw.STANDS_ON], [])
        self.assertEqual([x for x in self.rep if x.startswith("(iii-b)") or "stale" in x.lower()], [])
        comp = vw.computed_stands_on(self.terms)
        self.assertEqual(sorted(r["parent"] for r in comp if r["child"] == "R15"), ["W12", "W13", "W22"])
        self.assertEqual(sorted(r["parent"] for r in comp if r["child"] == "R16"), ["W13", "W14"])
        self.assertIn(("W08", "W04"), [(r["child"], r["parent"]) for r in comp])

    def test_the_first_ns_row_is_in_the_world_w05_bound_in_w06_line_and_it_is_the_only_one(self):
        out = "\n".join(vw.show(self.terms, self.nest, "W05"))
        self.assertEqual(len([ln for ln in out.split("\n") if "TIER.NS" in ln]), 1)
        self.assertIn("(this term is the child) TIER.NS W06 (line)", out)
        self.assertIn("(this term is the child) TIER.EM W02 (dot)", out)           # its other tier row stays EM
        _, table, lines = vw.build(self.terms, self.nest)
        ns = [(r["object"], r["target"]) for r in vw.read_back(lines, table) if isinstance(r["action"], vw.line_form.Detailed) and r["action"].extra.endswith(".NS")]
        self.assertEqual(ns, [("W05", "W06")])
        self.assertTrue(any(x.startswith("(vi)") and "NS links 1 (W05>W06)" in x for x in self.rep), self.rep)

    def test_every_link_is_read_back_by_id(self):
        rows, table, lines = vw.build(self.terms, self.nest)
        back = vw.read_back(lines, table)
        links = [r for r in back if isinstance(r["action"], vw.line_form.Detailed)]
        want = vw.all_links(self.terms, self.nest)
        self.assertEqual(len(links), 1122)      # was 1121 (the table v0.4), 1102, 984 before
        self.assertEqual([(r["object"], r["target"], r["action"].extra) for r in links], [(r["child"], r["parent"], "%s.%s" % (r["axis"], r["word"])) for r in want])      # the word of the row, EM or NS
        self.assertEqual(len(lines), 3 + 273 + 1122)      # was 3 + 272 + 1102

    def test_the_stands_on_links_of_r15_are_w12_w13_w22(self):
        out = "\n".join(vw.show(self.terms, self.nest, "R15"))
        for p in ("W12 entity", "W13 world", "W22 actor"):
            self.assertIn("STANDS-ON.EM " + p.split()[0] + " (" + p.split()[1] + ")", out)

    def test_the_fields_with_no_tier_parent_are_computed_born_and_listed_none_at_v0_5(self):
        # was: the twelve of the table v0.3 (the six of the UNMAPPED lines of the table v0.2 before). Now (the table v0.5): the field-map terms (T-A and T-B rows) that are the child of no tier row, by the rows: none (v0.4 listed T-B-031 ROOT-NEG-6; v0.5 places it under R08).
        ids = set(t[0] for t in self.terms)
        got = vw.fields_without_tier_parent(self.terms, self.nest)
        for i in got:
            self.assertIn(i, ids)
        self.assertEqual(sorted(got), OPEN_FIELDS)
        with open(NESTING, encoding="utf-8") as fh:      # the same set, counted again from the raw bytes of the two files
            kids = set(ln.split("\t")[0] for ln in fh.read().split("\n") if ln and not ln.startswith("#") and "\tTIER" in ln)
        with open(LEDGER, encoding="utf-8") as fh:
            fields = [ln.split("\t")[0] for ln in fh.read().split("\n")[1:] if ln.startswith(("T-A-", "T-B-"))]
        self.assertEqual(sorted(i for i in fields if i not in kids), OPEN_FIELDS)
        self.assertEqual(len(fields), 93)
        self.assertTrue(any(x.startswith("(v)") and " yes: 0 of 93 field-map terms (T-A 0, T-B 0)" in x for x in self.rep), self.rep)
        self.assertEqual(sorted(x.split()[1] for x in self.rep if x.startswith("    OPEN ")), OPEN_FIELDS)

    def test_no_line_writes_separate_touching_or_overlapping(self):
        rows, table, lines = vw.build(self.terms, self.nest)
        text = ("\n".join(lines) + repr(vw.read_back(lines, table))).lower()
        for w in vw.NOT_WRITTEN:
            self.assertNotIn(w, text)

    def test_two_builds_are_byte_equal_and_inputs_unchanged(self):
        a = vw.build(self.terms, self.nest)[2]
        b = vw.build(self.terms, self.nest)[2]
        self.assertEqual(a, b)
        self.assertEqual((sha(NESTING), sha(LEDGER)), self.before)


class TestStandingInputs(unittest.TestCase):
    """AWIG-TN2: the defaults are the standing inputs by hash, the old delta is never found by default and is refused by name, check (v) is computed from the rows."""

    def test_the_defaults_and_their_pins_are_the_standing_files(self):
        self.assertEqual(vw.DEFAULT_LEDGER, LEDGER)
        self.assertEqual(vw.DEFAULT_NESTING, NESTING)
        self.assertEqual((vw.LEDGER_SHA256, vw.NESTING_SHA256), (LEDGER_SHA, NESTING_SHA))
        self.assertEqual((sha(vw.DEFAULT_LEDGER), sha(vw.DEFAULT_NESTING)), (vw.LEDGER_SHA256, vw.NESTING_SHA256))
        vw.pin_standing(vw.DEFAULT_LEDGER, vw.DEFAULT_NESTING)      # silent when equal

    def test_a_byte_changed_in_a_copy_of_the_nesting_table_is_refused_before_any_read(self):
        # PLANT 1: the standing nesting path points at a copy with one byte changed; the pin refuses, and no file is parsed (read_terms and read_nesting are made to fail the test if called)
        with tempfile.TemporaryDirectory() as d:
            copy = os.path.join(d, os.path.basename(NESTING))
            with open(NESTING, "rb") as fh:
                b = bytearray(fh.read())
            b[5] = ord("n") if b[5] != ord("n") else ord("N")
            with open(copy, "wb") as fh:
                fh.write(b)
            saved = (vw.DEFAULT_NESTING, vw.read_terms, vw.read_nesting)

            def never(*a, **k):
                raise AssertionError("a file was read before the pin was asserted")
            try:
                vw.DEFAULT_NESTING = copy
                vw.read_terms = never
                vw.read_nesting = never
                out, err = io.StringIO(), io.StringIO()
                with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                    code = vw.main([])
            finally:
                vw.DEFAULT_NESTING, vw.read_terms, vw.read_nesting = saved
            self.assertEqual(code, 2)
            self.assertIn("REFUSED input-pin-mismatch", err.getvalue())
            self.assertEqual(out.getvalue(), "")
            with self.assertRaises(vw.VocabRefused) as cm:
                vw.assert_pinned(copy, vw.NESTING_SHA256, "the nesting table")
            self.assertEqual(cm.exception.name, vw.PIN_MISMATCH)

    def test_a_ledger_copy_with_a_changed_byte_at_the_standing_path_is_refused_too(self):
        with tempfile.TemporaryDirectory() as d:
            copy = os.path.join(d, os.path.basename(LEDGER))
            with open(LEDGER, "rb") as fh:
                b = bytearray(fh.read())
            b[0] = ord("I")
            with open(copy, "wb") as fh:
                fh.write(b)
            saved = vw.DEFAULT_LEDGER
            try:
                vw.DEFAULT_LEDGER = copy
                with self.assertRaises(vw.VocabRefused) as cm:
                    vw.pin_standing(copy, NESTING)
            finally:
                vw.DEFAULT_LEDGER = saved
            self.assertEqual(cm.exception.name, vw.PIN_MISMATCH)

    def test_a_path_the_caller_names_in_place_of_a_standing_file_is_not_pinned(self):
        with tempfile.TemporaryDirectory() as d:
            own = os.path.join(d, "own-ledger.tsv")
            with open(own, "w", encoding="utf-8") as fh:
                fh.write("id\tterm\tlayer\tbuilt_from\nW01\ta\t1\tgiven\n")
            vw.pin_standing(own, own)      # no refusal: a caller's own file

    def test_the_default_run_reads_no_delta_and_never_calls_find_delta(self):
        saved = vw.find_delta

        def boom():
            raise AssertionError("find_delta was called by default")
        try:
            vw.find_delta = boom
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = vw.main([])
        finally:
            vw.find_delta = saved
        self.assertEqual((code, err.getvalue()), (0, ""))
        self.assertIn("COUNTS terms 273, links 1122 (STANDS-ON 872, TIER 250), seeds 3, fields without a tier parent 0, root W01, layer 2 cycle groups 2", out.getvalue())
        self.assertEqual(len(vw.read_terms(LEDGER)), 273)

    def test_a_delta_that_repeats_the_ledgers_rows_is_refused_by_name(self):
        # built from the ledger's own first T- row, so it does not need the TE1B folder
        with tempfile.TemporaryDirectory() as d:
            with open(LEDGER, encoding="utf-8") as fh:
                lines = fh.read().split("\n")
            row = [ln for ln in lines if ln.startswith("T-A-001\t")][0]
            delta = os.path.join(d, "delta.tsv")
            with open(delta, "w", encoding="utf-8") as fh:
                fh.write("id\tterm\tlayer\tbuilt_from\n" + row + "\n")
            with self.assertRaises(vw.VocabRefused) as cm:
                vw.read_terms(LEDGER, delta)
            self.assertEqual((cm.exception.name, cm.exception.listing), (vw.DUPLICATE_TERM, ["T-A-001"]))
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = vw.main(["--delta", delta])
            self.assertEqual(code, 2)
            self.assertIn("REFUSED duplicate-term", err.getvalue())

    def test_the_old_te1b_delta_named_beside_the_ledger_is_refused_by_name(self):
        try:
            old = vw.find_delta()
        except (vw.VocabRefused, OSError):
            self.skipTest("the TE1B delta is not in the tree")
        with self.assertRaises(vw.VocabRefused) as cm:
            vw.read_terms(LEDGER, old)
        self.assertEqual(cm.exception.name, vw.DUPLICATE_TERM)
        self.assertEqual(cm.exception.listing, ["T-A-001"])

    def test_plant_2_the_reading_refusal_removed_a_term_read_twice_is_red_by_check_viii(self):
        # PLANT 2: the refusal in read_terms removed on a copy of the source; the delta's rows are then read a second time; check (viii) reads red by its own name
        with open(TOOL_PATH, encoding="utf-8") as fh:
            text = fh.read()
        self.assertEqual(text.count("            if i in seen:\n"), 1)
        mod = types.ModuleType("awigos_vocab_world_plant_2")
        mod.__file__ = TOOL_PATH
        exec(compile(text.replace("            if i in seen:\n", "            if False:\n"), TOOL_PATH, "exec"), mod.__dict__)
        with tempfile.TemporaryDirectory() as d:
            with open(LEDGER, encoding="utf-8") as fh:
                lines = fh.read().split("\n")
            rows = [ln for ln in lines if ln.startswith(("T-A-001\t", "T-A-002\t"))]
            delta = os.path.join(d, "delta.tsv")
            with open(delta, "w", encoding="utf-8") as fh:
                fh.write("id\tterm\tlayer\tbuilt_from\n" + "\n".join(rows) + "\n")
            nest, _ = mod.read_nesting(NESTING)
            terms = mod.read_terms(LEDGER, delta)
            self.assertEqual(len(terms), 275)      # T-A-001 and T-A-002 read twice
            ok, rep = mod.run_checks(terms, nest)
            self.assertFalse(ok)
            self.assertTrue(any(x.startswith("(viii)") and " NO: 2 id(s) read twice: T-A-001 T-A-002" in x for x in rep), rep)
            green, rep_ok = mod.run_checks(mod.read_terms(LEDGER), nest)      # the same copy on the ledger alone stays green: the red belongs to the repeat
            self.assertTrue(green, rep_ok)
            with self.assertRaises(vw.VocabRefused):      # the real source still refuses it at the reading
                vw.read_terms(LEDGER, delta)

    def test_check_viii_reads_red_on_a_made_up_repeat(self):
        ok, rep = vw.run_checks(TERMS + [TERMS[1]], TIER_ROWS)
        self.assertTrue(any(x.startswith("(viii)") and " NO: 1 id(s) read twice: W02" in x for x in rep), rep)

    def test_check_v_is_computed_from_the_rows_and_the_field_map_not_from_unmapped_lines(self):
        terms = TERMS + [("T-A-001", "a form field", "3", "W01"), ("T-A-002", "a mapped field", "3", "W02"), ("T-B-001", "a label", "3", "W03")]
        nest = TIER_ROWS + [link("T-A-002", "T-K-001", "TIER")]
        self.assertEqual(vw.field_map(terms), ["T-A-001", "T-A-002", "T-B-001"])
        self.assertEqual(vw.fields_without_tier_parent(terms, nest), ["T-A-001", "T-B-001"])
        ok, rep = vw.run_checks(terms, nest)
        self.assertTrue(ok, rep)
        self.assertTrue(any(x.startswith("(v)") and " yes: 2 of 3 field-map terms (T-A 1, T-B 1)" in x for x in rep), rep)
        self.assertIn("    OPEN T-A-001 | a form field | the world's rows as child: STANDS-ON 1, TIER 0", rep)
        # a table file that carries UNMAPPED lines changes nothing: the lines are not read by the check
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "n.tsv")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write("child\tchild_name\tword\tparent\tparent_name\taxis\treason\nT-A-002\ta\tEM\tT-K-001\tr\tTIER\tx\n# UNMAPPED: T-A-002 | kind: elsewhere\n")
            nest2, unmapped2 = vw.read_nesting(p)
            self.assertEqual(unmapped2, [("T-A-002", "kind: elsewhere")])
            self.assertEqual(vw.fields_without_tier_parent(terms, nest2), ["T-A-001", "T-B-001"])

    def test_check_v_reads_red_when_the_world_drops_a_tier_link(self):
        terms = TERMS + [("T-A-002", "a mapped field", "3", "W02")]
        nest = TIER_ROWS + [link("T-A-002", "T-K-001", "TIER")]
        saved = vw.tier_links
        try:
            vw.tier_links = lambda n: []      # the world is built without the table's tier rows
            ok, rep = vw.run_checks(terms, nest)
        finally:
            vw.tier_links = saved
        self.assertFalse(ok)
        self.assertTrue(any(x.startswith("(v)") and " NO:" in x for x in rep), rep)


class TestPlants(unittest.TestCase):
    def setUp(self):
        self.terms = vw.read_terms(LEDGER)
        self.nest, self.unmapped = vw.read_nesting(NESTING)

    def test_the_four_plants_are_red_from_green(self):
        ok, rep = vw.run_plants(self.terms, self.nest)
        self.assertTrue(ok, "\n".join(rep))
        self.assertIn("REAL INPUTS: green", rep)
        self.assertTrue(any("first cycle: W01 > W02 > W01" in x for x in rep), rep)
        self.assertTrue(any("refused by name parent-not-a-row" in x for x in rep), rep)
        self.assertTrue(any("roots: W01, W03" in x for x in rep), rep)
        self.assertTrue(any(x.startswith("PLANT 4 (a tier word that is neither EM nor NS): red, refused by name word-not-EM-or-NS, listing [\"T-A-002>T-K-004 ('NSi')\"]") for x in rep), rep)

    def test_plant_4_the_odd_word_goes_on_the_first_tier_row_of_a_copy_and_the_real_table_is_not_touched(self):
        before = [dict(r) for r in self.nest]
        terms, odd = vw._plant_odd_word(self.terms, self.nest)
        self.assertEqual(self.nest, before)
        changed = [(a["child"], a["parent"], a["word"]) for a, b in zip(before, odd) if a != b]
        self.assertEqual(changed, [("T-A-002", "T-K-004", "EM")])
        self.assertEqual([r["word"] for r in odd if r["word"] not in ("EM", "NS")], ["NSi"])
        with self.assertRaises(vw.VocabRefused) as cm:
            vw.build(terms, odd)
        self.assertEqual(cm.exception.name, vw.WORD_NOT_EM_OR_NS)
        # through the command line on a copy of the table: the pin does not apply to a caller's own file, the build is refused, the run is red
        with tempfile.TemporaryDirectory() as d:
            copy = os.path.join(d, "nesting-odd-word.tsv")
            with open(NESTING, encoding="utf-8", newline="") as fh:
                text = fh.read()
            lines = text.split("\n")
            k = [i for i, ln in enumerate(lines) if ln.startswith("T-A-002\tobject\tEM\tT-K-004")][0]
            lines[k] = lines[k].replace("\tEM\t", "\tNSi\t", 1)
            with open(copy, "w", encoding="utf-8", newline="") as fh:
                fh.write("\n".join(lines))
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = vw.main(["--nesting", copy])
            self.assertEqual(code, 1)
            self.assertIn("BUILD REFUSED word-not-EM-or-NS", out.getvalue())
            self.assertIn("T-A-002>T-K-004 ('NSi')", out.getvalue())

    def test_a_plant_that_stays_green_would_fail_the_run(self):
        for name in ("_plant_cycle", "_plant_emptied", "_plant_odd_word"):
            original = getattr(vw, name)
            try:
                setattr(vw, name, lambda t, n: (t, n))      # a plant that changes nothing
                ok, rep = vw.run_plants(self.terms, self.nest)
            finally:
                setattr(vw, name, original)
            self.assertFalse(ok, name)
            self.assertTrue(any("STAYS GREEN OR WRONG RED" in x for x in rep), rep)


class TestSuiteEntry(unittest.TestCase):
    def test_entry_is_tree_bound_with_the_writers_path(self):
        spec = importlib.util.spec_from_file_location("awigos_suite_classes_vw", os.path.join(HERE, "suite_classes.py"))
        sc = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sc)
        entry = sc.SUITE_CLASSES["test_awigos_foundation_vocab_world"]
        self.assertEqual(entry, (sc.TREE_BOUND, "tools/constitution/vocab_world.py"))


if __name__ == "__main__":
    unittest.main()
