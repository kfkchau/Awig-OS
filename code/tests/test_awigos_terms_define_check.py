# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tests · OS-architecture vocabulary (tests for a read-only tool that checks the returns of a definition pilot: every quoted defining sentence must occur word for word in its markdown file at or within two lines of the named line, and every written definition must meet the owner's word rules and cite real source files; host only, it reads tree files). NON-GOAL: no offensive capability. Validate by running its module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-REFOUND-TD3 - THE DEFINITION CHECK (tools/terms/define_check.py).

Host only; the tool and the two data files it reads (the banned list, the owner's lexicon) are tree files. The plan is planning/exec/AWIG-REFOUND-TD3-... and its plan paper
planning/method/AWIG-TERMS-AND-CONCEPTS-INFRASTRUCTURE-PLAN-2026-10-31.md (step 3a). Every probe of the unit lands here as a check that can fail:

  T0  STATIC: the header; the standard library only; no network or model import; the one writer (write_lists) opens a file for writing; the tool holds none of the banned seat words outside quotes and
      not the retired working names.
  T1  THE QUOTE (A2 (i)): an exact sentence at its line passes; white space folds; a sentence over two lines passes; two lines off passes, three lines off fails (QUOTE-WRONG-LINE); one word changed fails
      (QUOTE-NOT-IN-FILE); an empty, a short and a line-less quote fail; a missing file and a path outside the root fail.
  T2  THE WORD RULES (A2 (ii)): 25 words pass and 26 fail; an empty definition fails; a banned seat word fails, whole words only, and a capitals-only word matches only in capitals; a stop-list -ing word and a
      be-verb with -ing fail; one of his words that ends in -ing is exempt; a plain word such as 'thing' passes.
  T3  SOURCES AND KINDS: an empty sources column, a source that does not exist and a quote file that is not among the sources fail; the kinds CONCEPT, CONFLICT and HOMONYM are checked for their shape.
  T4  NOTHING INVENTED (A2 (iii)): a clean merge passes; an unmapped returned term, a mapped term nobody returned, a concept with no definition and a sources mismatch each fail; the counts are printed.
  T5  THE RUN: exit 0 on clean input, 1 on a failing row, 3 on STOP (b) (more than 1 returned quote in 10 failing; exactly 1 in 10 does not stop), 2 on a bad file; the three lists are written; two runs are
      byte-equal; the source files have the same sha256 before and after.
  T6  PLANTS (A2 (vi)), each run once beside the clean run of the same check: PLANT 1 a defining sentence changed by one word reds the quote check; PLANT 2 a banned seat word put into a definition reds the
      word check; PLANT 3 a concept row with its sources column emptied reds the sources check.
  T7  THE REAL DATA: the real banned list and the real lexicon load; a real line of the real lexicon passes at its own line and fails three lines off.

The binding read of this module in tests/suite_classes.py is the tool's path: tools/terms/define_check.py.
"""
import ast
import hashlib
import importlib.util
import os
import re
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TOOL = os.path.join(REPO, "tools", "terms", "define_check.py")                      # tools/terms/define_check.py
WORDS = os.path.join(REPO, "tools", "refound", "owner_words.tsv")
LEXICON = os.path.join(REPO, "planning", "method", "OWNER-LEXICON-2026-10-24.md")
RETIRED = ("ce" + "ll", "gov" + "-" + "os", "gov" + "os", "gov" + "_" + "os")          # the retired working names, built from parts: the rename word gate reads literals

SCRATCH = []


def scratch_dir():
    d = tempfile.mkdtemp(prefix="awigos-define-test-")
    SCRATCH.append(d)
    return d


def tearDownModule():
    for d in SCRATCH:
        shutil.rmtree(d, ignore_errors=True)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def banned_words():
    out = []
    with open(WORDS, encoding="utf-8") as fh:
        for ln in fh:
            if ln.strip() and not ln.startswith("#"):
                out.append(ln.split("\t")[0].strip())
    return out


# A crafted source file. Line numbers matter: the defining sentences sit on the lines the rows name.
SRC_A = "\n".join([
    "# A crafted paper",                                                                  # 1
    "",                                                                                   # 2
    "Some words that define nothing at all here.",                                       # 3
    "A record is the list of rows that nobody edits after the write.",                 # 4
    "",                                                                                   # 5
    "A hash is the short value that changes",                                           # 6
    "when one byte of the file changes.",                                               # 7
    "",                                                                                   # 8
    "More filler text about other matters to keep the lines apart.",                   # 9
    "Another filler line that says nothing about terms.",                               # 10
    "The test   proves   the claim by command.",                                         # 11
    "A far line.",                                                                       # 12
    "",
])
SRC_B = "\n".join([
    "# Second crafted paper",                                                            # 1
    "",                                                                                   # 2
    "The box is the sealed image that holds the whole system.",                          # 3
    "A box is also the case that holds the printed paper.",                              # 4
    "A test is the pass over the whole system by the lab.",                              # 5
    "",
])
RET_A = [
    ("design/a.md", "record", "4", "A record is the list of rows that nobody edits after the write.", ""),
    ("design/a.md", "hash", "6", "A hash is the short value that changes when one byte of the file changes.", "digest"),
    ("design/a.md", "test", "11", "The test proves the claim by command.", ""),
]
RET_B = [("design/b.md", "box", "3", "The box is the sealed image that holds the whole system.", "")]
DEFS = [
    # concept_id, base, kind, definition, quote, file, line, sources, aliases, note
    ("record", "record", "CONCEPT", "The record is the list of rows. Nobody edits a row after the write.", RET_A[0][3], "design/a.md", "4", "design/a.md", "", ""),
    ("hash", "hash", "CONCEPT", "A hash is a short value. It changes when one byte of the file changes.", RET_A[1][3], "design/a.md", "6", "design/a.md", "", ""),
    ("test", "test", "CONCEPT", "A test proves one claim by a command.", RET_A[2][3], "design/a.md", "11", "design/a.md", "", ""),
    ("box", "box", "CONCEPT", "The box is the sealed image that holds the whole system.", RET_B[0][3], "design/b.md", "3", "design/b.md", "", ""),
]
MERGE = [(f, t, t, t) for (f, t, _, _, _) in RET_A + RET_B]
DEF_HEAD = "concept_id\tbase\tkind\tdefinition\tquote\tfile\tline\tsources\taliases\tnote"
RET_HEAD = "file\tterm\tline\tsentence\taliases"
MERGE_HEAD = "file\tterm\tbase\tconcept_id"


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def tsv(head, rows):
    return head + "\n" + "\n".join("\t".join(r) for r in rows) + "\n"


def fixture(defs=None, rets=None, merge=None, src_a=SRC_A):
    """-> dict of paths. A root with two crafted papers, the returns, the definitions and the merge."""
    root = scratch_dir()
    write(os.path.join(root, "design", "a.md"), src_a)
    write(os.path.join(root, "design", "b.md"), SRC_B)
    rets = RET_A + RET_B if rets is None else rets
    write(os.path.join(root, "r1.tsv"), tsv(RET_HEAD, [r for r in rets if r[0] == "design/a.md"]))
    write(os.path.join(root, "r2.tsv"), tsv(RET_HEAD, [r for r in rets if r[0] == "design/b.md"]))
    write(os.path.join(root, "defs.tsv"), tsv(DEF_HEAD, DEFS if defs is None else defs))
    write(os.path.join(root, "merge.tsv"), tsv(MERGE_HEAD, MERGE if merge is None else merge))
    return {"root": root, "r": [os.path.join(root, "r1.tsv"), os.path.join(root, "r2.tsv")], "defs": os.path.join(root, "defs.tsv"),
            "merge": os.path.join(root, "merge.tsv"), "a": os.path.join(root, "design", "a.md"), "b": os.path.join(root, "design", "b.md")}


def go(mod, fx, **kw):
    return mod.run(fx["r"], fx["root"], WORDS, LEXICON, kw.get("defs", fx["defs"]), kw.get("merge", fx["merge"]))


class TestStatic(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(TOOL, encoding="utf-8") as f:
            cls.src = f.read()
        cls.tree = ast.parse(cls.src)

    def test_header_and_standard_library_only(self):
        self.assertTrue(self.src.startswith("#!/usr/bin/env python3\n# Awig OS provenance"))
        self.assertIn("NON-GOAL: no offensive capability", self.src.split("\n")[1])
        mods = set()
        for n in ast.walk(self.tree):
            if isinstance(n, ast.Import):
                mods.update(a.name.split(".")[0] for a in n.names)
            elif isinstance(n, ast.ImportFrom) and n.module:
                mods.add(n.module.split(".")[0])
        self.assertEqual(sorted(mods), ["argparse", "bisect", "os", "re", "sys"])
        for banned in ("socket", "urllib", "http", "requests", "subprocess", "anthropic", "ssl"):
            self.assertNotIn(banned, mods)

    def test_the_only_open_for_writing_is_in_write_lists(self):
        writers = []
        for fn in [n for n in ast.walk(self.tree) if isinstance(n, ast.FunctionDef)]:
            for c in ast.walk(fn):
                if isinstance(c, ast.Call) and isinstance(c.func, ast.Name) and c.func.id == "open":
                    mode = None
                    if len(c.args) > 1 and isinstance(c.args[1], ast.Constant):
                        mode = c.args[1].value
                    for kw in c.keywords:
                        if kw.arg == "mode" and isinstance(kw.value, ast.Constant):
                            mode = kw.value.value
                    if mode and any(ch in str(mode) for ch in "wax+"):
                        writers.append(fn.name)
        self.assertEqual(sorted(set(writers)), ["write_lists"])

    def test_the_tool_holds_no_banned_seat_word_outside_quotes_and_not_the_retired_name(self):
        banned = banned_words()
        self.assertTrue(len(banned) > 10)
        t = re.sub(r"`[^`]*`", " ", self.src)
        t = re.sub(r'"[^"\n]*"', " ", t)
        for b in banned:
            m = re.search(r"(?<![A-Za-z0-9-])" + re.escape(b) + r"(?![A-Za-z0-9-])", t, re.I)
            self.assertIsNone(m, "define_check.py holds the banned seat word %r outside quotes" % b)
        for r in RETIRED:
            self.assertIsNone(re.search(r"(?<![a-z])" + re.escape(r) + r"s?(?![a-z])", self.src.lower()), "define_check.py holds the retired name %r" % r)


class TestQuote(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = load(TOOL, "define_check_quote")
        cls.root = scratch_dir()
        write(os.path.join(cls.root, "design", "a.md"), SRC_A)
        cls.sources = cls.mod.Sources(cls.root)
        cls.src, _ = cls.sources.get("design/a.md")

    def v(self, quote, line):
        return self.mod.quote_verdict(self.src, quote, line)

    def test_exact_sentence_at_its_line_passes(self):
        self.assertEqual(self.v("A record is the list of rows that nobody edits after the write.", 4), "")

    def test_a_part_of_a_line_passes(self):
        self.assertEqual(self.v("the list of rows that nobody edits", "4"), "")

    def test_white_space_folds(self):
        self.assertEqual(self.v("The test proves the claim by command.", 11), "")
        self.assertEqual(self.v("The   test\tproves the claim   by command.", 11), "")

    def test_a_sentence_over_two_lines_passes_at_its_first_line(self):
        q = "A hash is the short value that changes when one byte of the file changes."
        self.assertEqual(self.v(q, 6), "")
        self.assertEqual(self.v(q, 7), "")

    def test_two_lines_off_passes_and_three_lines_off_fails(self):
        q = "A record is the list of rows that nobody edits after the write."
        self.assertEqual(self.v(q, 2), "")
        self.assertEqual(self.v(q, 6), "")
        self.assertEqual(self.v(q, 1), "QUOTE-WRONG-LINE")
        self.assertEqual(self.v(q, 7), "QUOTE-WRONG-LINE")

    def test_one_word_changed_fails(self):
        self.assertEqual(self.v("A record is the list of rows that nobody edits after the read.", 4), "QUOTE-NOT-IN-FILE")
        self.assertEqual(self.v("A record is the list of rows that anybody edits after the write.", 4), "QUOTE-NOT-IN-FILE")

    def test_the_quote_is_not_trimmed_into_a_match(self):
        self.assertEqual(self.v("a record is the list of rows that nobody edits after the write.", 4), "QUOTE-NOT-IN-FILE")          # case is not folded

    def test_empty_short_and_lineless_quotes_fail(self):
        self.assertEqual(self.v("", 4), "QUOTE-EMPTY")
        self.assertEqual(self.v("   ", 4), "QUOTE-EMPTY")
        self.assertEqual(self.v("A record", 4), "QUOTE-SHORT")
        self.assertEqual(self.v("A record is the list", "four"), "LINE-NOT-A-NUMBER")
        self.assertEqual(self.v("A record is the list", ""), "LINE-NOT-A-NUMBER")

    def test_a_missing_file_and_a_path_outside_the_root_fail(self):
        self.assertEqual(self.sources.get("design/none.md"), (None, "FILE-MISSING"))
        self.assertEqual(self.sources.get("../outside.md"), (None, "FILE-OUTSIDE-ROOT"))
        self.assertEqual(self.sources.get("/etc/hostname"), (None, "FILE-OUTSIDE-ROOT"))


class TestWordRules(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = load(TOOL, "define_check_words")
        cls.banned = cls.mod.load_banned(WORDS)
        cls.his = cls.mod.load_his_words(LEXICON)

    def rows(self, definition, sources="design/a.md", kind="CONCEPT"):
        row = {"concept_id": "x", "base": "x", "kind": kind, "definition": definition, "quote": RET_A[0][3], "file": "design/a.md", "line": "4", "sources": sources, "aliases": "", "note": ""}
        root = scratch_dir()
        write(os.path.join(root, "design", "a.md"), SRC_A)
        ret = [dict(zip(("file", "term", "line", "sentence", "aliases"), RET_A[0]))]
        return self.mod.check_definitions([row], ret, self.mod.Sources(root), self.banned, self.his)[0]

    def test_twenty_five_words_pass_and_twenty_six_fail(self):
        self.assertEqual(self.rows(" ".join(["word"] * 25))[1], [])
        self.assertEqual(self.rows(" ".join(["word"] * 26))[1], ["TOO-LONG"])
        self.assertEqual(self.rows(" ".join(["word"] * 25))[3], 25)

    def test_an_empty_definition_fails(self):
        self.assertEqual(self.rows("  ")[1], ["EMPTY-DEFINITION"])

    def test_a_banned_seat_word_fails_whole_words_only(self):
        real = [b for b in self.banned if b.islower() and " " not in b][0]
        self.assertEqual(self.rows("A plain %s here." % real)[1], ["BANNED:" + real])
        self.assertEqual(self.rows("A plain %s here." % real.upper())[1], ["BANNED:" + real])           # lower-case words match in any case
        self.assertEqual(self.rows("A plain %sx here." % real)[1], [])                                    # not a whole word

    def test_a_capitals_only_banned_word_matches_only_in_capitals(self):
        caps = [b for b in self.banned if b == b.upper() and b.isalpha()][0]
        self.assertEqual(self.rows("It is %s now." % caps)[1], ["BANNED:" + caps])
        self.assertEqual(self.rows("It is %s now." % caps.lower())[1], [])

    def test_a_banned_phrase_fails(self):
        phrase = [b for b in self.banned if " " in b][0]
        self.assertIn("BANNED:" + phrase, self.rows("It is a %s here." % phrase)[1])

    def test_a_stop_list_ing_word_and_a_progressive_fail(self):
        self.assertEqual(self.rows("It holds rows including the last one.")[1], ["ING:including"])
        self.assertEqual(self.rows("The tool is running now.")[1], ["ING:running"])
        self.assertEqual(self.rows("The tool is standing there.")[1], ["ING:is standing"])
        self.assertEqual(self.rows("The check is done by naming each row.")[1], ["ING:naming"])

    def test_one_of_his_words_ending_in_ing_is_exempt_and_a_plain_word_passes(self):
        self.assertIn("boxing", self.his)
        self.assertEqual(self.rows("Boxing is the test of the whole image.")[1], [])
        self.assertEqual(self.rows("A thing that nothing changes.")[1], [])

    def test_another_ing_word_is_a_warning_and_not_a_fail(self):
        r, why, warn, n = self.rows("It stays standing near the wall.")
        self.assertEqual(why, [])
        self.assertEqual(warn, ["standing"])

    def test_sources_rules(self):
        self.assertEqual(self.rows("A plain line.", sources="")[1], ["NO-SOURCE"])
        self.assertIn("QUOTE-FILE-NOT-IN-SOURCES", self.rows("A plain line.", sources="design/b.md")[1])
        self.assertIn("SOURCE-MISSING:design/none.md", self.rows("A plain line.", sources="design/a.md;design/none.md")[1])
        self.assertEqual(self.rows("A plain line.", sources="design/a.md")[1], [])

    def test_kinds(self):
        self.assertEqual(self.rows("A plain line.", kind="MAYBE")[1], ["BAD-KIND"])
        self.assertEqual(self.rows("A plain line.", kind="CONFLICT")[1], ["CONFLICT-ONE-ROW"])
        self.assertEqual(self.rows("A plain line.", kind="HOMONYM")[1], ["HOMONYM-NO-SIBLING"])


class TestMerge(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = load(TOOL, "define_check_merge")

    def test_a_clean_run_passes_with_counts(self):
        fx = fixture()
        res = go(self.mod, fx)
        self.assertEqual(res["merge_problems"], [])
        self.assertFalse(self.mod.failed(res))
        self.assertEqual(res["merge_counts"]["concept ids"], 4)
        self.assertEqual(res["merge_counts"]["returned rows"], 4)

    def test_a_returned_term_with_no_mapping_fails(self):
        fx = fixture(merge=MERGE[:-1])
        res = go(self.mod, fx)
        self.assertTrue(any(p.startswith("MERGE-MISSING") for p in res["merge_problems"]))
        self.assertTrue(any(p.startswith("DEFINED-WITHOUT-MERGE") for p in res["merge_problems"]))
        self.assertTrue(self.mod.failed(res))

    def test_a_mapped_term_nobody_returned_fails(self):
        fx = fixture(merge=MERGE + [("design/a.md", "ghost", "ghost", "ghost")])
        res = go(self.mod, fx)
        self.assertTrue(any(p.startswith("MERGE-NOT-RETURNED") for p in res["merge_problems"]))
        self.assertTrue(any(p.startswith("MERGED-WITHOUT-DEFINITION") for p in res["merge_problems"]))

    def test_a_sources_mismatch_fails(self):
        defs = [list(d) for d in DEFS]
        defs[0][7] = "design/a.md;design/b.md"
        fx = fixture(defs=[tuple(d) for d in defs])
        res = go(self.mod, fx)
        self.assertTrue(any(p.startswith("SOURCES-MISMATCH: record") for p in res["merge_problems"]))

    def test_a_quote_no_agent_returned_fails(self):
        defs = [list(d) for d in DEFS]
        defs[3][4] = "The box is the sealed image that holds the whole system"        # a true sub-sentence of the file, but not a returned row
        fx = fixture(defs=[tuple(d) for d in defs])
        res = go(self.mod, fx)
        self.assertIn("QUOTE-NOT-IN-RETURNS", res["definitions"][3][1])

    def test_a_split_and_a_conflict_are_counted(self):
        # 'box' returned twice by one file with two meanings -> HOMONYM box#1, box#2 (one extra id) ; 'test' defined by two files -> CONFLICT (one concept, two rows)
        rets = RET_A + RET_B + [("design/b.md", "box", "4", "A box is also the case that holds the printed paper.", ""),
                                ("design/b.md", "test", "5", "A test is the pass over the whole system by the lab.", "")]
        defs = [DEFS[0], DEFS[1],
                ("test", "test", "CONFLICT", "A test proves one claim by a command.", RET_A[2][3], "design/a.md", "11", "design/a.md", "", ""),
                ("test", "test", "CONFLICT", "A test is the pass over the whole system by the lab.", rets[5][3], "design/b.md", "5", "design/b.md", "", ""),
                ("box#1", "box", "HOMONYM", "The box is the sealed image of the whole system.", RET_B[0][3], "design/b.md", "3", "design/b.md", "", ""),
                ("box#2", "box", "HOMONYM", "A box is the case that holds the printed paper.", rets[4][3], "design/b.md", "4", "design/b.md", "", "")]
        merge = [("design/a.md", "record", "record", "record"), ("design/a.md", "hash", "hash", "hash"), ("design/a.md", "test", "test", "test"),
                 ("design/b.md", "box", "box", "box#1"), ("design/b.md", "box", "box", "box#2"), ("design/b.md", "test", "test", "test")]
        fx = fixture(defs=defs, rets=rets, merge=merge)
        res = go(self.mod, fx)
        self.assertEqual(res["merge_problems"], [])
        self.assertEqual([x[1] for x in res["definitions"]], [[]] * 6)
        self.assertEqual(res["merge_counts"]["extra ids made by splits"], 1)
        self.assertEqual(res["merge_counts"]["concept ids"], 5)
        self.assertEqual(res["merge_counts"]["distinct base forms in the definitions"], 4)
        # a returned term mapped fewer times than returned is caught
        bad = fixture(defs=defs, rets=rets, merge=merge[:3] + merge[3:4] + merge[5:])
        self.assertTrue(any(p.startswith("MERGE-COUNT: design/b.md | box") for p in go(self.mod, bad)["merge_problems"]))


    def test_a_nodef_row_needs_no_definition_and_is_not_a_concept(self):
        rets = RET_A + RET_B + [("design/b.md", "case", "4", "A box is also the case that holds the printed paper.", "")]
        merge = MERGE + [("design/b.md", "case", "case", "NODEF:case")]
        res = go(self.mod, fixture(rets=rets, merge=merge))
        self.assertEqual(res["merge_problems"], [])
        self.assertEqual(res["merge_counts"]["concept ids"], 4)
        # the same row mapped to an ordinary id that has no definition is caught
        bad = go(self.mod, fixture(rets=rets, merge=MERGE + [("design/b.md", "case", "case", "case")]))
        self.assertTrue(any(p.startswith("MERGED-WITHOUT-DEFINITION: case") for p in bad["merge_problems"]))


class TestRun(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = load(TOOL, "define_check_run")

    def cli(self, fx, extra=()):
        argv = ["--returns"] + fx["r"] + ["--definitions", fx["defs"], "--merge", fx["merge"], "--root", fx["root"], "--words", WORDS, "--lexicon", LEXICON] + list(extra)
        return self.mod.main(argv)

    def test_exit_zero_on_clean_input_and_the_three_lists_are_written(self):
        fx = fixture()
        out = os.path.join(fx["root"], "out")
        self.assertEqual(self.cli(fx, ["--out", out]), 0)
        self.assertEqual(sorted(os.listdir(out)), ["CHECK-DEFINITIONS.tsv", "CHECK-RETURNS.tsv", "CHECK.txt"])
        with open(os.path.join(out, "CHECK.txt"), encoding="utf-8") as f:
            self.assertTrue(f.read().rstrip().endswith("VERDICT: PASS"))

    def test_two_runs_are_byte_equal_and_the_sources_do_not_change(self):
        fx = fixture()
        before = [sha(fx["a"]), sha(fx["b"])]
        o1, o2 = os.path.join(fx["root"], "o1"), os.path.join(fx["root"], "o2")
        self.cli(fx, ["--out", o1])
        self.cli(fx, ["--out", o2])
        for name in os.listdir(o1):
            self.assertEqual(sha(os.path.join(o1, name)), sha(os.path.join(o2, name)))
        self.assertEqual(before, [sha(fx["a"]), sha(fx["b"])])

    def test_exit_one_on_a_failing_definition_row(self):
        defs = [list(d) for d in DEFS]
        defs[1][3] = " ".join(["word"] * 30)
        fx = fixture(defs=[tuple(d) for d in defs])
        self.assertEqual(self.cli(fx), 1)

    def test_stop_b_is_more_than_one_in_ten(self):
        # ten returned rows, one wrong: 1 in 10 is not 'more than 1 in 10' -> exit 1 (a failing row), not 3 ; two wrong -> 3
        rows = [("design/a.md", "t%d" % i, "4", "A record is the list of rows that nobody edits after the write.", "") for i in range(10)]
        good = fixture(rets=rows, defs=[], merge=[])
        bad1 = [list(r) for r in rows]
        bad1[0][3] = "A record is the list of rows that nobody edits after the read."
        fx1 = fixture(rets=[tuple(r) for r in bad1], defs=[], merge=[])
        argv = lambda fx: ["--returns"] + fx["r"] + ["--root", fx["root"]]
        self.assertEqual(self.mod.main(argv(good)), 0)
        self.assertEqual(self.mod.main(argv(fx1)), 1)
        bad2 = [list(r) for r in bad1]
        bad2[1][3] = "A record is the list of rows that nobody edits after the read."
        fx2 = fixture(rets=[tuple(r) for r in bad2], defs=[], merge=[])
        self.assertEqual(self.mod.main(argv(fx2)), 3)
        res = self.mod.run(fx2["r"], fx2["root"], WORDS, LEXICON)
        self.assertTrue(res["stop_b"])
        self.assertIn("STOP (b)", self.mod.summary(res))
        self.assertFalse(self.mod.run(fx1["r"], fx1["root"], WORDS, LEXICON)["stop_b"])

    def test_exit_two_on_a_bad_file(self):
        fx = fixture()
        write(os.path.join(fx["root"], "bad.tsv"), "wrong\theader\nx\ty\n")
        self.assertEqual(self.mod.main(["--returns", os.path.join(fx["root"], "bad.tsv"), "--root", fx["root"]]), 2)
        self.assertEqual(self.mod.main(["--returns", os.path.join(fx["root"], "none.tsv"), "--root", fx["root"]]), 2)
        self.assertEqual(self.mod.main(["--returns", fx["r"][0], "--merge", fx["merge"], "--root", fx["root"]]), 2)


class TestPlants(unittest.TestCase):
    """Each plant is run once beside the clean run of the same check, and must change the outcome."""

    @classmethod
    def setUpClass(cls):
        cls.mod = load(TOOL, "define_check_plants")

    def test_plant_1_a_sentence_changed_by_one_word_reds_the_quote_check(self):
        clean = go(self.mod, fixture())
        self.assertEqual([w for _, w in clean["returns"]], [[], [], [], []])
        rets = list(RET_A + RET_B)
        rets[2] = rets[2][:3] + ("The test proves the claim by commands.",) + rets[2][4:]
        planted = go(self.mod, fixture(rets=rets))
        self.assertEqual(planted["returns"][2][1], ["QUOTE-NOT-IN-FILE"])
        self.assertTrue(self.mod.failed(planted))

    def test_plant_2_a_banned_seat_word_in_a_definition_reds_the_word_check(self):
        word = [b for b in banned_words() if b.islower() and " " not in b][0]
        clean = go(self.mod, fixture())
        self.assertEqual([x[1] for x in clean["definitions"]], [[], [], [], []])
        defs = [list(d) for d in DEFS]
        defs[0][3] = defs[0][3] + " Also a " + word + "."
        planted = go(self.mod, fixture(defs=[tuple(d) for d in defs]))
        self.assertEqual(planted["definitions"][0][1], ["BANNED:" + word])
        self.assertTrue(self.mod.failed(planted))

    def test_plant_3_a_concept_with_its_sources_emptied_reds_the_sources_check(self):
        defs = [list(d) for d in DEFS]
        defs[3][7] = ""
        planted = go(self.mod, fixture(defs=[tuple(d) for d in defs]))
        self.assertIn("NO-SOURCE", planted["definitions"][3][1])
        self.assertTrue(any(p.startswith("SOURCES-MISMATCH: box") for p in planted["merge_problems"]))
        self.assertTrue(self.mod.failed(planted))


class TestRealData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = load(TOOL, "define_check_real")

    def test_the_real_lists_load(self):
        banned = self.mod.load_banned(WORDS)
        self.assertTrue(len(banned) >= 15)
        his = self.mod.load_his_words(LEXICON)
        for w in ("record", "row", "boxing", "wiring", "rename"):
            self.assertIn(w, his)
        self.assertNotIn("his", his)

    def test_a_real_line_of_the_real_lexicon_passes_at_its_line_and_fails_three_lines_off(self):
        with open(LEXICON, encoding="utf-8") as f:
            lines = f.read().split("\n")
        # an independent pick: the first line of ten or more words that holds no table bar and appears once in the file
        pick = None
        for i, ln in enumerate(lines, 1):
            if len(ln.split()) >= 10 and "|" not in ln and sum(1 for x in lines if x == ln) == 1:
                pick = (i, ln.strip())
                break
        self.assertIsNotNone(pick)
        src, why = self.mod.Sources(REPO).get("planning/method/OWNER-LEXICON-2026-10-24.md")
        self.assertEqual(why, "")
        self.assertEqual(self.mod.quote_verdict(src, pick[1], pick[0]), "")
        self.assertEqual(self.mod.quote_verdict(src, pick[1], pick[0] + 3), "QUOTE-WRONG-LINE")
        self.assertEqual(self.mod.quote_verdict(src, pick[1].replace(pick[1].split()[3], "zzqx", 1), pick[0]), "QUOTE-NOT-IN-FILE")


if __name__ == "__main__":
    unittest.main()
