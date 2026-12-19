# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tests · OS-architecture vocabulary (tests for a standard-library writer that adds the rules' birth rows and region rows after the last row of a copy of the
# candidate and reads them back through the region store and the rule book; every case runs over a small crafted candidate, none runs the rebuild driver).
# NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-RG1 - THE RULES' REGION ROWS BORN IN THE CANDIDATE (tools/regions/born_in_candidate.py), build c1's second tool.

Host only; the side file and the pack are tree files. The binding read of this module in tests/suite_classes.py is the tool's path: tools/regions/born_in_candidate.py. It boots no guest and owes no boot-guard line.

  TestStatic        the header; standard library only; the tool opens the side file, the pack and the candidate for reading and writes only its --out folder
  TestForms         a rule's form from its old row: a constitutional pack record asserted, a law record decided by its old decider, a ledger row asserted and listed for the owner's word
  TestRows          the birth rows and the region rows of the crafted side file as the copy holds them: the form of each row, the narrowing's row after the row it narrows, held names not born again
  TestRepeats       a class or thing the side file declares twice is born once and listed; the acts of the added rows are counted by name
  TestReadBack      the checks (i) to (iv) green on the crafted candidate; the whole committed side file over the crafted candidate read back equal
  TestPlants        PLANT 1 (a region row dropped, the read-back names the rule), a holds row dropped (the read-back names the class), PLANT 2 (a row inserted before the last row), PLANT 3 (a deny row), a text piece
  TestRefusals      a candidate that lacks a name the tool reads is refused by name; a name with a glyph the form cannot hold is refused by name
  TestMain          the command writes the copy and the files, leaves the input byte-equal and two runs byte-equal
  TestSuiteEntry    tests/suite_classes.py names this module once, tree-bound, with the tool's path as its binding read.
"""
import hashlib
import importlib.util
import json
import os
import re
import shutil
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TOOL_PATH = os.path.join(REPO, "tools", "constitution", "born_in_candidate.py")        # tools/constitution/born_in_candidate.py

from tools.constitution import born_in_candidate as bic
rar = bic.rar
lf = bic.lf

T3 = "1A72Ui0000000"

# a crafted candidate: row k births the thing z.k. (name, act name or None for the first rows, birth act)
CAND = [
    ("PC_RUNTIME", None), ("CREATE-INFO", None), ("event-store", "CREATE-INFO"), ("draft-rule", "CREATE-INFO"), ("approve-rule", "CREATE-INFO"), ("CAP-IS-LAW", "CREATE-INFO"),
    ("CREATE-ACTOR", "CREATE-INFO"), ("CREATE-OP", "CREATE-INFO"),
    ("owner", "CREATE-INFO"), ("owner", "CREATE-ACTOR"), ("op:REVIEW", "CREATE-OP"), ("review", "CREATE-INFO"), ("SYS-RECORD", "draft-rule"),
    ("op:CREATE-RELATIONSHIP", "CREATE-INFO"), ("NS", "CREATE-INFO"), ("field-range", "CREATE-INFO"),
    ("members-told-by", "CREATE-INFO"), ("set-by-condition", "CREATE-INFO"), ("set-by-listing", "CREATE-INFO"),          # AWIG-FR1 part 1C R1: the founder's dimension and its two choices, born by step 1's frame
]


def crafted_candidate(extra_names=()):
    """-> (lines, names): the crafted candidate. Row k births the thing z.k with the act named in CAND (a thing with no act is born by its own id)."""
    first = {}
    for k, (name, act) in enumerate(CAND, 1):
        first.setdefault(name, lf.id_text(k))
    lines, names = [], []
    for k, (name, act) in enumerate(CAND, 1):
        me = lf.id_text(k)
        lines.append("%s %s %s _ _ %s %s %s\n" % (lf.id_text(1), me if act is None else first[act], me, T3, T3, T3))
        names.append((me, name))
    for name in extra_names:
        k = len(lines) + 1
        lines.append("%s %s %s _ _ %s %s %s\n" % (lf.id_text(1), first["CREATE-INFO"], lf.id_text(k), T3, T3, T3))
        names.append((lf.id_text(k), name))
    return lines, names


def founding_inputs_of(side_text):
    """AWIG-SW6E re-point (30 Nov): -> [(operation, input)] the founding words the side file itself holds, read from its own `link mints` lines, never typed."""
    return [(r[2], r[3]) for r in rar.parse_side(side_text) if r[0] == "link" and r[1] == bic.MINTS_WORD]


def crafted_candidate_with_founding_inputs(side_text, extra_names=()):
    """-> (lines, names): crafted_candidate plus, for each founding word of the side file, the operation it names (born by CREATE-OP) and one CREATE-RELATIONSHIP row of that operation whose target is `<input id>:content`, the input named as the side file names it: the inputs the founding words ask the candidate to hold, read from the side file."""
    lines, names = crafted_candidate(extra_names)
    first = {}
    for ln_, (i_, nm_) in zip(lines, names):
        first.setdefault(nm_, i_)
    for op, inp in founding_inputs_of(side_text):
        for nm_, act_ in ((op, "CREATE-OP"), (inp, "CREATE-INFO")):
            if nm_ not in first:
                k = len(lines) + 1
                lines.append("%s %s %s _ _ %s %s %s\n" % (lf.id_text(1), first[act_], lf.id_text(k), T3, T3, T3))
                names.append((lf.id_text(k), nm_))
                first[nm_] = lf.id_text(k)
        k = len(lines) + 1
        lines.append("%s %s %s %s:content _ %s %s %s\n" % (lf.id_text(1), first["op:CREATE-RELATIONSHIP"], first[op], first[inp], T3, T3, T3))
        names.append((lf.id_text(k), "rel:%s:%s" % (op, inp)))
    return lines, names


PACK = {"steps": [{"step": "t", "records": [
    {"actor": "PC_RUNTIME", "action": "CREATE-RULE", "object": "FAM-CONST", "payload": {"rule_id": "FAM-CONST", "root": True}},
    {"actor": "PC_RUNTIME", "action": "CREATE-RULE", "object": "FAM-LAW", "payload": {"rule_id": "FAM-LAW", "text": "a law rule"}},
    {"actor": "PC_RUNTIME", "action": "GRANT", "object": "grant:x", "payload": {"kind": "grant"}},
]}]}

SIDE_HEAD = "kind\tname\taxis\tvalue\tnote\n"
SIDE_ROWS = [
    ("name", "FAM-CONST", "-", "-", "-"), ("name", "FAM-LAW", "-", "-", "-"), ("name", "SYS-RECORD", "-", "-", "-"),
    ("thing", "owner", "actor", "-", "-"), ("thing", "alice", "actor", "-", "case fixture"), ("class", "CAT.human", "actor", "-", "-"), ("member", "CAT.human", "actor", "owner", "-"), ("member", "CAT.human", "actor", "alice", "-"),
    ("thing", "REVIEW", "operation", "-", "-"), ("thing", "LAWOP", "operation", "-", "-"), ("thing", "O1", "object", "-", "-"), ("thing", "O2", "object", "-", "-"), ("thing", "T1", "target", "-", "-"),
    ("link", "made-by", "O1", "alice", "-"),
    ("thing", "w1", "object", "-", "-"), ("thing", "pk1", "object", "-", "-"), ("class", "PACKS.x", "object", "-", "-"),
    ("link", "nesting-link", "pk1", "w1", "-"), ("link", "nesting-source", "PACKS.x", "w1", "-"),
    # a law rule from a pack record, decided; then retired and narrowed by a constitutional rule (the second form of a narrowing)
    ("rule", "GR/REVIEW/human", "steps[0].records[1]", "FAM-LAW", "-"),
    ("scope", "GR/REVIEW/human", "actor", "CAT.human", "-"), ("scope", "GR/REVIEW/human", "operation", "REVIEW", "-"), ("scope", "GR/REVIEW/human", "object", "O1", "-"), ("scope", "GR/REVIEW/human", "target", "T1", "-"),
    ("outcome", "GR/REVIEW/human", "-", "OUT.permit", "-"), ("cite", "GR/REVIEW/human", "-", "FAM-LAW", "-"), ("decide", "GR/REVIEW/human", "-", "-", "-"),
    ("retire", "GR/REVIEW/human", "-", "-", "-"),
    ("rule", "NARROW/REVIEW/owner", "steps[0].records[1]", "FAM-LAW", "-"),
    ("scope", "NARROW/REVIEW/owner", "actor", "owner", "-"), ("scope", "NARROW/REVIEW/owner", "operation", "REVIEW", "-"), ("scope", "NARROW/REVIEW/owner", "object", "O1", "-"), ("scope", "NARROW/REVIEW/owner", "target", "T1", "-"),
    ("outcome", "NARROW/REVIEW/owner", "-", "OUT.permit", "-"), ("cite", "NARROW/REVIEW/owner", "-", "FAM-LAW", "-"), ("narrows", "NARROW/REVIEW/owner", "-", "GR/REVIEW/human", "-"), ("decide", "NARROW/REVIEW/owner", "-", "-", "-"),
    # a constitutional rule from a pack record (root true): asserted, the creator's, no decide row
    ("rule", "ASRT/one", "steps[0].records[0]", "FAM-CONST", "-"),
    ("scope", "ASRT/one", "actor", "owner", "-"), ("scope", "ASRT/one", "operation", "REVIEW", "-"), ("scope", "ASRT/one", "object", "O1", "-"), ("scope", "ASRT/one", "target", "T1", "-"),
    ("outcome", "ASRT/one", "-", "OUT.permit", "-"), ("cite", "ASRT/one", "-", "FAM-CONST", "-"), ("decide", "ASRT/one", "-", "-", "-"),
    # a ledger rule (no pack record), and a rule the candidate already holds
    ("rule", "RM/CREATE", "ledger T-B-006", "CAP-IS-LAW", "-"),
    ("scope", "RM/CREATE", "actor", "owner", "-"), ("scope", "RM/CREATE", "operation", "REVIEW", "-"), ("scope", "RM/CREATE", "object", "O1", "-"), ("scope", "RM/CREATE", "target", "T1", "-"),
    ("outcome", "RM/CREATE", "-", "OUT.permit", "-"), ("cite", "RM/CREATE", "-", "CAP-IS-LAW", "-"), ("decide", "RM/CREATE", "-", "-", "-"),
    # a later version of the asserted rule, directly after the first (no decide row on either: a scope row after a cite row opens the next version)
    ("scope", "RM/CREATE", "object", "O2", "-"), ("cite", "RM/CREATE", "-", "FAM-CONST", "-"), ("decide", "RM/CREATE", "-", "-", "-"),
    # a hand-case fixture: a draft that is never decided
    ("rule", "DRAFT/fx", "case fixture", "FAM-LAW", "a fixture"),
    ("scope", "DRAFT/fx", "actor", "CAT.human", "-"), ("scope", "DRAFT/fx", "operation", "LAWOP", "-"), ("scope", "DRAFT/fx", "object", "O1", "-"), ("scope", "DRAFT/fx", "target", "T1", "-"),
    ("outcome", "DRAFT/fx", "-", "OUT.permit", "-"), ("cite", "DRAFT/fx", "-", "FAM-LAW", "-"),
    ("rule", "SYS-RECORD", "steps[0].records[0]", "FAM-CONST", "-"),
    ("scope", "SYS-RECORD", "actor", "owner", "-"), ("scope", "SYS-RECORD", "operation", "REVIEW", "-"), ("scope", "SYS-RECORD", "object", "O1", "-"), ("scope", "SYS-RECORD", "target", "T1", "-"),
    ("outcome", "SYS-RECORD", "-", "OUT.permit", "-"), ("cite", "SYS-RECORD", "-", "FAM-CONST", "-"), ("decide", "SYS-RECORD", "-", "-", "-"),
]


def with_values(rows):
    """AWIG-FR1 part 1C R1: every class row carries ONE value row (link members-told-by <class> <choice>) beside it, by archi's list; a test that crafts a class with its own value row keeps it."""
    have = set(r[2] for r in rows if r[0] == "link" and r[1] == "members-told-by")
    out = []
    for r in rows:
        out.append(r)
        if r[0] == "class" and r[1] not in have:
            out.append(("link", "members-told-by", r[1], rar.value_of_class(r[1]), "-"))
    return out


def side_text(rows=SIDE_ROWS):
    return SIDE_HEAD + "".join("\t".join(r) + "\n" for r in with_values(rows))


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def built(lines=None, names=None, text=None):
    if lines is None:
        lines, names = crafted_candidate()
    return lines, names, bic.build(lines, names, text or side_text(), PACK)


def copy_of(lines, names, b):
    return list(lines) + b["lines"], list(names) + b["names"]


def decoded(lines, names, b):
    cl, cn = copy_of(lines, names, b)
    return cl, cn, bic.decode_rows(cl, cn, len(lines))


class TestStatic(unittest.TestCase):
    def test_headers_and_standard_library_only(self):
        src = read(TOOL_PATH)
        self.assertTrue(src.startswith("#!/usr/bin/env python3\n# Awig OS provenance"))
        self.assertIn("NON-GOAL: no offensive capability.", src.split('"""')[0])
        imports = set(re.findall(r"^(?:import|from)\s+([A-Za-z_][A-Za-z0-9_]*)", src, re.M))
        std = {"sys", "hashlib", "importlib", "json", "os", "re", "shutil"}
        self.assertEqual(imports - std, set(), "the tool imports only the standard library; the estate's modules are loaded by path")

    def test_the_tool_edits_no_driver_no_side_file_and_runs_no_process(self):
        src = read(TOOL_PATH)
        for word in ("subprocess", "socket", "os.system", "new_founding"):
            self.assertNotIn(word, src, word)
        writes = [ln for ln in src.splitlines() if "open(" in ln and '"w"' in ln]
        self.assertTrue(writes, "the tool writes its --out files")
        for ln in writes:
            self.assertIn("out", ln, ln)
            self.assertNotIn("side_path", ln)

    def test_the_marker_is_in_the_code(self):
        self.assertIn("NOTE[RG1]", read(TOOL_PATH))


class TestForms(unittest.TestCase):
    def test_a_constitutional_pack_record_is_asserted(self):
        fm, dec, why = bic.form_of("R", "steps[0].records[0]", "FAM-CONST", PACK, {})
        self.assertEqual((fm, dec), (bic.ASSERTED, None))
        self.assertIn("root true", why)

    def test_a_law_record_is_decided_by_the_old_decider(self):
        fm, dec, _ = bic.form_of("R", "steps[0].records[1]", "FAM-LAW", PACK, {})
        self.assertEqual((fm, dec), (bic.DECIDED, "PC_RUNTIME"))
        fm, dec, _ = bic.form_of("R", "steps[0].records[1]", "FAM-LAW", PACK, {"FAM-LAW": "deciderX"})
        self.assertEqual(dec, "deciderX", "the actor of the candidate's own approve-rule row of the family is the old decider")

    def test_a_case_fixture_stays_a_draft(self):
        fm, dec, why = bic.form_of("R", "case fixture", "OPENNESS-GRANT", PACK, {})
        self.assertEqual((fm, dec), (bic.DRAFTED, None))
        self.assertIn("draft", why)

    def test_a_grant_record_is_decided(self):
        self.assertEqual(bic.form_of("R", "steps[0].records[2]", "OPENNESS-GRANT", PACK, {})[0], bic.DECIDED)

    def test_a_ledger_row_is_asserted_and_listed_for_the_owner(self):
        fm, dec, why = bic.form_of("R", "ledger T-B-006", "CAP-IS-LAW", PACK, {})
        self.assertEqual((fm, dec), (bic.ASSERTED, None))
        self.assertIn("ledger row", why)
        lines, names, b = built()
        row = [k for k in b["key"] if k[0] == "RM/CREATE"][0]
        self.assertTrue(row[7].startswith("FOR-MTR"), row)

    def test_a_pack_step_out_of_range_reads_as_no_record(self):
        self.assertIsNone(bic.pack_record(PACK, "steps[9].records[0]"))
        self.assertIsNone(bic.pack_record(PACK, "steps[0].records[9]"))


class TestRows(unittest.TestCase):
    def setUp(self):
        self.lines, self.names, self.b = built()
        self.cl, self.cn, self.dec = decoded(self.lines, self.names, self.b)
        self.at = lambda name: [d for d in self.dec if d[4] == name]

    def test_every_added_row_is_eight_pieces_of_ids(self):
        for ln in self.b["lines"]:
            p = ln.rstrip("\n").split(" ")
            self.assertEqual(len(p), 8)
            self.assertEqual(p[5:], [T3, T3, T3])
            for v in (p[0], p[2], p[4]):
                self.assertRegex(v, r"^(?:%s)[0-9A-Za-z]+$" % "|".join(re.escape(f) for f in lf.ID_FAMILIES))      # NOTE[TF1B] a made-up name's birth row is written in family t, every other id in z

    def test_the_ids_are_the_positions_of_the_birth_rows(self):
        by = dict((n, i) for i, n in self.cn)
        for name, i in by.items():
            pos = lf.parse_id(i)
            self.assertEqual(self.cl[pos - 1].split(" ")[2], i, name)

    def test_the_asserted_rule_is_the_creators_assertion_citing_the_seal(self):
        rows = self.at("ASRT/one")
        self.assertEqual(rows[0][2], "CREATE-INFO")
        for d in rows:
            self.assertEqual((d[1], d[6]), ("PC_RUNTIME", "event-store"), d)
        self.assertNotIn("decide", [d[2] for d in rows], "an asserted constitutional rule carries no decide row (mtr :9579 (1))")
        self.assertEqual(rows[-1][2], "cite", "its in-force row is its assertion: the last row of its region rows")

    def test_the_decided_rule_is_drafted_and_approved_by_the_owner_citing_the_rule_making_region(self):
        rows = self.at("GR/REVIEW/human")
        self.assertEqual(rows[0][2], "draft-rule")
        for d in rows:
            self.assertEqual((d[1], d[6]), ("owner", "CAP-IS-LAW"), d)
        self.assertIn("approve-rule", [d[2] for d in rows])
        self.assertNotIn("decide", [d[2] for d in rows])

    def test_the_departure_lists_the_move_of_the_decider_one_line_per_decided_rule(self):
        self.assertEqual([x[0] for x in self.b["departure"]], ["GR/REVIEW/human", "NARROW/REVIEW/owner"])
        r = self.b["departure"][0]
        self.assertEqual((r[3], r[4], r[5]), ("PC_RUNTIME", "owner", 1))

    def test_a_fixture_is_born_as_a_draft_and_listed_and_never_decided(self):
        rows = self.at("DRAFT/fx")
        self.assertEqual(rows[0][2], "draft-rule")
        self.assertNotIn("approve-rule", [d[2] for d in rows])
        self.assertNotIn("decide", [d[2] for d in rows])
        self.assertEqual([x[0] for x in self.b["drafts"]], ["DRAFT/fx"])
        self.assertEqual(self.b["forms"]["DRAFT/fx"][0], bic.DRAFTED)

    def test_the_second_version_of_an_asserted_rule_is_read_back_as_a_second_decision(self):
        text = side_text()
        book = rar.RuleBook(rar.events_of_side(rar.parse_side(text)))
        self.assertEqual(len(book.versions["RM/CREATE"]), 2)
        ok, rep = bic.run_checks(self.lines, self.names, self.cl, self.cn, text, self.b)
        self.assertTrue(ok, rep)

    def test_the_narrowings_rows_stand_after_the_row_it_narrows(self):
        wide_retire = [d[0] for d in self.at("GR/REVIEW/human") if d[2] == "retire"][0]
        narrow_first = min(d[0] for d in self.at("NARROW/REVIEW/owner") if d[2] == "scope")      # NOTE[RG1] the births come first; the narrowing's REGION rows are the ones that follow the row it narrows
        narrow_row = [d[0] for d in self.at("NARROW/REVIEW/owner") if d[2] == "narrows"][0]
        self.assertLess(wide_retire, narrow_first)
        self.assertLess(wide_retire, narrow_row)

    def test_a_held_name_is_not_born_again_and_a_name_held_twice_takes_the_births_act(self):
        added = [n for _, n in self.b["names"]]
        for held in ("owner", "REVIEW", "SYS-RECORD", "PC_RUNTIME", "CREATE-INFO"):
            self.assertNotIn(held, added)
        taken = dict((r[0], r[3]) for r in self.b["resolved"])
        self.assertEqual(taken["owner"], lf.id_text(10), "owner is held at rows 9 and 10; the actor axis takes the CREATE-ACTOR birth")
        self.assertEqual(taken["REVIEW"], lf.id_text(11), "REVIEW is held under the kind prefix op:")

    def test_a_rule_the_candidate_holds_keeps_its_old_birth_row(self):
        self.assertEqual(self.b["hmap"].get("SYS-RECORD"), lf.id_text(13))
        self.assertTrue(all(d[2] != "CREATE-INFO" for d in self.at("SYS-RECORD")))
        self.assertFalse(any(d[2] in ("decide", "approve-rule") for d in self.at("SYS-RECORD")), "the held asserted rule gets region rows and no decide row")
        self.assertEqual([d[2] for d in self.at("SYS-RECORD")][-1], "cite")

    def test_a_class_is_a_region_row_a_holds_row_and_a_holds_row_per_member(self):
        reg = [d for d in self.dec if d[2] == "region" and d[5] == "CAT.human"]
        self.assertEqual(len(reg), 1)
        self.assertEqual(reg[0][3], "actor")
        hold = [d for d in self.dec if d[2] == "holds" and d[5] == reg[0][4]]
        self.assertEqual(sorted(d[4] for d in hold), ["CAT.human", "alice", "owner"])

    def test_the_regions_are_born_by_their_own_region_rows(self):
        rg = [(i, n) for i, n in self.b["names"] if n.startswith("RGN.")]
        self.assertTrue(rg)
        for i, n in rg:
            self.assertEqual(self.cl[lf.parse_id(i) - 1].split(" ")[1].partition(":")[0], dict((nm, ii) for ii, nm in self.cn)["region"])

    def test_the_axes_are_things_so_every_detail_is_an_id(self):
        names = [n for _, n in self.b["names"]]
        for axis in ("actor", "operation", "object", "target"):
            self.assertIn(axis, names)
        for ln in self.b["lines"]:
            piece = ln.split(" ")[1]
            self.assertRegex(piece, r"^z\.[0-9A-Za-z]+(:z\.[0-9A-Za-z]+)?$")

    def test_the_birth_key_has_a_line_for_every_rule(self):
        self.assertEqual(sorted(k[0] for k in self.b["key"]), sorted(self.b["rules"]))


class TestLayers(unittest.TestCase):
    """mtr :9617 RAISE-7 (design/79 section 4 step 3, L24, archi :9585 (1)): the owner's drafts are law and stand in y; what a z row names stays z, born by the creator; what only the law names is born by the owner."""

    def setUp(self):
        self.lines, self.names, self.b = built()
        self.cl, self.cn = copy_of(self.lines, self.names, self.b)
        self.n = len(self.lines)
        self.by = dict((nm, i) for i, nm in self.cn)
        self.line_of = lambda name: lf.parse_id(self.by[name])
        self.row = lambda name: self.cl[self.line_of(name) - 1].split(" ")

    def test_what_a_z_row_names_is_born_by_the_creator(self):
        for name in ("O1", "T1", "OUT.permit", "scope", "region"):
            self.assertEqual(self.row(name)[0], self.b["hmap"][bic.FOUNDER], name)
            self.assertEqual(self.row(name)[4], self.b["hmap"][bic.SEAL], name)

    def test_a_class_only_the_law_names_is_born_by_the_owner_after_the_drafts_birth_and_before_its_scope_rows(self):
        owner = self.b["hmap"][bic.OWNER]
        self.assertEqual(self.row("CAT.human")[0], owner)
        self.assertEqual(self.row("CAT.human")[4], self.b["hmap"][bic.RULE_MAKING])
        dec = bic.decode_rows(self.cl, self.cn, self.n)
        draft = [d[0] for d in dec if d[4] == "GR/REVIEW/human" and d[2] == "draft-rule"][0]
        first_scope = min(d[0] for d in dec if d[4] == "GR/REVIEW/human" and d[2] == "scope")
        self.assertLess(draft, self.line_of("CAT.human"))
        self.assertLess(self.line_of("CAT.human"), first_scope)
        self.assertEqual(self.row("RGN.actor.CAT.human")[0], owner)

    def test_a_thing_only_the_law_names_and_its_link_are_the_owners(self):
        owner = self.b["hmap"][bic.OWNER]
        self.assertEqual(self.row("alice")[0], owner)
        dec = bic.decode_rows(self.cl, self.cn, self.n)
        link = [d for d in dec if d[2] == "made-by"][0]
        self.assertEqual(link[1], "owner")

    def test_a_member_row_of_a_z_class_naming_a_law_rule_is_the_owners_and_follows_the_drafts_birth(self):
        lines, names = crafted_candidate()
        rows = SIDE_ROWS + [("class", "DR.all", "object", "-", "-"), ("member", "DR.all", "object", "DRAFT/fx", "-"),
                            ("scope", "ASRT/one", "object", "DR.all", "-"), ("cite", "ASRT/one", "-", "FAM-CONST", "-"), ("decide", "ASRT/one", "-", "-", "-")]
        b = bic.build(lines, names, side_text(rows), PACK)
        cl, cn = copy_of(lines, names, b)
        dec = bic.decode_rows(cl, cn, len(lines))
        member = [d for d in dec if d[2] == "holds" and d[4] == "DRAFT/fx" and d[5] == "RGN.object.DR.all"][0]
        draft = [d[0] for d in dec if d[4] == "DRAFT/fx" and d[2] == "draft-rule"][0]
        self.assertEqual(member[1], "owner")
        self.assertGreater(member[0], draft)
        dr = [d for d in dec if d[2] == "region" and d[5] == "DR.all"][0]
        self.assertEqual(dr[1], "PC_RUNTIME", "the class a z row names stays z")
        ok, rep = bic.run_checks(lines, names, cl, cn, side_text(rows), b)
        self.assertTrue(ok, rep)

    def test_an_operation_only_the_law_names_is_born_by_the_owner_before_the_first_draft_that_names_it(self):
        owner = self.b["hmap"][bic.OWNER]
        r = self.row("LAWOP")
        self.assertEqual((r[0], r[1]), (owner, self.by["CREATE-OP"]))
        draft = [d[0] for d in bic.decode_rows(self.cl, self.cn, self.n) if d[4] == "DRAFT/fx" and d[2] == "draft-rule"][0]
        self.assertLess(self.line_of("LAWOP"), draft)

    def test_the_founding_packs_links_to_the_root_are_written_z_and_listed(self):
        lines, names = crafted_candidate(extra_names=("pack:ontology-terms", "root"))
        b = bic.build(lines, names, side_text(), PACK)
        self.assertEqual([x[0] for x in b["pack_links"]], ["pack:ontology-terms"])
        self.assertEqual(len(b["pack_unheld"]), len(rar.founding_pack_links()) - 1)
        cl, cn = copy_of(lines, names, b)
        dec = bic.decode_rows(cl, cn, len(lines))
        link = [d for d in dec if d[2] == "CREATE-RELATIONSHIP" and d[4] == "ontology-terms"][0]            # a held thing is written without its kind prefix
        self.assertEqual((link[1], link[5], link[6]), ("PC_RUNTIME", "root:NS", "event-store"))
        self.assertNotIn("nesting-link", [n for _, n in cn], "no new act word (mtr :9629)")

    def test_a_nesting_link_is_a_create_relationship_row_with_the_ns_detail_and_a_nesting_source_a_definition_row(self):
        dec = bic.decode_rows(self.cl, self.cn, self.n)
        link = [d for d in dec if d[2] == "CREATE-RELATIONSHIP" and d[4] == "pk1"][0]
        src = [d for d in dec if d[2] == "CREATE-RELATIONSHIP" and d[4] == "PACKS.x" and d[5] == "w1:field-range"][0]          # R1: the class PACKS.x also carries its value row, a CREATE-RELATIONSHIP too
        self.assertEqual((link[1], link[5]), ("owner", "w1:NS"), "pk1 and w1 are named only by the law: the owner's link")
        self.assertEqual((src[1], src[5]), ("owner", "w1:field-range"))
        names = [n for _, n in self.cn]
        for word in ("nesting-link", "nesting-source"):
            self.assertNotIn(word, names)
        self.assertEqual(bic.links_of(dec), sorted([("made-by", "O1", "alice"), ("nesting-link", "pk1", "w1"), ("nesting-source", "PACKS.x", "w1"), ("members-told-by", "CAT.human", "set-by-condition"), ("members-told-by", "PACKS.x", "set-by-condition")]))          # AWIG-FR1 part 1C R1: each class's value row reads back as a link

    def test_a_link_row_dropped_is_named_by_the_read_back(self):
        dec = bic.decode_rows(self.cl, self.cn, self.n)
        victim = [d for d in dec if d[2] == "CREATE-RELATIONSHIP" and d[4] == "pk1"][0]
        p = self.cl[:victim[0] - 1] + self.cl[victim[0]:]
        ok, rep = bic.run_checks(self.lines, self.names, p, self.cn, side_text(), self.b)
        self.assertFalse(ok)
        self.assertTrue(any("links" in x and "nesting-link" in x for x in rep), rep)

    def test_the_root_is_the_governed_space_when_the_candidate_holds_it_three_times(self):
        lines, names = crafted_candidate(extra_names=("pack:ontology-terms", "root", "space:root", "root"))
        b = bic.build(lines, names, side_text(), PACK)
        pick = [r for r in b["resolved"] if r[0] == "root"][0]
        self.assertEqual(pick[3], dict((n, i) for i, n in names)["space:root"])

    def test_plant_a_law_only_class_born_by_the_creator_is_refused_by_name(self):
        p = list(self.cl)
        q = self.row("CAT.human")
        q[0], q[4] = self.b["hmap"][bic.FOUNDER], self.b["hmap"][bic.SEAL]
        p[self.line_of("CAT.human") - 1] = " ".join(q)
        ok, rep = bic.run_checks(self.lines, self.names, p, self.cn, side_text(), self.b)
        self.assertFalse(ok)
        self.assertTrue(any(bic.LAW_ONLY_BORN_BY_CREATOR in x and "CAT.human" in x for x in rep), rep)

    def test_plant_a_law_only_operation_born_after_its_first_naming_draft_is_refused_by_name(self):
        draft_line = [d[0] for d in bic.decode_rows(self.cl, self.cn, self.n) if d[4] == "DRAFT/fx" and d[2] == "draft-rule"][0]
        p = list(self.cl)
        a, b_ = self.line_of("LAWOP") - 1, draft_line - 1
        p[a], p[b_] = p[b_], p[a]
        ok, rep = bic.run_checks(self.lines, self.names, p, self.cn, side_text(), self.b)
        self.assertFalse(ok)
        self.assertTrue(any(bic.BORN_AFTER_USE in x for x in rep), rep)

    def test_plant_a_creators_row_naming_an_owners_birth_is_refused_by_name(self):
        p = list(self.cl)
        dec = bic.decode_rows(self.cl, self.cn, self.n)
        victim = [d for d in dec if d[2] == "cite" and d[4] == "ASRT/one"][0]
        q = p[victim[0] - 1].split(" ")
        q[3] = self.by["CAT.human"]
        p[victim[0] - 1] = " ".join(q)
        ok, rep = bic.run_checks(self.lines, self.names, p, self.cn, side_text(), self.b)
        self.assertFalse(ok)
        self.assertTrue(any(bic.Z_NAMES_LAW_BIRTH in x and "CAT.human" in x for x in rep), rep)

    def test_the_layers_listing_counts_creator_and_owner_rows(self):
        self.assertTrue(set(self.b["layer"]) == {"z", "y"})
        self.assertEqual(len(self.b["layer"]), len(self.b["lines"]))


class TestRepeats(unittest.TestCase):
    def test_a_class_or_thing_the_side_file_declares_twice_is_born_once_and_listed(self):
        rows = SIDE_ROWS + [("class", "owner", "actor", "-", "-")]
        lines, names = crafted_candidate()
        b = bic.build(lines, names, side_text(rows), PACK)
        self.assertEqual([r[1:] for r in b["repeats"]], [("class", "owner", "actor")])
        cl, cn = copy_of(lines, names, b)
        dec = bic.decode_rows(cl, cn, len(lines))
        self.assertEqual(sum(1 for d in dec if d[2] == "region" and d[5] == "owner" and d[3] == "actor"), 1)
        ok, rep = bic.run_checks(lines, names, cl, cn, side_text(rows), b)
        self.assertTrue(ok, rep)

    def test_the_acts_of_the_added_rows_are_counted_by_name(self):
        lines, names, b = built()
        tmp = tempfile.mkdtemp(prefix="rg1-acts-")
        self.addCleanup(shutil.rmtree, tmp, True)
        bic.write_copy(tmp, tmp, b, lines, names)
        text = read(os.path.join(tmp, "ACTS.tsv"))
        self.assertEqual(text.splitlines()[0], "act\taxis_detail\tactor\tcites\trows")
        total = sum(int(ln.split("\t")[4]) for ln in text.splitlines()[1:])
        self.assertEqual(total, len(b["lines"]))
        self.assertIn("approve-rule", text)
        self.assertNotIn("\tdecide\t", text, "no row uses the act decide")


class TestReadBack(unittest.TestCase):
    def test_the_checks_are_green_on_the_crafted_candidate(self):
        lines, names, b = built()
        cl, cn = copy_of(lines, names, b)
        ok, rep = bic.run_checks(lines, names, cl, cn, side_text(), b)
        self.assertTrue(ok, rep)
        self.assertTrue(rep[0].startswith("(i) READ BACK yes"), rep)

    def test_two_builds_are_byte_equal(self):
        lines, names = crafted_candidate()
        a = bic.build(lines, names, side_text(), PACK)
        b = bic.build(lines, names, side_text(), PACK)
        self.assertEqual((a["lines"], a["names"], a["key"]), (b["lines"], b["names"], b["key"]))

    def test_every_rule_is_read_back_by_its_id_in_the_copy(self):
        lines, names, b = built()
        cl, cn = copy_of(lines, names, b)
        self.assertEqual(bic.check_by_id(b, cl, cn), [])

    def test_the_committed_side_file_over_the_crafted_candidate_reads_back_equal(self):
        text = read(rar.SIDE_PATH)
        with open(rar.PACK_PATH, encoding="utf-8") as fh:
            pack = json.load(fh)
        lines, names = crafted_candidate_with_founding_inputs(text, TestSV1P2BDefinitionRowsAndDecidedFixtures.HELD + ("clock", "succession"))          # AWIG-SV1 part 2B: as above
        b = bic.build(lines, names, text, pack)
        cl, cn = copy_of(lines, names, b)
        ok, rep = bic.run_checks(lines, names, cl, cn, text, b)
        self.assertTrue(ok, rep)
        side = rar.parse_side(text)
        n_rules = sum(1 for r in side if r[0] == "rule")
        self.assertEqual(len(b["rules"]), n_rules)
        self.assertEqual(len(b["key"]), n_rules, "one BIRTH-KEY line per rule of the side file")
        asserted = set(r for r, (fm, _d, _w) in b["forms"].items() if fm == bic.ASSERTED)
        decide = sum(1 for r in side if r[0] == "decide" and r[1] not in asserted)
        dec = bic.decode_rows(cl, cn, len(lines))
        self.assertEqual(sum(1 for d in dec if d[2] == "approve-rule"), decide, "a decided rule keeps one approve row per decision row of the side file")
        self.assertEqual(sum(1 for d in dec if d[2] == "decide"), 0, "an asserted rule has no decide row")
        self.assertTrue(asserted, "the side file holds asserted rules")
        # NOTE[RG1] C03b and C12b read REFUSE over the copy only while the four hand-case fixtures stay drafts: never asserted, never decided
        # AWIG-SV1 part 2B (archi :10469 (5)): a test rule that carries a decide row in the side file is DECIDED, one with none stays a draft, told by the row and never by its source mark
        fixtures = [r for r, (o, _f, _n) in b["rules"].items() if o == "case fixture"]
        has_decide = set(r[1] for r in side if r[0] == "decide")
        for r in fixtures:
            rows = [d for d in dec if d[4] == r]
            if r in has_decide:
                self.assertEqual(b["forms"][r][0], bic.DECIDED, r)
                self.assertEqual(rows[0][2], "draft-rule", r)
                self.assertTrue([d for d in rows if d[2] == "approve-rule"], r)
                continue
            self.assertEqual(b["forms"][r][0], bic.DRAFTED, r)
            self.assertNotIn(r, asserted)
            self.assertEqual(rows[0][2], "draft-rule", r)
            self.assertFalse([d for d in rows if d[2] in ("approve-rule", "decide")], r)
        self.assertEqual(sorted(x[0] for x in b["drafts"]), sorted([r for r in fixtures if r not in has_decide] + [r for r in b["rules"] if r not in fixtures and b["forms"][r][0] == bic.DRAFTED]))
        self.assertTrue(set(x[0] for x in b["departure"]).isdisjoint(fixtures), "no fixture is in the departure list")


class TestPlants(unittest.TestCase):
    def setUp(self):
        self.lines, self.names, self.b = built()
        self.cl, self.cn = copy_of(self.lines, self.names, self.b)
        self.n = len(self.lines)

    def test_plant_1_a_region_row_dropped_the_read_back_names_the_rule(self):
        dec = bic.decode_rows(self.cl, self.cn, self.n)
        victim = [d for d in dec if d[2] == "scope" and d[4] == "NARROW/REVIEW/owner" and d[3] == "target"][0]
        p = self.cl[:victim[0] - 1] + self.cl[victim[0]:]
        ok, rep = bic.run_checks(self.lines, self.names, p, self.cn, side_text(), self.b)
        self.assertFalse(ok)
        self.assertTrue(any("NARROW/REVIEW/owner" in x for x in rep), rep)

    def test_a_cite_row_dropped_the_read_back_names_the_rule(self):
        dec = bic.decode_rows(self.cl, self.cn, self.n)
        victim = [d for d in dec if d[2] == "cite" and d[4] == "RM/CREATE"][0]
        p = self.cl[:victim[0] - 1] + self.cl[victim[0]:]
        ok, rep = bic.run_checks(self.lines, self.names, p, self.cn, side_text(), self.b)
        self.assertFalse(ok)
        self.assertTrue(any("RM/CREATE" in x and "cites differ" in x for x in rep), rep)

    def test_a_member_row_dropped_the_read_back_names_the_class(self):
        dec = bic.decode_rows(self.cl, self.cn, self.n)
        victim = [d for d in dec if d[2] == "holds" and d[4] == "alice" and d[5].startswith("RGN.actor.CAT")][0]
        p = self.cl[:victim[0] - 1] + self.cl[victim[0]:]
        ok, rep = bic.run_checks(self.lines, self.names, p, self.cn, side_text(), self.b)
        self.assertFalse(ok)
        self.assertTrue(any("actor CAT.human" in x for x in rep), rep)

    def test_a_decision_row_dropped_the_read_back_names_the_rule(self):
        dec = bic.decode_rows(self.cl, self.cn, self.n)
        victim = [d for d in dec if d[2] == "approve-rule" and d[4] == "GR/REVIEW/human"][0]
        p = self.cl[:victim[0] - 1] + self.cl[victim[0]:]
        ok, rep = bic.run_checks(self.lines, self.names, p, self.cn, side_text(), self.b)
        self.assertFalse(ok)
        self.assertTrue(any("GR/REVIEW/human" in x for x in rep), rep)

    def test_a_decide_row_added_to_an_asserted_rule_is_refused_by_name(self):
        by = dict((n, i) for i, n in self.cn)
        rid = by["ASRT/one"]
        dec_id = self.b["hmap"][bic.APPROVE]
        row = "%s %s %s %s %s %s %s %s\n" % (self.b["hmap"][bic.FOUNDER], dec_id, rid, rid, self.b["hmap"][bic.SEAL], T3, T3, T3)
        ok, rep = bic.run_checks(self.lines, self.names, self.cl + [row], self.cn, side_text(), self.b)
        self.assertFalse(ok)
        self.assertTrue(any("asserted rule ASRT/one" in x for x in rep), rep)

    def test_plant_5_a_founding_grant_decided_by_the_old_decider_is_refused_by_name(self):
        by = dict((n, i) for i, n in self.cn)
        rid, appr, owner, founder = by["GR/REVIEW/human"], self.b["hmap"][bic.APPROVE], self.b["hmap"][bic.OWNER], self.b["hmap"][bic.FOUNDER]
        p = list(self.cl)
        hit = 0
        for k in range(self.n, len(p)):
            q = p[k].split(" ")
            if q[1] == appr and q[2] == rid:
                self.assertEqual(q[0], owner)
                q[0] = founder
                p[k] = " ".join(q)
                hit += 1
        self.assertEqual(hit, 1)
        ok, rep = bic.run_checks(self.lines, self.names, p, self.cn, side_text(), self.b)
        self.assertFalse(ok)
        self.assertTrue(any(bic.DECIDER_NOT_OWNER in x and "GR/REVIEW/human" in x for x in rep), rep)

    def test_a_creators_assertion_made_by_the_owner_is_refused_by_name(self):
        by = dict((n, i) for i, n in self.cn)
        rid = by["ASRT/one"]
        p = list(self.cl)
        for k in range(self.n, len(p)):
            q = p[k].split(" ")
            if q[2] == rid and q[1] == by["outcome"]:
                q[0] = self.b["hmap"][bic.OWNER]
                p[k] = " ".join(q)
        ok, rep = bic.run_checks(self.lines, self.names, p, self.cn, side_text(), self.b)
        self.assertFalse(ok)
        self.assertTrue(any(bic.DECIDER_NOT_OWNER in x for x in rep), rep)

    def test_plant_2_a_row_inserted_before_the_last_row_is_refused_by_name(self):
        p = self.cl[:self.n - 1] + [self.b["lines"][0]] + self.cl[self.n - 1:]
        ok, rep = bic.run_checks(self.lines, self.names, p, self.cn, side_text(), self.b)
        self.assertFalse(ok)
        self.assertTrue(any(bic.ROW_BEFORE_END in x for x in rep), rep)
        bad = bic.check_additions(self.lines, self.names, p, self.cn)
        self.assertEqual(bad[0][0], bic.ROW_BEFORE_END)

    def test_a_name_changed_before_the_end_is_refused_by_name(self):
        cn = list(self.cn)
        cn[3] = (cn[3][0], "draft-rule-x")
        self.assertEqual(bic.check_additions(self.lines, self.names, self.cl, cn)[0][0], bic.NAME_CHANGED)

    def test_plant_3_a_deny_row_is_refused_by_name(self):
        new_id = lf.id_text(len(self.cl) + 1)
        p = self.cl + ["%s %s %s _ %s %s %s %s\n" % (self.b["hmap"][bic.FOUNDER], self.b["hmap"][bic.BIRTH], new_id, self.b["hmap"][bic.SEAL], T3, T3, T3)]
        pn = self.cn + [(new_id, "deny-outbound")]
        ok, rep = bic.run_checks(self.lines, self.names, p, pn, side_text(), self.b)
        self.assertFalse(ok)
        self.assertTrue(any(bic.DENY_IN_ROW in x for x in rep), rep)

    def test_a_side_file_row_of_the_kind_deny_is_refused_before_any_row_is_written(self):
        rows = SIDE_ROWS + [("deny", "GR/REVIEW/human", "-", "-", "-")]
        with self.assertRaises(rar.RulesRefused) as cm:
            bic.build(self.lines, self.names, side_text(rows), PACK)
        self.assertEqual(cm.exception.name, rar.DENY_ROW)

    def test_a_text_piece_is_refused_by_name(self):
        p = list(self.b["lines"])
        p[0] = p[0].replace(" ", " free-text ", 1)
        bad = bic.check_no_text_no_deny(p, [], T3)
        self.assertEqual(bad[0][0], bic.TEXT_IN_ROW)
        q = list(self.b["lines"])
        q[0] = q[0].rstrip("\n") + "\tsome text\n"
        self.assertEqual(bic.check_no_text_no_deny(q, [], T3)[0][0], bic.TEXT_IN_ROW)

    def test_the_plants_function_is_green_on_the_crafted_candidate(self):
        ok, rep = bic.plants(self.lines, self.names, self.b, side_text())
        self.assertTrue(ok, rep)
        self.assertEqual(sum(1 for x in rep if x.startswith("PLANT")), 7)


class TestRefusals(unittest.TestCase):
    def test_a_candidate_without_the_seal_is_refused_by_name(self):
        lines, names = crafted_candidate()
        names = [(i, "no-seal" if n == "event-store" else n) for i, n in names]
        with self.assertRaises(bic.BornRefused) as cm:
            bic.build(lines, names, side_text(), PACK)
        self.assertEqual(cm.exception.name, bic.CANDIDATE_LACKS)

    def test_a_name_with_a_glyph_the_form_cannot_hold_is_refused_by_name(self):
        rows = SIDE_ROWS + [("thing", "bad name", "actor", "-", "-")]
        lines, names = crafted_candidate()
        with self.assertRaises(bic.BornRefused) as cm:
            bic.build(lines, names, side_text(rows), PACK)
        self.assertEqual(cm.exception.name, bic.GLYPH_IN_NAME)


class TestMain(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="rg1-test-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.d = os.path.join(self.tmp, "in")
        os.makedirs(os.path.join(self.d, "blobs"))
        lines, names = crafted_candidate()
        with open(os.path.join(self.d, "candidate-founding.lines"), "w", newline="") as fh:
            fh.write("".join(lines))
        with open(os.path.join(self.d, "candidate-names.tsv"), "w", newline="") as fh:
            fh.write("".join("%s\t%s\n" % x for x in names))
        with open(os.path.join(self.d, "blobs", "b1"), "w") as fh:
            fh.write("x")
        self.side = os.path.join(self.tmp, "side.tsv")
        with open(self.side, "w") as fh:
            fh.write(side_text())
        self.pack = os.path.join(self.tmp, "pack.json")
        with open(self.pack, "w") as fh:
            json.dump(PACK, fh)

    def sha(self, p):
        return hashlib.sha256(open(p, "rb").read()).hexdigest()

    def test_the_command_writes_the_copy_and_the_files_and_leaves_the_input_alone(self):
        before = [self.sha(os.path.join(self.d, f)) for f in ("candidate-founding.lines", "candidate-names.tsv")] + [self.sha(self.side), self.sha(self.pack)]
        out = os.path.join(self.tmp, "out1")
        self.assertEqual(bic.main([self.d, "--out", out, "--side", self.side, "--pack", self.pack, "--plants"]), 0)
        for f in ("candidate-founding.lines", "candidate-names.tsv", "RG1-ROWS.lines", "RG1-NAMES.tsv", "BIRTH-KEY.tsv", "RESOLVE.tsv", "COUNT.txt", "CHECKS.txt", "READ-BACK.txt", "INPUTS.txt"):
            self.assertTrue(os.path.isfile(os.path.join(out, f)), f)
        self.assertTrue(os.path.isfile(os.path.join(out, "blobs", "b1")))
        after = [self.sha(os.path.join(self.d, f)) for f in ("candidate-founding.lines", "candidate-names.tsv")] + [self.sha(self.side), self.sha(self.pack)]
        self.assertEqual(before, after)
        inp = read(os.path.join(self.d, "candidate-founding.lines"))
        cp = read(os.path.join(out, "candidate-founding.lines"))
        self.assertTrue(cp.startswith(inp))
        self.assertEqual(cp[len(inp):], read(os.path.join(out, "RG1-ROWS.lines")))
        self.assertIn("PLANT 1", read(os.path.join(out, "CHECKS.txt")))

    def test_two_runs_are_byte_equal(self):
        o1, o2 = os.path.join(self.tmp, "o1"), os.path.join(self.tmp, "o2")
        for o in (o1, o2):
            self.assertEqual(bic.main([self.d, "--out", o, "--side", self.side, "--pack", self.pack]), 0)
        for f in ("candidate-founding.lines", "candidate-names.tsv", "BIRTH-KEY.tsv", "RESOLVE.tsv", "READ-BACK.txt", "CHECKS.txt"):
            self.assertEqual(self.sha(os.path.join(o1, f)), self.sha(os.path.join(o2, f)), f)

    def test_the_read_back_text_shows_the_three_rules(self):
        out = os.path.join(self.tmp, "o3")
        bic.main([self.d, "--out", out, "--side", self.side, "--pack", self.pack])
        lines, names, b = built()
        cl, cn = read_candidate_pair(out)
        text = bic.read_back_text(b, cl, cn, [("a constitutional rule", "ASRT/one"), ("a law rule", "GR/REVIEW/human")])
        self.assertIn("form ASSERTED", text)
        self.assertIn("form DECIDED, decided by owner", text)
        self.assertIn("owner | retire |", text)

    def test_bad_arguments_exit_3_and_a_missing_input_exits_2(self):
        self.assertEqual(bic.main([]), 3)
        self.assertEqual(bic.main([self.d]), 3)
        self.assertEqual(bic.main([os.path.join(self.tmp, "nope"), "--out", os.path.join(self.tmp, "o4"), "--side", self.side, "--pack", self.pack]), 2)


def read_candidate_pair(d):
    return bic.read_candidate(d)


class TestTheSecondFamilyOfAnId(unittest.TestCase):
    """TF1 part A1: the reader takes the families of an id from the written form's module: a t id is read as an id, a stranger family is not."""

    def test_the_id_patterns_take_z_and_t_and_refuse_a_stranger(self):
        for ok in ("z.3V", "t.3V"):
            self.assertIsNotNone(bic.ID_RE.match(ok), ok)
            self.assertIsNotNone(bic.ID_DETAIL_RE.match(ok), ok)
        for ok in ("z.4:t.5", "t.4:z.5", "t.4:t.5", "z.4:z.5"):
            self.assertIsNotNone(bic.ID_DETAIL_RE.match(ok), ok)
        for bad in ("q.3V", "y.3V", "t.", "z.", "t.3V:q.5", "q.4:t.5", "t.3V:", "t.3V x"):
            self.assertIsNone(bic.ID_DETAIL_RE.match(bad), bad)
        for bad in ("q.3V", "t.", "t.3V:t.4"):
            self.assertIsNone(bic.ID_RE.match(bad), bad)

    def test_an_added_row_written_with_t_ids_is_read_as_ids_and_a_stranger_family_is_named(self):
        line = "t.1 t.2 t.3 _ t.4 %s %s %s\n" % (T3, T3, T3)
        self.assertEqual(bic.check_no_text_no_deny([line], [("t.1", "a")], T3), [])
        self.assertEqual(bic.check_no_text_no_deny([line.replace("t.1", "z.1", 1)], [("z.1", "a")], T3), [])
        found = bic.check_no_text_no_deny([line.replace("t.3", "q.3", 1)], [("t.1", "a")], T3)
        self.assertEqual([k for k, _ in found], [bic.TEXT_IN_ROW])
        self.assertIn("q.3", found[0][1])


def madeup_names(text, pack=None):
    """The test set, written again here on its own (it shares no code with step 2): the names of the thing rows whose note cell is 'case fixture', the rules whose source cell starts with 'case fixture', and the rules
    with a scope row whose value is a marked name. `pack` is not read: a pack string does not decide."""
    marked, by_source, scopes = set(), set(), []
    for ln in text.split("\n"):
        p = ln.split("\t")
        if ln.startswith("#") or len(p) < 5:
            continue
        if p[0] == "thing" and p[4] == "case fixture":
            marked.add(p[1])
        elif p[0] == "rule" and p[2].startswith("case fixture"):
            by_source.add(p[1])
        elif p[0] == "scope":
            scopes.append((p[1], p[3]))
    return marked | by_source | set(r for r, v in scopes if v in marked)


def outside_family_t(names, text, pack=None):
    """The check of the plan's design point (5), over a list of (id, name): the test names whose id is not in family t, and the names with a t id that the rule does not name. It shares no code with step 2."""
    rset = madeup_names(text, pack)
    t = lf.ID_FAMILIES[1]
    return sorted(n for i, n in names if n in rset and not i.startswith(t)) + sorted(n for i, n in names if n not in rset and i.startswith(t))


SOP_ALICE = [("rule", "SOPX/alice", "steps[0].records[1]", "FAM-LAW", "-"),
             ("scope", "SOPX/alice", "actor", "alice", "-"), ("scope", "SOPX/alice", "operation", "REVIEW", "-"), ("scope", "SOPX/alice", "object", "O1", "-"), ("scope", "SOPX/alice", "target", "T1", "-"),
             ("outcome", "SOPX/alice", "-", "OUT.permit", "-"), ("cite", "SOPX/alice", "-", "FAM-LAW", "-"), ("decide", "SOPX/alice", "-", "-", "-")]      # a rule from a pack record whose scope names the marked thing alice (the SOP/REVIEW/<test actor> shape)
FRESH = [("member", "CAT.human", "actor", "fresh1", "-")]                                                                                                       # a side member no pack string holds and no thing row marks (the GRANT shape)


class TestMadeUpNamesAreBornInFamilyT(unittest.TestCase):
    """TF1 part B2B2 (the owner's ruling: the letter t for test names only): a name is born in family t when the side file marks it a test name (a thing row noted 'case fixture', a rule whose source cell is 'case fixture',
    a rule whose scope names a marked thing), its number the birth row's position; every other born name stays in z; no name and no family is typed in the tool."""

    def setUp(self):
        self.lines, self.names, self.b = built()
        self.ids = dict((n, i) for i, n in self.b["names"])
        self.t = lf.ID_FAMILIES[1]

    def build_with(self, rows, pack=PACK):
        text = side_text(SIDE_ROWS + rows)
        lines, names = crafted_candidate()
        b = bic.build(lines, names, text, pack)
        return text, b, dict((n, i) for i, n in b["names"])

    def test_a_marked_side_thing_is_born_t_with_the_number_of_its_birth_row(self):
        i = self.ids["alice"]
        self.assertTrue(i.startswith(self.t), i)
        self.assertEqual(i, self.t + lf.id_text(self.b["born"]["alice"])[len(lf.ID_FAMILY):], "the number is the whole-order position, only the family letter differs from a z id")
        cl, _cn = copy_of(self.lines, self.names, self.b)
        self.assertEqual(cl[lf.parse_id(i) - 1].split(" ")[2], i, "the birth row names the t id")

    def test_every_row_that_names_the_marked_thing_writes_the_t_id(self):
        number = lf.id_text(self.b["born"]["alice"])[len(lf.ID_FAMILY):]
        tokens = [t for ln in self.b["lines"] for t in re.findall(lf.ID_PATTERN, ln)]
        mine = [t for t in tokens if t[len(lf.ID_FAMILY):] == number]
        self.assertGreater(len(mine), 1, "alice's birth row and the rows that name it")
        self.assertEqual(sorted(set(t[:len(lf.ID_FAMILY)] for t in mine)), [self.t], "every token that names alice is written in family t, none in z")

    def test_an_unmarked_side_member_no_pack_string_holds_is_born_z(self):
        _text, _b, ids = self.build_with(FRESH)
        self.assertIn("fresh1", ids)
        self.assertTrue(ids["fresh1"].startswith(lf.ID_FAMILY), ids["fresh1"])

    def test_the_mark_decides_and_a_pack_string_does_not(self):
        pack = dict(PACK, steps=PACK["steps"] + [{"step": "u", "records": [{"actor": "PC_RUNTIME", "action": "GRANT", "object": "alice"}]}])
        b = bic.build(self.lines, self.names, side_text(), pack)
        ids = dict((n, i) for i, n in b["names"])
        self.assertTrue(ids["alice"].startswith(self.t), "alice is marked: it is born t though a pack string holds it")
        self.assertEqual(outside_family_t(b["names"], side_text(), pack), [])

    def test_a_rule_whose_scope_names_a_marked_thing_is_born_t(self):
        text, b, ids = self.build_with(SOP_ALICE)
        self.assertIn("SOPX/alice", ids)
        self.assertTrue(ids["SOPX/alice"].startswith(self.t), ids["SOPX/alice"])
        self.assertEqual(outside_family_t(b["names"], text, PACK), [])

    def test_a_rule_whose_source_is_a_pack_record_is_born_z(self):
        text, b, ids = self.build_with(SOP_ALICE)
        for r in ("GR/REVIEW/human", "NARROW/REVIEW/owner", "ASRT/one", "RM/CREATE", "SYS-RECORD"):
            if r in ids:
                self.assertTrue(ids[r].startswith(lf.ID_FAMILY), (r, ids[r]))
        self.assertIn("GR/REVIEW/human", ids)
        self.assertEqual(outside_family_t(b["names"], text, PACK), [])

    def test_a_rule_whose_source_is_case_fixture_is_born_t(self):
        self.assertIn("DRAFT/fx", self.ids)
        self.assertTrue(self.ids["DRAFT/fx"].startswith(self.t), self.ids["DRAFT/fx"])

    def test_every_other_born_name_stays_in_family_z(self):
        rset = madeup_names(side_text(), PACK)
        others = [(i, n) for i, n in self.b["names"] if n not in rset]
        self.assertTrue(others, "the build births names that are no test name")
        for i, n in others:
            self.assertTrue(i.startswith(lf.ID_FAMILY), (i, n))
        self.assertEqual(sorted(n for n in rset if n in self.ids), ["DRAFT/fx", "alice"], "in the crafted side file the test names born are alice (marked) and the case fixture draft")

    def test_a_marked_name_the_candidate_holds_keeps_its_held_id_and_is_not_born(self):
        rows = [("thing", "held-fx", "actor", "-", "case fixture"), ("member", "CAT.human", "actor", "held-fx", "-")]
        text = side_text(SIDE_ROWS + rows)
        lines, names = crafted_candidate(extra_names=("held-fx",))
        b = bic.build(lines, names, text, PACK)
        self.assertIn("held-fx", madeup_names(text, PACK))
        self.assertNotIn("held-fx", [n for _i, n in b["names"]])
        self.assertEqual(b["hmap"]["held-fx"], dict((n, i) for i, n in names)["held-fx"], "a held name keeps its held id")
        self.assertNotIn("owner", self.ids)
        self.assertNotIn("owner", madeup_names(side_text(), PACK), "owner is a real name: no mark")

    def test_the_crafted_copy_reads_back_with_the_t_id(self):
        cl, cn = copy_of(self.lines, self.names, self.b)
        ok, rep = bic.run_checks(self.lines, self.names, cl, cn, side_text(), self.b)
        self.assertTrue(ok, rep)

    def test_two_builds_write_the_same_family(self):
        again = bic.build(self.lines, self.names, side_text(), PACK)
        self.assertEqual(self.b["names"], again["names"])

    def test_the_check_is_green_on_the_build_and_red_when_one_test_id_goes_back_to_z_or_a_real_id_goes_to_t(self):
        self.assertEqual(outside_family_t(self.b["names"], side_text(), PACK), [])
        flipped = [((lf.ID_FAMILY + i[len(self.t):]) if n == "alice" else i, n) for i, n in self.b["names"]]
        self.assertEqual(outside_family_t(flipped, side_text(), PACK), ["alice"])
        wrong = [((self.t + i[len(lf.ID_FAMILY):]) if n == "GR/REVIEW/human" else i, n) for i, n in self.b["names"]]
        self.assertEqual(outside_family_t(wrong, side_text(), PACK), ["GR/REVIEW/human"], "a t id on a real rule is found too")

    def test_the_real_side_file_marks_the_generators_names_and_build_types_none_of_them_and_no_family(self):
        import ast
        text = read(rar.SIDE_PATH)
        with open(rar.PACK_PATH, encoding="utf-8") as fh:
            pack = json.load(fh)
        rset = madeup_names(text, pack)
        # AWIG-SW6E PART LT: the count was a literal (181, then 183) that every edit of the law table would have turned: it is a property now. The marked names are the generator's own test fixtures (the marked things, the rules by their source
        # 'case fixture', the SOP/REVIEW/<test actor> rules by their scope); the committed side file holds exactly the marked names that the generator, read over the law table, writes. A side file changed by hand is red.
        generated, _model = rar.generate(rar.Pack())
        self.assertEqual(sorted(rset), sorted(madeup_names(generated, pack)), "the marked names of the committed side file are the generator's, read over the law table")
        self.assertTrue(rset, "the generator marks its test fixtures")
        for real in ("owner", "SYSTEM", "PC_RUNTIME", "record", "root-authority", "dual-audit-actions", "stamp-climb", "place", "attestation", "dual-audit-record", "dual-audit-b-record"):
            self.assertNotIn(real, rset, real)
        tree = ast.parse(read(TOOL_PATH))
        build_fn = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "build")
        consts = set(n.value for n in ast.walk(build_fn) if isinstance(n, ast.Constant) and isinstance(n.value, str))
        self.assertEqual(sorted(consts & rset), [], "the rule lives in build(): no test name is typed there")
        every = set(n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str))
        self.assertEqual(sorted(every & set(lf.ID_FAMILIES)), [], "no family is typed in the tool: the written form's module names them")

    def test_both_birth_points_write_family_t_over_the_real_side_file(self):
        text = read(rar.SIDE_PATH)
        with open(rar.PACK_PATH, encoding="utf-8") as fh:
            pack = json.load(fh)
        lines, names = crafted_candidate_with_founding_inputs(text, TestSV1P2BDefinitionRowsAndDecidedFixtures.HELD)          # AWIG-SV1 part 2B: step 1 holds the kind, shape and field words and no and yes
        b = bic.build(lines, names, text, pack)
        self.assertEqual(outside_family_t(b["names"], text, pack), [])
        by_layer = {"z": set(), "y": set()}
        for k, (e, lay) in enumerate(zip(b["entries"], b["layer"])):
            if b["born"].get(e[3]) == b["base_n"] + k + 1:
                by_layer[lay].add(e[3])
        rset = madeup_names(text, pack)
        self.assertTrue(by_layer["z"] & rset, "a test name born by the z pass")
        self.assertTrue(by_layer["y"] & rset, "a test name born by ensure (the y rows)")

    def test_root_authority_is_not_born_when_the_candidate_holds_it_under_a_kind_prefix(self):
        lines, names = crafted_candidate(extra_names=("system:root-authority",))
        side = side_text(SIDE_ROWS + [("member", "CAT.human", "actor", "root-authority", "-")])
        b = bic.build(lines, names, side, PACK)
        self.assertNotIn("root-authority", [n for _i, n in b["names"]])
        self.assertNotIn("root-authority", madeup_names(side, PACK), "root-authority is a real name (the pack holds system:root-authority): no mark")


class TestFR1AFoundingRulesAreAssertedRows(unittest.TestCase):
    """AWIG-FR1 part 1A, third text (board :10289, :10293) and part 1D (board :9919, :9920): the OS's founding rules carry a board string as their source cell, so form_of reads them as the creator's assertion; step 2 writes their rows as z rows (actor FOUNDER, cite SEAL, no decision row, no draft row)
    and their sets' member rows too, each kind class (held by the candidate) not born again. The owner's three scope the class OWNERS; the body's two scope the thing SYSTEM over the same sets. Laid over the crafted candidate from the generator's own founding blocks."""
    INFO = ("class:blob", "class:category_pack", "class:info_space", "class:standing_item")
    BODY_SOURCE = "board :9919, :9920"
    # (rule, operation, the actor scope, the kind classes of its sets, family, source cell, the cites besides the family)
    RULES = (("L21/CREATE-OP", "CREATE-OP", "OWNERS", ("class:operation",), rar.FOUNDING_FAMILY, rar.FOUNDING_SOURCE, ("CAP-IS-LAW",)),
             ("L21/CREATE-VIEW", "CREATE-VIEW", "OWNERS", ("class:view",), rar.FOUNDING_FAMILY, rar.FOUNDING_SOURCE, ("CAP-IS-LAW",)),
             ("L21/CREATE-INFO", "CREATE-INFO", "OWNERS", INFO, rar.FOUNDING_FAMILY, rar.FOUNDING_SOURCE, ("CAP-IS-LAW",)),
             ("BODY-ACTS/CREATE-OP", "CREATE-OP", "SYSTEM", ("class:operation",), "BODY-ACTS", BODY_SOURCE, ("L15", "L05")),
             ("BODY-ACTS/CREATE-INFO", "CREATE-INFO", "SYSTEM", INFO, "BODY-ACTS", BODY_SOURCE, ("L15", "L05")))
    SETS = (("CREATE-OP", ("class:operation",)), ("CREATE-VIEW", ("class:view",)), ("CREATE-INFO", INFO))
    KIND_CLASSES = ("class:operation", "class:view") + INFO

    def side_rows(self):
        rows = [("name", "L21-OWNER-REGIONS", "-", "-", "-"), ("name", "BODY-ACTS", "-", "-", "-"), ("name", "OUT.permit", "-", "-", "-"), ("thing", "owner", "actor", "-", "-"), ("class", "OWNERS", "actor", "-", "-"), ("member", "OWNERS", "actor", "owner", "-"),
                ("thing", "SYSTEM", "actor", "-", "-"), ("thing", "CREATE-VIEW", "operation", "-", "-"), ("thing", "CREATE-INFO", "operation", "-", "-")]
        for op, kcs in self.SETS:
            rows += [("class", "FOUNDING." + op, "object", "-", "-"), ("class", "FOUNDING.%s.target" % op, "target", "-", "-")]
            rows += [("member", "FOUNDING." + op, "object", kc, "-") for kc in kcs] + [("member", "FOUNDING.%s.target" % op, "target", kc, "-") for kc in kcs]
        for rid, op, actor, kcs, family, source, cites in self.RULES:
            rows += [("rule", rid, source, family, "-"), ("scope", rid, "actor", actor, "-"), ("scope", rid, "operation", op, "-"), ("scope", rid, "object", "FOUNDING." + op, "-"),
                     ("scope", rid, "target", "FOUNDING.%s.target" % op, "-"), ("outcome", rid, "-", "OUT.permit", "-"), ("cite", rid, "-", family, "-")] + [("cite", rid, "-", c, "-") for c in cites] + [("decide", rid, "-", "-", "-")]
        return rows

    def setUp(self):
        self.lines, self.names = crafted_candidate(extra_names=self.KIND_CLASSES + ("L15", "L05"))
        self.b = bic.build(self.lines, self.names, side_text(self.side_rows()), PACK)
        self.cl, self.cn, self.dec = decoded(self.lines, self.names, self.b)

    def test_the_rows_laid_here_are_the_generators_own_for_the_five_rules_and_their_three_sets(self):
        """the hand rows above equal what the generator writes for them (kind, name, axis, value), so the asserted-row cases below are laid over the generator's own founding blocks, never a copy that could drift"""
        text = rar.generate(rar.Pack())[0]
        gen = [tuple(ln.split("\t")[:4]) for ln in text.split("\n") if ln and not ln.startswith(("#", "kind\t"))]
        mine = [r[:4] for r in self.side_rows()]
        left_out = set(x for r in rar.law_table_rows() if r["row"] == rar.ROW_NARROW for x in rar._cells(r["narrows"]))          # the rules the kept table's NARROW rows leave out
        for rid, *_rest in self.RULES:
            kinds = ("rule", "scope", "outcome", "cite", "decide")          # the rule's own rows (the generator also writes the rule as a thing of the object and target axes for the rule-making rule)
            if rid in left_out:
                # the generator writes no block of a rule the table narrows away; the hand rows of it stay only as a crafted fixture of the asserted-row cases below, and are not claimed to be the generator's own
                self.assertEqual([g for g in gen if g[1] == rid], [], "narrowed out by the table: " + rid)
                continue
            self.assertEqual([g for g in gen if g[1] == rid and g[0] in kinds], [m for m in mine if m[1] == rid], rid)
        for op, _kcs in self.SETS:
            for cls in ("FOUNDING." + op, "FOUNDING.%s.target" % op):
                self.assertEqual(sorted(g for g in gen if g[1] == cls), sorted(m for m in mine if m[1] == cls), cls)

    def test_the_source_cell_reads_as_the_creators_assertion(self):
        for rid, _op, _a, _kcs, family, source, _c in self.RULES:
            self.assertEqual(bic.form_of(rid, source, family, PACK, {})[0], bic.ASSERTED, rid)
        self.assertEqual(sorted(k[0] for k in self.b["key"] if k[0].startswith(("L21/CREATE-", "BODY-ACTS/CREATE-"))), sorted(r[0] for r in self.RULES))
        self.assertEqual([k[3] for k in self.b["key"] if k[0].startswith(("L21/CREATE-", "BODY-ACTS/CREATE-"))], [bic.ASSERTED] * 5)

    def test_their_rows_are_z_rows_of_the_founder_citing_the_seal_with_no_decision_and_no_draft_row(self):
        founder = self.dec[0][1]
        for rid, op, actor, kcs, family, source, cites in self.RULES:
            mine = [d for d in self.dec if d[4] == rid and d[2] != "CREATE-INFO"]
            self.assertEqual(sorted(d[2] for d in mine), sorted(["cite"] * (1 + len(cites)) + ["outcome", "scope", "scope", "scope", "scope"]), rid)
            for d in mine:
                self.assertEqual((d[1], d[6]), (founder, bic.SEAL), d)
        for op, kcs in self.SETS:
            sets = [d for d in self.dec if d[4] in ("RGN.object.FOUNDING." + op, "RGN.target.FOUNDING.%s.target" % op, "FOUNDING." + op, "FOUNDING.%s.target" % op) + tuple(kcs) and d[2] in ("region", "holds")]
            for kc in kcs:
                self.assertEqual(len([d for d in sets if d[4] == kc]), 2, "each kind class is a member of the object set and of the target set: two holds rows: " + kc)
            for d in sets:
                self.assertEqual((d[1], d[6]), (founder, bic.SEAL), d)
        acts = [d[2] for d in self.dec]
        self.assertNotIn(bic.APPROVE, acts)
        self.assertNotIn(bic.DRAFT, acts)

    def test_the_held_kind_classes_are_held_not_born_again(self):
        held = [i for i, n in self.names if n in self.KIND_CLASSES]
        self.assertEqual(len(held), len(self.KIND_CLASSES))
        born = [n for _i, n in self.b["names"]]
        for kc in self.KIND_CLASSES:
            self.assertNotIn(kc, born)


class TestSV1TheLoadRowIsTheFoundersRow(unittest.TestCase):
    """AWIG-SV1 part 1 (archi :10370): the side file's ONE row kind load is written by step 2 as the set-mode row is: one z row (FOUNDER, INCARNATION-LOAD, the program, SEAL), its names in z. Laid over the crafted candidate."""

    def rows(self):
        return SIDE_ROWS + [("class", "CAT.program", "actor", "-", "-"), ("thing", "prog1", "actor", "-", "case fixture"), ("member", "CAT.program", "actor", "prog1", "-"), ("load", "prog1", "-", "-", "-")]

    def setUp(self):
        self.lines, self.names = crafted_candidate(extra_names=("INCARNATION-LOAD",))
        self.b = bic.build(self.lines, self.names, side_text(self.rows()), PACK)
        self.cl, self.cn, self.dec = decoded(self.lines, self.names, self.b)

    def test_one_z_row_of_the_founder_citing_the_seal_with_the_program_as_its_object_and_no_target(self):
        founder = self.dec[0][1]
        mine = [d for d in self.dec if d[2] == "INCARNATION-LOAD"]
        self.assertEqual(len(mine), 1)
        d = mine[0]
        self.assertEqual((d[1], d[4], d[6]), (founder, "prog1", bic.SEAL), d)
        self.assertIn(d[5], (None, "-", "_"))
        k = [i for i, e in enumerate(self.b["entries"]) if e[1] == "INCARNATION-LOAD"]
        self.assertEqual([self.b["layer"][i] for i in k], ["z"])

    def test_its_act_word_is_the_records_own_operation_born_by_no_row_of_this_build_and_the_program_is_born_before_it(self):
        held = [i for i, n in self.names if n == "INCARNATION-LOAD"]
        self.assertEqual(len(held), 1)
        born = [n for _i, n in self.b["names"]]
        self.assertNotIn("INCARNATION-LOAD", born, "no new name is born: the record already holds the operation")
        births = [d for d in self.dec if d[2] == "CREATE-INFO" and d[4] == "prog1"]
        self.assertEqual(len(births), 1)
        at = [d[0] for d in self.dec if d[2] == "INCARNATION-LOAD"][0]
        self.assertTrue(births[0][0] < at)
        self.assertEqual(births[0][1], self.dec[0][1])

    def test_a_side_file_with_no_load_row_writes_no_such_row(self):
        b = bic.build(self.lines, self.names, side_text(), PACK)
        cl, cn, dec = decoded(self.lines, self.names, b)
        self.assertEqual([d for d in dec if d[2] == "INCARNATION-LOAD"], [])


class TestFR1C5EachClassCarriesItsValue(unittest.TestCase):
    """AWIG-FR1 part 1C R1 (archi :10386 (1), :10460, :10468): every class of the side file carries ONE value on the founder's dimension members-told-by, a link row beside the class row, written by step 2 as a CREATE-RELATIONSHIP row whose detail is the word, right after the class's own region and holds rows;
    the translator STOPS, with no candidate written, on a class with no value, with two, or with a value that is no choice; the three names are the candidate's (born by step 1's frame) and a candidate that lacks one is refused by name."""

    def rows_of(self, lines, names, b):
        cl, cn, dec = decoded(lines, names, b)
        return dec

    def test_every_class_row_has_exactly_one_value_row_by_archis_list(self):
        for name in ("OWNERS", "RULE-MAKERS", "FOUNDING.CREATE-OP", "FOUNDING.CREATE-INFO.target", "OBJ.role", "TGT.role", "OBJ.role@ai", "OBJ.role@system"):
            self.assertEqual(rar.value_of_class(name), "set-by-listing", name)
        for name in ("CAT.human", "A01.OUTSIDE", "EXTERNAL-SENDERS", "DRAFTS.sight", "OBJ.grant", "OBJ.driver@human", "VIEW.owners", "OWNER-TIER-OPS", "TGT.human"):
            self.assertEqual(rar.value_of_class(name), "set-by-condition", name)
        side = [r for r in rar.parse_side(rar.generate()[0])]
        classes = [r[1] for r in side if r[0] == "class"]
        values = [r for r in side if r[0] == "link" and r[1] == "members-told-by"]
        self.assertEqual(sorted(r[2] for r in values), sorted(classes))
        self.assertEqual(len(set(classes)), len(classes))
        self.assertTrue(all(r[3] in ("set-by-condition", "set-by-listing") for r in values))

    def test_the_value_row_is_written_once_per_class_right_after_its_region_and_holds_rows_and_reads_back(self):
        lines, names, b = built()
        dec = self.rows_of(lines, names, b)
        for cls in ("CAT.human", "PACKS.x"):
            at = [k for k, (ln, actor, act, det, obj, tgt, cite) in enumerate(dec) if act == "CREATE-RELATIONSHIP" and obj == cls and tgt == "set-by-condition:members-told-by"]          # a held thing's act is written without its kind prefix
            self.assertEqual(len(at), 1, cls)
            k = at[0]
            self.assertEqual((dec[k - 1][2], dec[k - 1][4]), ("holds", cls))          # right after its own holds row
            self.assertEqual(dec[k - 2][2], "region")                                 # which follows its region row
        for k, d in enumerate(dec):
            if d[2] == "CREATE-RELATIONSHIP" and d[5].endswith(":members-told-by"):
                self.assertEqual(b["layer"][k], b["layer"][k - 1], d[4])          # the value row stands in the layer of its class's own holds row, the creator's for a z class and the owner's for a y class

    def test_a_class_with_no_value_stops_the_translator_with_no_candidate_written(self):
        rows = [r for r in with_values(SIDE_ROWS) if not (r[0] == "link" and r[1] == "members-told-by" and r[2] == "PACKS.x")]
        lines, names = crafted_candidate()
        with self.assertRaises(bic.BornRefused) as e:
            bic.build(lines, names, SIDE_HEAD + "".join("\t".join(r) + "\n" for r in rows), PACK)
        self.assertEqual((e.exception.name, e.exception.listing), (bic.CLASS_WITHOUT_ONE_VALUE, ["PACKS.x"]))

    def test_a_class_with_two_values_or_a_value_that_is_no_choice_stops_it_too(self):
        lines, names = crafted_candidate()
        for extra, why in ((("link", "members-told-by", "PACKS.x", "set-by-listing", "-"), "two values"), (("link", "members-told-by", "PACKS.x", "O1", "-"), "no choice")):
            rows = with_values(SIDE_ROWS) + [extra]
            if why == "no choice":
                rows = [r for r in rows if not (r[0] == "link" and r[1] == "members-told-by" and r[2] == "PACKS.x")] + [extra]
            with self.assertRaises(bic.BornRefused, msg=why) as e:
                bic.build(lines, names, SIDE_HEAD + "".join("\t".join(r) + "\n" for r in rows), PACK)
            self.assertEqual(e.exception.name, bic.CLASS_WITHOUT_ONE_VALUE, why)

    def test_a_candidate_that_lacks_the_dimension_or_a_choice_is_refused_by_name(self):
        for gone in ("members-told-by", "set-by-condition", "set-by-listing"):
            lines, names = crafted_candidate()
            names = [(i, n) for i, n in names if n != gone]          # a name with no birth in the candidate
            with self.assertRaises(bic.BornRefused) as e:
                bic.build(lines, names, side_text(), PACK)
            self.assertEqual(e.exception.name, bic.CANDIDATE_LACKS, gone)


class TestFR1C5R2TheGrantRulesCarryTheirMemberLines(unittest.TestCase):
    """AWIG-FR1 part 1C R2 (archi :10371 (4), :10386 (3)): the founding rule L21/GRANT is the founder's assertion (z rows of the creator, no decide row); each GRANT rule is a member of OBJ.grant (object axis) and TGT.grant (target axis) by member rows that stand INSIDE ITS OWN WRITE,
    right after its draft row (born_in_candidate's own pending member lines); THE PLANT: a side file without a GRANT rule's member line writes no such row. Laid over the crafted candidate."""
    FAMILY, SOURCE, RULE = rar.GRANT_FOUNDING_FAMILY, rar.GRANT_FOUNDING_SOURCE, "GRANT/LAWOP/human"

    def rows(self, object_line=True, target_line=True):
        r = SIDE_ROWS + [("name", self.FAMILY, "-", "-", "-"), ("name", "OUT.permit", "-", "-", "-"), ("thing", "GRANT", "operation", "-", "-"), ("class", "OWNERS", "actor", "-", "-"), ("member", "OWNERS", "actor", "owner", "-"),
                         ("class", "OBJ.grant", "object", "-", "-"), ("class", "TGT.grant", "target", "-", "-"),
                         ("rule", "L21/GRANT", self.SOURCE, self.FAMILY, "-"), ("scope", "L21/GRANT", "actor", "OWNERS", "-"), ("scope", "L21/GRANT", "operation", "GRANT", "-"), ("scope", "L21/GRANT", "object", "OBJ.grant", "-"), ("scope", "L21/GRANT", "target", "TGT.grant", "-"),
                         ("outcome", "L21/GRANT", "-", "OUT.permit", "-"), ("cite", "L21/GRANT", "-", self.FAMILY, "-"), ("decide", "L21/GRANT", "-", "-", "-"),
                         ("thing", self.RULE, "object", "-", "-"), ("thing", self.RULE, "target", "-", "-"),
                         ("rule", self.RULE, "steps[0].records[1]", "FAM-LAW", "-"), ("scope", self.RULE, "actor", "CAT.human", "-"), ("scope", self.RULE, "operation", "LAWOP", "-"), ("scope", self.RULE, "object", "O1", "-"), ("scope", self.RULE, "target", "T1", "-"),
                         ("outcome", self.RULE, "-", "OUT.permit", "-"), ("cite", self.RULE, "-", "FAM-LAW", "-"), ("decide", self.RULE, "-", "-", "-")]
        if object_line:
            r.append(("member", "OBJ.grant", "object", self.RULE, "-"))
        if target_line:
            r.append(("member", "TGT.grant", "target", self.RULE, "-"))
        return r

    def dec_of(self, **kw):
        lines, names = crafted_candidate()
        b = bic.build(lines, names, side_text(self.rows(**kw)), PACK)
        return b, decoded(lines, names, b)[2]

    def test_the_founding_rule_is_the_founders_assertion_with_no_decision_row(self):
        b, dec = self.dec_of()
        self.assertEqual([k[3] for k in b["key"] if k[0] == "L21/GRANT"], [bic.ASSERTED])
        founder = dec[0][1]
        mine = [d for d in dec if d[4] == "L21/GRANT" and d[2] != "CREATE-INFO"]
        self.assertEqual(sorted(d[2] for d in mine), sorted(["cite", "outcome", "scope", "scope", "scope", "scope"]))
        for d in mine:
            self.assertEqual((d[1], d[6]), (founder, bic.SEAL), d)

    def test_each_grant_rule_stands_a_member_of_both_sets_by_rows_right_after_its_draft_row(self):
        b, dec = self.dec_of()
        draft = [d for d in dec if d[2] == bic.DRAFT and d[4] == self.RULE]
        self.assertEqual(len(draft), 1)
        into_object = [d for d in dec if d[2] == "holds" and d[4] == self.RULE and d[5] == "RGN.object.OBJ.grant"]
        into_target = [d for d in dec if d[2] == "holds" and d[4] == self.RULE and d[5] == "RGN.target.TGT.grant"]
        self.assertEqual((len(into_object), len(into_target)), (1, 1), "one member row into each set")
        self.assertTrue(draft[0][0] < into_object[0][0] and draft[0][0] < into_target[0][0], "the member rows stand after the rule's draft row, in its own write")
        scope = [d[0] for d in dec if d[2] == "scope" and d[4] == self.RULE]
        self.assertTrue(into_object[0][0] < min(scope) and into_target[0][0] < min(scope), "and before the rule's scope rows: the rule is a member of both sets when its scope rows stand")

    def test_the_plant_a_side_file_without_the_member_line_writes_no_member_row(self):
        for kw, gone, kept in (({"object_line": False}, "RGN.object.OBJ.grant", "RGN.target.TGT.grant"), ({"target_line": False}, "RGN.target.TGT.grant", "RGN.object.OBJ.grant")):
            b, dec = self.dec_of(**kw)
            self.assertEqual([d for d in dec if d[2] == "holds" and d[4] == self.RULE and d[5] == gone], [], gone)
            self.assertEqual(len([d for d in dec if d[2] == "holds" and d[4] == self.RULE and d[5] == kept]), 1, "the control: the other member row stands")


class TestSH1P3fR2TheFoundingRuleOfTheRevokeIsAssertedInTheCandidate(unittest.TestCase):
    """AWIG-SH1 part 3f R2 (archi's word of 21 Nov, A3; mtr :10555): the founding rule L21/REVOKE, the mirror of L21/GRANT, is the founder's assertion: its source cell is a board string, so the candidate reads it ASSERTED (no decision row, the creator's rows, sealed); it is a thing of both axes and a member
    of TGT.record by its own rows; THE PLANT: the same rule whose source cell is a pack pointer reads DECIDED, by the decider of its family, never the founder's assertion. Laid over the crafted candidate."""
    FAMILY, SOURCE, RULE = rar.REVOKE_FOUNDING_FAMILY, rar.REVOKE_FOUNDING_SOURCE, "L21/REVOKE"

    def rows(self, source=None):
        r = SIDE_ROWS + [("name", self.FAMILY, "-", "-", "-"), ("name", "OUT.permit", "-", "-", "-"), ("thing", "REVOKE", "operation", "-", "-"), ("class", "OWNERS", "actor", "-", "-"), ("member", "OWNERS", "actor", "owner", "-"),
                         ("class", "OBJ.grant", "object", "-", "-"), ("class", "TGT.grant", "target", "-", "-"),
                         ("rule", self.RULE, source or self.SOURCE, self.FAMILY, "-"), ("scope", self.RULE, "actor", "OWNERS", "-"), ("scope", self.RULE, "operation", "REVOKE", "-"), ("scope", self.RULE, "object", "OBJ.grant", "-"), ("scope", self.RULE, "target", "TGT.grant", "-"),
                         ("outcome", self.RULE, "-", "OUT.permit", "-"), ("cite", self.RULE, "-", self.FAMILY, "-"), ("decide", self.RULE, "-", "-", "-")]
        return r

    def dec_of(self, **kw):
        lines, names = crafted_candidate()
        b = bic.build(lines, names, side_text(self.rows(**kw)), PACK)
        return b, decoded(lines, names, b)[2]

    def test_the_founding_rule_is_the_founders_assertion_with_no_decision_row(self):
        b, dec = self.dec_of()
        self.assertEqual([k[3] for k in b["key"] if k[0] == self.RULE], [bic.ASSERTED])
        founder = dec[0][1]
        mine = [d for d in dec if d[4] == self.RULE and d[2] != "CREATE-INFO"]
        self.assertEqual(sorted(d[2] for d in mine), sorted(["cite", "outcome", "scope", "scope", "scope", "scope"]))
        self.assertFalse([d for d in dec if d[4] == self.RULE and d[2] in (bic.DRAFT, "approve-rule")], "an asserted rule carries no draft row and no decision row")
        for d in mine:
            self.assertEqual((d[1], d[6]), (founder, bic.SEAL), d)

    def test_the_plant_the_same_rule_with_a_pack_pointer_for_its_source_is_no_assertion(self):
        b, dec = self.dec_of(source="steps[0].records[1]")
        self.assertEqual([k[3] for k in b["key"] if k[0] == self.RULE], [bic.DECIDED])
        b2, dec2 = self.dec_of()
        self.assertEqual([k[3] for k in b2["key"] if k[0] == self.RULE], [bic.ASSERTED], "the control: the board string reads asserted")



class TestSV1P2BDefinitionRowsAndDecidedFixtures(unittest.TestCase):
    """AWIG-SV1 part 2B (archi :10469 (5), :10475): a test rule that carries a decide row is read as DECIDED and one with none as a draft, told by the row and never by its source mark (form_of takes the side file's decide set); a definition row (field-kind, field-shape,
    field-range) and an input row nested with EM are written as CREATE-RELATIONSHIP rows with that word as their detail, read back equal, the kind row first; a name the candidate holds is taken, never born twice (THE PLANT: the held thing hidden, the name born a second
    time, red at the names check); a set of programs with no value stops the translator."""
    HELD = ("field-kind", "field-shape", "EM", "line of numbers", "injective values", "one dot", "tuple", "not stated", "two choices", "no", "yes")
    FIXTURE = [("rule", "DRAFT/fxd", "case fixture", "FAM-LAW", "a decided test rule"),
               ("scope", "DRAFT/fxd", "actor", "CAT.human", "-"), ("scope", "DRAFT/fxd", "operation", "LAWOP", "-"), ("scope", "DRAFT/fxd", "object", "O1", "-"), ("scope", "DRAFT/fxd", "target", "T1", "-"),
               ("outcome", "DRAFT/fxd", "-", "OUT.permit", "-"), ("cite", "DRAFT/fxd", "-", "FAM-LAW", "-"), ("decide", "DRAFT/fxd", "-", "-", "-")]
    DEFS = [("thing", "FUNCTION-SHED", "operation", "-", "case fixture"), ("thing", "budget", "object", "-", "case fixture"), ("thing", "final_act", "object", "-", "case fixture"),
            ("thing", "FUNCTION-SHED.in.budget", "object", "-", "case fixture"),
            ("link", "field-kind", "budget", "line of numbers", "-"), ("link", "field-shape", "budget", "tuple", "-"), ("link", "field-range", "budget", "not stated", "-"),
            ("link", "field-kind", "final_act", "two choices", "-"), ("link", "field-shape", "final_act", "one dot", "-"), ("link", "field-range", "final_act", "not stated", "-"),
            ("link", "EM", "no", "final_act", "-"), ("link", "EM", "yes", "final_act", "-"),
            ("link", "EM", "FUNCTION-SHED.in.budget", "FUNCTION-SHED", "-")]

    def build_with(self, rows, held=HELD):
        lines, names = crafted_candidate(held)
        text = side_text(rows)
        return lines, names, text, bic.build(lines, names, text, PACK)

    def test_a_test_rule_with_a_decide_row_is_decided_and_one_with_none_is_a_draft(self):
        self.assertEqual(bic.form_of("R", "case fixture", "OPENNESS-GRANT", PACK, {}, {"R"})[:1], (bic.DECIDED,))
        self.assertEqual(bic.form_of("R", "case fixture", "OPENNESS-GRANT", PACK, {}, {"other"})[:1], (bic.DRAFTED,))
        self.assertEqual(bic.form_of("R", "case fixture", "OPENNESS-GRANT", PACK, {})[:1], (bic.DRAFTED,))          # a caller that hands no set changes no answer

    def test_the_decided_test_rule_is_drafted_approved_by_the_owner_and_not_listed_as_a_draft_while_the_one_with_no_decide_row_stays_one(self):
        lines, names, text, b = self.build_with(SIDE_ROWS + self.FIXTURE)
        _cl, _cn, dec = decoded(lines, names, b)
        rows = [d for d in dec if d[4] == "DRAFT/fxd"]
        self.assertEqual(b["forms"]["DRAFT/fxd"][0], bic.DECIDED)
        self.assertIn("approve-rule", [d[2] for d in rows])
        self.assertEqual([x[0] for x in b["drafts"]], ["DRAFT/fx"])          # the fixture of the other test keeps its draft listing; the decided one is not on it
        self.assertNotIn("DRAFT/fxd", [x[0] for x in b["departure"]])          # a test rule has no old decider: no departure
        self.assertEqual(b["forms"]["DRAFT/fx"][0], bic.DRAFTED)

    def test_definition_rows_and_an_input_row_are_written_with_the_word_as_their_detail_the_kind_row_first_and_read_back_equal(self):
        lines, names, text, b = self.build_with(SIDE_ROWS + self.DEFS)
        _cl, _cn, dec = decoded(lines, names, b)
        rel = [d for d in dec if d[2] == "CREATE-RELATIONSHIP"]
        at = lambda obj, det: [k for k, d in enumerate(rel) if d[4] == obj and d[5].endswith(":" + det)]
        for p, kind, shape in (("budget", "line of numbers", "tuple"), ("final_act", "two choices", "one dot")):
            k, s, r = at(p, "field-kind"), at(p, "field-shape"), at(p, "field-range")
            self.assertEqual((len(k), len(s), len(r)), (1, 1, 1), p)
            self.assertLess(k[0], s[0])
            self.assertLess(s[0], r[0])
            self.assertEqual((rel[k[0]][5], rel[s[0]][5], rel[r[0]][5]), (kind + ":field-kind", shape + ":field-shape", "not stated:field-range"), p)
        nests = [d[4] for d in rel if d[5] == "final_act:EM"]          # the choice rows: '<parameter>:EM'
        self.assertEqual(sorted(nests), ["no", "yes"])
        self.assertEqual([d for d in rel if d[5] == "final_act:NS"], [])
        self.assertLess(at("final_act", "field-kind")[0], [k for k, d in enumerate(rel) if d[4] == "no" and d[5] == "final_act:EM"][0], "the kind row stands before the choices")
        em = [d for d in rel if d[5] == "FUNCTION-SHED:EM"]
        self.assertEqual([d[4] for d in em], ["FUNCTION-SHED.in.budget"])
        cl, cn = copy_of(lines, names, b)
        ok, rep = bic.run_checks(lines, names, cl, cn, text, b)
        self.assertTrue(ok, rep)

    def sides_of_final_act(self, rows):
        """-> (the objects of the rows '<final_act>:EM' in order, the check-4 refusals naming a third choice) over the built copy read by row_check"""
        import tempfile
        from tools.constitution import row_check as RC
        lines, names, text, b = self.build_with(rows)
        cl, cn = copy_of(lines, names, b)
        dec = bic.decode_rows(cl, cn, len(lines))
        em = [d[4] for d in dec if d[2] == "CREATE-RELATIONSHIP" and d[5] == "final_act:EM"]
        d_ = tempfile.mkdtemp(prefix="awigos-sv1p2b-")
        try:
            with open(os.path.join(d_, "candidate-founding.lines"), "w", encoding="utf-8", newline="") as fh:
                fh.write("".join(cl))
            with open(os.path.join(d_, "candidate-names.tsv"), "w", encoding="utf-8", newline="") as fh:
                fh.write("".join("%s\t%s\n" % (i, n) for i, n in cn))
            rep = RC.run_checks(RC.read_candidate(d_))
        finally:
            shutil.rmtree(d_, ignore_errors=True)
        third = [w for (k, c), w in rep.why.items() if c == "c4" and "third choice" in w]
        return em, third

    def test_the_case_row_checks_check_4_reads_final_act_with_exactly_two_choices_its_sides_the_records_own_no_and_yes(self):
        em, third = self.sides_of_final_act(SIDE_ROWS + self.DEFS)
        self.assertEqual(em, ["no", "yes"])
        self.assertEqual(third, [], "two choices hold exactly two: no third is red")

    def test_the_plant_a_side_written_by_nesting_link_is_no_choice_and_a_third_choice_is_red(self):
        plant = [("link", "nesting-link", r[2], r[3], r[4]) if (r[0] == "link" and r[1] == "EM" and r[3] == "final_act") else r for r in self.DEFS]
        em, _third = self.sides_of_final_act(SIDE_ROWS + plant)
        self.assertEqual(em, [], "the sides written by nesting-link are rows with the detail NS: no choice row of final_act reads them")
        self.assertNotEqual(em, ["no", "yes"], "the case above reads red on this plant")
        three = self.DEFS + [("link", "EM", "O2", "final_act", "-")]
        em3, third3 = self.sides_of_final_act(SIDE_ROWS + three)
        self.assertEqual(len(em3), 3)
        self.assertTrue(third3, "a third choice of a two-choices definition is red at check 4")

    def test_a_name_the_candidate_holds_is_taken_never_born_twice_and_the_plant_the_held_thing_hidden_is_red_at_the_names_check(self):
        def duplicates(lines_, names_, b_):          # the names this build births that the candidate already holds: a name born twice (the crafted candidate's own repeat of owner is not this build's)
            held = set(n for _i, n in names_)
            return sorted(n for _i, n in b_["names"] if n in held)
        lines, names, text, b = self.build_with(SIDE_ROWS + self.DEFS)
        self.assertEqual(duplicates(lines, names, b), [])
        self.assertEqual([n for _i, n in b["names"] if n in self.HELD], [])
        real = bic.Held.births_of
        try:
            bic.Held.births_of = lambda self_, name: [] if name == "yes" else real(self_, name)          # THE PLANT: the held thing is not seen, so this part would birth a second thing named yes
            lines2, names2, text2, b2 = self.build_with(SIDE_ROWS + self.DEFS)
        finally:
            bic.Held.births_of = real
        self.assertEqual(duplicates(lines2, names2, b2), ["yes"])

    def test_the_plant_the_set_of_programs_with_no_value_stops_the_translator(self):
        rows = [("class", "OWNER-SHED.programs", "object", "-", "-"), ("member", "OWNER-SHED.programs", "object", "O1", "-")]
        lines, names, text, b = self.build_with(SIDE_ROWS + rows)
        self.assertEqual([r for r in rar.parse_side(text) if r[0] == "link" and r[2] == "OWNER-SHED.programs"][0][3], "set-by-listing")
        rows_no_value = [r for r in with_values(SIDE_ROWS + rows) if not (r[0] == "link" and r[2] == "OWNER-SHED.programs")]
        with self.assertRaises(bic.BornRefused) as e:
            bic.build(lines, names, SIDE_HEAD + "".join("\t".join(r) + "\n" for r in rows_no_value), PACK)
        self.assertEqual((e.exception.name, e.exception.listing), (bic.CLASS_WITHOUT_ONE_VALUE, ["OWNER-SHED.programs"]))


class TestFR1P2AEachRealDeclaredSetStandsInTheCreatorsBlock(unittest.TestCase):
    """AWIG-FR1 part 2A (archi :11672 (3), :11674, :11677): a real declared set (OBJ.<kind>, TGT.<kind>, their @class forms, the PACKS and DRAFTS classes) stands in the creator's block as frame, before every rule that names it and every member; its members
    born after the cut keep their birth and their own write; a set that only hand cases name, a set whose world the owner first makes after the cut, and a set that holds a creator's own thing are listed and stay where they were."""

    GR_KX = [("rule", "GR/KX/human", "steps[0].records[1]", "FAM-LAW", "-"),
             ("scope", "GR/KX/human", "actor", "CAT.human", "-"), ("scope", "GR/KX/human", "operation", "REVIEW", "-"), ("scope", "GR/KX/human", "object", "OBJ.kx", "-"), ("scope", "GR/KX/human", "target", "T1", "-"),
             ("outcome", "GR/KX/human", "-", "OUT.permit", "-"), ("cite", "GR/KX/human", "-", "FAM-LAW", "-"), ("decide", "GR/KX/human", "-", "-", "-")]
    KX = [("class", "OBJ.kx", "object", "-", "the kind kx"), ("thing", "KX1", "object", "-", "-"), ("member", "OBJ.kx", "object", "KX1", "-")]

    def build_with(self, rows, extra_names=()):
        lines, names = crafted_candidate(extra_names=extra_names)
        b = bic.build(lines, names, side_text(SIDE_ROWS + rows), PACK)
        cl, cn = copy_of(lines, names, b)
        by = dict((nm, i) for i, nm in cn)
        dec = bic.decode_rows(cl, cn, len(lines))
        return lines, names, b, cl, cn, by, dec

    def births(self, dec, name):
        return [d for d in dec if d[2] == "CREATE-INFO" and d[4] == name]

    def test_a_set_first_used_by_a_member_after_the_cut_and_named_later_by_a_rule_stands_in_the_creators_block_before_both(self):
        lines, names, b, cl, cn, by, dec = self.build_with(self.KX + self.GR_KX)
        self.assertIn("OBJ.kx", b["set_moved"])
        self.assertNotIn("OBJ.kx", [x[0] for x in b["set_listed"]])
        birth = self.births(dec, "OBJ.kx")
        self.assertEqual([(d[1], d[6]) for d in birth], [("PC_RUNTIME", "event-store")], "the creator's birth row, citing the seal; no owner's CREATE-INFO write of the set")
        own = [d for d in dec if d[4] in ("OBJ.kx", "RGN.object.OBJ.kx")]
        self.assertTrue(len(own) >= 4 and all(d[1] == "PC_RUNTIME" for d in own), "its birth, region, holds and value link rows are the creator's")
        member = [d for d in dec if d[2] == "holds" and d[4] == "KX1" and d[5] == "RGN.object.OBJ.kx"][0]
        draft = [d[0] for d in dec if d[4] == "GR/KX/human" and d[2] == "draft-rule"][0]
        first_scope = min(d[0] for d in dec if d[4] == "GR/KX/human" and d[2] == "scope")
        self.assertLess(birth[0][0], min(member[0], draft, first_scope))
        ok, rep = bic.run_checks(lines, names, cl, cn, side_text(SIDE_ROWS + self.KX + self.GR_KX), b)
        self.assertTrue(ok, rep)

    def test_a_member_born_after_the_cut_keeps_its_birth_and_its_own_write_and_the_closure_does_not_pull_it(self):
        lines, names, b, cl, cn, by, dec = self.build_with(self.KX + self.GR_KX)
        self.assertNotIn("KX1", b["zn"])
        self.assertIn("OBJ.kx", b["zn"])
        self.assertEqual([d[1] for d in self.births(dec, "KX1")], ["owner"])
        member = [d for d in dec if d[2] == "holds" and d[4] == "KX1" and d[5] == "RGN.object.OBJ.kx"][0]
        self.assertEqual(member[1], "owner")

    def test_a_member_that_is_itself_the_creators_has_its_member_row_written_as_the_creators_row(self):
        rows = [("class", "OBJ.kz", "object", "-", "the kind kz"), ("member", "OBJ.kz", "object", "class:kz", "-")]
        lines, names, b, cl, cn, by, dec = self.build_with(rows, extra_names=("class:kz",))
        self.assertIn("OBJ.kz", b["set_moved"])
        member = [d for d in dec if d[2] == "holds" and d[4] != "OBJ.kz" and d[5] == "RGN.object.OBJ.kz"]
        self.assertEqual([(d[4], d[1]) for d in member], [("class:kz", "PC_RUNTIME")])

    def test_a_set_whose_world_the_owner_first_makes_after_the_cut_is_listed_and_not_moved(self):
        lines, names, b, cl, cn, by, dec = self.build_with([])
        listed = dict((x[0], x[1]) for x in b["set_listed"])
        self.assertEqual(listed.get("PACKS.x"), bic.SET_LATE)
        self.assertNotIn("PACKS.x", b["set_moved"])
        self.assertEqual([d[1] for d in self.births(dec, "PACKS.x")], ["owner"])

    def test_plant_the_same_set_over_a_candidate_that_holds_the_world_moves(self):
        lines, names, b, cl, cn, by, dec = self.build_with([], extra_names=("w1",))
        self.assertIn("PACKS.x", b["set_moved"])
        self.assertEqual([d[1] for d in self.births(dec, "PACKS.x")], ["PC_RUNTIME"])

    def test_a_set_whose_kind_the_candidate_holds_by_a_law_act_is_listed_and_one_held_by_a_creators_row_moves(self):
        lines, names = crafted_candidate()
        n = len(lines) + 1
        lines.append("%s %s %s _ %s %s %s %s\n" % (lf.id_text(1), lf.id_text(2), lf.id_text(n), lf.id_text(6), T3, T3, T3))          # a thing born by a row that cites the rule-making region: a law act
        names.append((lf.id_text(n), "kq"))
        n += 1
        lines.append("%s %s %s _ %s %s %s %s\n" % (lf.id_text(1), lf.id_text(2), lf.id_text(n), lf.id_text(3), T3, T3, T3))          # a thing born by a row that cites the seal: a creator's row
        names.append((lf.id_text(n), "kc"))
        rows = [("class", "OBJ.kq", "object", "-", "the kind kq"), ("class", "OBJ.kc", "object", "-", "the kind kc")]
        b = bic.build(lines, names, side_text(SIDE_ROWS + rows), PACK)
        listed = dict((x[0], x[1]) for x in b["set_listed"])
        self.assertEqual(listed.get("OBJ.kq"), bic.SET_LATE)
        self.assertNotIn("OBJ.kq", b["set_moved"])
        self.assertIn("OBJ.kc", b["set_moved"])

    def test_a_set_that_only_hand_cases_name_is_listed_and_not_moved(self):
        rows = [("class", "OBJ.hx", "object", "-", "the kind hx"),
                ("rule", "DRAFT/hx", "case fixture", "FAM-LAW", "a fixture"),
                ("scope", "DRAFT/hx", "actor", "CAT.human", "-"), ("scope", "DRAFT/hx", "operation", "LAWOP", "-"), ("scope", "DRAFT/hx", "object", "OBJ.hx", "-"), ("scope", "DRAFT/hx", "target", "T1", "-"),
                ("outcome", "DRAFT/hx", "-", "OUT.permit", "-"), ("cite", "DRAFT/hx", "-", "FAM-LAW", "-")]
        lines, names, b, cl, cn, by, dec = self.build_with(rows)
        listed = dict((x[0], x[1]) for x in b["set_listed"])
        self.assertEqual(listed.get("OBJ.hx"), bic.SET_HAND)
        self.assertNotIn("OBJ.hx", b["set_moved"])
        self.assertEqual([d[1] for d in self.births(dec, "OBJ.hx")], ["owner"])

    def test_plant_the_same_set_named_also_by_a_real_rule_moves(self):
        rows = [("class", "OBJ.hx", "object", "-", "the kind hx"),
                ("rule", "DRAFT/hx", "case fixture", "FAM-LAW", "a fixture"),
                ("scope", "DRAFT/hx", "actor", "CAT.human", "-"), ("scope", "DRAFT/hx", "operation", "LAWOP", "-"), ("scope", "DRAFT/hx", "object", "OBJ.hx", "-"), ("scope", "DRAFT/hx", "target", "T1", "-"),
                ("outcome", "DRAFT/hx", "-", "OUT.permit", "-"), ("cite", "DRAFT/hx", "-", "FAM-LAW", "-")]
        rows += [(r[0], r[1].replace("GR/KX/human", "GR/HX/human"), r[2], "OBJ.hx" if r[3] == "OBJ.kx" else r[3], r[4]) for r in self.GR_KX]
        lines, names, b, cl, cn, by, dec = self.build_with(rows)
        self.assertIn("OBJ.hx", b["set_moved"])
        self.assertEqual([d[1] for d in self.births(dec, "OBJ.hx")], ["PC_RUNTIME"])

    def test_a_set_that_holds_a_creators_own_thing_is_listed_and_stays_as_the_genesis_order_pulls_it(self):
        rows = [("class", "OBJ.cz", "object", "-", "the kind cz"), ("member", "OBJ.cz", "object", "owner", "-")]
        lines, names, b, cl, cn, by, dec = self.build_with(rows)
        listed = dict((x[0], x[1]) for x in b["set_listed"])
        self.assertEqual(listed.get("OBJ.cz"), bic.SET_PULLED)
        self.assertNotIn("OBJ.cz", b["set_moved"])

    def test_a_class_by_listing_or_a_name_outside_the_translations_prefixes_is_not_taken(self):
        rows = [("class", "ZZ.free", "object", "-", "no kind"), ("member", "ZZ.free", "object", "KX1", "-"), ("thing", "KX1", "object", "-", "-")]
        lines, names, b, cl, cn, by, dec = self.build_with(rows)
        self.assertNotIn("ZZ.free", b["set_moved"])
        self.assertNotIn("ZZ.free", [x[0] for x in b["set_listed"]])
        self.assertEqual([d[1] for d in self.births(dec, "ZZ.free")], ["owner"])

    def test_two_builds_of_a_moved_set_are_byte_equal(self):
        a = self.build_with(self.KX + self.GR_KX)[2]
        c = self.build_with(self.KX + self.GR_KX)[2]
        self.assertEqual((a["lines"], a["names"], a["set_moved"], a["set_listed"]), (c["lines"], c["names"], c["set_moved"], c["set_listed"]))


class TestSuiteEntry(unittest.TestCase):
    def test_suite_classes_names_this_module_once_tree_bound(self):
        src = read(os.path.join(HERE, "suite_classes.py"))
        hits = re.findall(r'"test_awigos_rg1_rule_rows_in_the_candidate":\s*\((\w+),\s*\'([^\']+)\'\)', src)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0][0], "TREE_BOUND")
        self.assertIn(hits[0][1], read(os.path.abspath(__file__)))


if __name__ == "__main__":
    unittest.main()
