# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tests · OS-architecture vocabulary (tests for a read-only driver that lists every name the rule-table chain founds and splits it into the owner's words, the old record's own words and the names the chain made, and for the part of the table tool that writes the output side of each operation as a class-membership row). NON-GOAL: no offensive capability — these tests build and read. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-REFOUND-LX1 - THE NAMES THE TABLE CHAIN FOUNDS ARE READ AGAINST THE OWNER'S WORDS, AND THE WORD THE OWNER DOES NOT USE LEAVES THE NAMES THE CHAIN INVENTS
(tools/refound/names_audit.py, tools/refound/table_gen.py: T4B's class constant and the flag --lx1).

Host only; the tools and the data they read are tree files. Archi's rulings :8424, :8426 and :8548, mtr's reading :8545, the brief constants of planning/method/AWIG-REFOUND-LX1-AND-S6-BRIEF-CONSTANTS-COLLECTED-2026-10-27.md,
and the plan of planning/exec/AWIG-REFOUND-LX1-... Every probe of the unit lands here as a check that can fail:

  L0  STATIC: both tools carry the header; the audit imports only the standard library, opens a file for writing in main alone and refuses an output path under src/; the constants are the rulings; the part sits after
      PART SIX and its text holds the retired word only through the two constants; the flag goes alone and refuses a missing TABLE-2 and a check run.
  L1  THE AUDIT, SYNTHETIC: the lexicon reader (the gradings section and the row with no quote set aside), the word match (all the words of one phrase, side by side, two phrases marked), the CARRIED rule (every
      segment exactly a key or a string of the old record), INVENTED with and without a sentence, a sentence that holds a banned seat word, a ruled rename, coverage (every name in exactly one group), the ledger text.
  L2  THE AUDIT, ON THE REAL RUNS (the names run and the LX1 run only): every name in exactly one group; the groups sum; the rename; the invented list; the ledger holds no banned seat word outside quotes and the
      retired word only masked; the filed table of planning/method/AWIG-NAMES-AGAINST-HIS-WORDS.md reads as the audit reads it.
  L3  THE OUTPUT SIDE PART: R3474 to R3572, one line per operation, each holds on exactly its operation; two class-membership rows per operation, the input side T4B's and the output side this part's, to class:structured, the
      side beside the geometry word; the inverse gives S; the letter U is born as unstructured; a value that is neither is held; the checks on the real run; two runs byte-equal; the pack unchanged.
  L4  NOTHING ELSE MOVES (A2 (iii)): T4B's part under the old constants against the new, equal once the two declared substitutions are applied.
  L5  PLANTS, each run once: PLANT 1 a name left unclassified, PLANT 2 a rename applied to a name nobody ruled, PLANT 3 one operation left with a single membership row, PLANT 4 a banned seat word in the table for
      him; and further: a sentence with a banned word, the output row before the input row, a founded name that holds the retired word and is not carried.
"""
import collections
import contextlib
import copy
import hashlib
import importlib.util
import io
import itertools
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

import driver_runs as DR          # NOTE[TW1C] the input pins are read from tests/baselines/INPUT-PINS.tsv

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TOOL = os.path.join(REPO, "tools", "refound", "table_gen.py")
AUDIT = os.path.join(REPO, "tools", "refound", "names_audit.py")      # tools/refound/names_audit.py
LEXICON = os.path.join(REPO, "planning", "method", "OWNER-LEXICON-2026-10-24.md")
WORDS = os.path.join(REPO, "tools", "refound", "owner_words.tsv")
LEDGER = os.path.join(REPO, "planning", "method", "AWIG-NAMES-AGAINST-HIS-WORDS.md")
PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
EVID = os.path.join(REPO, "planning", "evidence")
C1 = os.path.join(EVID, "AWIG-REFOUND-C1-THE-CALL-CENSUS-THE-PAYLOAD-FIELD-CENSUS-AND-THE-PILOT-FIT-SPIKE")
Q4 = os.path.join(C1, "Q4.txt")
PATHS = os.path.join(C1, "commands", "q4-paths.tsv")
Q3 = os.path.join(C1, "commands", "q3-table.tsv")
OVERRIDES = os.path.join(REPO, "tools", "refound", "papers_overrides.tsv")
APPENDIX = os.path.join(REPO, "planning", "method", "AWIG-REFOUND-PAPER-ONE-APPENDIX-A-VERSION-2.md")
C4 = [os.path.join(EVID, d) for d in os.listdir(EVID) if d.startswith("AWIG-REFOUND-C4-")][0]
TABLE2 = os.path.join(C4, "TABLE-2-DECIDES-NOTHING.tsv")
HELD = os.path.join(os.path.expanduser("~"), "gov" + "-lab", "gov" + "os-w4", "rec.jsonl")      # built from parts: the rename word gate reads literals
W = "ce" + "ll"                                                              # the retired word, built from parts
PACK_SHA = DR.pin("PACK_SHA")
OLD_CLASS = "class:" + W + ":S"
NEW_CLASS = "class:structured"


def AG(group):
    """The committed figure of the names audit's groups (configuration lx1-names-audit of the baseline): the count of names, or the names of one group."""
    return DR.figure_int("lx1-names-audit", "audit-groups", group)


def AU(name):
    """The committed figure of the audit's uses column for one name."""
    return DR.figure_int("lx1-names-audit", "audit-uses", name)


EXPECT = {"first_id": int(DR.pin("LX1_FIRST_ID"))}          # the pin only: the last id, the lines and the operations are read from the plan and the pack, never typed

SCRATCH = []
_N = itertools.count(1)


def scratch_dir():
    d = tempfile.mkdtemp(prefix="awigos-lx1-test-")
    SCRATCH.append(d)
    return d


def tearDownModule():
    for d in SCRATCH:
        shutil.rmtree(d, ignore_errors=True)


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def read(path):
    with open(path, "rb") as fh:
        return fh.read()


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(data if isinstance(data, bytes) else data.encode("utf-8"))


def load(path, tag):
    spec = importlib.util.spec_from_file_location("lx1_%s_under_test_%d" % (tag, next(_N)), path)
    mod = importlib.util.module_from_spec(spec)
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = keep
    return mod


TG = load(TOOL, "table_gen")
KL1_OWN = (TG.KL1_RULING, TG.KL1_RECORD_RULING, TG.KR1_RULING)          # the rulings of the kinds themselves, taken by name from the table tool: a line of another ruling is no line of a kind this module orders
NA = load(AUDIT, "names_audit")
STATE = {}
COMMON = ["--q4", Q4, "--paths", PATHS, "--q3", Q3, "--overrides", OVERRIDES, "--inventory", PATHS, "--table2", TABLE2, "--appendix", APPENDIX, "--apply-check-rulings"]


def cli(pack, out, flags):
    r = subprocess.run([sys.executable, "-I", TOOL, "--pack", pack] + COMMON + ["--out", out] + flags + ["--run"], capture_output=True, timeout=1200,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    return r.returncode, r.stdout.decode("utf-8", "replace")


def setUpModule():
    d = scratch_dir()
    copy_path = os.path.join(d, "pack-copy.json")
    shutil.copyfile(PACK, copy_path)
    assert sha(copy_path) == PACK_SHA, "the scratch copy is not the founding pack"
    STATE.update(dir=d, copy=copy_path)
    STATE["doc"] = TG.translate.load_pack_bytes(read(copy_path))
    STATE["lx1_exit"], STATE["lx1_out"] = cli(copy_path, os.path.join(d, "lx1"), ["--lx1"])
    STATE["names_exit"], STATE["names_out"] = cli(copy_path, os.path.join(d, "names"), ["--opkeys", "--o1", "--i1", "--b1", "--r1", "--r2", "--g1", "--names"])
    L = os.path.join(d, "lx1")
    STATE["lx1_dir"], STATE["names_dir"] = L, os.path.join(d, "names")
    STATE["lx1_table"] = read(os.path.join(L, "TABLE.txt")).decode("utf-8")
    STATE["out"] = TG.translate.load_pack_bytes(read(os.path.join(L, "run1", "pack-out.json")))
    STATE["prev"] = TG.translate.load_pack_bytes(read(os.path.join(L, "g1-prev", "run-to-g1", "pack-out.json")))
    STATE["trail"] = [json.loads(x) for x in read(os.path.join(L, "run1", "trail.jsonl")).decode("utf-8").split("\n") if x.strip()]
    app_rows, _c = TG.read_appendix(APPENDIX)
    STATE["app_rows"] = app_rows
    STATE["plan"] = TG.lx1_plan(STATE["doc"], STATE["prev"], app_rows, EXPECT["first_id"])
    sources = [copy_path]
    if os.path.isfile(HELD):
        h = os.path.join(d, "held-copy.jsonl")
        shutil.copyfile(HELD, h)
        sources.append(h)
    STATE["sources"] = sources
    runs = [NA.read_run("names", STATE["names_dir"]), NA.read_run("lx1", L)]
    STATE["runs"] = runs
    STATE["audit"] = NA.audit(runs, LEXICON, WORDS, sources, None, [(OLD_CLASS, NEW_CLASS, ":8424 and :8548 (3)")])


def rows_of(doc):
    return TG.all_rows(doc)


class TestL0Static(unittest.TestCase):
    def test_both_tools_carry_the_header_and_the_audit_is_standard_library_only(self):
        for p in (AUDIT, TOOL):
            first = " ".join(read(p).decode("utf-8").split("\n")[:6])
            self.assertTrue("Awig OS provenance" in first and "NON-GOAL" in first, p)
        import ast
        tree = ast.parse(read(AUDIT).decode("utf-8"))
        mods = set()
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                mods.update(a.name.split(".")[0] for a in n.names)
            if isinstance(n, ast.ImportFrom):
                mods.add((n.module or "").split(".")[0])
        self.assertEqual(sorted(mods), ["argparse", "collections", "json", "os", "re", "sys"])

    def test_the_audit_opens_a_file_for_writing_only_in_main(self):
        import ast
        tree = ast.parse(read(AUDIT).decode("utf-8"))
        bad = []
        for fn in [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]:
            for c in ast.walk(fn):
                if isinstance(c, ast.Call) and getattr(c.func, "id", "") == "open" and len(c.args) > 1 and isinstance(c.args[1], ast.Constant) and "w" in str(c.args[1].value):
                    if fn.name != "main":
                        bad.append(fn.name)
        self.assertEqual(bad, [])

    def test_it_refuses_an_output_path_under_src_and_a_missing_run(self):
        d = scratch_dir()
        for out in (os.path.join(REPO, "src", "awigos", "x-ledger.md"),):
            code = NA.main(["--run", "a=" + d, "--lexicon", LEXICON, "--words", WORDS, "--source", STATE["copy"], "--out-ledger", out])
            self.assertEqual(code, 2)
            self.assertFalse(os.path.exists(out))
        self.assertEqual(NA.main(["--run", "a=" + d, "--lexicon", LEXICON, "--words", WORDS, "--source", STATE["copy"], "--out-ledger", os.path.join(d, "l.md")]), 2)

    def test_the_constants_are_the_rulings(self):
        self.assertEqual((TG.CELL_CLASS, TG.SIDE_WORD, TG.SIDE_KEY, TG.SIDE_INPUT, TG.SIDE_OUTPUT), ("class:", {"S": "structured", "U": "unstructured"}, "side", "input", "output"))
        self.assertEqual((TG.LX1_AFTER_IW1, TG.IW1_AFTER_KY1, TG.KY1_AFTER_V1, TG.V1_AFTER_H1), tuple(int(DR.pin(n)) for n in ("LX1_AFTER_IW1", "IW1_AFTER_KY1", "KY1_AFTER_V1", "V1_AFTER_H1")))
        self.assertEqual((TG.side_class("S"), TG.side_class("U")), (NEW_CLASS, "class:unstructured"))
        self.assertEqual(TG.side_letter(NEW_CLASS, NEW_CLASS), "S")
        self.assertEqual(TG.side_letter(NEW_CLASS, "class:unstructured"), "U")
        self.assertEqual(TG.side_letter("class:unstructured", NEW_CLASS), "U")
        self.assertEqual(TG.side_letter("class:unstructured", "class:unstructured"), "U")

    def test_the_part_text_holds_the_retired_word_only_through_the_two_constants(self):
        src = read(TOOL).decode("utf-8")
        a = src.index("PART SEVEN (AWIG-REFOUND-LX1)")
        b = src.index("end of PART SEVEN")
        part = src[a:b]
        self.assertIsNone(re.search(W, re.sub(r"CELL_CLASS|CELL_KEY", "", part), re.I))
        a2 = src.index("THE OUTPUT SIDE PLAN (AWIG-REFOUND-LX1)")
        self.assertIsNone(re.search(W, src[a2:src.index('"""\nimport argparse')], re.I))

    def test_the_audit_tool_and_this_module_hold_the_retired_word_nowhere_but_built_from_parts(self):
        self.assertIsNone(re.search(W, read(AUDIT).decode("utf-8"), re.I))
        own = read(os.path.abspath(__file__)).decode("utf-8")
        self.assertEqual(len(re.findall(r"CELL_CLASS|CELL_KEY|CELL-LAW|REL-LAW-GEOMETRY-CELL", own)), len(re.findall(W, own, re.I)))

    def test_the_part_sits_after_part_six_and_no_earlier_part_was_touched(self):
        src = read(TOOL).decode("utf-8")
        self.assertLess(src.index("PART SIX (AWIG-REFOUND-N1)"), src.index("PART SEVEN (AWIG-REFOUND-LX1)"))
        self.assertLess(src.index("PART SEVEN (AWIG-REFOUND-LX1)"), src.rindex("the command\n"))
        for name in ("iw1_chain", "ky1_command", "v1_chain", "g1_plan", "h1_plan", "r1_plan", "r2_plan", "b1_plan", "n1_plan", "opkeys_command", "lx1_chain", "lx1_plan", "lx1_command", "verify_lx1_run"):
            self.assertTrue(callable(getattr(TG, name)), name)

    def test_the_flag_goes_alone_needs_table2_and_refuses_a_check_run(self):
        d = scratch_dir()
        base = [sys.executable, "-I", TOOL, "--pack", STATE["copy"], "--q4", Q4, "--paths", PATHS, "--q3", Q3, "--overrides", OVERRIDES, "--inventory", PATHS, "--appendix", APPENDIX, "--apply-check-rulings"]
        for extra, word in ((["--lx1", "--iw1", "--table2", TABLE2, "--out", d], "goes alone"), (["--lx1", "--out", d], "--table2"), (["--lx1", "--check", "--table2", TABLE2], "--check")):
            r = subprocess.run(base + extra, capture_output=True, timeout=300)
            self.assertEqual(r.returncode, 2, extra)
            self.assertIn(word, r.stdout.decode("utf-8"))


class TestL1AuditSynthetic(unittest.TestCase):
    def fixture(self):
        d = scratch_dir()
        lex = os.path.join(d, "lex.md")
        write(lex, "\n".join([
            "## A. things", "", "| his word | his quote and source | seat words | ruling |", "|---|---|---|---|",
            "| the record | \"full master record\" (chat) | ledger | stands |", "| master record | \"master record\" (chat) | x | stands |", "| hash / hash match | \"hash match yes no\" (chat) | digest | stands |",
            "| rule / constitution | \"rule\" (chat) | y | stands |", "| odd | NO VERBATIM QUOTE of his | z | seat |", "",
            "## E. His gradings", "", "| his word | his quote and source | seat words for the same thing | ruling |", "|---|---|---|---|", "| candidate | \"candidate\" | w | banned |", ""]))
        words = os.path.join(d, "words.tsv")
        write(words, "# c\nanchor\tthe sealing row\nslot\tfield\n")
        src = os.path.join(d, "src.json")
        write(src, json.dumps({"steps": [{"step": 1, "records": [{"actor": "A", "action": "CREATE-OP", "object": "op:X", "rule_cited": "R1", "payload": {"max_reads": 3, "then": {"refuse": "x"}, "tag": "carriedword"}}]}]}))
        return d, lex, words, src

    def run_for(self, names, extra_rows=(), sentences=None, renamed=()):
        d, lex, words, src = self.fixture()
        table = []
        for i, nm in enumerate(names, 1):
            table += ["# R%d | ids - | op:X | place: a birth row | treatment: FOUND-NAME | ruling: :1 | found the name %s before its first use" % (i, nm),
                      'R%d IF action is CREATE-OP AND object is "op:X" THEN INSERT BEFORE row WITH {"actor":"@actor","action":"found-name","object":"%s","rule_cited":"@rule_cited"}' % (i, nm)]
        rows = [{"actor": "A", "action": "found-name", "object": nm} for nm in names] + list(extra_rows)
        write(os.path.join(d, "run", "COMBINED-TABLE.txt"), "\n".join(table))
        write(os.path.join(d, "run", "run1", "pack-out.json"), json.dumps({"steps": [{"step": 1, "records": rows}]}))
        sf = None
        if sentences is not None:
            sf = os.path.join(d, "sent.tsv")
            write(sf, "".join("%s\t%s\n" % kv for kv in sentences.items()))
        return NA.audit([NA.read_run("run", os.path.join(d, "run"))], lex, words, [src], sf, renamed), d

    def test_the_lexicon_reader_sets_aside_the_gradings_and_the_row_with_no_quote(self):
        d, lex, words, src = self.fixture()
        entries, aside = NA.read_lexicon(lex)
        phrases = sorted(e["phrase"] for e in entries)
        self.assertEqual(phrases, ["constitution", "hash", "hash match", "master record", "record", "rule"])
        self.assertEqual(sorted(a["phrase"] for a in aside), ["candidate", "odd"])

    def test_a_name_holds_the_phrase_of_his_only_with_all_its_words_side_by_side(self):
        res, _d = self.run_for(["param:master_record", "param:record_id", "param:master_x_record", "HASH-MATCH", "draft-rule"])
        g = dict((r["name"], r) for r in res["names"])
        self.assertEqual(g["param:master_record"]["group"], NA.G_HIS)
        self.assertEqual(g["param:master_record"]["strict_phrases"], ["master record", "record"])
        self.assertTrue(g["param:master_record"]["two_words"])
        self.assertNotEqual(g["param:record_id"]["group"], NA.G_HIS)         # one word of his and one of ours: a compound noun, not his word
        self.assertEqual(g["param:record_id"]["partly_his"], ["record"])
        self.assertNotEqual(g["param:master_x_record"]["group"], NA.G_HIS)
        self.assertTrue(g["HASH-MATCH"]["two_words"])
        self.assertEqual(g["HASH-MATCH"]["group"], NA.G_HIS)
        self.assertEqual(g["draft-rule"]["group"], NA.G_PENDING)
        self.assertEqual(g["draft-rule"]["partly_his"], ["rule"])

    def test_carried_needs_every_segment_exactly_a_key_or_a_string_of_the_old_record(self):
        res, _d = self.run_for(["param:then.refuse", "param:then.nosuch", "check-key:max_reads", "label:tag:carriedword", "param:carried"])
        g = dict((r["name"], r["group"]) for r in res["names"])
        self.assertEqual(g["param:then.refuse"], NA.G_CARRIED)
        self.assertEqual(g["param:then.nosuch"], NA.G_PENDING)
        self.assertEqual(g["check-key:max_reads"], NA.G_CARRIED)
        self.assertEqual(g["label:tag:carriedword"], NA.G_CARRIED)
        self.assertEqual(g["param:carried"], NA.G_PENDING)
        c = [r for r in res["names"] if r["name"] == "param:then.refuse"][0]
        self.assertEqual([x[0] for x in c["carried_from"]], ["then", "refuse"])

    def test_an_invented_name_with_a_sentence_and_one_without(self):
        res, _d = self.run_for(["any-actor", "permit"], sentences={"any-actor": "Stands for any actor at all."})
        g = dict((r["name"], r) for r in res["names"])
        self.assertEqual(g["any-actor"]["group"], NA.G_INVENTED)
        self.assertEqual(g["any-actor"]["evidence"], "Stands for any actor at all.")
        self.assertEqual(g["permit"]["group"], NA.G_PENDING)

    def test_a_sentence_that_holds_a_banned_seat_word_leaves_the_name_pending(self):
        res, _d = self.run_for(["any-actor"], sentences={"any-actor": "The slot that takes any actor."})
        r = res["names"][0]
        self.assertEqual(r["group"], NA.G_PENDING)
        self.assertEqual(r["sentence_banned"], ["slot"])

    def test_a_ruled_rename_is_its_own_group_and_comes_before_the_others(self):
        res, _d = self.run_for(["class:structured", "class:then"], renamed=[("class:old", "class:structured", ":1")])
        g = dict((r["name"], r["group"]) for r in res["names"])
        self.assertEqual(g["class:structured"], NA.G_RENAME)
        self.assertEqual(g["class:then"], NA.G_CARRIED)

    def test_every_name_is_in_exactly_one_group_and_the_check_can_fail(self):
        res, _d = self.run_for(["param:then.refuse", "any-actor", "param:record_id"])
        self.assertEqual(NA.coverage_problems(res), [])
        bad = copy.deepcopy(res)
        del bad["names"][1]["group"]
        self.assertTrue(NA.coverage_problems(bad))
        bad2 = copy.deepcopy(res)
        bad2["names"].append(copy.deepcopy(bad2["names"][0]))
        self.assertTrue(NA.coverage_problems(bad2))

    def test_the_banned_word_test_reads_outside_quotes_only(self):
        banned = NA.read_banned(WORDS)
        self.assertEqual(NA.banned_hits("the anchor row", banned), [("anchor", 1)])
        self.assertEqual(NA.banned_hits('the "anchor" row and `slot`', banned), [])
        self.assertEqual(NA.banned_hits("anchored and slots", banned), [])

    def test_the_strip_cuts_the_role_prefix_and_keeps_the_value_of_a_label(self):
        self.assertEqual(NA.stripped("param:driver"), "driver")
        self.assertEqual(NA.stripped("label:actor_class:ai"), "ai")
        self.assertEqual(NA.stripped("check-key:message"), "message")
        self.assertEqual(NA.stripped("verdict:MATCH"), "MATCH")
        self.assertEqual(NA.stripped("out:grant:founding-openness"), "grant:founding-openness")
        self.assertEqual(NA.stripped("system"), "system")

    def test_the_table_for_him_names_the_counts_the_fields_and_the_strip(self):
        res, _d = self.run_for(["param:then.refuse", "any-actor"], extra_rows=[{"actor": "A", "action": "parameter", "object": "o", "target": "any-actor", "payload": {"value": "param:then.refuse"}}])
        text = NA.render_ledger(res, [])
        self.assertIn("**4 names.", text)       # the two names and the two placeholder acts the rows use
        self.assertIn("| `any-actor` | `any-actor` | target | 1 | MADE, SENTENCE TO WRITE |", text)
        self.assertIn("payload.value", text)
        self.assertEqual(NA.banned_hits(text, NA.read_banned(WORDS)), [])


class TestL2AuditOnTheRealRuns(unittest.TestCase):
    def test_every_name_of_the_names_run_and_the_lx1_run_is_in_exactly_one_group(self):
        res = STATE["audit"]
        self.assertEqual(NA.coverage_problems(res), [])
        self.assertGreater(len(res["names"]), 400)
        self.assertEqual(sum(1 for r in res["names"] if r["group"] in NA.GROUPS), len(res["names"]))

    def test_the_counts_of_the_two_runs_are_the_ones_the_unit_printed(self):
        res = STATE["audit"]
        import collections
        c = collections.Counter(r["group"] for r in res["names"])
        self.assertEqual((len(res["names"]), c["CARRIED"], c["HIS WORD"], c["INVENTED PENDING AUTHORED"], c["RULED RENAME"], c["INVENTED WITH SENTENCE"]),
                         tuple(AG(g) for g in ("names", "CARRIED", "HIS WORD", "INVENTED PENDING AUTHORED", "RULED RENAME", "INVENTED WITH SENTENCE")))

    def test_the_class_the_chain_invented_is_the_one_ruled_rename(self):
        res = STATE["audit"]
        ren = [r for r in res["names"] if r["group"] == NA.G_RENAME]
        self.assertEqual([r["name"] for r in ren], [NEW_CLASS])
        self.assertIn("[LX1]", ren[0]["evidence"])
        self.assertNotIn(W, ren[0]["evidence"].lower())
        self.assertFalse(any(OLD_CLASS == r["name"] for r in res["names"]))
        self.assertFalse(any(r["name"] == "class:unstructured" for r in res["names"]))

    def test_no_invented_name_holds_the_retired_word_and_the_carried_ones_name_their_pack_word(self):
        res = STATE["audit"]
        holders = [r for r in res["names"] if W in r["name"].lower()]
        self.assertTrue(all(r["group"] == NA.G_CARRIED for r in holders), [(r["name"], r["group"]) for r in holders])
        self.assertEqual(sorted(NA.mask(r["name"]) for r in holders), ["param:arrivals_per_admitted_act.[LX1]", "param:max_arrivals.[LX1]"])

    def test_the_invented_list_is_the_names_with_no_sentence_and_no_pack_word(self):
        res = STATE["audit"]
        inv = NA.invented(res)
        self.assertEqual(len(inv), sum(1 for r in res["names"] if r["group"] in (NA.G_INVENTED, NA.G_PENDING, NA.G_RENAME)))
        names = set(r["name"] for r in inv)
        for n in ("any-actor", "any-action", "any-information", NEW_CLASS):
            self.assertIn(n, names, n)
        self.assertTrue(all(r["group"] in (NA.G_PENDING, NA.G_RENAME) for r in inv))      # no sentence exists yet: this tool writes none

    def test_the_filed_table_reads_the_way_the_audit_reads_it(self):
        self.assertTrue(os.path.isfile(LEDGER))
        text = read(LEDGER).decode("utf-8")
        self.assertEqual(NA.banned_hits(text, NA.read_banned(WORDS)), [])
        self.assertIsNone(re.search(W, text.replace("[LX1]", ""), re.I))
        self.assertIn("## THE TABLE", text)
        self.assertIn("| `%s` |" % NEW_CLASS, text)
        rows = [l for l in text.split("\n") if l.startswith("| `")]
        self.assertGreater(len(rows), 500)
        res = STATE["audit"]
        for r in res["names"]:
            self.assertIn("| `%s` |" % NA.mask(r["name"]), text, r["name"])

    def test_the_ledger_text_of_the_run_holds_no_banned_word_and_masks_the_retired_word(self):
        text = NA.render_ledger(STATE["audit"], [(OLD_CLASS, NEW_CLASS, ":8424 and :8548 (3)")])
        self.assertEqual(NA.banned_hits(text, NA.read_banned(WORDS)), [])
        self.assertIsNone(re.search(W, text, re.I))

    def test_the_audit_writes_only_the_files_it_is_told_to(self):
        d = scratch_dir()
        led, dat = os.path.join(d, "l.md"), os.path.join(d, "d.json")
        code = NA.main(["--run", "lx1=" + STATE["lx1_dir"], "--lexicon", LEXICON, "--words", WORDS, "--source", STATE["copy"], "--out-ledger", led, "--out-data", dat])
        self.assertEqual(code, 0)
        self.assertEqual(sorted(os.listdir(d)), ["d.json", "l.md"])
        self.assertEqual(sha(STATE["copy"]), PACK_SHA)


class TestL3OutputSidePart(unittest.TestCase):
    def test_the_run_is_green_and_exits_3(self):
        self.assertEqual(STATE["lx1_exit"], 3, STATE["lx1_out"][-600:])
        self.assertIsNone(re.search(r"(?m)^RED ", STATE["lx1_out"]))
        self.assertIn("PASS  (i) COVERAGE", STATE["lx1_out"])

    def test_the_ids_take_the_next_free_range_after_iw1(self):
        p = STATE["plan"]
        n_ops = sum(1 for r in rows_of(STATE["doc"]) if r.get("action") == "CREATE-OP")          # the second reading: the pack's own operation rows
        self.assertEqual((p["first_id"], len(p["lines"]), len(p["ops"])), (EXPECT["first_id"], n_ops, n_ops))          # one line per operation
        self.assertEqual(p["last_id"], p["first_id"] + len(p["lines"]) - 1)
        ids = [int(re.match(r"R(\d+) ", l).group(1)) for l in STATE["lx1_table"].split("\n") if re.match(r"R\d+ ", l)]
        self.assertEqual(ids, list(range(EXPECT["first_id"], EXPECT["first_id"] + len(ids))))          # one unbroken run of ids from the pin: the output-side lines, then the kind lines
        self.assertEqual(len(ids), len(p["lines"]) + len(p["kind_lines"]))          # the text holds exactly the plan's lines (two readings: the written table and the plan)

    def test_every_line_has_its_comment_and_holds_on_exactly_its_operation(self):
        p = STATE["plan"]
        self.assertEqual(TG.check_lx1_table_text(STATE["lx1_table"], p, STATE["app_rows"]), [])
        self.assertEqual(TG.lx1_generation_conservation(p), [])

    def test_two_rows_per_operation_input_then_output_to_the_one_class(self):
        out = STATE["out"]
        blocks = TG.lx1_blocks(rows_of(out))
        self.assertEqual(len(blocks), 99)
        for o, b in blocks.items():
            sides = [x for x in b if x.get("action") == "CREATE-RELATIONSHIP" and x.get("target") == NEW_CLASS]
            self.assertEqual([x["payload"] for x in sides], [{"geometry": "IN", "side": "input"}, {"geometry": "IN", "side": "output"}], o)
            self.assertTrue(all(x["object"] == o for x in sides))

    def test_the_class_unstructured_is_not_born_and_the_structured_one_is_born_once_before_its_first_use(self):
        rows = rows_of(STATE["out"])
        births = [i for i, r in enumerate(rows) if r.get("action") == "found-name" and r.get("object") in ("class:structured", "class:unstructured")]
        self.assertEqual([rows[i]["object"] for i in births], [NEW_CLASS])
        first = min(i for i, r in enumerate(rows) if r.get("target") == NEW_CLASS)
        self.assertLess(births[0], first)
        self.assertFalse(any(r.get("target") == "class:unstructured" for r in rows))

    def test_the_old_letter_is_given_back_by_the_pair_and_the_inverse_reads_u_otherwise(self):
        c, problems = TG.lx1_findings(STATE["doc"], STATE["out"])
        self.assertEqual(problems, [])
        self.assertEqual(c["operations with both side rows (the old letter given back)"], 99)
        self.assertEqual(c["letter S"], 99)

    def test_kr1_the_kind_rows_are_306_table_lines_after_the_output_side_lines(self):
        p = STATE["plan"]
        kl = p["kind_lines"]
        ids = [int(re.match(r"R(\d+) ", l).group(1)) for l in STATE["lx1_table"].split("\n") if re.match(r"R\d+ ", l)]          # the written table's ids: the second reading
        out_last = p["first_id"] + len(p["lines"]) - 1
        self.assertEqual([int(x["lid"][1:]) for x in kl], list(range(out_last + 1, out_last + 1 + len(kl))))          # the kind lines follow the output-side lines in one run of ids
        self.assertEqual([int(x["lid"][1:]) for x in kl], ids[len(p["lines"]):])
        self.assertEqual(p["kind_last_id"], int(kl[-1]["lid"][1:]))
        members = [x for x in kl if x["kind"] == "KIND-LINK"]
        c_kr1, _problems = TG.kr1_findings(STATE["doc"], STATE["out"], p)          # the second reading: the written pack's info rows that carry a kind row
        self.assertEqual(len(members), c_kr1["info rows with a kind row"])
        self.assertEqual([int(x["lid"][1:]) for x in members], list(range(int(members[0]["lid"][1:]), int(members[0]["lid"][1:]) + len(members))))          # the member lines keep one run of ids and their form
        self.assertEqual(sorted(set(x["tmpl"]["target"] for x in members)), ["class:category_pack", "class:info_space", "class:standing_item"])
        self.assertTrue(all(x["tmpl"]["payload"] == {"geometry": "IN"} for x in members))          # the interim form the tier rows have; S6's lift folds the word
        self.assertTrue(all(x["where"] == "AFTER" for x in members))
        self.assertEqual([x["tmpl"]["object"] for x in kl if x["kind"] in ("KIND-BIRTH", "FRAME-BIRTH") and x["ruling"] in KL1_OWN],          # the births of the kinds, those of the own rulings
                         ["class:class", "class:kind", "class:record", "class:category_pack", "class:rule", "class:tunnel", "class:info_space", "class:operation", "class:standing_item", "class:view"])
        self.assertEqual([x["tmpl"]["object"] for x in kl if x["kind"] == "FRAME-BIRTH" and x["ruling"] == TG.KL1_VALUE_RULING], [TG.KL1_DIMENSION, TG.KL1_BY_CONDITION, TG.KL1_BY_LISTING])          # the dimension and its two choices, by the constitution's own names
        self.assertEqual([x["tmpl"]["object"] for x in kl if x["kind"] == "FRAME-BIRTH" and x["ruling"] == TG.KL1_EXISTENCE_RULING], [TG.KL1_EXISTENCE, TG.KL1_NOT_THERE, TG.KL1_THERE])          # AWIG-SH1 P3f R1 (archi :10567): the parameter existence and its two choices, the value 0 and the value 1, by the constitution's own names, born in the frame beside members-told-by's three
        self.assertEqual([x["kind"] for x in kl if x["ruling"] == TG.KL1_EXISTENCE_RULING], ["FRAME-BIRTH"] * 3)          # three births and nothing else: no kind link, no member line, no value link (the parameter and its choices take no kind link)
        self.assertEqual(TG.lx1_generation_conservation(p), [])

    def test_kr1_each_info_row_has_exactly_its_kind_row_and_each_class_is_born_once_before_its_first_use(self):
        c, problems = TG.kr1_findings(STATE["doc"], STATE["out"], STATE["plan"])
        self.assertEqual(problems, [])
        self.assertEqual(c["info rows with a kind row"], 31)
        self.assertEqual(sorted(c["classes"]), ["class:category_pack", "class:info_space", "class:standing_item"])

    def test_kr1_the_lift_writes_none_of_them_and_the_constant_stays(self):
        lift = load(os.path.join(REPO, "tools", "refound", "lift.py"), "lift")
        self.assertIs(lift.KINDS_FOR_CREATE_INFO, False)
        self.assertEqual(len(re.findall(r"^KINDS_FOR_CREATE_INFO = ", read(os.path.join(REPO, "tools", "refound", "lift.py")).decode("utf-8"), re.M)), 1)

    def test_the_letter_u_translates_to_unstructured_and_another_value_is_held(self):
        doc = copy.deepcopy(STATE["doc"])
        ops = [r for r in rows_of(doc) if r.get("action") == "CREATE-OP"]
        ops[0]["payload"]["definition"][TG.CELL_KEY] = "U"
        ops[1]["payload"]["definition"][TG.CELL_KEY] = "U{s}"
        plan = TG.lx1_plan(doc, doc, STATE["app_rows"], EXPECT["first_id"])
        self.assertEqual(len(plan["lines"]), 98)
        self.assertEqual(plan["held"], [(ops[1]["object"], "U{s}")])
        first = [ln for ln in plan["lines"] if ln["op"] == ops[0]["object"]][0]
        self.assertEqual(first["tmpl"]["target"], "class:unstructured")
        self.assertEqual(first["tmpl"]["payload"], {"geometry": "IN", "side": "output"})

    def test_nothing_else_moved_two_runs_equal_and_the_pack_unchanged(self):
        L = STATE["lx1_dir"]
        self.assertEqual(read(os.path.join(L, "run1", "pack-out.json")), read(os.path.join(L, "run2", "pack-out.json")))
        self.assertEqual(read(os.path.join(L, "run1", "trail.jsonl")), read(os.path.join(L, "run2", "trail.jsonl")))
        self.assertEqual(sha(STATE["copy"]), PACK_SHA)
        self.assertEqual(sha(PACK), PACK_SHA)

    def test_the_old_pack_carriers_of_the_retired_word_are_listed_not_renamed(self):
        np_, carried, places = TG.lx1_name_findings(STATE["doc"], STATE["out"])
        self.assertEqual(np_, [])
        self.assertEqual(sorted(TG.lx1_mask(x) for x in carried), ["param:arrivals_per_admitted_act.[LX1]", "param:max_arrivals.[LX1]"])
        rule_ids = sorted(p[0] for p in places if p[1] == "column object")
        self.assertEqual(rule_ids, ["CELL-LAW", "REL-LAW-GEOMETRY-CELL"])
        self.assertTrue(any(p[2] == "key" for p in places))


class TestL4NothingElseMoves(unittest.TestCase):
    def run_opkeys(self, tag):
        d = scratch_dir()
        out = os.path.join(d, tag)
        buf = io.StringIO()
        argv = ["--pack", STATE["copy"], "--q4", Q4, "--paths", PATHS, "--q3", Q3, "--overrides", OVERRIDES, "--inventory", PATHS, "--appendix", APPENDIX, "--apply-check-rulings", "--out", out, "--opkeys", "--run"]
        with contextlib.redirect_stdout(buf):
            code = TG.main(argv)
        return code, out, buf.getvalue()

    def under_old_constants(self):
        keep = (TG.CELL_CLASS, dict(TG.SIDE_WORD), TG.SIDE_KEY)
        TG.CELL_CLASS, TG.SIDE_WORD, TG.SIDE_KEY = "class:" + W + ":", {"S": "S", "U": "U"}, None
        try:
            return self.run_opkeys("old")
        finally:
            TG.CELL_CLASS, TG.SIDE_WORD, TG.SIDE_KEY = keep

    @staticmethod
    def normalise(o):
        if isinstance(o, dict):
            if o.get("target") == OLD_CLASS and o.get("payload") == {"geometry": "IN"}:
                o = dict(o, target=NEW_CLASS, payload={"geometry": "IN", "side": "input"})
            if o.get("object") == OLD_CLASS:
                o = dict(o, object=NEW_CLASS)
            return dict((k, TestL4NothingElseMoves.normalise(v)) for k, v in o.items())
        if isinstance(o, list):
            return [TestL4NothingElseMoves.normalise(v) for v in o]
        return o

    def test_t4b_under_the_old_constants_equals_the_new_once_the_declared_substitutions_are_applied(self):
        c_old, d_old, out_old = self.under_old_constants()
        c_new, d_new, out_new = self.run_opkeys("new")
        self.assertEqual((c_old, c_new), (3, 3))
        a = json.loads(read(os.path.join(d_old, "run1", "pack-out.json")))
        b = json.loads(read(os.path.join(d_new, "run1", "pack-out.json")))
        self.assertNotEqual(a, b)
        self.assertEqual(self.normalise(a), b)
        t_old = read(os.path.join(d_old, "TABLE.txt")).decode("utf-8")
        t_new = read(os.path.join(d_new, "TABLE.txt")).decode("utf-8")
        self.assertGreater(t_old.count(OLD_CLASS), 0)
        self.assertEqual(t_old.count(OLD_CLASS), t_new.count(NEW_CLASS))
        self.assertEqual(t_old.count('"target":"%s","rule_cited":"@rule_cited","payload":{"geometry":"IN"}}' % OLD_CLASS), 99)
        self.assertEqual(t_new.count('"target":"%s","rule_cited":"@rule_cited","payload":{"geometry":"IN","side":"input"}}' % NEW_CLASS), 99)
        self.assertNotIn(OLD_CLASS, t_new)
        self.assertEqual(sha(STATE["copy"]), PACK_SHA)

    def test_plant_2_a_rename_nobody_ruled_makes_the_equality_fail(self):
        c_old, d_old, _o = self.under_old_constants()
        keep = TG.KIND_ATTR
        TG.KIND_ATTR = "value-kinds"      # a rename nobody ruled
        try:
            c_new, d_new, _o2 = self.run_opkeys("plant")
        finally:
            TG.KIND_ATTR = keep
        a = json.loads(read(os.path.join(d_old, "run1", "pack-out.json")))
        b = json.loads(read(os.path.join(d_new, "run1", "pack-out.json")))
        self.assertNotEqual(self.normalise(a), b)


class TestL5Plants(unittest.TestCase):
    def test_plant_1_a_name_left_unclassified_reds_the_coverage(self):
        res = copy.deepcopy(STATE["audit"])
        self.assertEqual(NA.coverage_problems(res), [])
        res["names"][5].pop("group")
        self.assertTrue(NA.coverage_problems(res))

    def test_plant_3_one_operation_left_with_a_single_membership_row_reds_the_coverage_check(self):
        out = copy.deepcopy(STATE["out"])
        c0, p0 = TG.lx1_findings(STATE["doc"], out)
        self.assertEqual(p0, [])
        rows = rows_of(out)
        victim = next(r for r in rows if r.get("action") == "CREATE-RELATIONSHIP" and r.get("target") == NEW_CLASS and (r.get("payload") or {}).get("side") == "output")
        for s in out["steps"]:
            if victim in s["records"]:
                s["records"].remove(victim)
        c1, p1 = TG.lx1_findings(STATE["doc"], out)
        self.assertTrue(p1)
        self.assertEqual(c1["operations with both side rows (the old letter given back)"], 98)

    def test_plant_4_a_banned_seat_word_in_the_table_for_him_is_found(self):
        text = NA.render_ledger(STATE["audit"], [])
        self.assertEqual(NA.banned_hits(text, NA.read_banned(WORDS)), [])
        self.assertEqual(NA.banned_hits(text + "\nthe slot of the row", NA.read_banned(WORDS)), [("slot", 1)])

    def test_kr1_plant_a_kind_row_written_by_the_lift_as_well_as_the_table_reds_the_check_that_no_row_is_written_twice(self):
        out = copy.deepcopy(STATE["out"])
        rows = rows_of(out)
        link = next(r for r in rows if r.get("action") == "CREATE-RELATIONSHIP" and r.get("target") == "class:category_pack")
        for s_ in out["steps"]:
            if link in s_["records"]:
                s_["records"].insert(s_["records"].index(link) + 1, copy.deepcopy(link))
                break
        c, problems = TG.kr1_findings(STATE["doc"], out, STATE["plan"])
        self.assertTrue(any("2 class-membership row(s)" in x for x in problems), problems)
        prev = copy.deepcopy(STATE["prev"])
        for s_ in prev["steps"]:
            for i_, r in enumerate(s_["records"]):
                if r.get("action") == "CREATE-INFO" and r.get("object") == link["object"]:
                    s_["records"].insert(i_ + 1, copy.deepcopy(link))
                    break
            else:
                continue
            break
        res = TG.verify_lx1_run(STATE["doc"], prev, STATE["out"], STATE["trail"], STATE["plan"], (True, "eq"), (True, "same"), 0)
        red = [n for n, ok, _d in res if not ok]
        self.assertTrue(any(n.startswith("(v) NO ROW IS WRITTEN TWICE") for n in red), red)

    def test_the_output_row_before_the_input_row_reds(self):
        out = copy.deepcopy(STATE["out"])
        for s in out["steps"]:
            recs = s["records"]
            for i, r in enumerate(recs):
                if r.get("action") == "CREATE-RELATIONSHIP" and r.get("target") == NEW_CLASS and (r.get("payload") or {}).get("side") == "input":
                    j = next(k for k in range(i + 1, len(recs)) if recs[k].get("target") == NEW_CLASS and (recs[k].get("payload") or {}).get("side") == "output")
                    recs[i], recs[j] = recs[j], recs[i]
                    break
            else:
                continue
            break
        c, p = TG.lx1_findings(STATE["doc"], out)
        self.assertTrue(any("before" in x or "owes" in x for x in p))

    def test_a_founded_name_the_chain_invents_that_holds_the_retired_word_reds(self):
        out = copy.deepcopy(STATE["out"])
        rows = rows_of(out)
        first = next(r for r in rows if r.get("action") == "found-name")
        first["object"] = "param:made_" + W
        np_, _carried, _places = TG.lx1_name_findings(STATE["doc"], out)
        self.assertEqual(len(np_), 1)

    def test_the_wrong_class_or_a_wrong_side_word_reds(self):
        out = copy.deepcopy(STATE["out"])
        victim = next(r for r in rows_of(out) if r.get("target") == NEW_CLASS and (r.get("payload") or {}).get("side") == "output")
        victim["payload"]["side"] = "input"
        c, p = TG.lx1_findings(STATE["doc"], out)
        self.assertTrue(p)


def kl1_designed_kinds(doc):
    """The designed order of the kinds of the frame lines whose ruling is not the value ruling, with each run's length read from the pack's own acts (never typed): the 4 of the class of classes, the 4 of the record,
    the tunnel's 3, the 3 of class:rule and one link after each rule row and the grant, the actor classes, class:operation's 3 and a link after each operation row, class:view's 3 and a link after each view row,
    the member lines of the info rows, and a kind link and a member line for each of the four actor classes."""
    n = collections.Counter(r.get("action") for r in rows_of(doc))
    rules = n["CREATE-RULE"] + n["GRANT"]
    c_kr1, _problems = TG.kr1_findings(STATE["doc"], STATE["out"], STATE["plan"])
    return (["FRAME-BIRTH", "FRAME-BIRTH", "FRAME-KIND-LINK", "FRAME-MEMBER"] + ["FRAME-BIRTH", "FRAME-KIND-LINK", "FRAME-MEMBER", "FRAME-THING-LINK"] + ["KIND-BIRTH", "FRAME-KIND-LINK", "FRAME-MEMBER"]
            + ["FRAME-BIRTH", "FRAME-KIND-LINK", "FRAME-MEMBER"] + ["FRAME-THING-LINK"] * rules          # class:rule at the first row of either act, one link after each rule row and the grant row
            + ["FRAME-BIRTH", "FRAME-KIND-LINK", "FRAME-MEMBER", "FRAME-THING-LINK"] + ["KIND-BIRTH", "FRAME-KIND-LINK", "FRAME-MEMBER"]
            + ["FRAME-BIRTH", "FRAME-KIND-LINK", "FRAME-MEMBER"] + ["FRAME-THING-LINK"] * n["CREATE-OP"]          # class:operation at the first CREATE-OP row, one link after each operation row
            + ["KIND-BIRTH", "FRAME-KIND-LINK", "FRAME-MEMBER"]
            + ["FRAME-BIRTH", "FRAME-KIND-LINK", "FRAME-MEMBER"] + ["FRAME-THING-LINK"] * n["CREATE-VIEW"]          # class:view at the first CREATE-VIEW row, one link after each view row
            + ["KIND-LINK"] * c_kr1["info rows with a kind row"]
            + ["FRAME-KIND-LINK", "FRAME-MEMBER"] * len(KL1_ACTORS))          # a kind link and a member line for each of the four actor classes, no birth


KL1_NEW = ("class:operation", "class:view")          # KL1 part 2: the two classes the operations and the views of the old pack are told into
KL1_NINE = ["class:class", "class:kind", "class:record", "class:tunnel", "class:category_pack", "class:info_space", "class:operation", "class:standing_item", "class:view", "class:rule"]          # the nine of parts 1 and 2 and class:rule of part 4b (the name is kept)


def kl1_part2_lines(plan):
    """The lines of part 2 of the kinds: a line whose row is, or whose target is, one of the two new classes."""
    return [x for x in plan["kind_lines"] if (x["tmpl"].get("object") in KL1_NEW or x["tmpl"].get("target") in KL1_NEW) and x["ruling"] in KL1_OWN]          # a line of any other ruling (the value ruling's line of each class, and a lawful new one) is no line of this part


KL1_ACTORS = ["system", "human", "ai", "program"]          # the four as the pack gives them in order (CREATE-ACTOR's actor_class values, then the levels of the live pack:actor-classes row): a test NAMES them to compare; the tool types none


def kl1_actor_lines(plan):
    """The lines of part 4a: a line whose row is one of the four (the kind link into the class of classes and the member line into the mark of each; no birth)."""
    return [x for x in plan["kind_lines"] if x["tmpl"].get("object") in KL1_ACTORS]


def kl1_rule_lines(plan):
    """The lines of part 4b: class:rule's birth, kind link and member line, and the kind link of each rule row (the object of a thing link is the template's '@object', its target class:rule)."""
    return [x for x in plan["kind_lines"] if (x["tmpl"].get("object") == "class:rule" or x["tmpl"].get("target") == "class:rule") and x["ruling"] in KL1_OWN]          # a line of any other ruling is no line of this part


def kl1_plan_of(doc):
    return TG.lx1_plan(doc, doc, STATE["app_rows"], EXPECT["first_id"])


def kl1_mutated_doc(change):
    doc = copy.deepcopy(STATE["doc"])
    for st in doc["steps"]:
        recs = []
        for r in st["records"]:
            recs += change(r)
        st["records"] = recs
    return doc


def kl1_frame_of(plan):
    """The frame of part 1 of a plan: the FRAME lines of the rulings of part 1 BY NAME (the kind classes' and the record's) that are not part 2's, 4a's or 4b's. A line of another ruling is no line of this frame."""
    p2 = set(x["lid"] for x in kl1_part2_lines(plan)) | set(x["lid"] for x in kl1_actor_lines(plan)) | set(x["lid"] for x in kl1_rule_lines(plan))
    return [x for x in plan["kind_lines"] if x["kind"].startswith("FRAME-") and x["ruling"] in (TG.KL1_RULING, TG.KL1_RECORD_RULING) and x["lid"] not in p2]


def kl1_own_kinds(plan):
    """The kinds of the lines of the constitution's own rulings, in the plan's order."""
    return [x["kind"] for x in plan["kind_lines"] if x["ruling"] in KL1_OWN]


class TestL6KL1TheFrameOfKinds(unittest.TestCase):
    """AWIG-KL1 version 3 part 1: the kind class of classes is born first, one class of the creator lists the kind classes, each kind class keeps one kind link and one member line, the tunnel and the record have their kind."""

    def frame(self):
        """The frame of part 1: the FRAME lines that are not part 2's (the two new classes and their links)."""
        return kl1_frame_of(STATE["plan"])

    def test_a2_i_eighteen_rows_each_once(self):
        fl = self.frame()
        self.assertEqual([x["tmpl"]["object"] for x in fl if x["kind"] == "FRAME-BIRTH"], ["class:class", "class:kind", "class:record", "class:tunnel"])
        self.assertEqual(sorted(x["tmpl"]["object"] for x in fl if x["kind"] == "FRAME-KIND-LINK"), sorted(["class:kind", "class:record", "class:category_pack", "class:tunnel", "class:info_space", "class:standing_item"]))
        self.assertTrue(all(x["tmpl"]["target"] == "class:class" for x in fl if x["kind"] == "FRAME-KIND-LINK"))
        self.assertEqual(sorted(x["tmpl"]["object"] for x in fl if x["kind"] == "FRAME-MEMBER"),
                         sorted(["class:class", "class:record", "class:category_pack", "class:tunnel", "class:info_space", "class:standing_item"]))
        self.assertTrue(all(x["tmpl"]["target"] == "class:kind" for x in fl if x["kind"] == "FRAME-MEMBER"))
        self.assertEqual([(x["tmpl"]["object"], x["tmpl"]["target"], x["where"]) for x in fl if x["kind"] == "FRAME-THING-LINK"],
                         [("event-store", "class:record", "BEFORE"), ("@object", "class:tunnel", "AFTER")])
        self.assertTrue(all(x["tmpl"].get("payload") in (None, {"geometry": "IN"}) for x in fl))
        self.assertEqual(len(set(x["lid"] for x in fl)), len(fl))          # every line has its own id

    def test_the_order_of_the_lines_is_the_designed_one_and_the_class_of_classes_has_no_kind_link(self):
        kl = STATE["plan"]["kind_lines"]
        kind_ruled = [x for x in kl if x["ruling"] in KL1_OWN]
        self.assertEqual([x["kind"] for x in kind_ruled], kl1_own_kinds(STATE["plan"]))          # the lines of the kinds: those of the constitution's own rulings, taken BY NAME (KL1_OWN); the lines of another ruling (the value ruling's dimension births and value links, a lawful new kind) enter no order of the kinds
        self.assertEqual([x["kind"] for x in kind_ruled], kl1_designed_kinds(STATE["doc"]))
        self.assertEqual(kind_ruled[0]["tmpl"]["object"], "class:class")
        self.assertTrue(all(x["kind"] in ("FRAME-BIRTH", "FRAME-VALUE-LINK") for x in kl if x["ruling"] == TG.KL1_VALUE_RULING))
        self.assertTrue(all(x["kind"] == "FRAME-BIRTH" and x["ruling"] not in KL1_OWN for x in kl if x["ruling"] == TG.KL1_EXISTENCE_RULING))          # AWIG-SH1 P3f R1: the existence births are no line of a kind, they enter no order of the kinds
        first = int(kl[0]["lid"][1:])
        self.assertEqual([x["lid"] for x in kl], ["R%d" % n for n in range(first, first + len(kl))])          # one run of ids
        self.assertEqual([x for x in kl if x["tmpl"].get("action") == "CREATE-RELATIONSHIP" and x["tmpl"]["object"] == "class:class" and x["tmpl"]["target"] == "class:class"], [])
        self.assertEqual([x["tmpl"]["target"] for x in kl if x["tmpl"].get("object") == "class:kind" and x["tmpl"].get("action") == "CREATE-RELATIONSHIP"], ["class:class"])          # the mark: ONE kind link, no member line into itself

    def test_the_tunnel_and_the_record_are_told_by_their_act_never_by_a_name(self):
        self.assertEqual(TG.KL1_ACT_KIND, (("CREATE-TUNNEL", "tunnel"), ("FOUND-STORE", "record"), ("CREATE-OP", "operation"), ("CREATE-VIEW", "view"), ("CREATE-RULE", "rule"), ("GRANT", "rule")))
        src = read(TOOL).decode("utf-8")
        fn = src[src.index("def kr1_lines("):src.index("def lx1_comment(")]
        self.assertNotIn("owner-tunnel", fn)
        self.assertNotIn("event-store", fn)
        thing = [x for x in self.frame() if x["kind"] == "FRAME-THING-LINK"]
        self.assertEqual([x["op"] for x in thing], ["pack:ontology-terms", "owner-tunnel"])          # the record's link stands at the first kind row, the tunnel's after the tunnel's own row

    def test_the_checks_are_green_on_the_real_plan_and_the_real_text_and_the_real_output(self):
        p = STATE["plan"]
        self.assertEqual(TG.kl1_frame_findings(TG.kl1_plan_entries(p)), [])
        self.assertEqual(TG.kl1_frame_findings(TG.kl1_text_entries(STATE["lx1_table"], set(x["lid"] for x in p["kind_lines"]))), [])
        c, problems = TG.kr1_findings(STATE["doc"], STATE["out"], p)
        self.assertEqual(problems, [])
        self.assertEqual(sorted(c["frame classes"]), sorted(KL1_NINE))

    def test_a_pack_with_no_tunnel_row_has_no_class_tunnel_and_no_link(self):
        doc = kl1_mutated_doc(lambda r: [] if r.get("action") == "CREATE-TUNNEL" else [r])
        p = kl1_plan_of(doc)
        self.assertFalse(any("class:tunnel" in json.dumps(x["tmpl"]) for x in p["kind_lines"]))
        self.assertEqual(TG.lx1_generation_conservation(p), [])

    def test_two_tunnel_rows_give_one_class_and_two_links(self):
        def two(r):
            if r.get("action") == "CREATE-TUNNEL":
                b = copy.deepcopy(r)
                b["object"] = "second-tunnel"
                return [r, b]
            return [r]
        p = kl1_plan_of(kl1_mutated_doc(two))
        births = [x for x in p["kind_lines"] if x["tmpl"].get("action") == "found-name" and x["tmpl"]["object"] == "class:tunnel"]
        links = [x for x in p["kind_lines"] if x["kind"] == "FRAME-THING-LINK" and x["tmpl"]["target"] == "class:tunnel"]
        self.assertEqual((len(births), len(links)), (1, 2))
        self.assertEqual(sorted(x["op"] for x in links), ["owner-tunnel", "second-tunnel"])
        self.assertEqual(TG.lx1_generation_conservation(p), [])

    def test_two_rows_of_the_act_found_store_make_the_function_refuse(self):
        def two(r):
            if r.get("action") == "FOUND-STORE":
                b = copy.deepcopy(r)
                b["object"] = "second-store"
                return [r, b]
            return [r]
        with self.assertRaises(TG.Refusal) as cm:
            kl1_plan_of(kl1_mutated_doc(two))
        self.assertIn("FOUND-STORE", str(cm.exception))

    def entries(self):
        return TG.kl1_plan_entries(STATE["plan"])

    def test_the_class_of_classes_placed_after_a_kind_class_is_refused(self):
        e = self.entries()
        i_root = next(i for i, x in enumerate(e) if x[2].get("action") == "found-name" and x[2]["object"] == "class:class")
        i_cat = next(i for i, x in enumerate(e) if x[2].get("action") == "found-name" and x[2]["object"] == "class:category_pack")
        moved = list(e)
        moved.insert(i_cat + 1, moved.pop(i_root))
        problems = TG.kl1_frame_findings(moved)
        self.assertTrue(any("class:class is born after" in x and "class:category_pack" in x for x in problems), problems)

    def test_a_kind_class_with_no_member_line_into_the_mark_is_refused(self):
        e = [x for x in self.entries() if not (x[2].get("object") == "class:info_space" and x[2].get("target") == "class:kind")]
        problems = TG.kl1_frame_findings(e)
        self.assertEqual(problems, ["the kind class class:info_space has 0 member line(s) into class:kind, it owes exactly one"])

    def test_a_kind_class_with_two_member_lines_into_the_mark_is_refused(self):
        e = self.entries()
        i = next(i for i, x in enumerate(e) if x[2].get("object") == "class:standing_item" and x[2].get("target") == "class:kind")
        e = e[:i + 1] + [("R9999", "BEFORE", dict(e[i][2]))] + e[i + 1:]
        self.assertEqual(TG.kl1_frame_findings(e), ["the kind class class:standing_item has 2 member line(s) into class:kind, it owes exactly one"])

    def test_a_kind_class_with_no_kind_link_into_the_class_of_classes_is_refused(self):
        e = [x for x in self.entries() if not (x[2].get("object") == "class:record" and x[2].get("target") == "class:class")]
        self.assertEqual(TG.kl1_frame_findings(e), ["class:record has 0 kind link(s) into class:class, it owes exactly one"])

    def test_the_mark_listing_itself_and_the_class_of_classes_with_a_kind_link_are_refused(self):
        e = self.entries()
        extra = ("R9998", "BEFORE", {"action": "CREATE-RELATIONSHIP", "object": "class:kind", "target": "class:kind", "payload": {"geometry": "IN"}})
        self.assertTrue(any("lists itself" in x for x in TG.kl1_frame_findings(e + [extra])))
        extra2 = ("R9997", "BEFORE", {"action": "CREATE-RELATIONSHIP", "object": "class:class", "target": "class:class", "payload": {"geometry": "IN"}})
        self.assertTrue(any("one class with none" in x for x in TG.kl1_frame_findings(e + [extra2])))

    def test_a_class_word_of_another_part_is_not_a_class_of_this_function(self):
        e = self.entries() + [("R9996", "BEFORE", {"action": "found-name", "object": "class:structured"})]
        self.assertEqual(TG.kl1_frame_findings(e, classes=set(KL1_NINE)), [])

    def test_plant_the_member_line_of_class_tunnel_into_the_mark_left_out_is_named_red(self):
        p = copy.deepcopy(STATE["plan"])
        gone = [x for x in p["kind_lines"] if x["kind"] == "FRAME-MEMBER" and x["tmpl"]["object"] == "class:tunnel"]
        self.assertEqual(len(gone), 1)
        # (a) on a copy of the table text: the line leaves the text
        text = "\n".join(ln for ln in STATE["lx1_table"].split("\n") if not ln.startswith(gone[0]["lid"] + " "))
        red = TG.check_lx1_table_text(text, STATE["plan"], STATE["app_rows"])
        self.assertTrue(any("class:tunnel has 0 member line(s) into class:kind" in x or "the kind class class:tunnel has 0 member line(s) into class:kind" in x for x in red), red)
        # (b) on a copy of the plan
        p["kind_lines"] = [x for x in p["kind_lines"] if x is not gone[0]]
        red2 = TG.lx1_generation_conservation(p)
        self.assertTrue(any("class:tunnel has 0 member line(s) into class:kind" in x for x in red2), red2)
        # (c) on a copy of the output rows
        out = copy.deepcopy(STATE["out"])
        for st in out["steps"]:
            st["records"] = [r for r in st["records"] if not (r.get("action") == "CREATE-RELATIONSHIP" and r.get("object") == "class:tunnel" and r.get("target") == "class:kind")]
        c, problems = TG.kr1_findings(STATE["doc"], out, STATE["plan"])
        self.assertTrue(any("class:tunnel has 0 member line(s) into class:kind" in x for x in problems), problems)
        # the control: the real plan, text and output are green
        self.assertEqual(TG.check_lx1_table_text(STATE["lx1_table"], STATE["plan"], STATE["app_rows"]), [])

    def test_kl1_the_four_new_names_read_carried_his_word_or_with_a_sentence_and_none_as_invented_without_one(self):
        sf = os.path.join(REPO, "planning", "method", "AWIG-NAMES-SENTENCES-2026-10-27.tsv")          # mtr's one sentence for class:tunnel stands at the end of this file (board :10072 (2))
        res = NA.audit(STATE["runs"], LEXICON, WORDS, STATE["sources"], sf, [(OLD_CLASS, NEW_CLASS, ":8424 and :8548 (3)")])
        grp = dict((r["name"], r["group"]) for r in res["names"])
        self.assertEqual([grp[n] for n in ("class:class", "class:kind", "class:record", "class:tunnel")], ["CARRIED", "CARRIED", "HIS WORD", "INVENTED WITH SENTENCE"])
        uses = dict((r["name"], r["uses"]) for r in res["names"])
        self.assertEqual([uses[n] for n in ("class:class", "class:kind", "class:record", "class:tunnel")], [AU(n) for n in ("class:class", "class:kind", "class:record", "class:tunnel")])
        self.assertEqual([r["name"] for r in res["names"] if r["group"] == NA.G_PENDING and r["name"].startswith("class:")], [])
        self.assertEqual(NA.coverage_problems(res), [])

    def test_the_table_the_held_world_gets_has_none_of_the_frame_and_all_of_the_kr1_lines(self):
        t = TG.kl1_without_frame(STATE["lx1_table"])
        kl = STATE["plan"]["kind_lines"]
        for x in kl:
            here = re.search(r"(?m)^%s " % x["lid"], t) is not None
            self.assertEqual(here, not x["kind"].startswith("FRAME-"), x["lid"])
        frame_n = sum(1 for x in kl if x["kind"].startswith("FRAME-"))          # the plan's reading of how many lines leave
        self.assertEqual(len(t.split("\n")), len(STATE["lx1_table"].split("\n")) - 2 * frame_n)          # each frame line leaves with its comment: the written table's reading
        self.assertEqual(TG.kl1_without_frame(t), t)

    def test_the_thing_of_the_tunnel_and_of_the_record_have_exactly_one_kind_link_each_in_the_output(self):
        rows = rows_of(STATE["out"])
        t = [i for i, r in enumerate(rows) if r.get("action") == "CREATE-RELATIONSHIP" and r.get("object") == "owner-tunnel" and r.get("target") == "class:tunnel"]
        r_ = [i for i, r in enumerate(rows) if r.get("action") == "CREATE-RELATIONSHIP" and r.get("object") == "event-store" and r.get("target") == "class:record"]
        self.assertEqual((len(t), len(r_)), (1, 1))
        tunnel_row = next(i for i, r in enumerate(rows) if r.get("action") == "CREATE-TUNNEL")
        self.assertLess(tunnel_row, t[0])          # after the tunnel's own row, among the rows the parts lay there (all of them relationship rows)
        self.assertTrue(all(rows[i].get("action") == "CREATE-RELATIONSHIP" for i in range(tunnel_row + 1, t[0])))
        birth_record = next(i for i, r in enumerate(rows) if r.get("action") == "found-name" and r.get("object") == "class:record")
        store = next(i for i, r in enumerate(rows) if r.get("action") == "FOUND-STORE")
        self.assertLess(store, birth_record)          # the store's own row stands before every class
        self.assertLess(birth_record, r_[0])          # and its kind link after the birth of its class
        first_kind_class = min(i for i, r in enumerate(rows) if r.get("action") == "found-name" and r.get("object") in ("class:category_pack", "class:info_space", "class:standing_item", "class:tunnel", "class:record"))
        root = next(i for i, r in enumerate(rows) if r.get("action") == "found-name" and r.get("object") == "class:class")
        self.assertLess(root, first_kind_class)


class TestL7KL1Part2TheOperationsAndTheViews(unittest.TestCase):
    """AWIG-KL1 version 3 part 2: class:operation and class:view are born in the frame, and the one kind function links each of the pack's 99 operations and 42 views to its class, told by the act and never by a name."""

    def p2(self):
        return kl1_part2_lines(STATE["plan"])

    def test_p2_the_act_table_holds_six_acts_and_the_loop_types_no_kind_word(self):
        import ast
        self.assertEqual([w for _a, w in TG.KL1_ACT_KIND], ["tunnel", "record", "operation", "view", "rule", "rule"])
        src = read(TOOL).decode("utf-8")
        tree = ast.parse(src)
        fn = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "kr1_lines")
        doc = ast.get_docstring(fn, clean=False)
        words = set()
        for n in ast.walk(fn):
            if isinstance(n, ast.Constant) and isinstance(n.value, str) and n.value is not doc and n.value != doc:
                words.add(n.value)
        for w in ("tunnel", "operation", "view", "CREATE-TUNNEL", "CREATE-OP", "CREATE-VIEW", "owner-tunnel", "event-store"):
            self.assertNotIn(w, words, w)          # the word of each act-told class is read from the act table: not one of them is typed in the function

    def test_p2_two_classes_with_three_lines_each_and_a_link_after_each_pack_row_of_the_act(self):
        p2 = self.p2()
        acts = collections.Counter(r.get("action") for r in rows_of(STATE["doc"]))          # the pack's own acts: the second reading of how many links the plan owes
        self.assertEqual(len(p2), 6 + acts["CREATE-OP"] + acts["CREATE-VIEW"])          # the birth, the kind link and the member line of each of the two classes, and one link for each row of the acts
        births = [x for x in p2 if x["tmpl"].get("action") == "found-name"]
        self.assertEqual([x["tmpl"]["object"] for x in births], ["class:operation", "class:view"])
        for c in KL1_NEW:
            kinds = collections.Counter(x["kind"] for x in p2 if x["tmpl"].get("object") == c)
            self.assertEqual(dict(kinds), {"FRAME-BIRTH": 1, "FRAME-KIND-LINK": 1, "FRAME-MEMBER": 1}, c)
            link = [x for x in p2 if x["tmpl"].get("object") == c and x["kind"] == "FRAME-KIND-LINK"][0]
            self.assertEqual(link["tmpl"]["target"], "class:class")
            member = [x for x in p2 if x["tmpl"].get("object") == c and x["kind"] == "FRAME-MEMBER"][0]
            self.assertEqual(member["tmpl"]["target"], "class:kind")
        rows = rows_of(STATE["doc"])
        for act, cls in (("CREATE-OP", "class:operation"), ("CREATE-VIEW", "class:view")):
            n = acts[act]
            links = [x for x in p2 if x["tmpl"].get("target") == cls]
            self.assertEqual(len(links), n)
            self.assertTrue(all(x["kind"] == "FRAME-THING-LINK" and x["where"] == "AFTER" and x["tmpl"]["object"] == "@object" and x["tmpl"]["payload"] == {"geometry": "IN"} for x in links))
            self.assertEqual([x["op"] for x in links], [r["object"] for r in rows if r.get("action") == act])          # one link for each pack row of the act, in the pack's order
            self.assertEqual([rows[x["row"]]["action"] for x in links], [act] * n)
        self.assertEqual(len(set(x["lid"] for x in p2)), len(p2))          # every line has its own id

    def test_p2_each_operation_and_each_view_of_the_old_pack_has_exactly_one_kind_link_in_the_output(self):
        rows = rows_of(STATE["out"])
        old = rows_of(STATE["doc"])
        for act, cls, n in (("CREATE-OP", "class:operation", 99), ("CREATE-VIEW", "class:view", 42)):
            things = [r["object"] for r in old if r.get("action") == act]
            self.assertEqual((len(things), len(set(things))), (n, n))
            for o in things:
                mine = [i for i, r in enumerate(rows) if r.get("action") == "CREATE-RELATIONSHIP" and r.get("object") == o and r.get("target") == cls]
                self.assertEqual(len(mine), 1, o)
                other = [i for i, r in enumerate(rows) if r.get("action") == "CREATE-RELATIONSHIP" and r.get("object") == o and r.get("target") in KL1_NINE and r.get("target") != cls]
                self.assertEqual(other, [], o)          # in exactly one kind class: none in a second
        c, problems = TG.kr1_findings(STATE["doc"], STATE["out"], STATE["plan"])
        self.assertEqual(problems, [])

    def test_p2_each_class_is_born_before_its_first_kind_link_and_takes_the_act_pattern_ruling(self):
        rows = rows_of(STATE["out"])
        for c in KL1_NEW:
            birth = [i for i, r in enumerate(rows) if r.get("action") == "found-name" and r.get("object") == c]
            self.assertEqual(len(birth), 1, c)
            first = min(i for i, r in enumerate(rows) if r.get("action") == "CREATE-RELATIONSHIP" and (r.get("target") == c or r.get("object") == c))
            self.assertLess(birth[0], first, c)
        # the ruling of each new line is :9977 (the act pattern), so that the held switch drops it: a comment names it
        text = STATE["lx1_table"]
        for x in self.p2():
            m = re.search(r"(?m)^# %s \| ids [^|]*\| [^|]*\| place: [^|]*\| treatment: [^|]*\| ruling: (\S+) \|" % x["lid"], text)
            self.assertIsNotNone(m, x["lid"])
            self.assertEqual(m.group(1), TG.KL1_RULING, x["lid"])
            self.assertEqual(x["ruling"], TG.KL1_RULING)

    def test_p2_the_frame_check_reads_the_two_new_classes(self):
        p = STATE["plan"]
        self.assertEqual(TG.kl1_frame_findings(TG.kl1_plan_entries(p)), [])
        e = [x for x in TG.kl1_plan_entries(p) if not (x[2].get("object") == "class:view" and x[2].get("target") == "class:kind")]
        self.assertEqual(TG.kl1_frame_findings(e), ["the kind class class:view has 0 member line(s) into class:kind, it owes exactly one"])
        e2 = [x for x in TG.kl1_plan_entries(p) if not (x[2].get("object") == "class:operation" and x[2].get("target") == "class:class")]
        self.assertEqual(TG.kl1_frame_findings(e2), ["class:operation has 0 kind link(s) into class:class, it owes exactly one"])

    def test_p2_a_pack_with_no_view_row_has_no_class_view_and_no_link(self):
        doc = kl1_mutated_doc(lambda r: [] if r.get("action") == "CREATE-VIEW" else [r])
        p = kl1_plan_of(doc)
        self.assertFalse(any("class:view" in json.dumps(x["tmpl"]) for x in p["kind_lines"]))
        self.assertEqual(TG.lx1_generation_conservation(p), [])

    def test_p2_plant_one_view_with_its_kind_link_taken_out_is_named_red(self):
        views = [r["object"] for r in rows_of(STATE["doc"]) if r.get("action") == "CREATE-VIEW"]
        victim = views[17]
        # (a) the output rows: the one link of that view leaves
        out = copy.deepcopy(STATE["out"])
        gone = 0
        for st in out["steps"]:
            keep = []
            for r in st["records"]:
                if r.get("action") == "CREATE-RELATIONSHIP" and r.get("object") == victim and r.get("target") == "class:view":
                    gone += 1
                    continue
                keep.append(r)
            st["records"] = keep
        self.assertEqual(gone, 1)
        c, problems = TG.kr1_findings(STATE["doc"], out, STATE["plan"])
        self.assertTrue(any(victim in x and "0 kind link(s) into class:view" in x for x in problems), problems)
        # (b) the output rows: a second link for it is named too (none with two)
        out2 = copy.deepcopy(STATE["out"])
        for st in out2["steps"]:
            recs = []
            for r in st["records"]:
                recs.append(r)
                if r.get("action") == "CREATE-RELATIONSHIP" and r.get("object") == victim and r.get("target") == "class:view":
                    recs.append(copy.deepcopy(r))
            st["records"] = recs
        c2, problems2 = TG.kr1_findings(STATE["doc"], out2, STATE["plan"])
        self.assertTrue(any(victim in x and "2 kind link(s) into class:view" in x for x in problems2), problems2)
        # (c) the table text: the line of the view leaves, and the table's own check reads the lines as not the plan's
        text = "\n".join(ln for ln in STATE["lx1_table"].split("\n") if not re.match(r"R\d+ IF action is CREATE-VIEW AND object is %s " % re.escape(json.dumps(victim)), ln))
        red = TG.check_lx1_table_text(text, STATE["plan"], STATE["app_rows"])
        self.assertTrue(red, red)
        # the control: the real plan, text and output are green
        c3, problems3 = TG.kr1_findings(STATE["doc"], STATE["out"], STATE["plan"])
        self.assertEqual(problems3, [])
        self.assertEqual(TG.check_lx1_table_text(STATE["lx1_table"], STATE["plan"], STATE["app_rows"]), [])

    def test_p2_the_two_new_names_read_his_word_and_with_a_sentence_and_none_as_invented_without_one(self):
        sf = os.path.join(REPO, "planning", "method", "AWIG-NAMES-SENTENCES-2026-10-27.tsv")          # mtr's one sentence for class:operation stands at the end of this file (board :10078)
        res = NA.audit(STATE["runs"], LEXICON, WORDS, STATE["sources"], sf, [(OLD_CLASS, NEW_CLASS, ":8424 and :8548 (3)")])
        grp = dict((r["name"], r["group"]) for r in res["names"])
        self.assertEqual([grp[n] for n in ("class:operation", "class:view")], ["INVENTED WITH SENTENCE", "HIS WORD"])
        uses = dict((r["name"], r["uses"]) for r in res["names"])
        self.assertEqual([uses[n] for n in ("class:operation", "class:view")], [AU("class:operation"), AU("class:view")])          # the committed figure of the audit for the open 'uses' column of the second addendum of the filed table
        self.assertEqual([r["name"] for r in res["names"] if r["group"] == NA.G_PENDING and r["name"].startswith("class:")], [])
        self.assertEqual(NA.coverage_problems(res), [])
        # without the sentences file the same name reads as invented and pending: the sentence is what lets it stand
        res0 = NA.audit(STATE["runs"], LEXICON, WORDS, STATE["sources"], None, [(OLD_CLASS, NEW_CLASS, ":8424 and :8548 (3)")])
        grp0 = dict((r["name"], r["group"]) for r in res0["names"])
        self.assertEqual([grp0[n] for n in ("class:operation", "class:view")], [NA.G_PENDING, "HIS WORD"])

    # ---- mtr's added case (board :10087, his ADD9 part G1): the held world's table holds none of the new lines -------------------------------------------------------------------------------
    def held_hits(self, held_text, plan):
        """-> [(line id, ruling named by the line's comment)] for every line of the kind function in the held table that is not one of KR1's 34 (a KR1 line stands on KR1_RULING and the info pattern's birth line on it)."""
        hits = []
        for x in plan["kind_lines"]:
            m = re.search(r"(?m)^# %s \| ids [^|]*\| [^|]*\| place: [^|]*\| treatment: [^|]*\| ruling: (\S+) \|" % x["lid"], held_text)
            if m and not (x["kind"] in ("KIND-BIRTH", "KIND-LINK") and x["ruling"] == TG.KR1_RULING):
                hits.append((x["lid"], m.group(1)))
            elif re.search(r"(?m)^%s " % x["lid"], held_text) and not (x["kind"] in ("KIND-BIRTH", "KIND-LINK") and x["ruling"] == TG.KR1_RULING):
                hits.append((x["lid"], "(the line stands with its comment gone)"))
        return hits

    def test_p2_the_held_worlds_table_holds_none_of_the_frame_of_part_1_and_none_of_the_lines_of_part_2(self):
        plan = STATE["plan"]
        held = TG.kl1_without_frame(STATE["lx1_table"])
        self.assertEqual(self.held_hits(held, plan), [])
        # each line that left is named by its comment's ruling: one of the constitution's three rulings, taken BY NAME (the kind classes', the record's, the value links' and dimension births')
        rulings = collections.Counter()
        for x in plan["kind_lines"]:
            if x["kind"].startswith("FRAME-"):
                m = re.search(r"(?m)^# %s \| ids [^|]*\| [^|]*\| place: [^|]*\| treatment: [^|]*\| ruling: (\S+) \|" % x["lid"], STATE["lx1_table"])
                self.assertIsNotNone(m, x["lid"])
                rulings[m.group(1)] += 1
                self.assertIn(m.group(1), (TG.KL1_RULING, TG.KL1_RECORD_RULING, TG.KL1_VALUE_RULING, TG.KL1_EXISTENCE_RULING), x["lid"])
        self.assertEqual(dict(rulings), dict(collections.Counter(x["ruling"] for x in plan["kind_lines"] if x["kind"].startswith("FRAME-"))))          # the written comments' reading against the plan's field
        for x in kl1_part2_lines(plan):
            self.assertEqual(x["ruling"], TG.KL1_RULING)          # the 147 lines of part 2 all stand on the ruling the held switch drops
        # what stays is KR1's lines and nothing of the kind function but them
        stay = [x["lid"] for x in plan["kind_lines"] if re.search(r"(?m)^%s " % x["lid"], held)]
        self.assertEqual(stay, [x["lid"] for x in plan["kind_lines"] if not x["kind"].startswith("FRAME-")])
        # the plant of the case, on a copy: ONE line of part 2 written with the info pattern's older ruling (KR1's :8563) is NOT dropped, and the case reads it in the held table, red
        victim = next(x for x in kl1_part2_lines(plan) if x["kind"] == "FRAME-THING-LINK" and x["op"] == "op:CREATE-RELATIONSHIP")
        bad = re.sub(r"(?m)^(# %s \| ids [^|]*\| [^|]*\| place: [^|]*\| treatment: [^|]*\| ruling: )%s( \|)" % (victim["lid"], re.escape(TG.KL1_RULING)), r"\g<1>%s\2" % TG.KR1_RULING, STATE["lx1_table"])
        self.assertNotEqual(bad, STATE["lx1_table"])
        held_bad = TG.kl1_without_frame(bad)
        hits = self.held_hits(held_bad, plan)
        self.assertEqual(hits, [(victim["lid"], TG.KR1_RULING)])          # red: the stray line is read in the held table, named with the older ruling its comment carries
        # and a birth line of a class of part 2 written with the older ruling (the info pattern) is read the same way
        birth = next(x for x in kl1_part2_lines(plan) if x["kind"] == "FRAME-BIRTH" and x["tmpl"]["object"] == "class:view")
        bad2 = re.sub(r"(?m)^(# %s \| ids [^|]*\| [^|]*\| place: [^|]*\| treatment: [^|]*\| ruling: )%s( \|)" % (birth["lid"], re.escape(TG.KL1_RULING)), r"\g<1>%s\2" % TG.KR1_RULING, STATE["lx1_table"])
        self.assertEqual(self.held_hits(TG.kl1_without_frame(bad2), plan), [(birth["lid"], TG.KR1_RULING)])


class TestL8KL1Part4aTheFourActorClasses(unittest.TestCase):
    """AWIG-KL1 version 3 part 4a: human, system, ai and program (found names of the names part N1) are LISTED as kind classes by the one kind function: each a kind link into class:class and a member line into class:kind, NO birth.
    The four are read from the pack's rows (CREATE-ACTOR's actor_class values and the one live pack:actor-classes row), never typed in the tool."""

    def lines(self):
        return kl1_actor_lines(STATE["plan"])

    def test_p4a_the_reader_gives_the_four_from_the_packs_rows_in_the_packs_order(self):
        names, at = TG.kl1_actor_classes(rows_of(STATE["doc"]))
        self.assertEqual(names, KL1_ACTORS)
        row = rows_of(STATE["doc"])[at]
        self.assertEqual((row["action"], row["object"]), ("CREATE-INFO", "pack:actor-classes"))
        self.assertTrue((row.get("payload") or {}).get("text"))          # the live row (the one with the text, whose levels I1 writes), not the first row of the object

    def test_p4a_the_reader_returns_the_row_that_i1_writes_not_a_row_chosen_by_hand(self):
        rows = rows_of(STATE["doc"])
        both = [i for i, r in enumerate(rows) if r.get("object") == "pack:actor-classes" and (r.get("payload") or {}).get("levels")]
        self.assertEqual(len(both), 2)          # the pack holds the object twice, with levels in each
        _names, at = TG.kl1_actor_classes(rows)
        self.assertEqual(at, [i for i in both if (rows[i].get("payload") or {}).get("text")][0])
        self.assertEqual(sum(1 for i in both if (rows[i].get("payload") or {}).get("text")), 1)
        cond, prob = TG.kr1_cond(rows, at)
        self.assertIsNone(prob)
        self.assertTrue(cond.endswith('AND payload has "text"'), cond)

    def test_p4a_the_tool_types_no_actor_class_word_in_the_reader_or_the_kind_function(self):
        import ast
        tree = ast.parse(read(TOOL).decode("utf-8"))
        for name in ("kl1_actor_classes", "kr1_lines"):
            fn = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == name)
            doc = ast.get_docstring(fn, clean=False)
            words = set(n.value for n in ast.walk(fn) if isinstance(n, ast.Constant) and isinstance(n.value, str) and n.value != doc)
            for w in KL1_ACTORS:
                self.assertNotIn(w, words, "%s types %s" % (name, w))

    def test_p4a_eight_lines_numbered_after_the_31_each_actor_one_kind_link_and_one_member_line_and_no_birth(self):
        ls = self.lines()
        ids = [int(re.match(r"R(\d+) ", l).group(1)) for l in STATE["lx1_table"].split("\n") if re.match(r"R\d+ ", l)]          # the written table's order: the second reading
        links31 = [int(x["lid"][1:]) for x in STATE["plan"]["kind_lines"] if x["kind"] == "KIND-LINK"]
        self.assertEqual(ids[-len(ls) - len(links31):], links31 + [int(x["lid"][1:]) for x in ls])          # the lines of the four stand last, directly after the member lines of the info rows, in one run
        self.assertEqual([x["kind"] for x in ls], ["FRAME-KIND-LINK", "FRAME-MEMBER"] * 4)
        self.assertEqual([(x["tmpl"]["object"], x["tmpl"]["target"]) for x in ls],
                         [(a, t) for a in KL1_ACTORS for t in ("class:class", "class:kind")])
        self.assertTrue(all(x["tmpl"]["action"] == "CREATE-RELATIONSHIP" and x["tmpl"]["payload"] == {"geometry": "IN"} and x["where"] == "AFTER" for x in ls))          # AFTER the live row of pack:actor-classes: the four stand after their first use
        self.assertEqual([x for x in STATE["plan"]["kind_lines"] if x["tmpl"].get("action") == "found-name" and x["tmpl"]["object"] in KL1_ACTORS], [])          # N1 bears the names
        self.assertEqual(len(set(x["row"] for x in ls)), 1)          # at ONE anchor row: the live row of pack:actor-classes, the row the reader returns, and not the frame's head (the pack's row 4)
        names, at = TG.kl1_actor_classes(rows_of(STATE["doc"]))
        self.assertEqual(set(x["row"] for x in ls), {at})
        self.assertNotEqual(at, STATE["plan"]["kind_lines"][0]["row"])
        self.assertGreater(at, STATE["plan"]["kind_lines"][0]["row"])
        for x in ls:
            self.assertTrue(x["text"].startswith("%s IF action is CREATE-INFO AND object is \"pack:actor-classes\" AND payload has \"text\" THEN INSERT AFTER row WITH " % x["lid"]), x["text"])
        self.assertEqual(TG.lx1_generation_conservation(STATE["plan"]), [])

    def test_p4a_each_line_names_the_ruling_9977_in_its_comment_and_10033_in_its_text_so_the_held_switch_drops_it(self):
        text = STATE["lx1_table"]
        held = TG.kl1_without_frame(text)
        for x in self.lines():
            m = re.search(r"(?m)^# %s \| ids [^|]*\| [^|]*\| place: [^|]*\| treatment: [^|]*\| ruling: (\S+) \| (.*)$" % x["lid"], text)
            self.assertIsNotNone(m, x["lid"])
            self.assertEqual(m.group(1), TG.KL1_RULING)
            self.assertIn(":10033", m.group(2), x["lid"])
            self.assertIsNone(re.search(r"(?m)^%s " % x["lid"], held), x["lid"])

    def test_p4a_the_frame_check_reads_the_actor_classes_from_the_lines_and_is_green_on_plan_text_and_output(self):
        p = STATE["plan"]
        self.assertEqual(TG.kl1_frame_findings(TG.kl1_plan_entries(p)), [])
        self.assertEqual(TG.kl1_frame_findings(TG.kl1_text_entries(STATE["lx1_table"], set(x["lid"] for x in p["kind_lines"]))), [])
        c, problems = TG.kr1_findings(STATE["doc"], STATE["out"], p)
        self.assertEqual(problems, [])
        self.assertEqual(sorted(c["actor classes"]), sorted(KL1_ACTORS))

    def test_p4a_plant_ai_member_line_out_is_named_red_in_the_plan_the_text_and_the_output(self):
        ai_member = [x for x in self.lines() if x["tmpl"]["object"] == "ai" and x["tmpl"]["target"] == "class:kind"]
        self.assertEqual(len(ai_member), 1)
        e = [x for x in TG.kl1_plan_entries(STATE["plan"]) if not (x[2].get("object") == "ai" and x[2].get("target") == "class:kind")]
        self.assertEqual(TG.kl1_frame_findings(e), ["the kind class ai has 0 member line(s) into class:kind, it owes exactly one"])
        text = "\n".join(ln for ln in STATE["lx1_table"].split("\n") if not ln.startswith(ai_member[0]["lid"] + " "))
        red = TG.check_lx1_table_text(text, STATE["plan"], STATE["app_rows"])
        self.assertTrue(any("ai has 0 member line(s) into class:kind" in x for x in red), red)
        out = copy.deepcopy(STATE["out"])
        for st in out["steps"]:
            st["records"] = [r for r in st["records"] if not (r.get("action") == "CREATE-RELATIONSHIP" and r.get("object") == "ai" and r.get("target") == "class:kind")]
        _c, problems = TG.kr1_findings(STATE["doc"], out, STATE["plan"])
        self.assertTrue(any("ai has 0 member line(s) into class:kind" in x for x in problems), problems)
        self.assertEqual(TG.check_lx1_table_text(STATE["lx1_table"], STATE["plan"], STATE["app_rows"]), [])          # the control

    def test_p4a_an_actor_class_with_no_kind_link_or_two_or_born_twice_is_refused(self):
        e = TG.kl1_plan_entries(STATE["plan"])
        no_link = [x for x in e if not (x[2].get("object") == "program" and x[2].get("target") == "class:class")]
        self.assertEqual(TG.kl1_frame_findings(no_link), ["program has 0 kind link(s) into class:class, it owes exactly one"])
        i = next(i for i, x in enumerate(e) if x[2].get("object") == "human" and x[2].get("target") == "class:class")
        two = e[:i + 1] + [("R9999", "BEFORE", dict(e[i][2]))] + e[i + 1:]
        self.assertEqual(TG.kl1_frame_findings(two), ["human has 2 kind link(s) into class:class, it owes exactly one"])
        born = [("R9001", "BEFORE", {"action": "found-name", "object": "system"}), ("R9002", "BEFORE", {"action": "found-name", "object": "system"})]
        self.assertEqual(TG.kl1_frame_findings(born + e), ["system is born 2 times, it owes exactly one birth"])
        one_birth = [("R9001", "BEFORE", {"action": "found-name", "object": "system"})]
        self.assertEqual(TG.kl1_frame_findings(one_birth + e), [])          # born outside this part's lines by N1: a birth in the entries is lawful once, and before the class of classes

    def test_p4a_a_found_name_born_after_a_line_that_names_it_is_refused(self):
        e = TG.kl1_plan_entries(STATE["plan"])
        late = e + [("R9003", "BEFORE", {"action": "found-name", "object": "human"})]
        self.assertTrue(any("names human in its object before the birth of the class" in x for x in TG.kl1_frame_findings(late)))

    def test_p4a_a_pack_actor_in_two_kind_classes_or_in_none_is_named_by_the_output_check(self):
        out = copy.deepcopy(STATE["out"])
        rows = [r for st in out["steps"] for r in st["records"]]
        link = next(r for r in rows if r.get("action") == "CREATE-RELATIONSHIP" and r.get("object") == "owner" and r.get("target") == "human")
        extra = dict(link, target="class:record")
        out["steps"][-1]["records"].append(extra)
        _c, problems = TG.kr1_findings(STATE["doc"], out, STATE["plan"])
        self.assertTrue(any("owner" in x and "kind class" in x for x in problems), problems)
        out2 = copy.deepcopy(STATE["out"])
        for st in out2["steps"]:
            st["records"] = [r for r in st["records"] if not (r.get("action") == "CREATE-RELATIONSHIP" and r.get("object") == "SYSTEM" and r.get("target") == "system")]
        _c, problems2 = TG.kr1_findings(STATE["doc"], out2, STATE["plan"])
        self.assertTrue(any("SYSTEM" in x and "kind class" in x for x in problems2), problems2)

    def test_p4a_stop_i_the_live_actor_classes_row_that_cannot_be_told_refuses(self):
        def no_write(r):
            if r.get("object") == "pack:actor-classes" and (r.get("payload") or {}).get("text"):
                r = copy.deepcopy(r)
                r["payload"]["levels"] = ["human", "ai \u2014 not a name"]
            return [r]
        with self.assertRaises(TG.Refusal) as cm:
            kl1_plan_of(kl1_mutated_doc(no_write))
        self.assertIn("pack:actor-classes", str(cm.exception))
        def two_write(r):
            if r.get("object") == "pack:actor-classes" and not (r.get("payload") or {}).get("text"):
                r = copy.deepcopy(r)
                r["payload"]["levels"] = ["human", "ai"]
            return [r]
        with self.assertRaises(TG.Refusal) as cm2:
            kl1_plan_of(kl1_mutated_doc(two_write))
        self.assertIn("pack:actor-classes", str(cm2.exception))

    def test_p4a_a_pack_with_actor_classes_and_no_row_of_the_levels_has_no_row_to_stand_after_and_refuses(self):
        doc = kl1_mutated_doc(lambda r: [] if r.get("object") == "pack:actor-classes" else [r])
        self.assertEqual(TG.kl1_actor_classes(rows_of(doc))[1], None)
        with self.assertRaises(TG.Refusal) as cm:
            kl1_plan_of(doc)
        self.assertIn("no row to stand after", str(cm.exception))

    def test_p4a_a_pack_whose_live_row_lists_two_levels_gives_those_two_and_the_pack_actors_classes(self):
        def cut(r):
            if r.get("object") == "pack:actor-classes" and (r.get("payload") or {}).get("text"):
                r = copy.deepcopy(r)
                r["payload"]["levels"] = ["human", "ai"]
            return [r]
        p = kl1_plan_of(kl1_mutated_doc(cut))
        self.assertEqual(TG.lx1_generation_conservation(p), [])

    def test_p4a_the_names_audit_gains_no_name(self):
        res = STATE["audit"]
        self.assertEqual(len(res["names"]), AG("names"))          # the count the baseline holds


class TestL9KL1Part4bTheRules(unittest.TestCase):
    """AWIG-KL1 version 3 part 4b: each of the 96 rules of the old pack (its 95 rows of the act CREATE-RULE and its one row of the act GRANT) has ONE kind link into class:rule, which is born ONCE in the frame by the one kind function;
    kr1_findings pairs old and output rows by object and rank; a tier is no kind."""

    def lines(self):
        return kl1_rule_lines(STATE["plan"])

    def old_rules(self):
        return [r for r in rows_of(STATE["doc"]) if r.get("action") in ("CREATE-RULE", "GRANT")]

    def test_p4b_the_act_table_tells_two_acts_one_word_and_one_named_mapping_gives_the_output_act(self):
        self.assertEqual([(a, w) for a, w in TG.KL1_ACT_KIND if w == "rule"], [("CREATE-RULE", "rule"), ("GRANT", "rule")])
        self.assertEqual(TG.KL1_OUT_ACT, {TG.RULE_ACTION: TG.DRAFT_ACT, TG.GRANT_ACTION: TG.DRAFT_ACT})          # built from the parts' own constants, R1's two and G1's one
        import ast
        tree = ast.parse(read(TOOL).decode("utf-8"))
        for name in ("kr1_lines", "kr1_findings"):
            fn = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == name)
            doc = ast.get_docstring(fn, clean=False)
            words = set(n.value for n in ast.walk(fn) if isinstance(n, ast.Constant) and isinstance(n.value, str) and n.value != doc)
            for w in ("rule", "draft-rule", "CREATE-RULE", "GRANT", "grant:founding-openness"):
                self.assertNotIn(w, words, "%s types %s" % (name, w))

    def test_p4b_class_rule_is_born_once_with_a_kind_link_and_a_member_line_and_ninety_six_links_follow(self):
        ls = self.lines()
        n_rules = len(self.old_rules())          # the second reading: the pack's own rows of the two acts
        self.assertEqual(len(ls), 3 + n_rules)
        self.assertEqual([x["kind"] for x in ls], ["FRAME-BIRTH", "FRAME-KIND-LINK", "FRAME-MEMBER"] + ["FRAME-THING-LINK"] * n_rules)
        self.assertEqual([(x["tmpl"]["action"], x["tmpl"]["object"]) for x in ls[:1]], [("found-name", "class:rule")])
        self.assertEqual([(x["tmpl"]["object"], x["tmpl"]["target"]) for x in ls[1:3]], [("class:rule", "class:class"), ("class:rule", "class:kind")])
        self.assertEqual(set(x["tmpl"]["target"] for x in ls[3:]), {"class:rule"})
        self.assertTrue(all(x["tmpl"]["payload"] == {"geometry": "IN"} and x["where"] == "AFTER" and x["ruling"] == TG.KL1_RULING for x in ls[3:]))
        births = [x for x in STATE["plan"]["kind_lines"] if x["tmpl"].get("action") == "found-name" and x["tmpl"]["object"] == "class:rule"]
        self.assertEqual(len(births), 1)          # born ONCE however many acts tell the word
        ids = [int(x["lid"][1:]) for x in ls]
        self.assertEqual(ids, sorted(ids))          # the order by anchor row
        inside = [x for x in STATE["plan"]["kind_lines"] if ids[0] < int(x["lid"][1:]) < ids[-1] and x not in ls]
        self.assertTrue(all(x["ruling"] not in KL1_OWN for x in inside))          # between the lines of the class stand no other lines of the kinds: only lines of another ruling (the class's own value link)

    def test_p4b_the_anchor_is_the_packs_row_five_and_the_frame_head_does_not_move(self):
        ls = self.lines()
        rows = rows_of(STATE["doc"])
        self.assertEqual(ls[0]["row"], 4)
        self.assertEqual((rows[4]["action"], rows[4]["object"]), ("CREATE-RULE", "REL-LAW-TWO-ENDS"))
        head = next(x for x in STATE["plan"]["kind_lines"] if x["ruling"] in KL1_OWN)          # the first line of the kinds: lines of another ruling (the dimension births of the value ruling) stand before it at the same row, and are no part of this frame
        self.assertEqual((head["tmpl"]["object"], head["row"]), ("class:class", 3))          # the head stays at the pack's row 4, before the first class of the kinds
        self.assertTrue(all(x["row"] == 4 for x in ls[:3]))

    def test_p4b_one_link_after_each_rule_row_and_after_the_grant_row_by_its_own_condition(self):
        ls = self.lines()[3:]
        rows = rows_of(STATE["doc"])
        old = [i for i, r in enumerate(rows) if r.get("action") in ("CREATE-RULE", "GRANT")]
        self.assertEqual(sorted(x["row"] for x in ls), old)          # one link for each row of the two acts
        self.assertEqual(len(set(x["row"] for x in ls)), len(old))
        g = [x for x in ls if rows[x["row"]]["action"] == "GRANT"]
        self.assertEqual(len(g), 1)
        self.assertEqual((rows[g[0]["row"]]["object"], g[0]["row"] + 1), ("grant:founding-openness", [i for i, r in enumerate(rows) if r.get("action") == "GRANT"][0] + 1))
        self.assertTrue(g[0]["text"].startswith('%s IF action is GRANT AND object is "grant:founding-openness" THEN INSERT AFTER row WITH ' % g[0]["lid"]), g[0]["text"])
        r5 = [x for x in ls if x["row"] == 4][0]
        self.assertTrue(r5["text"].startswith('%s IF action is CREATE-RULE AND object is "REL-LAW-TWO-ENDS" THEN INSERT AFTER row WITH ' % r5["lid"]), r5["text"])
        self.assertEqual(TG.lx1_generation_conservation(STATE["plan"]), [])

    def test_p4b_a_tier_is_no_kind_no_tier_class_is_listed_by_class_kind(self):
        e = TG.kl1_plan_entries(STATE["plan"])
        listed = set(t["object"] for _l, _p, t in e if t.get("target") == "class:kind")
        for tier in ("class:constitutional", "class:ordinary", "class:owner"):
            self.assertNotIn(tier, listed)
        self.assertIn("class:rule", listed)
        self.assertEqual(TG.kl1_frame_findings(e), [])
        self.assertEqual(TG.kl1_frame_findings(TG.kl1_text_entries(STATE["lx1_table"], set(x["lid"] for x in STATE["plan"]["kind_lines"]))), [])

    def test_p4b_the_checks_are_green_on_the_real_output_and_name_class_rule_in_the_frame(self):
        c, problems = TG.kr1_findings(STATE["doc"], STATE["out"], STATE["plan"])
        self.assertEqual(problems, [])
        self.assertIn("class:rule", c["frame classes"])

    def test_p4b_the_output_holds_96_draft_rows_and_the_grants_stands_among_the_rules(self):
        rows = rows_of(STATE["out"])
        dr = [(i, r["object"]) for i, r in enumerate(rows) if r.get("action") == TG.DRAFT_ACT]
        self.assertEqual(len(dr), 96)
        gi = [i for i, o in dr if o == "grant:founding-openness"]
        self.assertEqual(len(gi), 1)
        self.assertTrue(dr[0][0] < gi[0] < dr[-1][0])          # in the middle: a pairing by position would misalign after it

    def test_p4b_each_of_the_96_rules_has_one_link_into_class_rule_after_its_row_in_the_output(self):
        rows = rows_of(STATE["out"])
        for o in self.old_rules():
            j = [i for i, r in enumerate(rows) if r.get("action") == TG.DRAFT_ACT and r.get("object") == o["object"]]
            self.assertEqual(len(j), 1, o["object"])
            nxt = next((x for x in range(j[0] + 1, len(rows)) if TG.r1_is_original(rows[x])), len(rows))
            mine = [x for x in rows[j[0] + 1:nxt] if x.get("action") == "CREATE-RELATIONSHIP" and x.get("target") == "class:rule" and x.get("object") == o["object"]]
            self.assertEqual(len(mine), 1, o["object"])
        self.assertEqual(sum(1 for r in rows if r.get("action") == "CREATE-RELATIONSHIP" and r.get("target") == "class:rule" and r.get("object") != "class:rule" or False), 96)

    def test_p4b_plant_the_grants_kind_link_taken_out_is_named_red(self):
        out = copy.deepcopy(STATE["out"])
        for st in out["steps"]:
            st["records"] = [r for r in st["records"] if not (r.get("action") == "CREATE-RELATIONSHIP" and r.get("object") == "grant:founding-openness" and r.get("target") == "class:rule")]
        _c, problems = TG.kr1_findings(STATE["doc"], out, STATE["plan"])
        self.assertTrue(any("grant:founding-openness" in x and "0 kind link(s) into class:rule" in x for x in problems), problems)

    def test_p4b_plant_one_rules_kind_link_taken_out_is_named_red(self):
        out = copy.deepcopy(STATE["out"])
        victim = [r["object"] for r in rows_of(STATE["doc"]) if r.get("action") == "CREATE-RULE"][40]
        for st in out["steps"]:
            st["records"] = [r for r in st["records"] if not (r.get("action") == "CREATE-RELATIONSHIP" and r.get("object") == victim and r.get("target") == "class:rule")]
        _c, problems = TG.kr1_findings(STATE["doc"], out, STATE["plan"])
        self.assertTrue(any(victim in x and "0 kind link(s) into class:rule" in x for x in problems), problems)

    def _blocks(self, out):
        """-> (flat rows, [(start, end)] of each rule block from its draft row to the row before the next original row)"""
        rows = [r for st in out["steps"] for r in st["records"]]
        starts = [i for i, r in enumerate(rows) if r.get("action") == TG.DRAFT_ACT]
        res = []
        for i in starts:
            nxt = next((x for x in range(i + 1, len(rows)) if TG.r1_is_original(rows[x])), len(rows))
            res.append((i, nxt))
        return rows, res

    def test_p4b_plant_the_pairing_two_whole_rule_blocks_swapped_give_the_same_result_by_object(self):
        out = copy.deepcopy(STATE["out"])
        rows, blocks = self._blocks(out)
        (a0, a1), (b0, b1) = blocks[3], blocks[60]
        self.assertTrue(a1 <= b0)
        swapped = rows[:a0] + rows[b0:b1] + rows[a1:b0] + rows[a0:a1] + rows[b1:]
        self.assertEqual(len(swapped), len(rows))
        out["steps"] = [{"records": swapped}] + [dict(st, records=[]) for st in out["steps"][1:]]
        c0, p0 = TG.kr1_findings(STATE["doc"], STATE["out"], STATE["plan"])
        c1, p1 = TG.kr1_findings(STATE["doc"], out, STATE["plan"])
        self.assertEqual(p0, [])
        self.assertEqual(p1, p0)          # by object and rank the swap changes nothing; the zip by position would pair a rule with the other rule's link

    def test_p4b_plant_one_rule_draft_taken_out_names_that_rule_red(self):
        out = copy.deepcopy(STATE["out"])
        victim = [r["object"] for r in rows_of(STATE["doc"]) if r.get("action") == "CREATE-RULE"][20]
        for st in out["steps"]:
            st["records"] = [r for r in st["records"] if not (r.get("action") == TG.DRAFT_ACT and r.get("object") == victim)]
        _c, problems = TG.kr1_findings(STATE["doc"], out, STATE["plan"])
        self.assertTrue(any(victim in x for x in problems), problems)

    def test_p4b_class_rule_born_twice_is_refused_by_the_frame_check(self):
        e = TG.kl1_plan_entries(STATE["plan"])
        i = next(i for i, x in enumerate(e) if x[2].get("action") == "found-name" and x[2].get("object") == "class:rule")
        two = e[:i + 1] + [("R9999", "BEFORE", dict(e[i][2]))] + e[i + 1:]
        self.assertEqual(TG.kl1_frame_findings(two), ["class:rule is born 2 times, it owes exactly one birth"])

    def test_p4b_a_pack_with_no_grant_row_gives_one_link_for_each_rule_row_and_still_one_class(self):
        doc = kl1_mutated_doc(lambda r: [] if r.get("action") == "GRANT" else [r])
        p = kl1_plan_of(doc)
        self.assertEqual(len(kl1_rule_lines(p)), 3 + sum(1 for r in rows_of(doc) if r.get("action") == "CREATE-RULE"))          # the three of the class and one link for each rule row of the mutated pack
        self.assertEqual(sum(1 for x in p["kind_lines"] if x["tmpl"].get("action") == "found-name" and x["tmpl"]["object"] == "class:rule"), 1)
        self.assertEqual(TG.lx1_generation_conservation(p), [])

    def test_p4b_a_pack_with_no_rule_row_but_the_grant_still_bears_class_rule_once_at_the_grants_row(self):
        doc = kl1_mutated_doc(lambda r: [] if r.get("action") == "CREATE-RULE" else [r])
        p = kl1_plan_of(doc)
        ls = kl1_rule_lines(p)
        self.assertEqual(len(ls), 3 + sum(1 for r in rows_of(doc) if r.get("action") == "GRANT"))          # the three of the class and one link for each grant row left
        self.assertEqual(sum(1 for x in ls if x["tmpl"].get("action") == "found-name"), 1)
        self.assertEqual(TG.lx1_generation_conservation(p), [])

    def test_p4b_the_held_switch_drops_the_99_lines(self):
        text = STATE["lx1_table"]
        held = TG.kl1_without_frame(text)
        for x in self.lines():
            self.assertIsNone(re.search(r"(?m)^%s " % x["lid"], held), x["lid"])

    def test_p4b_the_names_audit_gains_class_rule_his_word_and_no_other_name(self):
        res = STATE["audit"]
        grp = dict((r["name"], r["group"]) for r in res["names"])
        self.assertEqual(grp["class:rule"], "HIS WORD")
        self.assertEqual(len(res["names"]), AG("names"))
        uses = dict((r["name"], r["uses"]) for r in res["names"])
        self.assertEqual((uses["class:class"], uses["class:kind"]), (AU("class:class"), AU("class:kind")))


class TestL10KL1Part2bTheBlobs(unittest.TestCase):
    """AWIG-KL1 version 3 part 2b: each distinct blob of the table's parts (T5, B1, R1, G1, IW1) has ONE kind link into class:blob, laid by the one kind function in LX1's part AFTER the blob's first host row (the lowest old row, ties by the lowest line id);
    class:blob is born ONCE, BEFORE the least first host row, kept out of the sort that picks the frame head; the blob lines take the last ids; the callers that pass nothing build no blob line. The real run is read in the new founding module's test."""

    def part(self, label, lid, name, i=None, op=None, kind="BLOBBIRTH", act=None):
        ln = {"lid": lid, "kind": kind, "tmpl": {"action": act or TG.BLOB_ACT, "object": name}, "where": "AFTER"}
        if i is not None:
            ln["i"] = i
        if op is not None:
            ln["op"] = op
        return ln

    def crafted(self):
        rows = rows_of(STATE["doc"])
        ops = [i for i, r in enumerate(rows) if r.get("action") == "CREATE-OP"]
        t5 = {"op_idx": ops, "lines": [self.part("T5", "R700", "blob:chk:op:X:0", op=rows[ops[3]]["object"], kind="BLOB"),
                                       self.part("T5", "R701", "blob:chk:op:X:0", op=rows[ops[3]]["object"], kind="LINK", act="parameter")]}
        b1 = {"lines": [self.part("B1", "R1840", "blob:aaaaaaaaaaaa", i=ops[5]), self.part("B1", "R1832", "blob:aaaaaaaaaaaa", i=ops[2]), self.part("B1", "R1834", "blob:bbbbbbbbbbbb", i=ops[2]),
                        self.part("B1", "R1836", "blob:cccccccccccc", i=ops[2], kind="LINK", act="parameter")]}
        r1 = {"lines": [self.part("R1", "R2392", "blob:dddddddddddd", i=ops[2], kind="TEXTBIRTH")]}
        g1 = {"lines": []}
        iw1 = {"lines": [self.part("IW1", "R3436", "blob:bbbbbbbbbbbb", i=ops[8])]}
        return rows, ops, {"T5": t5, "B1": b1, "R1": r1, "G1": g1, "IW1": iw1}

    def test_p2b_the_list_has_one_entry_for_each_distinct_blob_at_its_first_host_ties_by_the_lowest_line_id(self):
        rows, ops, plans = self.crafted()
        got = TG.kl1_blob_births(STATE["doc"], plans)
        self.assertEqual([(b["name"], b["row"], b["lid"], b["part"]) for b in got],
                         [("blob:aaaaaaaaaaaa", ops[2], "R1832", "B1"), ("blob:bbbbbbbbbbbb", ops[2], "R1834", "B1"), ("blob:dddddddddddd", ops[2], "R2392", "R1"), ("blob:chk:op:X:0", ops[3], "R700", "T5")])

    def test_p2b_a_line_that_is_no_blob_birth_gives_no_entry_and_a_t5_host_is_found_by_its_operations_object(self):
        rows, ops, plans = self.crafted()
        got = dict((b["name"], b) for b in TG.kl1_blob_births(STATE["doc"], plans))
        self.assertNotIn("blob:cccccccccccc", got)
        self.assertEqual(got["blob:chk:op:X:0"]["row"], ops[3])
        plans["T5"]["lines"][0]["op"] = "no such operation"
        with self.assertRaises(TG.Refusal):
            TG.kl1_blob_births(STATE["doc"], plans)

    def test_p2b_the_default_argument_builds_no_blob_line_and_the_plan_equals_the_one_the_callers_that_pass_nothing_get(self):
        p = TG.lx1_plan(STATE["doc"], STATE["prev"], STATE["app_rows"], EXPECT["first_id"])
        self.assertEqual(p["blobs"], [])
        self.assertEqual([(x["lid"], x["text"]) for x in p["kind_lines"]], [(x["lid"], x["text"]) for x in STATE["plan"]["kind_lines"]])

    def blobs3(self):
        rows = rows_of(STATE["doc"])
        return [{"name": "blob:p2b-a", "row": 3, "lid": "R1832", "part": "B1"}, {"name": "blob:p2b-b", "row": 3, "lid": "R1834", "part": "B1"}, {"name": "blob:p2b-c", "row": 4, "lid": "R2392", "part": "R1"}]

    def plan3(self):
        return TG.lx1_plan(STATE["doc"], STATE["prev"], STATE["app_rows"], EXPECT["first_id"], self.blobs3())

    def test_p2b_class_blob_is_born_once_before_the_least_first_host_and_each_blob_has_one_link_after_its_host(self):
        base, p = STATE["plan"], self.plan3()
        extra_all = p["kind_lines"][len(base["kind_lines"]):]
        extra = [x for x in extra_all if x["ruling"] in KL1_OWN]          # the lines of the kinds: those of the own rulings; the class's value link (another ruling) is set aside
        value = [x for x in extra_all if x["ruling"] not in KL1_OWN]
        self.assertEqual([(x["kind"], x["tmpl"]["object"]) for x in value], [("FRAME-VALUE-LINK", "class:blob")])          # the new class takes its own value link, once
        self.assertEqual(len(extra), 3 + len(self.blobs3()))          # the three of the class and one link for each blob
        self.assertEqual([x["kind"] for x in extra], ["FRAME-BIRTH", "FRAME-KIND-LINK", "FRAME-MEMBER"] + [TG.KL1_BLOB_LINK_KIND] * len(self.blobs3()))
        self.assertEqual(sum(1 for x in extra if x["tmpl"].get("action") == "found-name" and x["tmpl"]["object"] == "class:blob"), 1)          # born once
        self.assertEqual(TG.KL1_BLOB_LINK_KIND, "FRAME-BLOB-LINK")
        self.assertEqual((extra[0]["tmpl"]["action"], extra[0]["tmpl"]["object"], extra[0]["where"], extra[0]["row"]), ("found-name", "class:blob", "BEFORE", 3))
        self.assertEqual([(x["tmpl"]["object"], x["tmpl"]["target"]) for x in extra[1:3]], [("class:blob", "class:class"), ("class:blob", "class:kind")])
        self.assertEqual([(x["tmpl"]["object"], x["tmpl"]["target"], x["where"], x["row"]) for x in extra[3:]],
                         [("blob:p2b-a", "class:blob", "AFTER", 3), ("blob:p2b-b", "class:blob", "AFTER", 3), ("blob:p2b-c", "class:blob", "AFTER", 4)])
        self.assertTrue(all(x["ruling"] == TG.KL1_RULING and x["tmpl"].get("payload") == (None if x["kind"] == "FRAME-BIRTH" else {"geometry": "IN"}) for x in extra))
        self.assertEqual([int(x["lid"][1:]) for x in extra_all], list(range(base["kind_last_id"] + 1, base["kind_last_id"] + 1 + len(extra_all))))          # the last ids, after the actor lines
        self.assertEqual(p["kind_last_id"], base["kind_last_id"] + len(extra_all))
        self.assertEqual(p["info_rows"], base["info_rows"])          # no 'KIND-LINK' count moves

    def test_p2b_the_frame_head_and_every_earlier_line_stand_as_they_were_and_class_blob_is_kept_out_of_the_sort(self):
        base, p = STATE["plan"], self.plan3()
        self.assertEqual([(x["lid"], x["text"]) for x in p["kind_lines"][:len(base["kind_lines"])]], [(x["lid"], x["text"]) for x in base["kind_lines"]])
        self.assertEqual(p["kind_lines"][0]["row"], base["kind_lines"][0]["row"])

    def test_p2b_the_frame_check_the_table_check_and_the_conservation_stay_green_with_the_blob_lines(self):
        p = self.plan3()
        self.assertEqual(TG.kl1_frame_findings(TG.kl1_plan_entries(p)), [])
        self.assertEqual(TG.lx1_generation_conservation(p), [])
        text = TG.render_lx1_table(p, ["x"])
        self.assertEqual(TG.check_lx1_table_text(text, p, STATE["app_rows"]), [])

    def test_p2b_a_blob_with_no_link_leaves_class_blob_unused_and_a_second_link_is_named(self):
        p = self.plan3()
        entries = TG.kl1_plan_entries(p)
        no_links = [e for e in entries if e[2].get("target") != "class:blob" or e[2].get("object") == "class:blob"]
        self.assertTrue(any("class:blob" in x and "no thing of its kind" in x for x in TG.kl1_frame_findings(no_links)))
        twice = entries + [e for e in entries if e[2].get("object") == "blob:p2b-a"]
        self.assertEqual(TG.kl1_frame_findings(twice), [])          # the frame check counts the class, the per-blob check below counts the links

    def test_p2b_a_first_host_lower_than_the_frame_head_is_refused(self):
        low = [{"name": "blob:p2b-a", "row": 1, "lid": "R1832", "part": "B1"}]
        with self.assertRaises(TG.Refusal):
            TG.lx1_plan(STATE["doc"], STATE["prev"], STATE["app_rows"], EXPECT["first_id"], low)

    def test_p2b_the_held_switch_drops_every_blob_line(self):
        p = self.plan3()
        held = TG.kl1_without_frame(TG.render_lx1_table(p, ["x"]))
        for x in p["kind_lines"][len(STATE["plan"]["kind_lines"]):]:
            self.assertIsNone(re.search(r"(?m)^%s " % x["lid"], held), x["lid"])

    def test_p2b_the_ledger_counts_the_blob_links_among_the_frame_lines_and_the_old_counts_do_not_move(self):
        p = self.plan3()
        text = TG.render_lx1_ledger(p, [], [])
        table = TG.render_lx1_table(p, ["x"])          # the second source: the rendered table text, where each frame line leaves with its comment
        frame_in_text = (len(table.split("\n")) - len(TG.kl1_without_frame(table).split("\n"))) // 2
        self.assertIn("%d of those lines" % frame_in_text, text)
        self.assertIn("3 kind links of a blob", text)
        self.assertEqual(TG.render_lx1_ledger(STATE["plan"], [], []), TG.render_lx1_ledger(TG.lx1_plan(STATE["doc"], STATE["prev"], STATE["app_rows"], EXPECT["first_id"]), [], []))

    def test_p2b_the_one_capture_wraps_the_four_plans_counts_their_calls_and_puts_the_functions_back(self):
        before = (TG.checks_plan, TG.b1_plan, TG.r1_plan, TG.g1_plan)
        with TG.kl1_capture_plans() as got:
            self.assertEqual(sorted(got), ["B1", "G1", "R1", "T5"])
            self.assertTrue(all(v == {"plan": None, "calls": 0} for v in got.values()))
            self.assertTrue(all(a is not b for a, b in zip(before, (TG.checks_plan, TG.b1_plan, TG.r1_plan, TG.g1_plan))))
        self.assertEqual(before, (TG.checks_plan, TG.b1_plan, TG.r1_plan, TG.g1_plan))
        with TG.kl1_capture_plans(("B1",)) as one:
            self.assertEqual(sorted(one), ["B1"])
            self.assertIs(TG.checks_plan, before[0])
        self.assertIs(TG.b1_plan, before[1])

    def test_p2b_the_blob_list_of_the_captured_plans_refuses_a_plan_count_other_than_one(self):
        got = dict((k, {"plan": {"lines": []}, "calls": 1}) for k in TG.KL1_CAPTURED)
        self.assertEqual(TG.kl1_captured_blobs(STATE["doc"], got, {"lines": []}), [])
        for k, n in (("T5", 2), ("B1", 0), ("G1", 3)):
            bad = dict((a, dict(b)) for a, b in got.items())
            bad[k]["calls"] = n
            with self.assertRaises(TG.Refusal):
                TG.kl1_captured_blobs(STATE["doc"], bad, {"lines": []})
        with self.assertRaises(TG.Refusal):
            TG.kl1_captured_blobs(STATE["doc"], dict((k, v) for k, v in got.items() if k != "R1"), {"lines": []})

    # ---- the check of design point (4) on a crafted output: each distinct blob exactly one link, by the trail's insert record and by its place after its birth and its first host
    def out_case(self):
        op1, i1, op2 = {"action": "CREATE-OP", "object": "op1"}, {"action": "CREATE-INFO", "object": "i1"}, {"action": "CREATE-OP", "object": "op2"}
        cb = {"action": "found-name", "object": "class:blob"}
        ba, bb = {"action": TG.BLOB_ACT, "object": "blob:a"}, {"action": TG.BLOB_ACT, "object": "blob:b"}
        la = {"action": "CREATE-RELATIONSHIP", "object": "blob:a", "target": "class:blob"}
        lb = {"action": "CREATE-RELATIONSHIP", "object": "blob:b", "target": "class:blob"}
        rin = [op1, i1, op2]
        rout = [op1, cb, i1, ba, la, op2, bb, lb]
        plan = {"blobs": [{"name": "blob:a", "row": 1, "lid": "R10", "part": "B1"}, {"name": "blob:b", "row": 2, "lid": "R11", "part": "B1"}],
                "kind_lines": [{"kind": "FRAME-BIRTH", "lid": "R7", "tmpl": {"action": "found-name", "object": "class:blob"}},
                               {"kind": TG.KL1_BLOB_LINK_KIND, "lid": "R10", "tmpl": {"object": "blob:a", "target": "class:blob"}}, {"kind": TG.KL1_BLOB_LINK_KIND, "lid": "R11", "tmpl": {"object": "blob:b", "target": "class:blob"}}]}
        rec = [{"kind": "insert", "line": "R7", "new_row": 2, "anchor_new_row": 3}, {"kind": "insert", "line": "R10", "new_row": 5, "anchor_new_row": 3}, {"kind": "insert", "line": "R11", "new_row": 8, "anchor_new_row": 6}]
        return plan, rin, rout, rec, (la, lb, cb)

    def test_p2b_the_blob_check_is_green_on_a_whole_output(self):
        plan, rin, rout, rec, _x = self.out_case()
        self.assertEqual(TG.kl1_blob_findings(plan, rin, rout, rec), [])

    def test_p2b_plant_one_blobs_link_left_out_is_named_red(self):
        plan, rin, rout, rec, (la, lb, cb) = self.out_case()
        out = [r for r in rout if r is not la]
        red = TG.kl1_blob_findings(plan, rin, out, rec)
        self.assertTrue(any("blob:a" in x and "0 link row" in x for x in red), red)          # the later blob's record is stale only because the plant took a row out of the copy

    def test_p2b_plant_one_blobs_link_moved_to_a_later_host_is_named_red(self):
        plan, rin, rout, rec, (la, lb, cb) = self.out_case()
        out = [r for r in rout if r is not la]
        out.insert(len(out), la)          # after the host of the second blob
        red = TG.kl1_blob_findings(plan, rin, out, rec)
        self.assertTrue(any("blob:a" in x for x in red), red)

    def test_p2b_plant_a_link_before_its_blobs_birth_a_second_link_and_a_second_class_birth_are_named(self):
        plan, rin, rout, rec, (la, lb, cb) = self.out_case()
        out = list(rout)
        out.remove(la)
        out.insert(2, la)
        self.assertTrue(any("blob:a" in x for x in TG.kl1_blob_findings(plan, rin, out, rec)))
        twice = rout + [dict(la)]
        self.assertTrue(any("blob:a" in x or "link" in x for x in TG.kl1_blob_findings(plan, rin, twice, rec)))
        born_twice = rout + [dict(cb)]
        self.assertTrue(any("class:blob" in x for x in TG.kl1_blob_findings(plan, rin, born_twice, rec)))

    def test_p2b_a_plan_with_no_blob_has_no_blob_check(self):
        plan, rin, rout, rec, _x = self.out_case()
        plan = dict(plan, blobs=[])
        self.assertEqual(TG.kl1_blob_findings(plan, rin, rout, rec), [])


class TestTW1ThePlantsOfThePropertiesThatReplacedTheTotals(unittest.TestCase):
    """AWIG-TW1 part 3: each property that replaced a typed total can fail. A planted line of a lawful new kind and a new ruling, in a scratch copy of the plan (never the tool), enters none of the selections and leaves the order
    of the kinds equal; a planted extra line of an existing kind and an own ruling reds the order of the kinds; a pin changed in a scratch copy of the pins file is read by the module's reader and is not the pack's hash."""

    def planted(self, **over):
        plan = dict(STATE["plan"], kind_lines=copy.deepcopy(STATE["plan"]["kind_lines"]))
        kl = plan["kind_lines"]
        ln = copy.deepcopy(next(x for x in kl if x["kind"] == "FRAME-THING-LINK" and x["tmpl"].get("target") == "class:operation"))
        ln.update(over)
        kl.insert(len(kl) // 2, ln)
        return plan, ln

    def test_a_lawful_new_kind_of_line_with_a_new_ruling_enters_no_selection_and_no_order(self):
        plan, ln = self.planted(lid="R99999", kind="FRAME-A-LAWFUL-NEW-KIND", ruling=":99999")
        real = STATE["plan"]
        self.assertEqual([x["lid"] for x in kl1_frame_of(plan)], [x["lid"] for x in kl1_frame_of(real)])
        for sel in (kl1_part2_lines, kl1_actor_lines, kl1_rule_lines):
            self.assertEqual([x["lid"] for x in sel(plan)], [x["lid"] for x in sel(real)], sel.__name__)
        self.assertEqual(kl1_own_kinds(plan), kl1_own_kinds(real))
        self.assertEqual(kl1_own_kinds(plan), kl1_designed_kinds(STATE["doc"]))

    def test_an_extra_line_of_an_existing_kind_and_an_own_ruling_reds_the_order_of_the_kinds(self):
        plan, ln = self.planted(lid="R99998")
        self.assertEqual(ln["ruling"], TG.KL1_RULING)
        self.assertNotEqual(kl1_own_kinds(plan), kl1_designed_kinds(STATE["doc"]))
        self.assertEqual(kl1_own_kinds(STATE["plan"]), kl1_designed_kinds(STATE["doc"]))          # the control: the real plan

    def test_a_pin_changed_in_a_scratch_copy_of_the_pins_file_is_what_the_reader_gives_and_is_not_the_packs_hash(self):
        d = scratch_dir()
        planted = os.path.join(d, "PINS.tsv")
        text = DR.PINS_FILE and read(DR.PINS_FILE).decode("utf-8")
        real = DR.pin("PACK_SHA")
        write(planted, text.replace(real, ("0" if real[0] != "0" else "1") + real[1:]))
        keep = os.environ.get("AWIGOS_INPUT_PINS")
        os.environ["AWIGOS_INPUT_PINS"] = planted
        try:
            got = DR.pin("PACK_SHA")
        finally:
            if keep is None:
                del os.environ["AWIGOS_INPUT_PINS"]
            else:
                os.environ["AWIGOS_INPUT_PINS"] = keep
        self.assertNotEqual(got, real)
        self.assertEqual(sha(PACK), real)          # the control: the real pack is the real pin
        self.assertNotEqual(sha(PACK), got)          # the planted pin is not the pack's hash: a module that asserts the copy equals its pin reds


if __name__ == "__main__":
    unittest.main()
