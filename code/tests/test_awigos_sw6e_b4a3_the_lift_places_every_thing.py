# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the tool that lifts the translated founding to the new written form lays ONE place link at the birth of every thing that a record of the founding births, whatever act the translation lays the record as; the generator's case fixtures carry their place by one link into the root, the things it declares outside carry none).
# HOST ONLY: scratch copies, no guest, no boot. NON-GOAL: no offensive capability. Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E BUILD 4 PART 4a-3 (a), THE PLACING (plan sha256 3fb7f9dbca9393676ceea704254200ae1cacbe8e87486874d397b97c976467d9; archi's rulings of board :13144 to :13146; mtr's signature under the owner's word of 6 Dec 23:30).
The binding read for tests/suite_classes.py is the tool's path: tools/refound/lift.py.

WHAT (a) FLIPS: the lift (tools/refound/lift.py place_plan_of) read a record's thing as the thing of a place link ONLY where the lifted row's act was the old record's own act; the 95 rules and the one grant that the translation lays as a draft had no link (the laws lay by their scope).
The old law states the place of EVERY record (src/awigos/kernel/authority.py space_of), so now each thing that a record births lies in the space THE ONE READING gives (place_reading), whatever act the record is laid as.
The generator (tools/constitution/rules_as_regions.py) lays, in the side file, ONE nesting link into the root for each case fixture that things_in_world puts in the root by default (K-a) and none for a thing the model declares outside (K-z). NO ROW LEAVES; kept (e) stays.
  TestTheMath            over RANDOM founding records (fixed seeds), some of them records the translation lays as another act: one link each, by the one reading, and the decider's member reading of the root's class follows the links
  TestThePlants          the check can fail: the old guard put back (one rule thing unplaced) reds; a link taken out reads out of the root's class; a K-z fixture given a link reds; a K-a fixture without its link reds; a second link for a pack thing reds
  TestTheRealPack        the chain's step 1 runs once over copies: each thing a pack record births, rules and the grant among them, holds ONE link into the mother space; no blob and no kind class is placed
  TestTheGenerator       the side file's new rows are exactly the case fixtures that the model puts in the root by default, none for a K-z thing, none for a name a record of the pack bears
  TestTheMadeCopy        (read over the made copy the finder accepts; a test is skipped, named, where the tree's key has none) the listed members of the 20 world classes that stay unplaced are the kind classes and FIVE named operations; every rule of the pack reaches the root
THE MEMBERS THAT STAY UNPLACED AFTER (a), NAMED for part (b) (archi :13146: any listed member unplaced but kind classes, blobs and K-z is named and stops the leaving of kept (e), not the rest): the operations attestation, CREATE-TUNNEL, dual-audit-b-record, dual-audit-record and FOUND-STORE.
No record of the old founding births them: the table's own rows birth them (no origin), and the plan's reading lays no default."""
import collections
import importlib.util
import os
import random
import re
import sys
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
if REPO not in sys.path:
    sys.path.insert(0, REPO)
if os.path.join(REPO, "src") not in sys.path:
    sys.path.append(os.path.join(REPO, "src"))

from tools.constitution import rules_as_regions as rar          # noqa: E402
from tools.constitution import loop, scenarios as sc          # noqa: E402


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = keep
    return mod


P = _load("awigos_sw6e_b4a3_pl1", os.path.join(HERE, "test_awigos_sw6e_pl1_the_place_of_every_thing.py"))
L, MOTHER, FAR, ROOTCLS, ACTS = P.L, P.MOTHER, P.FAR, P.ROOTCLS, P.ACTS
SIDE = os.path.join(REPO, "planning", "method", "AWIG-RULES-AS-REGIONS-v0.1-2026-11-06.tsv")
TOOL = os.path.join(REPO, "tools", "refound", "lift.py")
LAID_AS_ANOTHER = ("CREATE-RULE", "GRANT")          # the acts of the old records that the translation lays as a draft
NAMED_TWICE_BORN = {"founding-openness"}          # the grant of the pack: the copy's names table births it twice (a name group), and the lift's link stands on the id of the second birth; named for part (b), not a listed member of any world class
NAMED_STAY_UNPLACED = {"attestation", "CREATE-TUNNEL", "dual-audit-b-record", "dual-audit-record", "FOUND-STORE"}
SEEDS = P.SEEDS


# ---------------------------------------------------------------- random records, some laid as another act
def world3(seed):
    """-> [(name, the old record's act, the act the translation lays it as, payload)]: P.world's records, and about four in ten of them (the mother space never) records of a rule or a grant that the lift's input holds as another act"""
    rng = random.Random(seed * 7 + 1)
    out = []
    for nm, act, pay in P.world(seed):
        old = act
        if nm != MOTHER and rng.random() < 0.4:
            old = rng.choice(LAID_AS_ANOTHER)
        out.append((nm, old, act, pay))
    return out


def lift3(recs, **kw):
    """the lift of the records through the tool's own function; a record whose old act differs from its row's act is one the translation laid as another act"""
    rows = [{"actor": sc.CREATOR, "action": "found-name", "object": FAR}]
    origin = [{"out": 1, "old": None, "line": "R1", "changed": []}]
    old_rows = []
    for nm, old, new, pay in recs:
        rows.append({"actor": sc.CREATOR, "action": new, "object": nm})
        old_rows.append(dict({"actor": sc.CREATOR, "action": old, "object": nm}, **({"payload": pay} if pay else {})))
        origin.append({"out": len(rows), "old": len(old_rows), "line": None, "changed": []})
    kw.setdefault("declare_names", False)
    kw.setdefault("place_links", True)
    return L.lift_rows(rows, origin, (), old_rows, "T", **kw)


def as_pl1(recs):
    return [(nm, new, pay) for nm, _old, new, pay in recs]


def check_every_thing_is_placed_by_its_reading(recs, res):
    """the checks of PART PL-1, over records that include records laid as another act: one link each, the decider's member reading follows"""
    r3 = as_pl1(recs)
    P.check_the_math(r3, res)
    P.check_one_link_each(res)
    P.check_links_follow_the_reading(r3, res)
    P.check_every_founding_thing_has_its_link(r3, res)


def taken_out(res, thing):
    """the lift's result with the place link of `thing` taken out of its rows"""
    keep = [k for k, (r, m) in enumerate(zip(res.rows, res.meta)) if not (m["tag"] == L.PLACE_LINK_TAG and r["object"] == thing)]
    out = L.Lifted()
    out.rows = [res.rows[k] for k in keep]
    out.meta = [res.meta[k] for k in keep]
    return out


def old_guard(real):
    """the plan function as it stood before 4a-3 (a): a thing lies in no place where its row's act is not its record's own act"""
    def plan(rows, origin, old_rows, birth):
        got, mother = real(rows, origin, old_rows, birth)
        keep = []
        for i, thing, space, how in got:
            o = origin[i]["old"]
            if rows[i].get("action") == old_rows[o - 1].get("action"):
                keep.append((i, thing, space, how))
        return keep, mother
    return plan


# ---------------------------------------------------------------- the checks of the generator's side text
def side_rows(text):
    return [ln.split("\t") for ln in text.split("\n") if ln and not ln.startswith("#")]


def fixtures_on_the_object_axis(text):
    """the things of the object axis whose row bears the case-fixture mark, as the side text states it"""
    return [f[1] for f in side_rows(text) if len(f) >= 5 and f[0] == "thing" and f[2] == "object" and f[4] == rar.CASE_FIXTURE]


def root_links(text):
    return collections.Counter(f[2] for f in side_rows(text) if len(f) >= 4 and f[0] == "link" and f[1] == rar.NESTING_LINK and f[3] == rar.ROOT_WORLD)


def check_the_fixtures_carry_their_place(text, model, pack_names):
    """K-a: each case fixture of the object axis that the model does not declare outside lies in a place by ONE link row, and holds no second link into the root; K-z: the links the model's own placement states and none beside them; a name the pack's records bear: no link of this part (the lift places it)"""
    # RE-CUT ON PURPOSE by AWIG-SW6E PART 4 SITTING 1c: a nesting link into a kind class is the thing's KIND link (part 4's sitting 1: each case fixture takes ONE at its birth); this check counts the links that PLACE a thing, and states the kind links apart. was: every nesting link of the thing
    all_links = collections.Counter(f[2] for f in side_rows(text) if len(f) >= 4 and f[0] == "link" and f[1] == rar.NESTING_LINK and not f[3].startswith(rar.KIND_CLASS_PREFIX))
    kind_links = collections.Counter(f[2] for f in side_rows(text) if len(f) >= 4 and f[0] == "link" and f[1] == rar.NESTING_LINK and f[3].startswith(rar.KIND_CLASS_PREFIX))
    into_root = root_links(text)
    fixtures = set(fixtures_on_the_object_axis(text))
    k_a = sorted(x for x in model.object_things if x in fixtures and x not in model.outside)
    for x in k_a:
        assert all_links[x] >= 1, "%s: a case fixture carries its place (one link row)" % x
        assert into_root[x] <= 1, "%s: ONE link into the root, never two" % x
        assert x in model.nest, "%s: the model places what the side file places" % x
    for x in sorted(fixtures & set(model.outside)):
        assert all_links[x] == len(model.nest.get(x, ())), "%s: a thing declared outside carries no link that this part lays (the links the model's own placement states stand as they were)" % x
    assert not [x for x in sorted(fixtures) if kind_links[x] > 1], "a case fixture carries ONE kind link, never two"
    clash = sorted(x for x in pack_names if x in fixtures and into_root[x] > 1)
    assert not clash, "a name that a record of the pack bears is placed by the lift, never twice: %s" % clash
    return len(k_a)


def pack_born_names():
    """the names the records of the pack birth, rules and the grant included, as the side file spells them (read from the pack, apart from the tools)"""
    with open(P.PACK, encoding="utf-8") as fh:
        doc = P.json.load(fh)
    out = set()
    for s in doc["steps"]:
        for r in s["records"]:
            if isinstance(r.get("object"), str):
                out.add(r["object"].split("#")[0])
    return out


class TestTheMath(unittest.TestCase):
    def test_over_random_records_each_thing_lies_where_its_record_says_whatever_act_the_record_is_laid_as(self):
        for seed in SEEDS:
            recs = world3(seed)
            check_every_thing_is_placed_by_its_reading(recs, lift3(recs))

    def test_the_seeds_reach_records_laid_as_another_act_and_records_laid_as_their_own(self):
        laid = [sum(1 for _nm, old, new, _p in world3(s) if old != new) for s in SEEDS]
        own = [sum(1 for nm, old, new, _p in world3(s) if old == new and nm != MOTHER) for s in SEEDS]
        self.assertTrue(any(laid), "no seed holds a record laid as another act: the check below would prove nothing")
        self.assertTrue(any(own), "no seed holds a record laid as its own act")

    def test_the_mother_space_is_never_placed_and_a_thing_that_no_record_births_gets_none(self):
        recs = world3(SEEDS[0])
        res = lift3(recs)
        got = P.links_of(res)
        self.assertNotIn(MOTHER, got)
        self.assertNotIn(FAR, got)


class TestThePlants(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        for seed in SEEDS:
            cls.recs = world3(seed)
            if any(old != new for _n, old, new, _p in cls.recs):
                cls.res = lift3(cls.recs)
                cls.thing = next(nm for nm, old, new, _p in cls.recs if old != new)
                return
        raise AssertionError("no seed holds a record laid as another act")

    def test_the_unplanted_control_is_green(self):
        check_every_thing_is_placed_by_its_reading(self.recs, self.res)

    def test_plant_1_the_old_guard_put_back_leaves_a_record_laid_as_another_act_with_no_link(self):
        with mock.patch.object(L, "place_plan_of", old_guard(L.place_plan_of)):
            planted = lift3(self.recs)
        self.assertNotIn(self.thing, P.links_of(planted))
        with self.assertRaises(AssertionError):
            check_every_thing_is_placed_by_its_reading(self.recs, planted)

    def test_plant_2_a_link_taken_out_leaves_the_check_of_the_links_red(self):
        with self.assertRaises(AssertionError):
            P.check_every_founding_thing_has_its_link(as_pl1(self.recs), taken_out(self.res, self.thing))
        P.check_every_founding_thing_has_its_link(as_pl1(self.recs), self.res)          # the control

    def test_plant_2b_the_member_reading_is_given_a_thing_that_reaches_the_root_so_the_plant_above_is_not_vacuous(self):
        """over the seeds, at least one rule-laid thing reaches the root, so plant 2 reads a real member out"""
        seen = 0
        for seed in SEEDS:
            recs = world3(seed)
            res = lift3(recs)
            st = dict((nm, pay.get("space")) for nm, _o, _n, pay in recs)
            for nm, old, new, _p in recs:
                if old == new:
                    continue
                x, ok, hops = nm, True, set()
                while x != MOTHER:
                    if x not in st or x in hops:
                        ok = False
                        break
                    hops.add(x)
                    x = st[x] or MOTHER
                if not ok:
                    continue
                rec, _ = P.record(res)
                cut, _ = P.record(taken_out(res, nm))
                self.assertTrue(rec.member(ROOTCLS, nm, "object", at=len(rec.lines) + 1))
                self.assertFalse(cut.member(ROOTCLS, nm, "object", at=len(cut.lines) + 1))
                seen += 1
        self.assertGreater(seen, 0)

    def test_the_side_text_plants(self):
        text, model = rar.generate()
        pack_names = pack_born_names()
        check_the_fixtures_carry_their_place(text, model, pack_names)          # the unplanted control
        lines = text.split("\n")
        fixtures = fixtures_on_the_object_axis(text)
        kz = next(x for x in fixtures if x in model.outside)
        ka = next(x for x in fixtures if x in root_links(text))
        at = max(k for k, ln in enumerate(lines) if ln.startswith("link\t" + rar.NESTING_LINK + "\t"))
        planted_kz = lines[:at + 1] + ["\t".join(("link", rar.NESTING_LINK, kz, rar.ROOT_WORLD, "-"))] + lines[at + 1:]
        with self.assertRaises(AssertionError):          # plant 3: a K-z fixture given a link
            check_the_fixtures_carry_their_place("\n".join(planted_kz), model, pack_names)
        without = [ln for ln in lines if ln != "\t".join(("link", rar.NESTING_LINK, ka, rar.ROOT_WORLD, "-"))]
        self.assertEqual(len(without), len(lines) - 1)
        with self.assertRaises(AssertionError):          # plant 4: a K-a fixture without its link
            check_the_fixtures_carry_their_place("\n".join(without), model, pack_names)
        twice = lines[:at + 1] + ["\t".join(("link", rar.NESTING_LINK, ka, rar.ROOT_WORLD, "-"))] + lines[at + 1:]
        with self.assertRaises(AssertionError):          # plant 5: a second link for one fixture
            check_the_fixtures_carry_their_place("\n".join(twice), model, pack_names)
        rule = next(x for x in sorted(pack_names) if x in fixtures) if any(x in fixtures for x in pack_names) else None
        if rule is None:
            self.skipTest("no fixture shares its name with a record of the pack: the clash check has nothing to turn on")
        planted_dup = lines[:at + 1] + ["\t".join(("link", rar.NESTING_LINK, rule, rar.ROOT_WORLD, "-"))] + lines[at + 1:]
        with self.assertRaises(AssertionError):
            check_the_fixtures_carry_their_place("\n".join(planted_dup), model, pack_names)


class TestTheGenerator(unittest.TestCase):
    def test_the_kept_side_file_is_the_generators_text(self):
        text, _model = rar.generate()
        with open(SIDE, encoding="utf-8") as fh:
            self.assertEqual(text, fh.read())

    def test_the_case_fixtures_carry_their_place_and_the_outside_things_none(self):
        text, model = rar.generate()
        n = check_the_fixtures_carry_their_place(text, model, pack_born_names())
        self.assertGreater(n, 0)
        self.assertTrue(set(model.outside) & set(fixtures_on_the_object_axis(text)), "the model declares fixtures outside: K-z has things to be left alone")

    def test_the_things_in_the_root_by_default_are_the_models_reading_and_never_a_list_of_this_module(self):
        text, model = rar.generate()
        fixtures = set(fixtures_on_the_object_axis(text))
        by_default = [x for x in rar.things_in_world(model, rar.ROOT_WORLD) if x in fixtures and x not in model.outside]
        self.assertTrue(by_default)
        self.assertEqual([x for x in by_default if x not in model.nest], [], "each fixture that the model reads as in the root is placed in the model, so the side file holds its link")
        self.assertEqual([x for x in by_default if root_links(text)[x] != 1 and not any(p != rar.ROOT_WORLD for p in model.nest[x])], [])

    def test_the_class_that_lists_every_thing_in_the_root_lists_the_fixtures_the_model_places_there(self):
        text, model = rar.generate()
        under = set(model.things_in_root("object"))
        members = set(f[3] for f in side_rows(text) if len(f) >= 4 and f[0] == "member" and f[1] == "ACTIVITIES" and f[2] == "object")
        fixtures = set(fixtures_on_the_object_axis(text))
        self.assertEqual(members, under)
        self.assertTrue(under & fixtures - set(model.outside), "the fixtures that lie in the root are listed by ACTIVITIES")

    def test_the_generators_own_record_reads_the_same_places_with_the_links_in_the_side_file(self):
        """the side text holds the link, so the generator's own record adds none beside it (build_record's `placed`): one link row for each fixture in the record's rows"""
        text, _model = rar.generate()
        rec, rows, _lines, _side = rar.build_record(text)
        per = collections.Counter(r["object"] for r in rows if r.get("action") == rar.CREATE_REL and isinstance(r.get("target"), rar.line_form.Detailed)
                                  and r["target"].extra == rar.NS_DETAIL and r["target"].value == rar.ROOT_WORLD)
        self.assertFalse([x for x, c in per.items() if c != 1], "a thing with two links into the root in the generator's own record")


class TestTheRealPack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        P.TestTheRealCopy.setUpClass.__func__(cls)

    def test_each_thing_a_pack_record_births_holds_one_link_into_the_mother_space_rules_and_the_grant_among_them(self):
        bears = collections.Counter(set(self.norm(r["object"]) for r in self.recs if isinstance(r.get("object"), str) and r["object"] != MOTHER))
        into = collections.Counter(self.norm(o) for _k, o, space, _a, _r in self.links if space == MOTHER and self.norm(o) in bears)          # the mother space by the copy's own spelling: the class and the second birth of the root are other things
        self.assertEqual(into, bears, "one link into the mother space for each thing a record births: a rule whose scope link already places it is placed ONCE, by that row")
        laid = set(self.norm(r["object"]) for r in self.recs if r["action"] in LAID_AS_ANOTHER and isinstance(r.get("object"), str))
        self.assertTrue(laid and all(into[x] == 1 for x in laid), "each rule and the grant: one link")
        self.assertFalse([1 for _k, o, sp, _a, _r in self.links if o == MOTHER and sp == MOTHER], "the mother space lies in no space (two identical ends)")

    norm = staticmethod(P.TestTheRealCopy.norm)

    def test_no_blob_and_no_kind_class_is_placed(self):
        placed = [o for _k, o, sp, _a, _r in self.links if sp == MOTHER]
        self.assertTrue(placed)
        self.assertFalse([x for x in placed if x.startswith("blob:") or x.startswith("class:")], "no blob and no kind class lies in a place by a row")

    def test_the_link_of_a_rule_stands_after_its_birth_and_the_mothers_and_wears_its_records_actor_and_rule(self):
        by = {}
        for r in self.recs:
            if r["action"] in LAID_AS_ANOTHER and isinstance(r.get("object"), str):
                by.setdefault(self.norm(r["object"]), r)
        seen = 0
        for k, o, space, actor, rule in self.links:
            n = self.norm(o)
            if n not in by or space != MOTHER:
                continue
            seen += 1
            self.assertLess(self.table.births[o], k, o)
            self.assertLess(self.table.births[space], k, o)
            self.assertEqual((self.norm(actor), rule), (self.norm(by[n]["actor"]), by[n].get("rule_cited")), o)
        self.assertGreater(seen, 0)


class TestTheMadeCopy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            from tools.probe import stick_copy
            cls.folder = stick_copy.find()
        except Exception as e:          # the finder refuses where the tree's key has no made copy
            raise unittest.SkipTest("no made copy keyed to this tree: %s" % str(e)[:120])
        cls.b4a2 = _load("awigos_sw6e_b4a3_b4a2", os.path.join(HERE, "test_awigos_sw6e_b4a2_the_premises_of_the_rows_leaving.py"))

    def test_the_five_named_operations_lie_in_the_root_and_no_kind_class_does(self):
        # RE-CUT ON PURPOSE by (b): after (a) the five operations stayed unplaced and listed; (b) item (5) places them, and the world classes list no member row
        rec, at, _cls_axis, members, computed = self.b4a2.world()
        root = computed["ROOT.every-thing"][1]
        for o in NAMED_STAY_UNPLACED:
            self.assertIn(root, rec.chain(o, "object", (), at), o)
            self.assertTrue(rec.member("ROOT.every-thing", o, "object", at=at), o)
        kinds = [t for t in rec.table.births if isinstance(t, str) and t.startswith("class:") and t != "class:kind"]          # the kind classes: held by step 1, no thing row of the axis
        self.assertTrue(kinds)
        self.assertEqual([t for t in kinds if rec.member("ROOT.every-thing", t, "object", at=at)], [])

    def test_every_rule_of_the_pack_reaches_the_root_by_its_own_link(self):
        rec, at, _cls_axis, _members, computed = self.b4a2.world()
        root = computed["ROOT.every-thing"][1]
        names = set()
        with open(P.PACK, encoding="utf-8") as fh:
            doc = P.json.load(fh)
        for s in doc["steps"]:
            for r in s["records"]:
                if r["action"] in LAID_AS_ANOTHER and isinstance(r.get("object"), str):
                    names.add(P.TestTheRealCopy.norm(r["object"]))          # the copy spells a name without its role prefix
        self.assertTrue(names)
        lost = sorted(n for n in names if root not in rec.chain(n, "object", (), at))
        self.assertEqual(lost, sorted(NAMED_TWICE_BORN), "a rule of the pack whose recorded chain reaches no root is named here and nowhere else")


# ---------------------------------------------------------------- PART (b), THE LEAVING (mtr's text 3fb7f9db with his [M1]; archi :13144 to :13146)
def world_classes_of(text):
    """the classes the side text tells by a world (its nesting-source link names one), the classes whose listing the decider keeps (loop.WORLD_LISTED) left out"""
    return set(f[2] for f in side_rows(text) if len(f) >= 4 and f[0] == "link" and f[1] == rar.NESTING_SOURCE and not f[2].startswith(loop.WORLD_LISTED))


def check_no_member_row_of_a_world_class(text):
    classes = world_classes_of(text)
    assert classes, "the side text holds classes told by a world"
    rows = [f for f in side_rows(text) if len(f) >= 4 and f[0] == "member" and f[1] in classes]
    assert not rows, "a member row of a class told by a world: %s" % sorted(set(f[1] for f in rows))
    return len(classes)


def generated_operations(model_pack):
    """the operations that the generator bears and no record of the pack bears (by object or by a string a payload holds), read from the pack apart from the tool under test"""
    with open(P.PACK, encoding="utf-8") as fh:
        doc = P.json.load(fh)
    seen = set()

    def walk(v):
        if isinstance(v, str):
            seen.add(v)
        elif isinstance(v, dict):
            for w in v.values():
                walk(w)
        elif isinstance(v, (list, tuple)):
            for w in v:
                walk(w)
    for st in doc["steps"]:
        for r in st["records"]:
            if isinstance(r.get("object"), str):
                seen.add(r["object"].split("#")[0].split(":", 1)[-1])
            walk(r.get("payload"))
    return sorted(o.name for o in model_pack.ops if not str(o.pos).startswith("steps[") and o.name not in seen)


def check_each_generated_operation_is_placed_once(text, model, ops):
    into = root_links(text)
    every = collections.Counter(f[2] for f in side_rows(text) if len(f) >= 4 and f[0] == "link" and f[1] == rar.NESTING_LINK)
    for o in ops:
        if o in model.outside:
            continue
        assert every[o] >= 1, "%s: an operation that the generator bears carries its place (one link row)" % o
        assert into[o] <= 1, "%s: never two links into the root" % o


class TestTheLeaving(unittest.TestCase):
    def test_the_side_text_lists_no_member_of_a_class_told_by_a_world_and_the_check_can_fail(self):
        text, _model = rar.generate()
        check_no_member_row_of_a_world_class(text)
        cls = sorted(world_classes_of(text))[0]
        planted = text + "\n" + "\t".join(("member", cls, "object", "x2", "-"))
        with self.assertRaises(AssertionError):          # PLANT: a member row put back
            check_no_member_row_of_a_world_class(planted)

    def test_the_depth_classes_and_the_classes_that_keep_their_list_keep_their_rows(self):
        text, _model = rar.generate()
        kept = collections.Counter(f[1] for f in side_rows(text) if f[0] == "member")
        self.assertTrue([c for c in kept if c.startswith(loop.NESTING_CLASS_PREFIX)], "the DEPTH classes keep their member rows")
        self.assertTrue([c for c in kept if c.startswith(loop.WORLD_LISTED)], "PACKS and DRAFTS keep theirs")

    def test_each_operation_the_generator_bears_and_no_record_of_the_pack_births_carries_one_place_link(self):
        text, model = rar.generate()
        ops = generated_operations(rar.Pack())
        self.assertTrue(set(NAMED_STAY_UNPLACED) <= set(ops), "the five operations of (a)'s close are among them, by command")
        check_each_generated_operation_is_placed_once(text, model, ops)
        five = sorted(NAMED_STAY_UNPLACED)
        lines = text.split("\n")
        cut = [ln for ln in lines if ln != "\t".join(("link", rar.NESTING_LINK, five[0], rar.ROOT_WORLD, "-"))]
        self.assertEqual(len(cut), len(lines) - 1)
        with self.assertRaises(AssertionError):          # PLANT: one of the five without its link
            check_each_generated_operation_is_placed_once("\n".join(cut), model, ops)

    def test_kept_e_has_left_the_decider_and_a_world_class_is_the_chain_alone(self):
        self.assertFalse(hasattr(loop.Record, "reaches_no_world"))
        with open(os.path.join(REPO, "tools", "constitution", "loop.py"), encoding="utf-8") as fh:
            self.assertNotIn("reaches_no_world", fh.read())

    def test_the_readers_world_sets_are_the_deciders_chain_and_the_reader_names_the_reading(self):
        with open(os.path.join(REPO, "tools", "constitution", "reader.py"), encoding="utf-8") as fh:
            src = fh.read()
        i = src.index("    def _world_sets(")
        body = src[i:src.index("    # ---- the name of a thing", i)]
        self.assertIn("computed_by(", body)
        self.assertIn(".chain(", body)
        self.assertIn("self.query.sets", body)
        self.assertIn("self.scan[", body)          # both ways of the relation read the one set

    def test_the_row_checks_region_half_asks_a_link_row_of_a_birth_write_as_the_writes_own_act(self):
        with open(os.path.join(REPO, "tools", "constitution", "row_check.py"), encoding="utf-8") as fh:
            src = fh.read()
        i, j = src.index("def region_acts("), src.index("def ", src.index("def region_acts(") + 10)
        body = src[i:j]
        self.assertIn("loop.FORM_LINK", body)
        self.assertIn('own["operation"]', body)
        self.assertIn('own["write"] != n', body)


class TestTheFence(unittest.TestCase):
    def test_the_suite_line_stands_once_and_the_binding_literal_is_in_this_module(self):
        with open(os.path.join(HERE, "suite_classes.py"), encoding="utf-8") as fh:
            text = fh.read()
        name = os.path.basename(__file__)[:-3]
        self.assertEqual(len(re.findall(r'"%s":' % re.escape(name), text)), 1)
        with open(__file__, encoding="utf-8") as fh:
            self.assertIn("tools/refound/lift.py", fh.read())

    def test_the_lift_holds_no_second_reading_and_no_typed_act_name_for_a_rule(self):
        with open(TOOL, encoding="utf-8") as fh:
            src = fh.read()
        i, j = src.index("def place_plan_of("), src.index("class Lifted(object):")
        body = re.sub(r"#.*", "", src[i:j])
        self.assertNotIn("CREATE-RULE", body)
        self.assertNotIn("draft-rule", body)
        self.assertNotIn("kind_class", body)


if __name__ == "__main__":
    unittest.main()
