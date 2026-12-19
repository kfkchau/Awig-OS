# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the tool that lifts the translated founding to the new written form lays, beside the record of each thing that a record of the founding bears, ONE nesting link into the space that the record states, else the mother space; the measure reads an act's place by the same one function). HOST ONLY: scratch copies, no guest, no boot. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-PL-1 - THE PLACE OF EVERY THING: tools/refound/lift.py (place_reading, mother_space, place_rows_of, place_plan_of; the PLACE-LINK rows of lift_rows) and tools/constitution/sw6e_comparison.py (place_of). (plan sha256 6289102d51e09647803787ba76694e8a96b76e0fe00d5f1b8ce640815926d852, with archi's [A1] of board :12779.)
The binding read for tests/suite_classes.py is the tool's path: tools/refound/lift.py.

THE ONE READING OF A PLACE (archi's [A1]): (1) the value of the input that the operation's own place row names (the act's value, else the input's default); (2) for a record with no such value, its payload's 'space'; (3) else the mother space (the CREATE-INFO record whose payload kind is info_space).
It stands in ONE function (lift.py place_reading); the lift calls it for each record and the measure's place_of calls it for each act.

(A1 i) BY THE MATH, over RANDOM founding records (the fixed seed list below, never the clock): the records state a space, state none, or state a space that lies in another (or in a world no record puts in the root); each born thing is a member of the class that lists the root,
read by the decider's one member reading (loop.Record.member, CALLED), exactly when the space its record states lies in the root or it states none, from the line where its chain is complete and at no earlier line; the thing that is the mother space has no link; one link to each thing, none to a name that no record bears.
The measure's place equals the lift's for every act (both are the one function). The refusals (a stated space that no row bears; a chain that leads back to itself) are by name.
(A2) PLANTS: a founding thing laid with no link; a place typed for a thing whose record states another; a second reading of a record's space beside the one; a member line of the root's class left in the side file for a founding thing; a generator's own name given a link. Each check is a function; each plant turns one reading and the same check refuses it; the unplanted control is green.
The real input (TestTheRealCopy): the chain's step 1 (tools/refound/new_founding.py, loaded as a program and never edited) runs once over COPIES of the pack and the held world; the folder read is its final folder, actor-classes/.
THE OPEN SIDE, NAMED AND PINNED (item (2) of the plan, raised to archi and not built): the side file's typed lines for founding things (98 member lines of ROOT.every-thing and the typed links of owner and SYSTEM) stand as the generator writes them; TestTheOpenSide pins the counts so that the day they leave, the pin turns red and says so.
"""
import ast
import collections
import importlib.util
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TOOLS = os.path.join(REPO, "tools", "refound")
TOOL = os.path.join(TOOLS, "lift.py")
COMP = os.path.join(REPO, "tools", "constitution", "sw6e_comparison.py")
SRC = os.path.join(REPO, "src")
sys.dont_write_bytecode = True
if REPO not in sys.path:
    sys.path.insert(0, REPO)
if SRC not in sys.path:
    sys.path.append(SRC)

from tools.constitution import loop, scenarios as sc          # noqa: E402
from tools.constitution import sw6e_comparison as C          # noqa: E402

rs = loop.rs
lf = loop.line_form


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = keep
    return mod


L = _load("awigos_sw6e_pl1_lift", TOOL)

PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
HELD = os.path.join(REPO, "planning", "method", "AWIG-HELD-WORLD-COPY-govos-w4-rec-2026-09-10.jsonl")
STREAM = os.path.join(REPO, "planning", "evidence", "C9-P5c0-THE-COPIER-WALK-SPIKE", "Q1-hash-acts.txt")
SIDE = os.path.join(REPO, "planning", "method", "AWIG-RULES-AS-REGIONS-v0.1-2026-11-06.tsv")
FLAGS = ["--round", "--by-reference", "--held-world-candidate", "--skip-own-checks", "--ledger-rows", "--definitions", "--actor-classes"]
SEEDS = tuple(range(3, 3 + 7 * 40, 7))          # forty fixed seeds
MOTHER = "space:root"
FAR = "far"          # a world that the generator's own row births and no record puts in the root
ROOTCLS = "ROOTCLS"          # the class that lists the root (its definition row names the root; its region holds the root)
ACTS = ("CREATE-INFO", "CREATE-ACTOR", "CREATE-VIEW", "CREATE-TUNNEL")
SCRATCH = []


def scratch():
    d = tempfile.mkdtemp(prefix="awigos-sw6e-pl1-")
    SCRATCH.append(d)
    return d


def tearDownModule():
    for d in SCRATCH:
        shutil.rmtree(d, ignore_errors=True)


# ---------------------------------------------------------------- random founding records and their lift
def world(seed):
    """-> [(name, act, payload)] in record order: the mother space among them at a random place; each other record states no space (65 percent), or a space that an earlier-numbered thing is, or the world FAR; no cycle is made."""
    rng = random.Random(seed)
    n = rng.randint(4, 12)
    names = ["t%d" % i for i in range(n)]
    order = names[:]
    rng.shuffle(order)
    seq = order[:rng.randint(0, n)]
    seq = seq + [MOTHER] + [x for x in order if x not in seq]
    recs = []
    for nm in seq:
        if nm == MOTHER:
            recs.append((nm, "CREATE-INFO", {"kind": "info_space"}))
            continue
        pay = {}
        if rng.random() < 0.35:
            pay["space"] = rng.choice([x for x in names if int(x[1:]) < int(nm[1:])] + [FAR])
        recs.append((nm, rng.choice(ACTS), pay))
    return recs


def lift(recs, label="T", **kw):
    """the lift of the records through the tool's own function; the generator's own world FAR is born by an inserted row (no record)"""
    rows = [{"actor": sc.CREATOR, "action": "found-name", "object": FAR}]
    origin = [{"out": 1, "old": None, "line": "R1", "changed": []}]
    old = []
    for nm, act, pay in recs:
        rows.append({"actor": sc.CREATOR, "action": act, "object": nm})
        old.append(dict({"actor": sc.CREATOR, "action": act, "object": nm}, **({"payload": pay} if pay else {})))
        origin.append({"out": len(rows), "old": len(old), "line": None, "changed": []})
    kw.setdefault("declare_names", False)
    kw.setdefault("place_links", True)
    return L.lift_rows(rows, origin, (), old, label, **kw)


def plain(v):
    return v.value if hasattr(v, "value") and hasattr(v, "extra") else v


def links_of(res):
    """-> {thing: (space, the row's index)} of the PLACE-LINK rows of a lift"""
    return dict((r["object"], (plain(r["target"]), k)) for k, (r, m) in enumerate(zip(res.rows, res.meta)) if m["tag"] == L.PLACE_LINK_TAG)


def record(res):
    """-> (the Record, {index of a lifted row: its line}): the scratch world, the words the rows use, the lifted rows, and the class that lists the root laid right after the mother's own birth row"""
    rows = sc.scratch_rows()
    rows += [{"actor": sc.CREATOR, "action": sc.CREATE, "object": n} for n in [ROOTCLS, "NS", "field-range", "CREATE-RELATIONSHIP"] + list(ACTS)]
    base = len(rows)
    conv = lambda v: lf.Detailed(v.value, v.extra) if (hasattr(v, "value") and hasattr(v, "extra")) else v
    lifted = [dict((k, conv(v)) for k, v in r.items()) for r in res.rows]
    m = next(k for k, r in enumerate(lifted) if r.get("object") == MOTHER)
    region = rs.region_name("object", ROOTCLS)
    cls = [{"actor": sc.CREATOR, "action": "CREATE-RELATIONSHIP", "object": ROOTCLS, "target": lf.Detailed(MOTHER, "field-range")},
           {"actor": sc.CREATOR, "action": lf.Detailed(rs.REGION, "object"), "object": region, "target": ROOTCLS}]
    cls += [{"actor": sc.CREATOR, "action": lf.Detailed(rs.HOLDS, "object"), "object": x, "target": region} for x in (ROOTCLS, MOTHER)]
    table, lines = rs.encode(rows + lifted[:m + 1] + cls + lifted[m + 1:])
    return loop.Record(lines, table), dict((k, base + 1 + k + (len(cls) if k > m else 0)) for k in range(len(lifted)))


# ---------------------------------------------------------------- the checks (each is a function that asserts; the plants turn the same checks red)
def check_the_math(recs, res):
    """(A1 i) over one random world: one link for each thing a record bears (the mother's none), the decider's member reading, the line of the chain's completion, nothing before birth"""
    lk = links_of(res)
    things = [nm for nm, _a, _p in recs if nm != MOTHER]
    assert sorted(lk) == sorted(things), "one link for each thing that a record bears, the mother space none, a name no record bears none: %s vs %s" % (sorted(lk), sorted(things))
    rec, line_of = record(res)
    st = dict((nm, pay.get("space")) for nm, _a, pay in recs)
    birth = {}
    for k, r in enumerate(res.rows):
        o = r.get("object")
        if res.meta[k]["tag"] != L.PLACE_LINK_TAG and isinstance(o, str) and o not in birth:
            birth[o] = line_of[k]

    def reaches(x, seen=()):
        if x == MOTHER:
            return True
        if x not in st or x in seen:
            return False
        return reaches(st[x] or MOTHER, seen + (x,))
    for nm in things:
        want = st[nm] or MOTHER
        assert lk[nm][0] == want, "%s: the link goes into the space its record states, else the mother space (%s, wanted %s)" % (nm, lk[nm][0], want)
        assert line_of[lk[nm][1]] > birth[nm] and line_of[lk[nm][1]] > birth[want], "%s: the link stands after the birth of the thing and of its space" % nm
        hops, x = [], nm
        while x != MOTHER and x in st:
            hops.append(line_of[lk[x][1]])
            x = st[x] or MOTHER
        done = max(hops)
        member = rec.member(ROOTCLS, nm, "object", at=done + 1)
        assert member == reaches(nm), "%s: member of the class that lists the root exactly when its space lies in the root (got %s)" % (nm, member)
        assert not rec.member(ROOTCLS, nm, "object", at=line_of[lk[nm][1]]), "%s: no member at the line of its own link" % nm
        assert not rec.member(ROOTCLS, nm, "object", at=birth[nm]), "%s: no member before its birth" % nm
        if reaches(nm):
            assert rec.member(ROOTCLS, nm, "object", at=len(rec.lines) + 1), "%s: still a member at the end" % nm
    return len(things)


def check_every_founding_thing_has_its_link(recs, res):
    got = links_of(res)
    miss = sorted(nm for nm, _a, _p in recs if nm != MOTHER and nm not in got)
    assert not miss, "a founding thing laid with no place link: %s" % miss


def check_one_link_each(res):
    """PART PL-1N: no founding thing holds two place links (the rows of the PLACE-LINK tag, counted by object)"""
    n = collections.Counter(r["object"] for r, m in zip(res.rows, res.meta) if m["tag"] == L.PLACE_LINK_TAG)
    two = sorted(plain(o) for o, c in n.items() if c != 1)
    assert not two, "a founding thing with two place links: %s" % two


def check_links_follow_the_reading(recs, res):
    mother = L.mother_space([dict(actor="x", action=a, object=n, payload=p) for n, a, p in recs])
    got = links_of(res)
    bad = [(nm, got[nm][0]) for nm, _a, pay in recs if nm in got and got[nm][0] != L.place_reading(None, pay, pay, mother)]
    assert not bad, "a place that the one reading does not give: %s" % bad


def check_links_only_of_records(recs, res):
    bearing = set(nm for nm, _a, _p in recs)
    extra = sorted(t for t in links_of(res) if t not in bearing)
    assert not extra, "a link for a name that no record of the founding bears (the generator's own): %s" % extra


def readings_of_a_records_space(source):
    """the number of places in the tool's source that read the key a record states its space by (the one constant PLACE_PAYLOAD_KEY, or its spelling 'space' in a payload read): the one reading is ONE"""
    tree = ast.parse(source)
    found = []
    for fn in [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]:
        for node in ast.walk(fn):
            if isinstance(node, ast.Name) and node.id == "PLACE_PAYLOAD_KEY":
                found.append(fn.name)
            elif isinstance(node, ast.Constant) and node.value == "space" and not (isinstance(getattr(node, "parent", None), ast.Expr)):
                found.append(fn.name)
    return sorted(set(n for n in found))


def check_one_reading_in_source(source):
    got = readings_of_a_records_space(source)
    assert got == ["place_reading"], "ONE function reads a record's space: %s" % got


def founding_bare_names():
    """the things that a record of the founding bears, spelled as the side file spells them (a name with its role prefix cut; for an operation also its payload name), read from the pack apart from the tool"""
    with open(PACK, encoding="utf-8") as fh:
        doc = json.load(fh)
    out = set()
    for s in doc["steps"]:
        for r in s["records"]:
            if r["action"] in ("CREATE-RULE", "GRANT") or not isinstance(r.get("object"), str):
                continue
            out.add(r["object"].split(":", 1)[1] if r["object"].startswith("op:") else r["object"])
            if r["action"] == "CREATE-OP":
                out.add((r.get("payload") or {}).get("name"))
    out.discard(None)
    return out


def typed_lines_for_founding_things(side_lines, bare):
    """-> (member lines of ROOT.every-thing, typed 'link nesting-link <thing> root' lines) that name a founding thing"""
    mem, lnk = [], []
    for ln in side_lines:
        f = ln.rstrip("\n").split("\t")
        if len(f) >= 4 and f[0] == "member" and f[1] == "ROOT.every-thing" and f[3] in bare:
            mem.append(f[3])
        if len(f) >= 4 and f[0] == "link" and f[1] == "nesting-link" and f[3] == "root" and f[2] in bare:
            lnk.append(f[2])
    return mem, lnk


def check_no_typed_line_for_a_founding_thing(side_lines, bare):
    mem, lnk = typed_lines_for_founding_things(side_lines, bare)
    assert not mem and not lnk, "a typed line stands beside the chain's own link: %d member lines, links %s" % (len(mem), lnk)


# ---------------------------------------------------------------- the tests
class TestTheMath(unittest.TestCase):
    def test_over_random_records_each_thing_lies_where_its_record_says(self):
        total = 0
        for seed in SEEDS:
            recs = world(seed)
            res = lift(recs)
            try:
                total += check_the_math(recs, res)
            except AssertionError as e:
                self.fail("seed %d: %s" % (seed, e))
        self.assertGreater(total, 150)

    def test_the_seeds_reach_all_three_cases(self):
        """the list is no thin sample: records that state no space, a space that is a thing of the founding, and the world no record puts in the root"""
        none = stated = far = 0
        for seed in SEEDS:
            for _nm, _a, pay in world(seed):
                if "space" not in pay:
                    none += 1
                elif pay["space"] == FAR:
                    far += 1
                else:
                    stated += 1
        self.assertTrue(none > 50 and stated > 20 and far > 10, (none, stated, far))

    def test_the_link_wears_the_actor_and_the_rule_of_its_record_and_the_tag_of_its_part(self):
        recs = [(MOTHER, "CREATE-INFO", {"kind": "info_space"}), ("t0", "CREATE-ACTOR", {})]
        rows = [{"actor": "PC_RUNTIME", "action": a, "object": n, "rule_cited": "BOOT-INT"} for n, a, _p in recs]
        origin = [{"out": i + 1, "old": i + 1, "line": None, "changed": []} for i in range(2)]
        old = [dict(r, payload=p) if p else dict(r) for r, (_n, _a, p) in zip(rows, recs)]
        res = L.lift_rows(rows, origin, (), old, "T", declare_names=False, place_links=True)
        k = [i for i, m in enumerate(res.meta) if m["tag"] == L.PLACE_LINK_TAG]
        self.assertEqual(len(k), 1)
        r = res.rows[k[0]]
        self.assertEqual((r["actor"], r["action"], r["object"], r["rule_cited"], r["target"].value, r["target"].extra), ("PC_RUNTIME", "CREATE-RELATIONSHIP", "t0", "BOOT-INT", MOTHER, L.NEST))

    def test_the_switch_off_lays_none_and_the_gate_holds(self):
        recs = world(SEEDS[0])
        self.assertEqual(links_of(lift(recs, place_links=False)), {})
        self.assertEqual(links_of(lift(recs, declare_names=False, place_links=None)), {})          # the gate follows declare_names: the held world's and the measure's lifts take none
        self.assertTrue(links_of(lift(recs, declare_names=False, place_links=True)))


class TestTheOneReading(unittest.TestCase):
    def test_the_order_of_the_three(self):
        place = ("space", "space:dflt")
        self.assertEqual(L.place_reading(place, {"space": "a"}, {"space": "b"}, "m"), "a", "(1) the input's value first")
        self.assertEqual(L.place_reading(place, {}, {"space": "b"}, "m"), "space:dflt", "(1) else the input's default, before the payload's")
        self.assertEqual(L.place_reading(("space", None), {}, {"space": "b"}, "m"), "b", "(2) the payload's 'space'")
        self.assertEqual(L.place_reading(None, {"x": 1}, {"space": "b"}, "m"), "b", "(2) an operation with no place row: the payload's")
        self.assertEqual(L.place_reading(None, None, {}, "m"), "m", "(3) else the mother space")
        self.assertEqual(L.place_reading(("space", None), {"space": ""}, None, "m"), "m", "an empty value names no place")
        self.assertEqual(L.place_reading(None, None, None, None), None)

    def test_the_mother_space_is_read_as_the_old_law_reads_it(self):
        rows = [{"action": "CREATE-INFO", "object": "x", "payload": {"kind": "category_pack"}}, {"action": "CREATE-INFO", "object": "m1", "payload": {"kind": "info_space"}}, {"action": "CREATE-INFO", "object": "m2", "payload": {"kind": "info_space"}}]
        self.assertEqual(L.mother_space(rows), "m1")
        self.assertIsNone(L.mother_space(rows[:1]))
        self.assertEqual(L.mother_space(L._read_rows(PACK)), MOTHER)

    def test_the_measures_place_is_the_lifts_for_every_act(self):
        rng = random.Random(11)
        C._load()
        keep = dict(C.S)
        try:
            C.S["places"] = {"CREATE-ROLE": ("space", "space:dflt"), "CREATE-SPACE": ("parent", None), "GRANT": ("space", None)}
            C.S["mother"] = MOTHER
            for op in ("CREATE-ROLE", "CREATE-SPACE", "GRANT", "op:CREATE-ROLE"):
                row = C.S["places"][C.bare(op)]
                for _ in range(40):
                    params = dict(rng.sample([("space", rng.choice(["a", "", None, "s:x"])), ("parent", rng.choice(["p", None])), ("other", "o")], rng.randint(0, 3)))
                    got, why = C.place_of(op, params)
                    self.assertEqual(got, L.place_reading(row, params, None, MOTHER), (op, params))
                    self.assertEqual(why, "")
            self.assertEqual(C.place_of("CREATE-ROLE", {}), ("space:dflt", ""), "the definition's default stands first")
            self.assertEqual(C.place_of("GRANT", {}), (MOTHER, ""), "an act that names no place lies in the mother space")
            self.assertEqual(C.place_of("GRANT", {"space": "w1"}), ("w1", ""))
            self.assertEqual(C.place_of("CREATE-INFO", {}), (None, ""), "an operation with no place row lays no place")
            self.assertEqual(C.place_of("GRANT", {"space": 7})[0], None, "a value that is not one name is no place")
            self.assertTrue(C.place_of("GRANT", {"space": 7})[1])
        finally:
            C.S.clear()
            C.S.update(keep)

    def test_the_tool_reads_a_records_space_in_one_function_and_the_measure_calls_it(self):
        with open(TOOL, encoding="utf-8") as fh:
            check_one_reading_in_source(fh.read())
        with open(COMP, encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "place_of")
        calls = [n.func.attr for n in ast.walk(fn) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)]
        self.assertIn("place_reading", calls, "place_of calls the lift's one function")
        self.assertFalse([n for n in ast.walk(fn) if isinstance(n, ast.Constant) and n.value in ("space", "parent", "lies_in")], "place_of names no input and no key")


class TestTheRefusals(unittest.TestCase):
    def test_a_stated_space_that_no_row_bears_is_refused_by_name(self):
        recs = [(MOTHER, "CREATE-INFO", {"kind": "info_space"}), ("t0", "CREATE-VIEW", {"space": "nowhere-born"})]
        with self.assertRaises(L.LiftRefused) as cm:
            lift(recs)
        self.assertEqual(cm.exception.name, "place-not-a-thing")

    def test_a_thing_that_states_itself_and_a_cycle_are_refused_by_name(self):
        for recs, name in (([(MOTHER, "CREATE-INFO", {"kind": "info_space"}), ("t0", "CREATE-VIEW", {"space": "t0"})], "place-is-the-thing"),
                           ([(MOTHER, "CREATE-INFO", {"kind": "info_space"}), ("t0", "CREATE-VIEW", {"space": "t1"}), ("t1", "CREATE-VIEW", {"space": "t0"})], "place-cycle")):
            with self.assertRaises(L.LiftRefused) as cm:
                lift(recs)
            self.assertEqual(cm.exception.name, name)

    def test_a_founding_with_no_mother_space_lays_no_link(self):
        self.assertEqual(links_of(lift([("t0", "CREATE-VIEW", {}), ("t1", "CREATE-VIEW", {})])), {})

    def test_a_rule_whose_record_is_laid_as_a_draft_lies_where_its_record_places_it(self):          # RE-CUT ON PURPOSE by AWIG-SW6E BUILD 4A-3 (a), archi :13144: it read {} (a rule was no thing here); the old law states the place of EVERY record (authority.py space_of), so the draft the record is laid as lies in the mother space
        rows = [{"actor": "p", "action": "CREATE-INFO", "object": MOTHER}, {"actor": "p", "action": "draft-rule", "object": "R-1"}]
        origin = [{"out": 1, "old": 1, "line": None, "changed": []}, {"out": 2, "old": 2, "line": None, "changed": []}]
        old = [{"actor": "p", "action": "CREATE-INFO", "object": MOTHER, "payload": {"kind": "info_space"}}, {"actor": "p", "action": "CREATE-RULE", "object": "R-1"}]
        res = L.lift_rows(rows, origin, (), old, "T", declare_names=False, place_links=True)
        self.assertEqual(links_of(res), {"R-1": (MOTHER, 2)})


class TestThePlants(unittest.TestCase):
    def setUp(self):
        self.recs = next(r for r in (world(s) for s in SEEDS) if any(p.get("space") for _n, _a, p in r) and any(not p for n, _a, p in r if n != MOTHER))
        self.res = lift(self.recs)

    def drop(self, res, keep):
        out = L.Lifted()
        out.rows = [r for k, r in enumerate(res.rows) if keep(k, r, res.meta[k])]
        out.meta = [m for k, m in enumerate(res.meta) if keep(k, res.rows[k], m)]
        return out

    def test_the_unplanted_controls_are_green(self):
        check_every_founding_thing_has_its_link(self.recs, self.res)
        check_links_follow_the_reading(self.recs, self.res)
        check_links_only_of_records(self.recs, self.res)
        check_the_math(self.recs, self.res)
        with open(TOOL, encoding="utf-8") as fh:
            check_one_reading_in_source(fh.read())
        check_no_typed_line_for_a_founding_thing(["member\tROOT.every-thing\tobject\tdriver-a\t-\n", "link\tnesting-link\talice\troot\t-\n"], {"FILE-CREATE", "owner"})

    def test_plant_1_a_founding_thing_laid_with_no_place_link(self):
        gone = sorted(links_of(self.res))[0]
        bad = self.drop(self.res, lambda k, r, m: not (m["tag"] == L.PLACE_LINK_TAG and r["object"] == gone))
        with self.assertRaises(AssertionError):
            check_every_founding_thing_has_its_link(self.recs, bad)
        with self.assertRaises(AssertionError):
            check_the_math(self.recs, bad)

    def test_plant_2_a_place_typed_for_a_thing_whose_record_states_another(self):
        stated = next(nm for nm, _a, p in self.recs if p.get("space"))
        bad = L.Lifted()
        bad.rows = [dict(r, target=L.lf.Detailed(MOTHER if r["target"].value != MOTHER else FAR, L.NEST)) if (m["tag"] == L.PLACE_LINK_TAG and r["object"] == stated) else r for r, m in zip(self.res.rows, self.res.meta)]
        bad.meta = list(self.res.meta)
        with self.assertRaises(AssertionError):
            check_links_follow_the_reading(self.recs, bad)

    def test_plant_3_a_second_reading_of_a_records_space_beside_the_one(self):
        with open(TOOL, encoding="utf-8") as fh:
            src = fh.read()
        planted = src.replace("    for i, r in enumerate(rows):\n        o = origin[i][\"old\"]\n        if o is None or not (1 <= o <= len(old_rows)):\n            continue\n",
                              "    for i, r in enumerate(rows):\n        o = origin[i][\"old\"]\n        if o is None or not (1 <= o <= len(old_rows)):\n            continue\n        _typed = (old_rows[o - 1].get(\"payload\") or {}).get(PLACE_PAYLOAD_KEY)\n", 1)
        self.assertNotEqual(planted, src, "the plant found its place")
        with self.assertRaises(AssertionError):
            check_one_reading_in_source(planted)
        planted2 = src.replace("def mother_space(old_rows):", "def second(x):\n    return x.get(\"space\")\n\n\ndef mother_space(old_rows):", 1)
        with self.assertRaises(AssertionError):
            check_one_reading_in_source(planted2)

    def test_plant_4_a_member_line_of_the_roots_class_left_for_a_founding_thing(self):
        side = ["member\tROOT.every-thing\tobject\tdriver-a\t-\n", "member\tROOT.every-thing\tobject\tFILE-CREATE\t-\n"]
        with self.assertRaises(AssertionError):
            check_no_typed_line_for_a_founding_thing(side, {"FILE-CREATE"})
        with self.assertRaises(AssertionError):
            check_no_typed_line_for_a_founding_thing(["link\tnesting-link\towner\troot\t-\n"], {"owner"})

    def test_plant_6_a_founding_thing_with_two_place_links(self):
        check_one_link_each(self.res)          # the control: green on the real lift
        k = next(k for k, m in enumerate(self.res.meta) if m["tag"] == L.PLACE_LINK_TAG)
        bad = L.Lifted()
        bad.rows = list(self.res.rows) + [dict(self.res.rows[k])]
        bad.meta = list(self.res.meta) + [dict(self.res.meta[k])]
        with self.assertRaises(AssertionError):
            check_one_link_each(bad)

    def test_plant_7_a_made_name_from_an_empty_place_input(self):
        k = next(k for k, m in enumerate(self.res.meta) if m["tag"] == L.PLACE_LINK_TAG)
        bad = L.Lifted()
        bad.rows = [dict(r, target=L.lf.Detailed("", L.NEST)) if j == k else r for j, r in enumerate(self.res.rows)]
        bad.meta = list(self.res.meta)
        with self.assertRaises(AssertionError):
            check_links_follow_the_reading(self.recs, bad)          # an empty input gives the mother space by the one reading, never an empty name

    def test_plant_5_a_generators_own_name_given_a_place_link(self):
        bad = L.Lifted()
        bad.rows = list(self.res.rows) + [{"actor": sc.CREATOR, "action": "CREATE-RELATIONSHIP", "object": FAR, "target": L.lf.Detailed(MOTHER, L.NEST)}]
        bad.meta = list(self.res.meta) + [{"pre": None, "tag": L.PLACE_LINK_TAG}]
        with self.assertRaises(AssertionError):
            check_links_only_of_records(self.recs, bad)


class TestTheOpenSide(unittest.TestCase):
    """item (2) of the plan, RAISED to archi and not built (the typed lines reach the copy by born_in_candidate.py reading the KEPT side file; the generator cannot drop them without the side file made again and its freshness test turned): the pin below holds the counts as the generator writes them today"""

    def test_the_typed_lines_for_founding_things_are_counted_as_the_part_found_them(self):
        with open(SIDE, encoding="utf-8") as fh:
            mem, lnk = typed_lines_for_founding_things(fh.readlines(), founding_bare_names())
        self.assertEqual((len(mem), sorted(lnk)), (98, ["SYSTEM", "owner"]), "the day these leave the generator, this pin turns red: set it to (0, []) and the plant 4's check stands on the real file")


class TestTheRealCopy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = scratch()
        d = os.path.join(cls.tmp, "D")
        os.makedirs(d)
        shutil.copy(PACK, os.path.join(d, "pack-copy.json"))
        shutil.copy(HELD, os.path.join(d, "held-copy.jsonl"))
        shutil.copy(STREAM, os.path.join(d, "stream-copy.txt"))
        cls.run1 = os.path.join(cls.tmp, "run")
        args = ["--pack", d + "/pack-copy.json", "--held-world", d + "/held-copy.jsonl", "--obs-stream", d + "/stream-copy.txt", "--out", cls.run1] + FLAGS
        p = subprocess.run([sys.executable, "-I", os.path.join(TOOLS, "new_founding.py")] + args, cwd=REPO, capture_output=True, text=True)
        assert p.returncode in (0, 3), p.stderr[-2000:]
        cls.out = os.path.join(cls.run1, "actor-classes")
        lines, names = sc.read_copy(cls.out)
        cls.table = sc.copy_table(names, lines)
        cls.lines = lines
        rel = cls.table.id_of("CREATE-RELATIONSHIP")
        cls.links = []
        for k, ln in enumerate(lines, 1):
            if ln.split("\t")[0].split(" ")[1] != rel:
                continue
            row = lf.decode_line(ln, cls.table)[0]
            t = row.get("target")
            if isinstance(t, lf.Detailed) and t.extra == L.NEST:          # the word of a nesting link stands as itself in the lift's own folder
                cls.links.append((k, plain(row["object"]), t.value, plain(row.get("actor")), row.get("rule_cited")))
        with open(PACK, encoding="utf-8") as fh:
            doc = json.load(fh)
        cls.recs = [r for s in doc["steps"] for r in s["records"]]

    @staticmethod
    def norm(n):
        """the pack's spelling of a name as the copy's table spells it: a second birth of a name is written name#id, a role prefix is cut where no other birth holds the bare name (scenarios.copy_table): both cut here"""
        n = n.split("#")[0]
        for p in lf.KIND_PREFIXES:
            if n.startswith(p):
                return n[len(p):]
        return n

    def bears(self):
        return [self.norm(r["object"]) for r in self.recs if r["action"] not in ("CREATE-RULE", "GRANT") and isinstance(r.get("object"), str) and r["object"] != MOTHER]

    def test_one_link_into_the_mother_space_for_each_thing_that_a_record_bears(self):
        bears = collections.Counter(set(self.bears()))          # a thing that two records bear is one thing: one link
        into = collections.Counter(self.norm(o) for _k, o, space, _a, _r in self.links if self.norm(space) == self.norm(MOTHER) and self.norm(o) in bears)
        self.assertEqual(into, bears, "each thing a record bears has its link into the mother space, and one only")
        self.assertEqual(sum(bears.values()), 176)
        self.assertFalse([1 for _k, o, sp, _a, _r in self.links if self.norm(o) == self.norm(MOTHER) and self.norm(sp) == self.norm(MOTHER)], "the mother space lies in no space (two identical ends)")

    def test_every_link_stands_after_the_birth_of_its_thing_and_of_the_mother(self):
        pos = self.table.births
        for k, o, space, _a, _r in self.links:
            if self.norm(space) == self.norm(MOTHER) and self.norm(o) in set(self.bears()):
                self.assertLess(pos[o], k, o)
                self.assertLess(pos[space], k, o)

    def test_each_thing_reaches_the_mother_space_by_its_own_link(self):
        up = collections.defaultdict(set)
        for _k, o, space, _a, _r in self.links:
            up[self.norm(o)].add(self.norm(space))
        mother, lost = self.norm(MOTHER), []
        for o in self.bears():
            seen, todo, ok = set(), [o], False
            while todo and not ok:
                x = todo.pop()
                if x == mother:
                    ok = True
                elif x not in seen:
                    seen.add(x)
                    todo += sorted(up.get(x, ()))
            if not ok:
                lost.append(o)
        self.assertEqual(lost, [], "no thing a record bears is held by no space")

    def test_the_link_wears_the_actor_and_the_rule_of_its_record(self):
        by = {}
        for r in self.recs:
            if r["action"] not in ("CREATE-RULE", "GRANT") and isinstance(r.get("object"), str):
                by.setdefault(self.norm(r["object"]), r)
        seen = 0
        for _k, o, space, actor, rule in self.links:
            if self.norm(space) != self.norm(MOTHER) or self.norm(o) not in by:
                continue          # a link of the table's own (a kind link, a rule's scope): not a link of this part
            seen += 1
            rec = by[self.norm(o)]
            self.assertEqual((self.norm(actor), rule), (self.norm(rec["actor"]), rec.get("rule_cited")), o)
        self.assertGreater(seen, 150)


class TestTheFence(unittest.TestCase):
    def test_the_suite_line_stands_once_and_the_binding_literal_is_in_this_module(self):
        with open(os.path.join(HERE, "suite_classes.py"), encoding="utf-8") as fh:
            text = fh.read()
        name = os.path.basename(__file__)[:-3]
        self.assertEqual(len(re.findall(r'"%s":' % re.escape(name), text)), 1)
        with open(__file__, encoding="utf-8") as fh:
            self.assertIn("tools/refound/lift.py", fh.read())

    def test_the_tool_holds_no_typed_space_name(self):
        with open(TOOL, encoding="utf-8") as fh:
            src = fh.read()
        i = src.index("AWIG-SW6E PART PL-1: THE PLACE OF EVERY THING")
        j = src.index("class Lifted(object):")
        self.assertNotIn("space:root", re.sub(r"#.*", "", src[i:j]).replace('"""', ""), "the mother space is read from the records, never typed")


if __name__ == "__main__":
    unittest.main()
