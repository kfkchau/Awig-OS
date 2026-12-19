# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the decider of the gate loop and the candidate builder name the root of a record by ONE rule: the governed space, the thing a class that lists the root ends in). HOST ONLY: crafted scratch records and names tables; no guest, no boot. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-PLTD - THE ROOT IS ONE THING OF THE COPY: tools/constitution/loop.py (ROOT_KIND, root_birth, Record.root) and tools/constitution/born_in_candidate.py (the resolve of the side file's 'root' and the stray check call the same function). (plan sha256 6b4d1714f0ac503887bc097fed1da250e50c2e29fa4f8a546c23ca10031a9ce9; archi :12104; mtr's text of 29 Nov 2026.)
A copy holds three births spelled 'root': the governed space 'space:root' (the root, the end of every nesting link of the side file and of every pack rule's scope), the pack's own thing 'root' (the key of a root rule's payload; the root rules nest in it) and the field 'root' of op:CREATE-RULE. The decider took the FIRST birth spelled 'root', which is
the pack's key thing: a thing that lies in 'the root' lay in a thing no class that lists the root ends in. After this part the decider's root and the chain's resolve of the side file's 'root' are ONE rule (loop.root_birth): the kind-prefixed birth where the record holds one, else the bare 'root' (a scratch record). The field 'root' and the pack's key thing keep their own births.
Each check is a function that asserts; each plant is a change that the same check must refuse. The binding read for tests/suite_classes.py is the decider's path: tools/constitution/loop.py (born_in_candidate.py is read here too).
"""
import ast
import inspect
import os
import sys
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import loop, scenarios as sc
from tools.constitution import born_in_candidate as bic

lf = loop.line_form
rs = loop.rs
KIND = "space:root"          # the governed space as a copy spells its birth: read from the decider's own rule in the checks, never compared by a second typed spelling except here (the fixture's names)
FOUND_OP, PLACE_A, ROOTCLS = "found-it", "space-a", "ROOTCLS"
LOOP_PATH = os.path.join(REPO, "tools", "constitution", "loop.py")
BORN_PATH = os.path.join(REPO, "tools", "constitution", "born_in_candidate.py")


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def old_root_birth(names):
    """the reading before this part: the first birth spelled 'root' (the name ROOT when the record holds it, whatever else is spelled so)"""
    return loop.ROOT if loop.ROOT in set(names) else None


def make(two_roots=True, link_to_bare_root=False):
    """-> a Record: the scratch rows, the births of the pack's key thing 'root' and, when `two_roots`, 'space:root' (the governed space), a founding operation, one thing founded with no place (it lies in the root), and a class ROOTCLS that lists the governed space
    (or the bare 'root' where the record holds no other); `link_to_bare_root` writes a nesting link from the thing into the pack's key thing besides. As a copy does, the two births are told by their ids: the key thing is written KEY while the rows are encoded and named 'root' in the names table of the record."""
    key = "KEY" if two_roots else "root"
    rows = sc.scratch_rows()
    listed = KIND if two_roots else "root"
    names = [key] + ([KIND] if two_roots else []) + ["mints", "mints_from", "val", "CREATE-OP", FOUND_OP, ROOTCLS] + (["CREATE-RELATIONSHIP", "NS"] if link_to_bare_root else [])
    rows += [{"actor": sc.CREATOR, "action": sc.CREATE, "object": n} for n in names]
    t0 = lf.names_to_ids(rows)
    rows.append({"actor": sc.CREATOR, "action": "CREATE-OP", "object": lf.Detailed(FOUND_OP, "%s-%s" % (t0.id_of("mints"), t0.id_of("val")))})
    rows.append({"actor": "ann", "action": FOUND_OP, "object": PLACE_A, "target": PLACE_A})
    region = rs.region_name("object", ROOTCLS)
    rows.append({"actor": sc.CREATOR, "action": lf.Detailed(rs.REGION, "object"), "object": region, "target": ROOTCLS})
    rows += [{"actor": sc.CREATOR, "action": lf.Detailed(rs.HOLDS, "object"), "object": m, "target": region} for m in (ROOTCLS, listed)]
    table, lines = rs.encode(rows)
    if link_to_bare_root:
        link = {"actor": "ann", "action": "CREATE-RELATIONSHIP", "object": PLACE_A, "target": lf.Detailed(key, "NS")}
        lines = lines + [lf.encode_row(link, table, [sc.TIME] * 3)]
    if two_roots:
        table = sc.copy_table([(table.id_of(n), "root" if n == key else n) for n in sorted(table.births, key=table.births.get)])
    return loop.Record(lines, table)


def spelled_root(name):
    """a name spelled root, bare or under a kind prefix (line_form.KIND_PREFIXES)"""
    return name == loop.ROOT or any(name == p + loop.ROOT for p in lf.KIND_PREFIXES)


# ---------------------------------------------------------------- the checks
def check_the_decider_reads_the_one_birth(rec):
    assert rec.root == KIND, "the decider's root is the governed space, not the first birth spelled root: %r" % (rec.root,)
    at = len(rec.lines) + 1
    assert rec.placed_in(PLACE_A, at=at) == frozenset([KIND]), rec.placed_in(PLACE_A, at=at)


def check_a_class_that_lists_the_root_reaches_a_thing_of_the_root(rec):
    assert rec.member(ROOTCLS, PLACE_A, "object", at=len(rec.lines) + 1), "a class that lists the root reaches a thing founded in the root"


def check_every_link_to_the_root_names_the_one_birth(rec):
    bad = [(c, p) for (c, p) in rec.edges if spelled_root(p) and p != rec.root]
    assert not bad, "a nesting link to the root that names another birth: %s" % bad


def check_three_births_keep_their_own(table):
    keys = [k for k in table.births if spelled_root(k.partition("#")[0])]
    assert len(keys) == 3 and len(set(table.births[k] for k in keys)) == 3, "the governed space, the pack's key thing and the field keep three births: %s" % keys
    assert loop.root_birth(table.births) == KIND and (KIND in keys) and "root" in keys, keys


def source_has_no_second_typed_root_spelling(loop_text, born_text):
    """the root's kind is typed ONCE, as ROOT_KIND in the decider; the chain's resolve and its stray check call root_birth and spell no kind of their own"""
    assert loop_text.count('"space:"') == 1 and loop_text.count('"space:root"') == 0, "the decider types the root's kind once: %d" % loop_text.count('"space:"')
    assert 'startswith("space:")' not in born_text and '"space:root"' not in born_text, "the chain types no second spelling of the root's kind"
    assert born_text.count("loop.root_birth(") >= 2, "the resolve and the stray check read the decider's one rule"


def copy_names(extra=()):
    return [("z.1", "root"), ("z.2", KIND), ("z.3", "root")] + list(extra)          # the pack's key thing (row 407), the governed space (row 399), the field (row 135): the three births of the kept copy, as the names file lists them


class TestTheRootIsOneThingOfTheCopy(unittest.TestCase):
    # ---- A1 (i): one rule
    def test_the_rule_names_the_governed_space_where_the_record_holds_it(self):
        self.assertEqual(loop.root_birth(["root", KIND, "root#z.3"]), KIND)
        self.assertEqual(loop.root_birth([KIND]), KIND)
        self.assertEqual(loop.root_birth(iter(["a", "b", KIND, "root"])), KIND, "any iterable of names")

    def test_a_scratch_record_reads_as_before(self):
        self.assertEqual(loop.root_birth(["root", "w1"]), "root")
        self.assertIsNone(loop.root_birth(["w1", "owner"]))
        rec = make(two_roots=False)
        self.assertEqual(rec.root, "root")
        self.assertTrue(rec.member(ROOTCLS, PLACE_A, "object", at=len(rec.lines) + 1))

    def test_the_record_of_a_copy_reads_the_one_birth(self):
        rec = make()
        check_the_decider_reads_the_one_birth(rec)
        check_a_class_that_lists_the_root_reaches_a_thing_of_the_root(rec)
        check_every_link_to_the_root_names_the_one_birth(rec)

    def test_the_names_table_of_a_copy_holds_three_births_and_the_rule_picks_one(self):
        table = sc.copy_table(copy_names())
        check_three_births_keep_their_own(table)
        self.assertEqual(table.births["root"], 1, "the FIRST birth spelled root is the pack's key thing: the name the decider took before this part")
        self.assertEqual(table.births["root#z.3"], 3, "the field keeps its own birth, written name#id")
        self.assertEqual(loop.root_birth(table.births), KIND)

    def test_the_chain_and_the_decider_share_the_one_rule(self):
        self.assertIs(bic.loop, loop)
        source_has_no_second_typed_root_spelling(read(LOOP_PATH), read(BORN_PATH))
        calls = [n for n in ast.walk(ast.parse(read(BORN_PATH))) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "root_birth"]
        self.assertGreaterEqual(len(calls), 2)

    def test_the_resolve_of_the_side_files_root_names_the_decider_root(self):
        """the chain's pick, run over the kept copy's three births as Held reads them (the function the resolve calls), is the decider's root"""
        lines = ["x\n"] * 3
        held = bic.Held(lines, copy_names())
        cands = held.births_of("root")
        self.assertEqual(len(cands), 3)
        name = loop.root_birth(held.name_of[i] for i in cands)
        self.assertEqual([held.name_of[i] for i in cands if held.name_of[i] == name], [KIND])

    # ---- A2: the plants, each red
    def test_plant_the_decider_reads_the_first_birth_spelled_root(self):
        with mock.patch.object(loop, "root_birth", old_root_birth):
            rec = make()
        self.assertEqual(rec.root, "root")
        for chk in (check_the_decider_reads_the_one_birth, check_a_class_that_lists_the_root_reaches_a_thing_of_the_root):
            with self.assertRaises(AssertionError):
                chk(rec)

    def test_plant_a_nesting_link_names_a_second_birth_of_the_root(self):
        rec = make(link_to_bare_root=True)
        self.assertIn((PLACE_A, "root"), rec.edges)
        with self.assertRaises(AssertionError):
            check_every_link_to_the_root_names_the_one_birth(rec)

    def test_plant_the_field_root_is_merged_into_the_root(self):
        merged = [(i, KIND if n == "root" else n) for i, n in copy_names()]          # every birth spelled root now one name
        with self.assertRaises(AssertionError):
            check_three_births_keep_their_own(sc.copy_table(merged))
        check_three_births_keep_their_own(sc.copy_table(copy_names()))

    def test_plant_the_roots_name_is_typed_in_the_decider_beside_the_copys_own(self):
        loop_text = read(LOOP_PATH)
        born_text = read(BORN_PATH)
        source_has_no_second_typed_root_spelling(loop_text, born_text)
        with self.assertRaises(AssertionError):
            source_has_no_second_typed_root_spelling(loop_text + '\nTYPED = "space:root"\n', born_text)
        with self.assertRaises(AssertionError):
            source_has_no_second_typed_root_spelling(loop_text, born_text.replace("loop.root_birth(", "no_rule(", 1) + '\nx = n.startswith("space:")\n')
        with self.assertRaises(AssertionError):
            source_has_no_second_typed_root_spelling(loop_text.replace('"space:"', '"op:"', 1), born_text)

    def test_the_decider_reads_the_root_in_the_one_place(self):
        src = inspect.getsource(loop.Record)          # PART D-1 split __init__: the table's names are read in table_reading, the one place a Record reads them
        self.assertEqual(src.count("root_birth("), 1, "the decider reads the root by the one rule, once")
        self.assertNotIn("if ROOT in table.births", src, "the old reading of the root is gone")

    # ---- A1 (ii): the kept copy, where one is given (a copy made again from the tree: planning/evidence of this part names the command)
    @unittest.skipUnless(os.environ.get("AWIG_LTD_COPY"), "AWIG_LTD_COPY names a chain copy (the final step's out4); not run by default")
    def test_the_kept_copy_reads_one_root(self):
        import json
        from tools.refound import genesis_order as go
        with open(os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json"), encoding="utf-8") as fh:
            root_rules = go.pack_roots(json.load(fh))[0]          # the rules of the pack marked root: they nest in the pack's key thing, by the rows of the step-1 input
        copy = sc.Copy(os.environ["AWIG_LTD_COPY"])
        check_three_births_keep_their_own(copy.table)
        self.assertEqual(copy.base.root, KIND)
        into_root = [c for (c, p) in copy.base.edges if p == KIND]
        into_key = [c for (c, p) in copy.base.edges if p == "root"]
        self.assertGreater(len(into_root), len(into_key), "the side file's links and the pack's rules end in the governed space")
        self.assertEqual(sorted(into_key), sorted(root_rules), "the pack's key thing 'root' holds the root rules and nothing else: rows of the step-1 input, which step 2a may not change")

if __name__ == "__main__":
    unittest.main()
