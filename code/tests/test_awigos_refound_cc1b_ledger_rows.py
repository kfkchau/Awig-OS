# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a default-off flag on the new-founding driver that adds the 78 things of the ruled clause table and every operation the OS
# performs to a COPY of the by-reference candidate as rows, each a creator's assertion citing the sealing row's written form, its formula or declaration as rows, its English a blob by hash, no text in any row; and the count of the
# needed things read from those rows alone). HOST ONLY: scratch copies, no guest, no boot, no lock; the real pack, the held world and the three input files are only read. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-CC1B - THE LEDGER FLAG: tools/refound/new_founding.py --ledger-rows
(plan sha256 316f7acd2a566686d85cbede712221725a268e023bd8c170838c988d6f468161, archi's countersign at board :9377. The binding read for tests/suite_classes.py is the tool's path: tools/refound/new_founding.py.)

HOST ONLY. No hash and no count is typed here: every figure is read from the three input files (the ledger v0.20, the clause table v4, the operations side file), from the pack and the held world, or from the driver's own output (RR1O's rule).

  T0  static: the flag is default OFF and needs --by-reference; a wrong hash of any of the three inputs is a refusal (plan section 7 (b)); the driver adds no import
  U1  THE COUNT AT ZERO (A2 i): every needed thing (the 78, the ledger's 52 operation rows, the side file's rows) has its assertion row, its nesting link into the foundation world, its rows and its built-from rows, read from the added rows alone;
      the lines for W09, L25 and the operation CREATE-RULE each name the three
  U2  PLANT 1: one thing's assertion row dropped on a copy: the count names it (and the control is green first); a link, a row birth and a built-from row dropped each name their thing
  U3  THE CITE (A2 ii): every added row cites the sealing row's id and no rule; PLANT 2: one row cites a rule and is refused
  U4  NO TEXT (A2 iii): every piece an id, a number, a stand-in time or a sha256 reference; PLANT 3: a law sentence written into a detail is refused (and a text payload slot, and a name in a piece)
  U5  ORDER: no name is used before its birth; the foundation world is the first birth and the 78 follow in the ledger's order, then the operations
  U6  FIDELITY: the clause table rebuilds from the added rows and their blobs, line for line, all 1711 rows; every reference row equals the reference the table states
  U7  THE SIDE FILE (A2 v): TE1B's checks 1, 2 (on the delta), 3 and 6 green over it (the copied script); each side operation's declaration rows equal its old definition: inputs in order, every default on its input's row, each check on its param
  U8  KEY TERMS and OUTSIDE REFERENCES: the twelve seam acts and the two incarnation acts get no row and are listed; every built_from id outside the 78 gets no row and is listed
  U9  two builds are byte-equal
  U10 EVERY OPERATION THE OS PERFORMS (A2 i): each CREATE-OP name and action word of the pack and the held world, and each act kind, is named by a ledger T row, a side-file row or the key terms; PLANT: the side rows dropped, then one
      ledger row dropped, on copies: the accounting names the operation
  I1  THE DRIVER, flag off and on: every file of the flag-off run equals the same file of the flag-on run (CHECKS.txt gains only the CC1B checks); the copy equals the candidate plus LEDGER-ROWS.lines; the real pack and the held world are untouched
"""
import collections
import csv
import hashlib
import importlib.util
import json
import os
import re
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TOOL = os.path.join(REPO, "tools", "refound", "new_founding.py")
PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
EVIDENCE = os.path.join(REPO, "planning", "evidence")
HELD_WORLD = os.path.join(os.path.expanduser("~"), "gov" + "-lab", "gov" + "os-w4", "rec.jsonl")
STREAM = os.path.join(EVIDENCE, "C9-P5c0-THE-COPIER-WALK-SPIKE", "Q1-hash-acts.txt")
SORT_TABLE = os.path.join(REPO, "planning", "method", "AWIG-FACT-OR-FORM-SORT-2026-11-02.tsv")
BOARD = os.path.join(REPO, "planning", "build", "BOARD-EVENTS.log")

SCRATCH = []


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = keep
    return mod


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def readb(path):
    with open(path, "rb") as fh:
        return fh.read()


def sha(path):
    return hashlib.sha256(readb(path)).hexdigest()


def md5(path):
    return hashlib.md5(readb(path)).hexdigest()


def scratch():
    d = tempfile.mkdtemp(prefix="awigos-cc1b-")
    SCRATCH.append(d)
    return d


def tearDownModule():
    for d in SCRATCH:
        shutil.rmtree(d, ignore_errors=True)


NF = load("awigos_cc1b_driver_under_test", TOOL)
lf = NF.lf

# a synthetic base candidate: the names this flag reads, born in the first rows, and the check kinds the side file cites; the added rows follow its last row
BASE_NAMES = [NF.LR_FOUNDER, NF.LR_BIRTH, NF.LR_REL, NF.LR_SEAL, NF.LR_ROOT, NF.LR_EM, "require_prior", "value_domain", "live_slot", "live_present", "fingerprint",
              NF.LR_OP_BIRTH, NF.LR_OP_RULE, "BOOT-INT", "SOP", "SIGN-LAW", "ROOT-NEG-6", "SYSTEM", "class:operation"]          # the actor "owner" is NOT here on purpose: it is not born once in the real candidate, and the fallback is exercised
STAND_IN = "1A72Ui0000000"


def synthetic_base():
    names = "".join("%s\t%s\n" % (lf.id_text(i), nm) for i, nm in enumerate(BASE_NAMES, 1))
    lines = ["%s %s %s _ _ %s %s %s\n" % (lf.id_text(1), lf.id_text(2), lf.id_text(i), STAND_IN, STAND_IN, STAND_IN) for i in range(1, len(BASE_NAMES) + 1)]
    return lines, names


_BUILD = {}


def built():
    if "res" not in _BUILD:
        lines, names = synthetic_base()
        _BUILD["lines"], _BUILD["names"] = lines, names
        _BUILD["res"] = NF.lr_build(lines, names, REPO, PACK, HELD_WORLD)
        _BUILD["inputs"] = NF.lr_load_inputs(REPO)
    return _BUILD


def count_of(parsed, res):
    return NF.lr_count(parsed, res)


class T0Static(unittest.TestCase):
    def test_the_flag_is_default_off_and_the_driver_adds_no_import(self):
        args = NF.parse_args(["--pack", "p", "--held-world", "h", "--obs-stream", "s", "--out", "o", "--table2", "t"])
        self.assertIs(args.ledger_rows, False)
        self.assertIs(NF.parse_args(["--pack", "p", "--held-world", "h", "--obs-stream", "s", "--out", "o", "--table2", "t", "--ledger-rows"]).ledger_rows, True)
        for ln in read(TOOL).split("\n"):
            m = re.match(r"^(?:import|from) (\w+)", ln)
            if m:
                self.assertIn(m.group(1), ("argparse", "collections", "contextlib", "copy", "hashlib", "importlib", "io", "json", "os", "re", "shutil", "sys"), ln)

    def test_the_flag_needs_by_reference(self):
        args = NF.parse_args(["--pack", "p", "--held-world", "h", "--obs-stream", "s", "--out", "o", "--table2", "t", "--ledger-rows"])
        with self.assertRaises(NF.Refused) as cm:
            NF.ledger_rows_run(args, "o", [], "", [])
        self.assertIn("--by-reference", str(cm.exception))

    def test_a_different_hash_of_an_input_is_a_refusal(self):
        d = scratch()
        p = os.path.join(d, "x.tsv")
        with open(p, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("id\tterm\nW01\tdistinction\n")
        with self.assertRaises(NF.Refused) as cm:
            NF.lr_rows(p, NF.LR_LEDGER[1], "the ledger v0.20")
        self.assertIn("STOP", str(cm.exception))
        # the three inputs of the tree are the asserted ones (the control)
        led, clauses, side, extra = built()["inputs"]
        self.assertEqual((len(led), len(clauses)), (len(led), 1711))
        self.assertEqual(len(set(r["thing"] for r in clauses)), 78)

    def test_the_unsettled_gate_is_open(self):
        # plan section 7 (b): DELTA-v4.tsv holds no UNSETTLED row (the column), read from the file TE1E left
        folders = [x for x in os.listdir(EVIDENCE) if x.startswith("AWIG-TE1E-")]
        self.assertEqual(len(folders), 1)
        with open(os.path.join(EVIDENCE, folders[0], "DELTA-v4.tsv"), encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh, delimiter="\t", quoting=csv.QUOTE_NONE))
        self.assertTrue(rows)
        self.assertEqual([r["thing"] for r in rows if r["unsettled"] != "-"], [])


class U1Count(unittest.TestCase):
    def test_every_needed_thing_is_present_as_rows_and_the_named_lines_name_all_three(self):
        b = built()
        res = b["res"]
        parsed = NF.lr_parse(res["new_lines"])
        lines, missing = count_of(parsed, res)
        self.assertEqual(missing, [])
        led, clauses, side, extra = b["inputs"]
        self.assertEqual(len(lines), len(set(r["thing"] for r in clauses)) + len(extra) + len(side))          # AWIG-LG1 part 1: the things of the clause table, the things of the table with no clause line, the operations: read from the three tables
        for want in ("W09", "L25"):
            line = [x for x in lines if x.split("\t")[0] == want]
            self.assertEqual(len(line), 1, want)
            self.assertRegex(line[0], r"assertion line \d+\tlink line \d+\trows \d+ of \d+\tbuilt-from \d+ of \d+\tpresent$")
        op = [r["id"] for r in side if r["term"] == "CREATE-RULE"]
        self.assertEqual(len(op), 1)
        line = [x for x in lines if x.startswith(op[0] + "\t")][0]
        self.assertRegex(line, r"CREATE-RULE\tlaw row line \d+\tlink line \d+\trows \d+ of \d+\tbuilt-from \d+ of \d+\tpresent$")
        # W09 holds exactly the table's rows
        n_w09 = sum(1 for r in b["inputs"][1] if r["thing"] == "W09")
        self.assertRegex([x for x in lines if x.startswith("W09\t")][0], r"rows %d of %d" % (n_w09, n_w09))

    def test_the_count_text_reads_as_the_plan_says(self):
        b = built()
        res = b["res"]
        txt, missing = NF.lr_count_text(res, NF.lr_parse(res["new_lines"]), {"x": "y"})
        self.assertEqual(missing, [])
        self.assertIn("MISSING: 0", txt)
        self.assertIn("key terms listed apart", txt)
        self.assertIn("unaccounted: 0", txt)


class U2Plant1(unittest.TestCase):
    def assertNames(self, parsed_mut, res, thing, what):
        lines, missing = count_of(parsed_mut, res)
        self.assertEqual(missing, [thing], what)
        self.assertIn("MISSING", [x for x in lines if x.startswith(thing + "\t")][0])

    def test_plant_1_one_assertion_row_dropped_the_count_names_it(self):
        res = built()["res"]
        parsed = NF.lr_parse(res["new_lines"])
        self.assertEqual(count_of(parsed, res)[1], [])                                # the control is green first
        for thing in ("W09", "T-S-001", "T-S-070"):
            tid = res["ids"][thing]
            mut = [t for t in parsed if not (t[0] != "BAD" and t[2] in (res["birth"], res["op_birth"]) and t[3] == tid)]
            self.assertEqual(len(mut), len(parsed) - 1)
            lines, missing = count_of(mut, res)
            self.assertEqual(missing, [thing])
            self.assertIn("assertion row" if thing == "W09" else "row of the law", [x for x in lines if x.startswith(thing + "\t")][0])

    def test_an_operation_written_as_a_z_row_does_not_count_it_is_missing_its_row_of_the_law(self):
        res = built()["res"]
        parsed = NF.lr_parse(res["new_lines"])
        tid = res["ids"]["T-S-002"]
        mut = [tuple(list(t[:2]) + [res["birth"]] + list(t[3:6]) + [res["seal"]] + list(t[7:])) if (t[0] != "BAD" and t[2] == res["op_birth"] and t[3] == tid) else t for t in parsed]
        lines, missing = count_of(mut, res)
        self.assertEqual(missing, ["T-S-002"])
        self.assertIn("row of the law", [x for x in lines if x.startswith("T-S-002\t")][0])

    def test_a_dropped_link_a_dropped_row_and_a_dropped_built_from_row_each_name_their_thing(self):
        res = built()["res"]
        parsed = NF.lr_parse(res["new_lines"])
        tid = res["ids"]["L25"]
        link = [t for t in parsed if t[0] != "BAD" and t[2] == res["rel"] and t[3] == tid and t[4] == res["fw"]]
        self.assertEqual(len(link), 1)
        mut = [t for t in parsed if t is not link[0]]
        self.assertEqual(count_of(mut, res)[1], ["L25"])
        row = res["ids"]["L25.c1"]
        mut = [t for t in parsed if not (t[0] != "BAD" and t[2] == res["birth"] and t[3] == row)]
        self.assertEqual(count_of(mut, res)[1], ["L25"])
        bf = [t for t in parsed if t[0] != "BAD" and t[2] == res["rel"] and t[3] == tid and t[5] == res["field_built_from"]]
        self.assertTrue(bf)
        mut = [t for t in parsed if t is not bf[0]]
        self.assertEqual(count_of(mut, res)[1], ["L25"])

    def test_a_row_with_the_cite_changed_does_not_count_as_an_assertion(self):
        res = built()["res"]
        parsed = NF.lr_parse(res["new_lines"])
        tid = res["ids"]["W02"]
        mut = [tuple(list(t[:6]) + ["z.1"] + list(t[7:])) if (t[0] != "BAD" and t[2] == res["birth"] and t[3] == tid) else t for t in parsed]
        self.assertEqual(count_of(mut, res)[1], ["W02"])


class U3Cite(unittest.TestCase):
    def test_a_thing_cites_the_sealing_row_and_an_operation_is_a_row_of_the_law(self):
        res = built()["res"]
        parsed = NF.lr_parse(res["new_lines"])
        self.assertEqual(NF.lr_check_cite(parsed, res), [])
        names = dict((v, k) for k, v in res["ids"].items())
        z = [t for t in parsed if names[t[3]].split(".")[0] not in res["law"]]
        law = [t for t in parsed if names[t[3]].split(".")[0] in res["law"]]
        self.assertTrue(z and law)
        self.assertEqual(set(t[6] for t in z), {res["seal"]})
        self.assertNotIn(res["seal"], set(t[6] for t in law))
        self.assertEqual(res["seal"], lf.id_text(BASE_NAMES.index(NF.LR_SEAL) + 1))
        # every operation's birth is the act CREATE-OP and its rule is the old declaring row's own (NB1's form); the actor "owner" of FOUND-STORE is not born once here, so the founder stands
        for t in law:
            if names[t[3]] in res["law"] and t[2] in (res["birth"], res["op_birth"]):
                self.assertEqual(t[2], res["op_birth"])
                self.assertEqual((t[1], t[6]), res["law"][names[t[3]]])
        self.assertIn("FOUND-STORE", [o for o, _w in res["fallback"]])

    def test_the_rules_are_the_old_rows_own(self):
        b = built()
        res = b["res"]
        recs, held = NF.lr_old_definitions(PACK, HELD_WORLD)
        rules = dict((lf.id_text(i), nm) for i, nm in enumerate(BASE_NAMES, 1))
        for x in res["needed"]:
            if x["kind"] != "operation":
                continue
            old = NF.lr_old_row(x["term"], recs, held)
            if x["term"] in NF.LR_LEDGER_ONLY:                       # mtr :9486 (1): no old row, the founder and CAP-IS-LAW stand and the fallback is listed
                self.assertIsNone(old)
                self.assertEqual(res["law"][x["id"]][1], lf.id_text(BASE_NAMES.index(NF.LR_OP_RULE) + 1))
                self.assertIn(x["term"], [o for o, _w in res["fallback"]])
                continue
            self.assertIsNotNone(old, x["term"])
            if old[1] in BASE_NAMES:
                self.assertEqual(rules[res["law"][x["id"]][1]], old[1], x["term"])
        by = dict((x["term"], x["id"]) for x in res["needed"] if x["kind"] == "operation")
        self.assertEqual(rules[res["law"][by["attestation"]][1]], "BOOT-INT")                        # NB1's form: the held row's own actor and rule
        self.assertEqual(rules[res["law"][by["dual-audit-record"]][1]], "SOP")
        self.assertEqual(rules[res["law"][by["ACT-KIND-01"]][1]], "BOOT-INT")

    def _z_line(self, res):
        names = dict((v, k) for k, v in res["ids"].items())
        return next(i for i, ln in enumerate(res["new_lines"]) if names[ln.split(" ")[2].split(":")[0]].split(".")[0] not in res["law"])

    def test_plant_2_a_rule_cite_on_a_thing_is_refused(self):
        res = built()["res"]
        lines = list(res["new_lines"])
        i = self._z_line(res) + 5
        p = lines[i].split(" ")
        p[4] = lf.id_text(BASE_NAMES.index("BOOT-INT") + 1)               # a rule, as BOOT-INT is in the real candidate
        lines[i] = " ".join(p)
        bad = NF.lr_check_cite(NF.lr_parse(lines), res)
        self.assertEqual(len(bad), 1)
        self.assertIn("line %d" % (i + 1), bad[0])

    def test_plant_2b_an_operation_written_as_a_z_row_is_refused_by_name(self):
        res = built()["res"]
        names = dict((v, k) for k, v in res["ids"].items())
        j = next(i for i, ln in enumerate(res["new_lines"]) if ln.split(" ")[1] == res["op_birth"])
        lines = list(res["new_lines"])
        p = lines[j].split(" ")
        p[1], p[4] = res["birth"], res["seal"]                            # the birth as a creator's assertion citing the sealing row
        lines[j] = " ".join(p)
        bad = NF.lr_check_cite(NF.lr_parse(lines), res)
        self.assertEqual(len(bad), 2, bad)
        self.assertTrue(any("not a CREATE-OP row" in x for x in bad))
        self.assertTrue(any("cites %s" % res["seal"] in x for x in bad))
        # an operation's relationship row citing the sealing row alone
        k = next(i for i, ln in enumerate(res["new_lines"]) if ln.split(" ")[1] == res["rel"] and names[ln.split(" ")[2]].split(".")[0] in res["law"])
        lines = list(res["new_lines"])
        p = lines[k].split(" ")
        p[4] = res["seal"]
        lines[k] = " ".join(p)
        self.assertEqual(len(NF.lr_check_cite(NF.lr_parse(lines), res)), 1)

    def test_a_row_citing_nothing_is_refused_too(self):
        res = built()["res"]
        lines = list(res["new_lines"])
        p = lines[3].split(" ")
        p[4] = "_"
        lines[3] = " ".join(p)
        self.assertEqual(len(NF.lr_check_cite(NF.lr_parse(lines), res)), 1)


class U4NoText(unittest.TestCase):
    def test_every_piece_is_an_id_a_number_a_time_or_a_hash_reference(self):
        res = built()["res"]
        self.assertEqual(NF.lr_check_text(NF.lr_parse(res["new_lines"]), res["t3"], NF.lr_kind_form(res)), [])

    def test_plant_3_a_law_sentence_in_a_detail_is_refused(self):
        res = built()["res"]
        lines = list(res["new_lines"])
        j = next(i for i, x in enumerate(lines) if ":" in x.split(" ")[3])
        p = lines[j].split(" ")
        head = p[3].split(":")[0]
        p[3] = head + ":everyactcitesaruleinforce"
        lines[j] = " ".join(p)
        bad = NF.lr_check_text(NF.lr_parse(lines), res["t3"], NF.lr_kind_form(res))
        self.assertEqual(len(bad), 1)
        self.assertIn("detail", bad[0])
        p = lines[j].split(" ")
        p[3] = head + ":every,act,cites"                       # nor does punctuation make it an id
        lines[j] = " ".join(p)
        self.assertEqual(len(NF.lr_check_text(NF.lr_parse(lines), res["t3"], NF.lr_kind_form(res))), 1)

    def test_a_text_payload_slot_and_a_name_in_a_piece_are_refused(self):
        res = built()["res"]
        lines = list(res["new_lines"])
        j = next(i for i, x in enumerate(lines) if "\t" in x)
        lines[j] = lines[j].split("\t")[0] + "\tthe act cites a rule\n"
        k = next(i for i, x in enumerate(lines) if i != j)
        p = lines[k].split(" ")
        p[2] = "W09"
        lines[k] = " ".join(p)
        bad = NF.lr_check_text(NF.lr_parse(lines), res["t3"], NF.lr_kind_form(res))
        self.assertEqual(sorted(x.split(":")[0] for x in bad), sorted(["line %d" % (j + 1), "line %d" % (k + 1)]))

    def test_a_number_is_a_lawful_detail(self):
        res = built()["res"]
        lines = list(res["new_lines"])
        j = next(i for i, x in enumerate(lines) if ":" in x.split(" ")[3])
        p = lines[j].split(" ")
        p[3] = p[3].split(":")[0] + ":3"
        lines[j] = " ".join(p)
        self.assertEqual(NF.lr_check_text(NF.lr_parse(lines), res["t3"], NF.lr_kind_form(res)), [])


class U5Order(unittest.TestCase):
    def test_no_name_is_used_before_its_birth(self):
        b = built()
        res = b["res"]
        base_n = res["base_n"]
        born = set(lf.id_text(i) for i in range(1, base_n + 1))
        for i, t in enumerate(NF.lr_parse(res["new_lines"]), 1):
            ids = [t[1], t[2], t[3], t[6]] + ([t[4]] if t[4] != "_" else []) + ([t[5]] if t[5] and t[5].startswith("z.") else [])
            for x in ids:
                if x == t[3] and t[2] in (res["birth"], res["op_birth"]):
                    continue                                        # a birth row births its own object
                self.assertIn(x, born, "line %d uses %s before its birth" % (i, x))
            if t[2] in (res["birth"], res["op_birth"]):
                born.add(t[3])
                self.assertEqual(t[3], lf.id_text(base_n + i), "a birth's id is its own position")

    def test_all_births_come_before_the_first_relationship_row_because_the_laws_cite_later_laws(self):
        b = built()
        res = b["res"]
        led = b["inputs"][0]
        pos = dict((r["id"], i) for i, r in enumerate(led))
        ids78 = set(x["id"] for x in res["needed"] if x["kind"] == "thing")
        forward = [(r["id"], c) for r in led if r["id"] in ids78 for c in r["built_from"].split() if c in ids78 and pos[c] > pos[r["id"]]]
        self.assertTrue(forward, "the premise of the two-phase order: some thing cites a thing later in the ledger")
        kinds = [t[2] for t in NF.lr_parse(res["new_lines"])]
        first_rel = kinds.index(res["rel"])
        self.assertNotIn(res["birth"], kinds[first_rel:])
        self.assertEqual(first_rel, res["first_rel"] - res["base_n"] - 1)

    def test_the_foundation_world_is_first_then_the_things_of_the_two_tables_in_the_ledgers_order_then_the_operations(self):
        b = built()
        res = b["res"]
        names = [nm for _i, nm in res["new_names"]]
        self.assertEqual(names[0], NF.LR_FW)
        led = [r["id"] for r in b["inputs"][0]]
        things = [x["id"] for x in res["needed"] if x["kind"] == "thing"]
        want = set(r["thing"] for r in b["inputs"][1]) | set(r["id"] for r in b["inputs"][3])          # AWIG-LG1 part 1: the clause table's things and the no-clause table's, one set
        self.assertEqual(set(things), want)
        self.assertEqual(things, [i for i in led if i in set(things)])
        order = [nm for nm in names if nm in set(x["id"] for x in res["needed"])]
        self.assertEqual(order, [x["id"] for x in res["needed"]])
        kinds = [x["kind"] for x in res["needed"]]
        self.assertEqual(kinds, sorted(kinds, key=["thing", "operation"].index))


class U6Fidelity(unittest.TestCase):
    def test_the_clause_table_rebuilds_from_the_rows_and_their_blobs(self):
        b = built()
        res = b["res"]
        led, clauses, side, extra = b["inputs"]
        names = dict((v, k) for k, v in res["ids"].items())
        blob_of = {}
        for t in NF.lr_parse(res["new_lines"]):
            if t[2] == res["birth"] and t[7] and "." in names[t[3]]:                      # a row of a table: its name is the thing's id, a dot and its index
                blob_of[names[t[3]]] = json.loads(res["blobs"][t[7][len("sha256:"):]].decode("utf-8"))
        rebuilt = []
        for x in res["needed"]:
            if x["kind"] != "thing":
                continue
            for r in x["table"]:
                body = blob_of["%s.%s" % (x["id"], r["index"])]
                rebuilt.append([x["id"]] + [body[c] for c in NF.LR_CLAUSE_COLS if c != "thing"])
        by_thing = [[r[c] for c in NF.LR_CLAUSE_COLS] for r in clauses]
        self.assertEqual(sorted(rebuilt), sorted(by_thing))
        self.assertEqual(len(rebuilt), len(clauses))

    def test_every_reference_row_equals_the_reference_the_table_states(self):
        b = built()
        res = b["res"]
        led, clauses, side, extra = b["inputs"]
        names = dict((v, k) for k, v in res["ids"].items())
        names.update((lf.id_text(i), nm) for i, nm in enumerate(BASE_NAMES, 1))
        field = dict((res["ids"][NF.LR_FIELD_PREFIX + f], f) for f in NF.LR_FIELDS)
        got = collections.defaultdict(list)
        place = {}
        for t in NF.lr_parse(res["new_lines"]):
            if t[2] != res["rel"]:
                continue
            if t[5] in field:
                got[(names[t[3]], field[t[5]])].append(names[t[4]])
            elif t[5] == res["em"] and t[4] != res["fw"]:
                place[names[t[3]]] = names.get(t[4])
        by = collections.defaultdict(list)
        for r in clauses:
            by[r["thing"]].append(r)
        n_args = 0
        for t, rs in by.items():
            inputs = dict((r["name"], r) for r in rs if r["role"] == "input")
            idx = dict((r["index"], r) for r in rs)
            for r in rs:
                me = "%s.%s" % (t, r["index"])
                for tok, fld in [(x, "arg") for x in ("" if r["args"] == "-" else r["args"]).split(";") if x]:
                    row = inputs.get(tok) or idx.get(tok)
                    self.assertIsNotNone(row, (t, tok))
                    n_args += 1
                self.assertEqual(sorted(got[(me, "arg")]), sorted("%s.%s" % (t, (inputs.get(x) or idx.get(x))["index"]) for x in ("" if r["args"] == "-" else r["args"]).split(";") if x), me)
                # the parent of a row: a clause under its parent clause or the parent row p, every other row under the thing
                if r["role"] == "clause":
                    want = "%s.%s" % (t, r["index"].rsplit(".", 1)[0]) if "." in r["index"] else "%s.p" % t
                else:
                    want = t
                self.assertEqual(place[me], want, me)
                if r["not_scope"] != "-":
                    sc = "%s.p" % t if r["not_scope"] == "p" else "%s.%s" % (t, (inputs.get(r["not_scope"]) or idx[r["not_scope"]])["index"])
                    self.assertEqual(got[(me, "scope")], [sc], me)
        self.assertGreater(n_args, 500)


class U6bCalls(unittest.TestCase):
    def test_a_call_names_the_row_of_the_called_thing_that_the_part_names_the_clause_first_then_the_output_then_the_input(self):
        b = built()
        res = b["res"]
        led, clauses, side, extra = b["inputs"]
        names = dict((v, k) for k, v in res["ids"].items())
        names.update((lf.id_text(i), nm) for i, nm in enumerate(BASE_NAMES, 1))
        call_id = res["ids"][NF.LR_FIELD_PREFIX + "call"]
        got = collections.defaultdict(list)
        for t in NF.lr_parse(res["new_lines"]):
            if t[2] == res["rel"] and t[5] == call_id:
                got[names[t[3]]].append(names[t[4]])
        by = collections.defaultdict(list)
        for r in clauses:
            by[r["thing"]].append(r)
        n_row, n_amb = 0, 0
        for t, rs in by.items():
            for r in rs:
                if r["call"] in ("-", "given"):
                    continue
                cid, _, part = r["call"].partition(":")
                me = "%s.%s" % (t, r["index"])
                if cid not in by:
                    self.assertEqual(got.get(me, []), [], me)                 # a call of a thing outside the 78 gets no row and is listed
                    continue
                if not part:
                    self.assertEqual(got[me], [cid], me)
                    continue
                cand = [x for x in by[cid] if x["role"] in ("clause", "output", "input") and part in ([x["name"]] + x["name"].split(", ")) and x["name"] != "-"]
                self.assertTrue(cand, (t, r["call"]))
                want = sorted(cand, key=lambda x: ("clause", "output", "input").index(x["role"]))[0]
                self.assertEqual(got[me], ["%s.%s" % (cid, want["index"])], me)
                n_row += 1
                n_amb += 1 if len(cand) > 1 else 0
        self.assertGreater(n_row, 300)
        self.assertGreater(n_amb, 0)
        listed = set((t, c) for t, c, _r in res["ambiguous"])
        self.assertGreaterEqual(len(listed), 1)


class U7SideFile(unittest.TestCase):
    def test_te1b_checks_one_two_three_and_six_are_green_over_the_side_file(self):
        evs = [x for x in os.listdir(EVIDENCE) if x.startswith("AWIG-CC1B-")]
        self.assertEqual(len(evs), 1)
        nine = load("awigos_cc1b_nine_checks", os.path.join(EVIDENCE, evs[0], "commands", "nine_checks.py"))
        ledger = nine.rows(os.path.join(REPO, NF.LR_LEDGER[0]))
        side = nine.rows(os.path.join(REPO, NF.LR_SIDE[0]))
        sort = [l.rstrip("\n").split("\t") for l in open(SORT_TABLE, encoding="utf8")][1:]
        self.assertEqual(nine.c1(ledger, side), [])
        # check 2 as the copied script has it also reads the ledger's own A, K, R, S rows (the v0.17 rule the v0.18 one block replaced); none of those is a finding about the side file's rows
        self.assertEqual([f for f in nine.c2(ledger, side) if not f.startswith("ledger ")], [])
        self.assertEqual(nine.c3(ledger, side), [])
        self.assertEqual(nine.c6(side, sort)[0], [])
        # the checks can fail: a T id in a built_from, a second row of one term, a row before the ledger rows it cites
        import copy
        p = copy.deepcopy(side)
        p[0][3] = "T-B-007 " + p[0][3]
        self.assertTrue(nine.c2(ledger, p))
        p = copy.deepcopy(side) + [copy.deepcopy(side[0])]
        p[-1][0] = "T-S-099"
        self.assertTrue(nine.c1(ledger, p))

    def test_every_operation_declares_its_old_definitions_inputs_defaults_and_checks(self):
        b = built()
        res = b["res"]
        recs, held = NF.lr_old_definitions(PACK, HELD_WORLD)
        names = dict((v, k) for k, v in res["ids"].items())
        body = {}
        for t in NF.lr_parse(res["new_lines"]):
            if t[2] in (res["birth"], res["op_birth"]) and t[7]:
                body[names[t[3]]] = res["blobs"][t[7][len("sha256:"):]]
        n_defaults = 0
        for x in res["needed"]:
            if x["kind"] != "operation":
                continue
            ins, checks = NF.lr_side_declarations(x["term"], recs, held)
            rows = [k for k in names.values() if k.startswith(x["id"] + ".in.")]
            self.assertEqual([k.split(".in.")[1] for k in rows], [i[0] for i in ins], x["id"])
            for (k, req, dg, dv, _extra) in ins:
                d = json.loads(body["%s.in.%s" % (x["id"], k)].decode("utf-8"))
                self.assertEqual(d["required"], req)
                self.assertEqual("default" in d, dg, (x["id"], k))
                if dg:
                    self.assertEqual(d["default"], dv)
                    n_defaults += 1
            self.assertEqual(len([k for k in names.values() if k.startswith(x["id"] + ".ck")]), len(checks))
            # the prose of the side file lists the same inputs in the same order
            prose = [m for m in re.findall(r"([A-Za-z0-9_.-]+) \((?:required|optional)", x["english"].split("its checks rows")[0])]
            self.assertEqual(prose, [i[0] for i in ins], x["id"])
            # the operation's own blob names its operation and the ledger row it cites
            d = json.loads(body[x["id"]].decode("utf-8"))
            self.assertEqual((d["operation"], d["t_row"]), (x["term"], x["t_row"]))
            self.assertEqual(d["english"], x["english"])
        # RR1B re-cut 3's hole (TC1's plan: pack rows 96, 100, 113, 114, 126 and 140 and their held twins) and the five operations more that mtr :9458 (6) owes: EVERY default of a pack
        # operation sits on its input's declaration row, whether params names the input or only payload_from does
        old = {}
        for r in recs:
            if r["action"] == "CREATE-OP":
                for k, v in (r["payload"]["definition"].get("param_defaults") or {}).items():
                    old[(r["payload"]["name"], k)] = v
        by = dict((x["term"], x["id"]) for x in res["needed"] if x["kind"] == "operation")
        for (op, k), v in old.items():
            d = json.loads(body["%s.in.%s" % (by[op], k)].decode("utf-8"))
            self.assertEqual(d["default"], v, (op, k))
        self.assertEqual(len(old), n_defaults)
        for op in ("CREATE-ROLE", "MEM-GRANT", "SCHED-ADMIT", "SCHED-HALT", "SCHED-RESUME"):
            self.assertTrue([k for (o, k) in old if o == op], op)
        owed_rows = (96, 100, 113, 114, 126, 140)
        held_twins = (83, 87, 100, 101, 112, 123)
        for n, hn in zip(owed_rows, held_twins):
            op = recs[n - 1]["payload"]["name"]
            self.assertEqual(held[hn - 1]["payload"]["name"], op)
            self.assertEqual(held[hn - 1]["payload"]["definition"]["param_defaults"], recs[n - 1]["payload"]["definition"]["param_defaults"])
        self.assertEqual(len([1 for (o, _k) in old if o in [recs[n - 1]["payload"]["name"] for n in owed_rows]]), 8)

    def test_an_act_kind_declares_the_inputs_the_old_rows_name(self):
        res = built()["res"]
        recs, held = NF.lr_old_definitions(PACK, HELD_WORLD)
        seam = [r for r in recs if (r.get("payload") or {}).get("kind") == "seam_act_definition"]
        inc = {r["object"]: r["payload"] for r in recs if (r.get("payload") or {}).get("kind") == "incarnation_act_definition"}
        self.assertEqual((len(seam), len(inc)), (12, 2))
        ins, checks = NF.lr_side_declarations("ACT-KIND-01", recs, held)
        self.assertEqual([i[0] for i in ins], [k for k in seam[0]["payload"] if k not in ("rule_id", "kind", "text")])
        self.assertEqual(checks, [])
        ins, _c = NF.lr_side_declarations("INCARNATION-LOAD", recs, held)
        self.assertEqual([(i[0], i[1]) for i in ins], [(k, True) for k in inc["INCARNATION-LOAD"]["row_fields"]] + [(k, False) for k in inc["INCARNATION-LOAD"]["optional_fields"]])
        self.assertEqual([i[0] for i in NF.lr_side_declarations("INCARNATION-END", recs, held)[0]], inc["INCARNATION-END"]["row_fields"])
        # NB1's three: the payload keys of their held rows
        for op in ("attestation", "dual-audit-record", "dual-audit-b-record"):
            keys = sorted(set(k for h in held if h["action"] == op for k in h["payload"]))
            self.assertEqual(sorted(i[0] for i in NF.lr_side_declarations(op, recs, held)[0]), keys)


class U8KeyTermsAndOutside(unittest.TestCase):
    def test_the_three_names_only_the_ledger_holds_are_rows_of_the_law_citing_their_t_rows(self):
        b = built()
        res = b["res"]
        led = b["inputs"][0]
        recs, held = NF.lr_old_definitions(PACK, HELD_WORLD)
        known = set(r["payload"]["name"] for r in recs if r["action"] == "CREATE-OP") | set(r["action"] for r in recs) | set(h["action"] for h in held) | set(r["object"] for r in recs if (r.get("payload") or {}).get("kind") in NF.LR_KEY_KINDS)
        only = [(n, t) for n, t in NF.lr_ledger_names(led) if n not in known]
        self.assertEqual([n for n, _t in only], list(NF.LR_LEDGER_ONLY))
        self.assertEqual(res["key_terms"], [])
        ops = dict((x["term"], x) for x in res["needed"] if x["kind"] == "operation")
        for n, t in only:
            self.assertEqual(ops[n]["t_row"], t)
            self.assertEqual(NF.lr_side_declarations(n, recs, held), ([], []))
            self.assertIn(ops[n]["id"], res["law"])

    def test_one_thing_per_operation_name_and_a_group_row_is_one_row_per_name_citing_its_t_row(self):
        b = built()
        res = b["res"]
        led = b["inputs"][0]
        ops = [x for x in res["needed"] if x["kind"] == "operation"]
        terms = [x["term"] for x in ops]
        self.assertEqual(len(terms), len(set(terms)))
        group = [r for r in led if r["id"] == "T-L-009"][0]
        names = [c.strip() for c in group["term"].split(" / ")]
        self.assertGreater(len(names), 1)
        for n in names:
            row = [x for x in ops if x["term"] == n]
            self.assertEqual(len(row), 1, n)
            self.assertEqual(row[0]["t_row"], "T-L-009")
        # the act kinds and the two operations no T row names are things too, citing no ledger row
        for n in ("ACT-KIND-01", "ACT-KIND-12", "INCARNATION-LOAD", "INCARNATION-END", "CREATE-RELATIONSHIP", "OPEN-CONTENT"):
            self.assertEqual([x["t_row"] for x in ops if x["term"] == n], ["-"], n)

    def test_a_built_from_id_outside_the_things_of_the_two_tables_gets_no_row_and_is_listed(self):
        res = built()["res"]
        ids78 = set(x["id"] for x in res["needed"] if x["kind"] == "thing")          # the things of the clause table and of the table with no clause line (AWIG-LG1 part 1)
        names = set(nm for _i, nm in res["new_names"])
        outside = set(b for t, b in res["outside"] if "." not in t and re.match(r"^[WCLAKRS]\d\d$", b))          # a built-from pair: its source is a thing, not a clause line; a CALL of a clause line (its source holds a dot) names a thing too and stays listed
        self.assertTrue(outside)
        for b in outside:
            self.assertNotIn(b, ids78)
            self.assertNotIn(b, names)
        listed = collections.Counter(t for t, b in res["outside"] if re.match(r"^[WCLAKRS]\d\d$", b))
        for x in res["needed"]:
            for b in x["built_from"]:
                if b != "given" and b not in ids78:
                    self.assertGreater(listed[x["id"]], 0, (x["id"], b))


class U9Determinism(unittest.TestCase):
    def test_two_builds_are_byte_equal(self):
        lines, names = synthetic_base()
        a = NF.lr_build(lines, names, REPO, PACK, HELD_WORLD)
        b = NF.lr_build(lines, names, REPO, PACK, HELD_WORLD)
        self.assertEqual(a["new_lines"], b["new_lines"])
        self.assertEqual(a["new_names"], b["new_names"])
        self.assertEqual(a["blobs"], b["blobs"])


class U10Accounting(unittest.TestCase):
    def test_every_operation_of_the_old_record_is_accounted(self):
        b = built()
        led, clauses, side, extra = b["inputs"]
        recs, held = NF.lr_old_definitions(PACK, HELD_WORLD)
        acc = NF.lr_accounting(led, side, recs, held)
        self.assertEqual(acc["unaccounted"], [])
        pack_ops = [r["payload"]["name"] for r in recs if r["action"] == "CREATE-OP"]
        for o in pack_ops:
            self.assertIn(o, acc["by_side"])
        for h in held:
            self.assertIn(h["action"], acc["by_side"])
        for r in recs:
            if (r.get("payload") or {}).get("kind") in NF.LR_KEY_KINDS:
                self.assertIn(r["object"], acc["by_side"])
        self.assertEqual(acc["key"], [(k[0], k[2]) for k in b["res"]["key_terms"]])
        self.assertEqual(b["res"]["accounting"]["unaccounted"], [])

    def test_plant_a_dropped_side_row_is_named(self):
        led, clauses, side, extra = built()["inputs"]
        recs, held = NF.lr_old_definitions(PACK, HELD_WORLD)
        self.assertEqual(NF.lr_accounting(led, side, recs, held)["unaccounted"], [])               # the control is green first
        acc = NF.lr_accounting(led, [r for r in side if r["term"] not in ("CREATE-RELATIONSHIP", "ACT-KIND-03")], recs, held)
        self.assertEqual(sorted(o for o, _w in acc["unaccounted"]), ["ACT-KIND-03", "CREATE-RELATIONSHIP"])
        acc = NF.lr_accounting(led, [r for r in side if r["term"] != "FILE-MKDIR"], recs, held)                 # a name inside a group row of the ledger
        self.assertIn("FILE-MKDIR", [o for o, _w in acc["unaccounted"]])
        # mtr :9486 (1): a name only the ledger holds is a row like the others; without its row it is unaccounted, never a key term
        self.assertEqual(NF.lr_accounting(led, side, recs, held)["key"], [])
        acc = NF.lr_accounting(led, [r for r in side if r["term"] != "WRITE-ACTIVITY"], recs, held)
        self.assertEqual([o for o, _w in acc["unaccounted"]], ["WRITE-ACTIVITY"])


class U11OneOwner(unittest.TestCase):
    def test_a_name_born_more_than_once_keeps_its_first_birth_and_the_later_births_are_listed_as_refused(self):
        lines, names = synthetic_base()
        n = len(BASE_NAMES)
        extra = ["owner", "owner", "owner"]
        names += "".join("%s\towner\n" % lf.id_text(n + 1 + k) for k in range(3))
        lines += ["%s %s %s _ _ %s %s %s\n" % (lf.id_text(1), lf.id_text(2), lf.id_text(n + 1 + k), STAND_IN, STAND_IN, STAND_IN) for k in range(3)]
        res = NF.lr_build(lines, names, REPO, PACK, HELD_WORLD)
        by = dict((x["term"], x["id"]) for x in res["needed"] if x["kind"] == "operation")
        self.assertEqual(res["law"][by["FOUND-STORE"]][0], lf.id_text(n + 1))               # the first birth stands
        self.assertEqual([r[0] for r in res["refused"]], ["owner", "owner"])
        self.assertIn(lf.id_text(n + 2), res["refused"][0][1])
        self.assertIn(lf.id_text(n + 3), res["refused"][1][1])
        self.assertNotIn("FOUND-STORE", [o for o, _w in res["fallback"]])                    # not a fallback
        self.assertIn("L25", res["refused"][0][1])
        # the refused births are never an actor, an object or a target of an added row
        used = set()
        for t in NF.lr_parse(res["new_lines"]):
            used.update([t[1], t[3], t[4]])
        self.assertNotIn(lf.id_text(n + 2), used)
        self.assertNotIn(lf.id_text(n + 3), used)

    def test_the_real_candidates_names_that_are_born_more_than_once_are_the_ones_listed(self):
        res = built()["res"]
        self.assertTrue(res["refused"] == [] or all(r[0] in ("owner",) for r in res["refused"]))


class U12ThingsWithNoClauseLine(unittest.TestCase):
    """AWIG-LG1 part 1 (the ledger rows that a row of the record names and no thing carries): the small table beside the clause table (the evidence folder of AWIG-LG1 part 1, AWIG-LEDGER-THINGS-WITH-NO-CLAUSE-v0.1-2026-11-14.tsv, id, why, ruling)
    gives the step its fifteen more things: each a thing of the same kind as the clause table's, in the ledger's order, born in the form a thing has with an empty clause list. No count is typed: every figure is read from the tables."""
    ARCHI_NAMES = ("R01", "R02", "R03", "R04", "R08", "R09", "R10", "R11", "R13", "R14", "R15", "R16", "R05", "T-B-028", "T-B-029")          # archi's ruling S3, board :9956: every R row of layer 2, the view, the two terms of the view loop

    @staticmethod
    def cells(led, extra):
        return dict((r["id"], r["layer"].split()[0]) for r in led if r["id"] in set(x["id"] for x in extra))

    def test_the_table_holds_exactly_the_rows_archi_named_and_every_r_row_of_layer_2(self):
        led, clauses, side, extra = built()["inputs"]
        self.assertEqual(sorted(r["id"] for r in extra), sorted(self.ARCHI_NAMES))
        layer = dict((r["id"], r["layer"].split()[0]) for r in led)
        r2 = sorted(i for i in layer if re.fullmatch(r"R\d+", i) and layer[i] == "2")
        self.assertEqual(sorted(i for i in (r["id"] for r in extra) if re.fullmatch(r"R\d+", i) and layer[i] == "2"), r2, "every R row of layer 2 of the ledger stands in the table")
        self.assertEqual(sorted(i for i in (r["id"] for r in extra) if layer[i] == "3"), ["R05", "T-B-028", "T-B-029"], "the three of layer 3, listed")
        self.assertEqual(set(r["id"] for r in extra) & set(r["thing"] for r in clauses), set(), "an id stands in one table only")
        for r in extra:
            self.assertTrue(r["why"].strip() and r["ruling"].strip(), r["id"])

    def test_each_of_the_fifteen_is_a_thing_of_the_same_kind_with_its_birth_its_nesting_link_its_built_from_links_and_no_clause_birth(self):
        b = built()
        res = b["res"]
        led, clauses, side, extra = b["inputs"]
        parsed = NF.lr_parse(res["new_lines"])
        by_id = dict((x["id"], x) for x in res["needed"])
        thing_ids = set(x["id"] for x in res["needed"] if x["kind"] == "thing")
        names = [nm for _i, nm in res["new_names"]]
        for r in extra:
            t = r["id"]
            x = by_id[t]
            self.assertEqual(x["kind"], "thing", t)
            self.assertEqual(x["table"], [], "no clause line: " + t)
            self.assertEqual(names.count(t), 1, "born once: " + t)
            self.assertEqual([nm for nm in names if nm.startswith(t + ".")], [], "no clause birth: " + t)
            tid = res["ids"][t]
            births = [q for q in parsed if q[0] != "BAD" and q[3] == tid and q[2] == res["birth"] and q[7] is not None]
            self.assertEqual(len(births), 1, t)
            self.assertEqual((births[0][1], births[0][6]), (res["founder"], res["seal"]), "the founder, citing the sealing row's form: " + t)
            nest = [q for q in parsed if q[0] != "BAD" and q[2] == res["rel"] and q[3] == tid and q[4] == res["fw"] and q[5] == res["em"]]
            self.assertEqual(len(nest), 1, "its nesting link into the foundation world: " + t)
            want = sorted(set(c for c in x["built_from"] if c != "given" and c in thing_ids))
            got = sorted(q[4] for q in parsed if q[0] != "BAD" and q[2] == res["rel"] and q[3] == tid and q[5] == res["field_built_from"])
            self.assertEqual(got, sorted(res["ids"][c] for c in want), "its built-from links: " + t)
            self.assertEqual(res["expect"][t], {"rows": 0, "built_from": len(want)})
        lines, missing = NF.lr_count(parsed, res)
        self.assertEqual(missing, [])
        for r in extra:
            line = [q for q in lines if q.split("\t")[0] == r["id"]]
            self.assertEqual(len(line), 1)
            self.assertRegex(line[0], r"\tthing\t.*assertion line \d+\tlink line \d+\trows 0 of 0\tbuilt-from \d+ of \d+\tpresent$")

    def test_the_count_of_the_things_is_read_from_the_two_tables_and_the_clause_tables_own_figure_is_unmoved(self):
        b = built()
        led, clauses, side, extra = b["inputs"]
        things = [x for x in b["res"]["needed"] if x["kind"] == "thing"]
        n_clause = len(set(r["thing"] for r in clauses))
        self.assertEqual(n_clause, 78, "the clause table's own figure")
        self.assertEqual(len(things), n_clause + len(extra))
        self.assertEqual(len(b["res"]["needed"]), n_clause + len(extra) + len(side))

    def test_a_built_from_link_to_one_of_the_fifteen_is_written_and_no_pair_of_them_is_left_in_the_list_of_outside_references(self):
        b = built()
        res = b["res"]
        extra_ids = set(r["id"] for r in b["inputs"][3])
        parsed = NF.lr_parse(res["new_lines"])
        links = set((q[3], q[4]) for q in parsed if q[0] != "BAD" and q[2] == res["rel"] and q[5] == res["field_built_from"])
        pairs = [(x["id"], c) for x in res["needed"] if x["kind"] == "thing" for c in x["built_from"] if c in extra_ids]
        self.assertTrue(pairs, "the premise: the laws, the actor rows and the fifteen build from some of the fifteen")
        for t, c in pairs:
            self.assertIn((res["ids"][t], res["ids"][c]), links, (t, c))
            self.assertNotIn((t, c), res["outside"])
        self.assertIn(("A01", "R02"), pairs)
        self.assertIn(("A02", "R04"), pairs)
        self.assertIn(("A03", "R04"), pairs)

    def test_a_call_of_a_clause_line_that_names_one_of_the_fifteen_stays_listed_and_is_not_written(self):
        look = {"X1": {"index": {}, "part": collections.defaultdict(list)}}
        ambiguous = []
        self.assertEqual(NF.lr_call(look, "X1", "R05:part", ambiguous), ("outside", "R05"))
        self.assertEqual(NF.lr_call(look, "X1", "R14", ambiguous), ("outside", "R14"))
        self.assertEqual(ambiguous, [])

    def test_an_id_in_both_tables_is_refused_and_named(self):
        led, clauses, side, extra = built()["inputs"]
        clash = next(iter(set(r["thing"] for r in clauses)))
        row = dict(extra[0], id=clash)
        with self.assertRaises(NF.Refused) as cm:
            NF.lr_needed(led, clauses, side, extra + [row])
        self.assertIn(clash, str(cm.exception))
        self.assertIn("both", str(cm.exception))

    def test_an_id_the_ledger_lacks_is_refused_and_named(self):
        led, clauses, side, extra = built()["inputs"]
        self.assertNotIn("R99", set(r["id"] for r in led))
        with self.assertRaises(NF.Refused) as cm:
            NF.lr_needed(led, clauses, side, extra + [dict(extra[0], id="R99")])
        self.assertIn("R99", str(cm.exception))

    def test_an_r_row_of_layer_2_in_neither_table_is_refused_and_named(self):
        led, clauses, side, extra = built()["inputs"]
        for gone in ("R01", "R16"):
            with self.assertRaises(NF.Refused) as cm:
                NF.lr_needed(led, clauses, side, [r for r in extra if r["id"] != gone])
            self.assertIn(gone, str(cm.exception))
        # the control: the table as it stands is lawful, and an R row of layer 3 (R06) stands in neither table without a refusal
        self.assertTrue(NF.lr_needed(led, clauses, side, extra))
        self.assertNotIn("R06", set(r["id"] for r in extra))

    def test_plant_the_ledger_step_with_r14_taken_out_of_the_table_on_a_copy_is_refused_by_name(self):
        b = built()
        led, clauses, side, extra = b["inputs"]
        self.assertTrue(any(r["id"] == "R14" for r in extra))                                           # the control: R14 stands in the table
        NF.lr_build(b["lines"], b["names"], REPO, PACK, HELD_WORLD, inputs=(led, clauses, side, extra))          # and the step builds
        with self.assertRaises(NF.Refused) as cm:
            NF.lr_build(b["lines"], b["names"], REPO, PACK, HELD_WORLD, inputs=(led, clauses, side, [r for r in extra if r["id"] != "R14"]))
        self.assertIn("R14", str(cm.exception))

    def test_the_table_is_read_by_path_and_hash_and_a_different_file_is_a_refusal(self):
        d = scratch()
        p = os.path.join(d, "x.tsv")
        with open(p, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("id\twhy\truling\nR01\ta\tb\n")
        with self.assertRaises(NF.Refused) as cm:
            NF.lr_rows(p, NF.LR_NO_CLAUSE[1], "the table of things with no clause line")
        self.assertIn("STOP", str(cm.exception))
        self.assertTrue(NF.LR_NO_CLAUSE[0].startswith("planning/evidence/AWIG-LG1-"), "the table lives in the evidence folder of the unit that made it, as the clause table does (mtr board :10065 S1); nothing is read from or written under planning/method")
        self.assertTrue(NF.LR_NO_CLAUSE[0].endswith("/AWIG-LEDGER-THINGS-WITH-NO-CLAUSE-v0.1-2026-11-14.tsv"))
        self.assertEqual(sha(os.path.join(REPO, NF.LR_NO_CLAUSE[0])), NF.LR_NO_CLAUSE[1])


KIND_CLASS = "class:operation"


def kind_class_id():
    return lf.id_text(BASE_NAMES.index(KIND_CLASS) + 1)


def kind_links(parsed, res):
    """name of an operation thing -> the line indexes of the rows that link it to the kind class by the word NS (read from the written rows alone)."""
    names = NF.names_of(res)
    out = collections.defaultdict(list)
    for t in parsed:
        if t[0] == "BAD":
            continue
        i, actor, action, obj, tv, td, rule, slot, _tm = t
        if action == res["rel"] and tv == kind_class_id() and td == NF.AC_NEST:
            out[names.get(obj, obj)].append(i)
    return out


def kind_link_gaps(parsed, res):
    """the operations of the step with no kind link, and those with more than one."""
    got = kind_links(parsed, res)
    ops = [x["id"] for x in res["needed"] if x["kind"] == "operation"]
    return [o for o in ops if len(got.get(o, [])) == 0], [o for o in ops if len(got.get(o, [])) > 1]


class U13KindLink(unittest.TestCase):
    def test_each_of_the_126_operations_has_one_kind_link_into_the_kind_class_in_its_own_write(self):
        res = built()["res"]
        parsed = NF.lr_parse(res["new_lines"])
        ops = [x["id"] for x in res["needed"] if x["kind"] == "operation"]
        self.assertEqual(len(ops), 126)
        got = kind_links(parsed, res)
        self.assertEqual(sorted(got), sorted(ops))
        self.assertEqual(kind_link_gaps(parsed, res), ([], []))
        self.assertEqual(sum(len(v) for v in got.values()), 126)
        names = NF.names_of(res)
        for o in ops:
            (i,) = got[o]
            row = parsed[i - 1]
            _i, actor, action, obj, tv, td, rule, slot, tm = row
            self.assertEqual((actor, rule), res["law"][o], o)
            self.assertEqual((action, obj, tv, td, slot, list(tm)), (res["rel"], res["ids"][o], kind_class_id(), NF.AC_NEST, None, [res["t3"]] * 3), o)
            nxt = parsed[i]
            self.assertEqual((nxt[3], nxt[4], nxt[5]), (res["ids"][o], res["fw"], res["em"]), "the kind link stands first, then the nesting link of the same operation: " + o)
            before = parsed[i - 2]
            self.assertNotEqual(names.get(before[3], "?").split(".")[0], o, "no row of the operation's own stands before its kind link: " + o)

    def test_the_kind_link_is_the_first_relationship_row_of_the_operations_own_rows(self):
        res = built()["res"]
        parsed = NF.lr_parse(res["new_lines"])
        names = NF.names_of(res)
        first = {}
        for t in parsed:
            if t[0] != "BAD" and t[2] == res["rel"]:
                first.setdefault(names[t[3]].split(".")[0], t)
        for x in res["needed"]:
            if x["kind"] == "operation":
                self.assertEqual((first[x["id"]][4], first[x["id"]][5]), (kind_class_id(), NF.AC_NEST), x["id"])

    def test_no_id_moves_and_no_name_enters_the_names_the_birth_rows_and_their_place_are_those_of_the_base_build(self):
        res = built()["res"]
        births = [t for t in NF.lr_parse(res["new_lines"]) if t[0] != "BAD" and t[2] in (res["birth"], res["op_birth"])]
        self.assertEqual(len(births), len(res["new_names"]))
        self.assertEqual(res["first_rel"] - res["base_n"] - 1, len(births))
        self.assertNotIn(KIND_CLASS, [nm for _i, nm in res["new_names"]])
        self.assertEqual(res["kind_class"], kind_class_id())

    def test_the_text_check_admits_the_word_on_that_form_only(self):
        res = built()["res"]
        t3 = res["t3"]
        lines = list(res["new_lines"])
        self.assertEqual(NF.lr_check_text(NF.lr_parse(lines), t3, NF.lr_kind_form(res)), [])
        refused = NF.lr_check_text(NF.lr_parse(lines), t3)          # without the form the 126 words are refused, as every word was
        self.assertEqual(len(refused), 126)
        for x in refused:
            self.assertIn("is not an id or a number", x)
        got = kind_links(NF.lr_parse(lines), res)
        o = sorted(got)[0]
        j = got[o][0] - 1
        nest = j + 1                                              # the same operation's nesting link into the foundation world
        # the word NS on a link row that is not a kind link: one bad
        p = lines[nest].split(" ")
        p[3] = p[3].split(":")[0] + ":" + NF.AC_NEST
        planted = list(lines)
        planted[nest] = " ".join(p)
        self.assertEqual(len(NF.lr_check_text(NF.lr_parse(planted), t3, NF.lr_kind_form(res))), 1)
        # the kind link aimed at another target, given another word, given on another act or on an object that is no operation: one bad each
        q = lines[j].split(" ")
        for cut, want in ((3, res["fw"] + ":" + NF.AC_NEST), (3, kind_class_id() + ":NSX"), (1, res["birth"]), (2, res["ids"]["foundation-world"])):
            r = list(q)
            r[cut] = want
            planted = list(lines)
            planted[j] = " ".join(r)
            self.assertEqual(len(NF.lr_check_text(NF.lr_parse(planted), t3, NF.lr_kind_form(res))), 1, (cut, want))
        # a word on a row of the step that is not NS is still refused
        r = list(q)
        r[3] = kind_class_id() + ":everyactcitesaruleinforce"
        planted = list(lines)
        planted[j] = " ".join(r)
        self.assertEqual(len(NF.lr_check_text(NF.lr_parse(planted), t3, NF.lr_kind_form(res))), 1)

    def test_plant_one_operations_kind_link_taken_out_the_check_names_the_operation(self):
        res = built()["res"]
        lines = list(res["new_lines"])
        self.assertEqual(kind_link_gaps(NF.lr_parse(lines), res), ([], []))          # the control is green first
        got = kind_links(NF.lr_parse(lines), res)
        o = sorted(got)[len(got) // 2]
        cut = lines[:got[o][0] - 1] + lines[got[o][0]:]
        self.assertEqual(kind_link_gaps(NF.lr_parse(cut), res), ([o], []))
        twice = lines[:got[o][0]] + [lines[got[o][0] - 1]] + lines[got[o][0]:]
        self.assertEqual(kind_link_gaps(NF.lr_parse(twice), res), ([], [o]))

    def test_a_copy_without_the_kind_class_is_the_steps_own_refusal(self):
        lines, names = synthetic_base()
        keep = "".join(x for x in names.splitlines(True) if not x.rstrip("\n").endswith("\t" + KIND_CLASS))
        self.assertNotEqual(keep, names)
        with self.assertRaises(NF.Refused) as cm:
            NF.lr_build(lines, keep, REPO, PACK, HELD_WORLD)
        self.assertIn(KIND_CLASS, str(cm.exception))

    def test_the_word_is_the_actor_classes_constant_and_is_written_through_a_literal_path(self):
        src = read(TOOL)
        self.assertEqual(NF.AC_NEST, "NS")
        a, b = src.index("def lr_build("), src.index("def lr_parse(")
        body = src[a:b]
        self.assertIn("AC_NEST", body)
        self.assertNotIn('"NS"', body)


DRIVER = {}


def driver_run(ledger):
    if ledger in DRIVER:
        return DRIVER[ledger]
    d = scratch()
    pack, held, stream = os.path.join(d, "pack-copy.json"), os.path.join(d, "held-copy.jsonl"), os.path.join(d, "stream-copy.txt")
    shutil.copyfile(PACK, pack)
    shutil.copyfile(HELD_WORLD, held)
    shutil.copyfile(STREAM, stream)
    out = os.path.join(d, "out-on" if ledger else "out-off")
    argv = ["--pack", pack, "--held-world", held, "--obs-stream", stream, "--out", out, "--skip-own-checks", "--by-reference"] + (["--ledger-rows"] if ledger else [])
    res = NF.run(NF.parse_args(argv))
    DRIVER[ledger] = (out, res, pack, held)
    return DRIVER[ledger]


def walk(root):
    out = {}
    for dp, _dn, fn in os.walk(root):
        for f in fn:
            p = os.path.join(dp, f)
            out[os.path.relpath(p, root)] = p
    return out


class I1Driver(unittest.TestCase):
    def test_the_flag_off_leaves_every_file_and_the_flag_on_adds_only_the_ledger_folder_and_its_checks(self):
        pack_sha, held_md5 = sha(PACK), md5(HELD_WORLD)
        off, res_off, _p, _h = driver_run(False)
        on, res_on, pack, held = driver_run(True)
        a, b = walk(off), walk(on)
        extra = sorted(k for k in b if k not in a)
        self.assertTrue(extra and all(k.startswith(NF.LR_DIR + os.sep) for k in extra), extra[:5])
        self.assertEqual(sorted(k for k in a if k not in b), [])
        for k in a:
            if k == "CHECKS.txt":
                continue
            self.assertEqual(readb(a[k]), readb(b[k]), k)
        on_lines = read(b["CHECKS.txt"]).splitlines()
        off_lines = read(a["CHECKS.txt"]).splitlines()
        added = [x for x in on_lines if x not in off_lines]
        self.assertTrue(any("(CC1B i) THE COUNT AT ZERO" in x for x in added))
        self.assertEqual([x for x in on_lines if x in off_lines or x in added], on_lines)
        self.assertEqual(res_on["red"], res_off["red"])
        self.assertEqual(sha(PACK), pack_sha)
        self.assertEqual(md5(HELD_WORLD), held_md5)
        self.assertEqual(sha(pack), pack_sha)
        self.assertEqual(md5(held), held_md5)

    def test_the_copy_is_the_candidate_plus_the_added_rows_and_the_count_is_zero(self):
        on, res_on, _p, _h = driver_run(True)
        base = readb(os.path.join(on, "candidate-founding.lines"))
        copy_ = readb(os.path.join(on, NF.LR_DIR, "candidate-founding.lines"))
        added = readb(os.path.join(on, NF.LR_DIR, "LEDGER-ROWS.lines"))
        self.assertEqual(copy_, base + added)
        names = readb(os.path.join(on, "candidate-names.tsv"))
        self.assertEqual(readb(os.path.join(on, NF.LR_DIR, "candidate-names.tsv")), names + readb(os.path.join(on, NF.LR_DIR, "LEDGER-NAMES.tsv")))
        txt = read(os.path.join(on, NF.LR_DIR, "COUNT.txt"))
        self.assertIn("MISSING: 0", txt)
        self.assertIn("unaccounted: 0", txt)
        # the cite is the sealing row's id, read by position: the row whose action is FOUND-STORE and whose object is event-store; an id is the position of its birth row
        names = dict(x.split("\t", 1) for x in read(os.path.join(on, "candidate-names.tsv")).splitlines())
        inv = dict((v, k) for k, v in names.items())
        cites = set(x.split(" ")[4] for x in added.decode("utf-8").splitlines())
        rules = set(inv[n] for n in ("CAP-IS-LAW", "BOOT-INT", "SOP", "SIGN-LAW", "ROOT-NEG-6"))
        self.assertIn(inv["event-store"], cites)                       # the things cite the sealing row's form
        self.assertTrue(cites - {inv["event-store"]} <= rules)           # the operations cite the rule of their old declaring row, never a name that is no rule
        rows = base.decode("utf-8").splitlines()
        at = lf.parse_id(inv["event-store"])
        self.assertEqual(rows[at - 1].split("\t")[0].split(" ")[1:3], [inv["FOUND-STORE"], inv["event-store"]])
        # every added hash resolves to a blob of the ledger folder whose sha256 it is
        for ln in added.decode("utf-8").splitlines():
            if "\t" in ln:
                h = ln.split("\t")[1][len("sha256:"):]
                self.assertEqual(hashlib.sha256(readb(os.path.join(on, NF.LR_DIR, "blobs", h))).hexdigest(), h)
        # a thing's id IS the position of the row that births it: in the copy, every added birth row holds the id of its own line position
        n_base = len(base.decode("utf-8").splitlines())
        births = 0
        for i, ln in enumerate(added.decode("utf-8").splitlines(), 1):
            p = ln.split("\t")[0].split(" ")
            if p[1] in (inv["CREATE-INFO"], inv["CREATE-OP"]):
                self.assertEqual(p[2], lf.id_text(n_base + i), "line %d" % i)
                births += 1
        self.assertGreater(births, 1000)
        self.assertEqual(births, len(read(os.path.join(on, NF.LR_DIR, "LEDGER-NAMES.tsv")).splitlines()))
        # ONE owner (mtr :9486 (3)): the actor of FOUND-STORE's operation row is the FIRST birth of the name; the later births are listed as refused and used by no added row
        owners = [i for i, nm in sorted(names.items(), key=lambda kv: lf.parse_id(kv[0])) if nm == "owner"]
        self.assertGreaterEqual(len(owners), 2)
        fb = read(os.path.join(on, NF.LR_DIR, "LAW-FALLBACKS.tsv"))
        for later in owners[1:]:
            self.assertIn(later, fb)
        used = set(tok for ln in added.decode("utf-8").splitlines() for tok in re.split(r"[ :\t]", ln))
        self.assertIn(owners[0], used)
        for later in owners[1:]:
            self.assertNotIn(later, used)
        self.assertEqual(res_on["red"], 0)
        for name, ok, _ls in res_on["checks"]:
            if name.startswith("(CC1B"):
                self.assertTrue(ok, name)


if __name__ == "__main__":
    unittest.main()
