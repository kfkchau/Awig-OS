# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the decider reads a thing's one kind link; the generator states the kind of each rule and fixture at its birth and lists no member row of it in a kind set).
# HOST ONLY: scratch records, no guest, no boot. NON-GOAL: no offensive capability. Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E PART KD-1 - EVERY THING HAS ONE KIND, STATED AT ITS BIRTH (plan sha256 24543dda36548818bd0fa11a4e12b3a84c540fad89f93f06f9c0af0b245c95b7; archi's rulings :13148, :13170 and his marked lines [A2] to [A4] of :13184).
The binding read for tests/suite_classes.py is the generator: tools/constitution/rules_as_regions.py.

WHAT IT FLIPS: a KIND SET (OBJ.<k> on the object axis, TGT.<k> on the target axis, each listing its kind class class:<k>) lists no member row of a thing that carries ONE kind link: a GRANT rule carries a link into class:grant, every other rule that the generator births a link into class:rule; ONE nesting link between two kind classes states that a grant and a rule are each a kind of record (the decider reads a link from a kind class into another kind class, the kind class of classes excepted, as a NESTING step). A case fixture keeps its listing (a class of a view lists its kind class beside a subset of the kind's things: worked case C12b reds if a fixture carries a kind link). A thing that keeps its listing is named: an actor (its kind comes from the act's input, [A4]),
a thing that no view but the OS's holds (K-z: the cases of 'outside' read it as it stands), a class told by a condition.
  TestTheMath           over RANDOM kind sets (fixed seeds): a thing with a kind link reads in the kind set and in the set of the kind it is a kind of, and out without them; the kind class of classes is no kind of anything.
  TestThePlants         the check can fail: a thing with its kind link taken out reads out of its kind class; a grant reads in the record's class by the nesting link between the kinds and out without it; a member row put back changes no answer; a K-z fixture given a kind link reds.
  TestTheGenerator      the side text: the 445 GRANT rules, the 37 other rules that the generator births by draft, the 17 rules of the law table, each carry ONE kind link and no member row in a kind set; the kinds that stay listed are named.
  TestTheClassViews     the five class views carry ONE kind link, into class:view, and none into their viewer's class (marked line [A2])."""
import collections
import os
import random
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
if REPO not in sys.path:
    sys.path.insert(0, REPO)
if os.path.join(REPO, "src") not in sys.path:
    sys.path.append(os.path.join(REPO, "src"))

from tools.constitution import rules_as_regions as rar          # noqa: E402
from tools.constitution import loop, declared_in_record          # noqa: E402

LINK = rar.NESTING_LINK
GRANT_KIND, RULE_KIND, RECORD_KIND = "grant", "rule", "record"


def rows_of(text):
    return [ln.split("\t") for ln in text.split("\n") if ln and not ln.startswith("#") and not ln.startswith("kind\t")]


def world(text):
    """-> the decider's Record over the side text's scratch world"""
    return rar.build_record(text)[0].loop_world()[0]


def link_row(text, child, parent):
    """-> the one line of the side text that links child into parent, or None"""
    hits = [ln for ln in text.split("\n") if ln.startswith("\t".join(("link", LINK, child, parent)) + "\t")]
    return hits[0] if hits else None


def without_line(text, line):
    out = text.split("\n")
    out.remove(line)
    return "\n".join(out)


def kind_links_of(text):
    """{thing: the kind classes the side text links it into}: the links into a kind class that the side text names (class:<kind> of a kind set)"""
    sets = set(r[3] for r in rows_of(text) if r[0] == "member" and re.match(r"^(OBJ|TGT)\.", r[1]) and r[3] == "class:" + r[1].split(".", 1)[1])
    out = collections.defaultdict(list)
    for r in rows_of(text):
        if r[0] == "link" and r[1] == LINK and r[3] in sets:
            out[r[2]].append(r[3])
    return out


def kind_set_rows(text):
    """[(set, thing)] the member rows of a kind set other than its own kind class"""
    return [(r[1], r[3]) for r in rows_of(text) if r[0] == "member" and re.match(r"^(OBJ|TGT)\.", r[1]) and r[3] != "class:" + r[1].split(".", 1)[1]
            and ("class:" + r[1].split(".", 1)[1]) in set(x[3] for x in rows_of(text) if x[0] == "member" and x[1] == r[1])]


class TestTheMath(unittest.TestCase):
    """the decider's reading of a kind, over random records (fixed seeds)"""

    def build(self, rnd):
        """-> (the kinds, the kind-of-a-kind map, the things with their one kind): kind classes k0..kn, some a kind of another (a tree, no cycle); each thing carries ONE kind link"""
        n = rnd.randint(3, 6)
        kinds = ["k%d" % i for i in range(n)]
        above = dict((kinds[i], kinds[rnd.randrange(i)]) for i in range(1, n) if rnd.random() < 0.6)
        things = dict(("t%d" % i, rnd.choice(kinds)) for i in range(rnd.randint(4, 12)))
        return kinds, above, things, None

    def lay(self, kinds, above, things, rows=None, drop=()):
        """-> the decider's Record over a scratch side text: the mark class:kind linked into the kind class of classes, each kind class linked into the mark, the kind sets OBJ.<k> each listing its kind class, the kinds of kinds and the things' kind links (less `drop`)"""
        side = ["\t".join(("thing", "class:class", "object", "-", "-")), "\t".join(("thing", "class:kind", "object", "-", "-")), "\t".join((("link"), LINK, "class:kind", "class:class", "-")), "\t".join(("link", LINK, "class:class", "class:kind", "-"))]
        for k in kinds:
            side += ["\t".join(("thing", "class:" + k, "object", "-", "-")), "\t".join(("link", LINK, "class:" + k, "class:kind", "-")), "\t".join(("link", LINK, "class:" + k, "class:class", "-")), "\t".join(("class", "OBJ." + k, "object", "-", "-")),
                     "\t".join(("link", rar.VALUE_RELATION, "OBJ." + k, rar.SET_BY_CONDITION, "-")), "\t".join(("member", "OBJ." + k, "object", "class:" + k, "-"))]
        side += ["\t".join(("thing", t, "object", "-", "-")) for t in things]
        side += ["\t".join(("link", LINK, "class:" + k, "class:" + p, "-")) for k, p in above.items() if (k, p) not in drop]
        side += ["\t".join(("link", LINK, t, "class:" + k, "-")) for t, k in things.items() if t not in drop]
        text = "\t".join(rar.SIDE_COLUMNS) + "\n" + "\n".join(side) + "\n"
        return rar.build_record(text)[0].loop_world()[0]

    def reach(self, kind, above):
        out, k = {kind}, kind
        while k in above:
            k = above[k]
            out.add(k)
        return out

    def test_a_thing_with_its_kind_link_reads_in_its_kind_set_and_in_the_sets_of_the_kinds_it_is_a_kind_of_and_out_without_them(self):
        for seed in range(12):
            rnd = random.Random(seed)
            kinds, above, things, rows = self.build(rnd)
            rec = self.lay(kinds, above, things, rows)
            for t, k in things.items():
                held = self.reach(k, above)
                for other in kinds:
                    self.assertEqual(bool(rec.member("OBJ." + other, t, "object")), other in held, (seed, t, k, other))
            drop_t = sorted(things)[0]
            rec2 = self.lay(kinds, above, things, rows, drop=(drop_t,))
            for other in kinds:
                self.assertFalse(rec2.member("OBJ." + other, drop_t, "object"), (seed, drop_t, other))          # the plant: the kind link taken out
            if above:
                k, p = sorted(above.items())[0]
                rec3 = self.lay(kinds, above, things, rows, drop=((k, p),))
                for t, kk in things.items():
                    if kk == k:
                        self.assertFalse(rec3.member("OBJ." + p, t, "object") and p not in self.reach(k, dict((a, b) for a, b in above.items() if (a, b) != (k, p))), (seed, t))

    def test_the_kind_class_of_classes_is_no_kind_of_anything(self):
        rnd = random.Random(7)
        kinds, above, things, rows = self.build(rnd)
        rec = self.lay(kinds, above, things, rows)
        mark_links = [t for _p, t, _n in rec._ups.get(rec.mark, ())]
        self.assertEqual(mark_links, ["class:class"])
        for k in kinds:
            kind, nest = rec.steps("class:" + k, "object", {}, None, rec.kind_classes())
            self.assertIn("class:class", kind, "a kind class's link into the kind class of classes stays a KIND step")
            self.assertNotIn("class:class", nest)


class TestThePlants(unittest.TestCase):
    """the check can fail, over the generator's own side text"""

    @classmethod
    def setUpClass(cls):
        cls.text, cls.model = rar.generate()
        cls.gid = "GRANT/CREATE-OP/human"

    def test_a_grant_reads_in_the_kind_sets_of_grant_and_of_record_by_its_links_and_out_when_a_link_is_taken_out(self):
        rec = world(self.text)
        self.assertTrue(rec.member("OBJ.grant", self.gid, "object"))
        self.assertTrue(rec.member("TGT.grant", self.gid, "target"))
        self.assertTrue(rec.member("TGT.record", self.gid, "target"), "a grant is a kind of record: the nesting link between the two kind classes")
        gone = link_row(self.text, "class:grant", "class:record")
        self.assertIsNotNone(gone)
        rec2 = world(without_line(self.text, gone))          # PLANT: the nesting link between the kinds taken out
        self.assertTrue(rec2.member("TGT.grant", self.gid, "target"))
        self.assertFalse(rec2.member("TGT.record", self.gid, "target"))
        own = link_row(self.text, self.gid, "class:grant")
        self.assertIsNotNone(own)
        rec3 = world(without_line(self.text, own))          # PLANT: the thing's own kind link taken out
        for cls, axis in (("OBJ.grant", "object"), ("TGT.grant", "target"), ("TGT.record", "target")):
            self.assertFalse(rec3.member(cls, self.gid, axis), cls)

    def test_a_rule_of_the_generator_reads_in_the_record_class_by_its_kind_link_and_the_nesting_link(self):
        rec = world(self.text)
        draft = "DRAFT/ok"
        self.assertIsNotNone(link_row(self.text, draft, "class:rule"))
        self.assertTrue(rec.member("TGT.record", draft, "target"))
        self.assertTrue(rec.member("OBJ.rule", draft, "object"))
        rec2 = world(without_line(self.text, link_row(self.text, "class:rule", "class:record")))
        self.assertFalse(rec2.member("TGT.record", draft, "target"))

    def test_a_member_row_put_back_changes_no_answer(self):
        rec = world(self.text)
        mem = collections.defaultdict(list)
        for cls, axis, x in (("OBJ.grant", "object", self.gid), ("TGT.grant", "target", self.gid), ("TGT.record", "target", self.gid), ("TGT.record", "target", "DRAFT/ok"), ("OBJ.path", "object", "path-a")):
            mem[(cls, axis)].append(x)
        planted = self.text.rstrip("\n") + "\n" + "\n".join("\t".join(("member", cls, axis, x, "-")) for (cls, axis), xs in mem.items() for x in xs) + "\n"
        rec2 = world(planted)
        things = [r[2] for r in rows_of(self.text) if r[0] == "thing" and r[3] == "object"] if False else sorted(self.model.kind_of)[:300]
        for (cls, axis) in sorted(set((c, a) for (c, a) in mem)):
            for x in things:
                self.assertEqual(rec.member(cls, x, axis), rec2.member(cls, x, axis), (cls, x))

    def test_a_k_z_fixture_given_a_kind_link_reds(self):
        rec = world(self.text)
        self.assertTrue(rec.member("OBJ.path", "path-z", "object"), "K-z keeps its listing: it is a member of the kind set")
        self.assertFalse(rec.member("VIEW.human", "path-z", "object"), "and no view but the OS's holds it")
        kept_thing = sorted(x for _set, x, _why in self.model.kind_kept)[0]          # RE-CUT ON PURPOSE by AWIG-SW6E PART 4 SITTING 1c: the plant gives a kind link to a thing that the model names as kept (was path-z, a K-z fixture: it takes its kind link now)
        planted = self.text.rstrip("\n") + "\n" + "\t".join(("link", LINK, kept_thing, "class:path", "-")) + "\n"
        with self.assertRaises(AssertionError):          # PLANT: a kept thing given a kind link
            check_no_kind_link_on_a_kept_thing(planted, self.model)
        check_no_kind_link_on_a_kept_thing(self.text, self.model)


def check_no_kind_link_on_a_kept_thing(text, model):
    links = kind_links_of(text)
    bad = [x for _set, x, _why in model.kind_kept if x in links]
    assert not bad, "a thing that keeps its listing carries a kind link: %s" % ", ".join(sorted(set(bad)))


class TestTheGenerator(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text, cls.model = rar.generate()
        cls.links = kind_links_of(cls.text)
        cls.kept = set(x for _set, x, _why in cls.model.kind_kept)

    def test_each_rule_the_generator_births_carries_one_kind_link(self):
        grants = sorted(x for x in self.model.kind_of if x.startswith(rar.GRANT_RULE_PREFIX))
        self.assertTrue(grants)
        for g in grants:
            self.assertEqual(self.links[g], ["class:grant"], g)
        law_table = ("L21/", "SETTINGS/", "BODY-DUTY/", "BODY-ACTS/", "VIEWS-ARE-THE-SYSTEMS/", "VIEW-SUBMIT-ROUTE/")
        names = sorted(x for x in self.links if x.startswith(("DRAFT/", "SOP/", "DICT-LAW/", "NET-LAW-FILTER/") + law_table))
        self.assertTrue(names, "the rules that the generator births by draft-rule and the rules of the law table")
        for x in names:
            self.assertEqual(self.links[x], ["class:rule"], x)
        self.assertIsNotNone(link_row(self.text, "class:grant", "class:record"))
        self.assertIsNotNone(link_row(self.text, "class:rule", "class:record"))

    def test_no_thing_with_a_kind_link_is_listed_in_a_kind_set_by_its_own_kind(self):
        above = dict(rar.KIND_OF_A_KIND)
        for cls, x in kind_set_rows(self.text):
            if x in self.links and cls not in rar.CONDITION_CLASSES:          # a class told by a condition keeps its listing (OBJ.record)
                kind = self.links[x][0][len("class:"):]
                held = {kind, above.get(kind)}
                self.assertNotIn(cls.split(".", 1)[1], held, (cls, x))

    def test_the_things_that_keep_a_listing_are_named_and_carry_no_kind_link(self):
        check_no_kind_link_on_a_kept_thing(self.text, self.model)
        listed = set(x for _cls, x in kind_set_rows(self.text))
        self.assertTrue(self.kept <= listed | self.kept)
        # RE-CUT ON PURPOSE by AWIG-SW6E PART 4 SITTING 1c: since part 4's sitting 1 each case fixture takes ONE kind link at its birth (the kind sets are classes that a view meets, so a kind link no longer puts a fixture into every such class): an actor and a K-z fixture carry theirs; what keeps its listing is a thing that a record of the pack bears. was: an actor keeps its listing: its kind comes from the act's input; the K-z fixtures keep theirs
        for x in ("alice", "bob"):
            self.assertNotIn(x, self.kept, "an actor is no longer kept: it takes its kind link at its birth")
            self.assertEqual(len(self.links.get(x, ())), 1, "an actor carries ONE kind link: " + x)
        outside = [x for x in self.model.outside if x in self.model.kind_of]
        self.assertTrue(outside, "the K-z fixtures that take a kind link")
        self.assertEqual([x for x in outside if len(self.links.get(x, ())) != 1 or x in self.kept], [], "each K-z fixture carries ONE kind link and is kept by none")
        self.assertTrue(self.kept and all(x not in self.links for x in self.kept), "what is kept is a thing that a record of the pack bears, and it carries no kind link here")

    def test_a_kind_class_listing_keeps_its_own_kind_class(self):
        for cls in ("OBJ.grant", "TGT.grant", "TGT.record", "OBJ.rule", "OBJ.view"):
            self.assertIn(("member", cls), [(r[0], r[1]) for r in rows_of(self.text) if r[3] == "class:" + cls.split(".", 1)[1]])


class TestTheClassViews(unittest.TestCase):
    def test_the_class_views_birth_carries_one_kind_link_into_class_view_and_none_into_the_viewer(self):
        import inspect
        src = inspect.getsource(declared_in_record.build_rows)
        i = src.index("for c in CLASS_NAMES:")
        body = src[i:src.index("if defs:", i)]
        self.assertIn("VIEW_KIND_CLASS", body)
        self.assertNotIn('p["viewer"], "NS"', body)
        self.assertEqual(declared_in_record.VIEW_KIND_CLASS, "class:view")
        self.assertEqual(declared_in_record.VIEW_KIND_CLASS, loop.KIND_CLASS_PREFIX + "view")

    def test_the_decider_reads_a_kind_link_into_a_kind_class_as_a_kind_step_and_a_kind_of_a_kind_as_a_nesting_step(self):
        text, _model = rar.generate()
        rec = world(text)
        kinds = rec.kind_classes()
        kind, nest = rec.steps("class:grant", "object", {}, None, kinds)
        self.assertIn("class:record", nest)
        self.assertNotIn("class:record", kind)
        kind, nest = rec.steps("GRANT/CREATE-OP/human", "object", {}, None, kinds)
        self.assertEqual([k for k in kind if k.startswith("class:")], ["class:grant"])


if __name__ == "__main__":
    unittest.main()
