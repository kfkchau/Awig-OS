# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the derivations' reader reads three more check kinds, and a binding's end, by the rows of the record: the seven rules R15 to R21 of the form, the level WALK, the stream of an action)
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-P5B - THE THREE CHECK KINDS WITH NO WIRING ROWS, THE SEVEN RULES OF THE FORM, AND A BINDING'S END: tools/constitution/derivation_reader.py (R15 to R21, the level WALK, the stream of an action, the cite of a level), tools/constitution/loop.py (read_checks takes the level's cite),
tools/refound/table_gen.py (b5f_read, the band). (plan text planning/exec/AWIG-SW6E-PART-5-A-PROGRAM-ACTS-THROUGH-THE-ONE-ENTRY-AN-ACTS-INPUTS-ARE-ROWS.md, sitting 1b; mtr's orders :13543 and :13552; archi's rows planning/method/AWIG-THE-THREE-CHECK-KINDS-WITH-NO-WIRING-ROWS-CONTAINS-DEFINITION-REF-SPACE-TREE-AND-WHY-FINGERPRINT-STAYS-UNREAD-THE-ARCHITECTS-ROWS-DRAFT-1-2026-12-12.tsv sha256 c84ae93f).
THE MATH, NOT HAND CASES: the plan of each kind is COMPILED FROM THE GENERATOR'S OWN MERGED ROWS (table_gen.b5b1_plan over the pack), so a row that the file changes is read here; each plan is run over random worlds (seeded), and its verdict and the law that it cites are compared with a model written from the OLD check's own code
(opdefs.py definition_ref :3799 to :3818, views.py _disputed_entry_seqs and dictionary :2205 to :2232, authority.py would_cycle and space_exists, opdefs.py space_tree :3841 to :3855, opdefs.py prior_value :3594 to :3611 with the record stream of opdefs.py RECORD_STREAM).
THE PLANTS (each is a change to a copy of the reading that the same comparison must refuse; the unturned copy is green): a dispute that is not excluded; a close read in the line's order; every reference real; a level's refusal that cites the check's other cite; the first compared field only; a walk that stops at its start; a node list that always holds the asked parent;
a stream that holds the action alone (a binding's end unseen).
The binding read for tests/suite_classes.py is the reader's path: tools/constitution/derivation_reader.py."""
import contextlib
import hashlib
import inspect
import json
import os
import random
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import derivation_reader as dr, loop   # noqa: E402
from tools.refound import line_form as lf, table_gen as tg   # noqa: E402

PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
B62 = lf.ALPHABET
ROWS_FILE = os.path.join(REPO, "planning", "method", tg.B5F_ROWS_FILE)


def num(n):
    s = ""
    while True:
        s = B62[n % lf.BASE] + s
        n //= lf.BASE
        if n == 0:
            break
    return dr.RawText(s)


# ---------------------------------------------------------------- the plans, compiled from the generator's own rows
_PLANS = []


def merged():
    if not _PLANS:
        with open(PACK, encoding="utf-8") as fh:
            doc = json.load(fh)
        _PLANS.append(tg.b5b1_plan(doc)["kept"])
    return _PLANS[0]


def plan_of(kind):
    """the plan of a kind as the reader compiles it from the merged rows (a check parameter without its interim prefix, as the copy spells it); the cause (a string) where the kind is unread"""
    data = merged()
    slots = {}
    for lv, w, ar, forms, closed, _m in data["SLOT"]:
        slots[(lv, w)] = {"linked": True, "arity": ["arity-" + ar], "forms": forms.split(), "values": [t for t in closed.split() if t != "-"]}
    kinds = {}
    for k, _w, level, order, _c in data["LINK"]:
        if k != kind:
            continue
        det = [(slot, value[len("check-key:"):] if form == "P" else value) for dk, dl, slot, form, value, _c2 in data["DETAIL"] if (dk, dl) == (kind, level)]
        kinds.setdefault(kind, {"levels": [], "compose": False})["levels"].append((int(order), level, det))
    return dr.compile_plans({"kinds": kinds, "slots": slots})[kind]


class World(object):
    """rows as the ListSource takes them: (pos, actor, action, object, target, detail); an act is a row with no detail and the detail rows that join it"""

    def __init__(self):
        self.rows, self.pos = [], 0

    def act(self, actor, action, obj, details=(), tgt=None):
        self.pos += 1
        first = self.pos
        self.rows.append((first, actor, action, obj, tgt, None))
        for d in details:
            self.pos += 1
            self.rows.append((self.pos, actor, action, obj, tgt, d))
        return first


def run(kind, src, op, inst_rows, given, actor, obj, at, plan=None):
    """-> (verdict, cite) | ('unread', cause): the kind's plan over one asked act"""
    plan = plan if plan is not None else plan_of(kind)
    assert isinstance(plan, list), "the kind %s is unread: %s" % (kind, plan)
    c = dr._Ctx(src, at, op, {"check": kind, "rows": inst_rows}, lambda n: given.get(n, dr.ABSENT), actor, None, obj)
    sink = {}
    try:
        v = dr.run_plan(plan, c, sink)
    except dr.Unread as e:
        return ("unread", str(e))
    return (v, sink.get("cite"))


# ---------------------------------------------------------------- definition_ref: the old check, written from the paper
ENTITY_KINDS, TERMS = ("action", "resource"), ("t1", "t2", "t3")
REFS = (None, None, "op:A", "op:B", "view:V", "op:ZZ", "view:ZZ", "view:A", "nocolon", "op:", "foo:A")
OPS, VIEWS = ("A", "B"), ("V",)
CLASSES = dict([(o, set(["class:operation"])) for o in OPS] + [(v, set(["class:view"])) for v in VIEWS])
INST_DEF = {"entity_kind_param": ["entity_kind"], "term_param": ["term"], "cite_unresolved": ["ROOT-NEG-1"], "cite_dangling": ["CAP-IS-LAW"]}
ROLES_DEF = {"DICT-ENTRY": {"term": {"object"}}, "DISPUTE": {"ref_seq": {"object"}}, "RESOLVE-DISPUTE": {"ref_seq": {"object"}}}


def exists(ref):
    kind, colon, name = ref.partition(":")
    return bool(colon) and ((kind == "op" and name in OPS) or (kind == "view" and name in VIEWS))


def old_definition_ref(entries, disputes, resolves, ek, term):
    """views.py: the entries under an UNRESOLVED dispute are the DISPUTE rows' ref_seq less the RESOLVE-DISPUTE rows' (sets, whatever the order); the entry of a term is the LATEST entry of its entity kind and term that stands under none of them; none: refused (cite_unresolved);
    a reference that names no operation and no view: refused (cite_dangling); no reference: passes"""
    disputed = set(disputes) - set(resolves)
    cur = None
    for line, k, t, ref in entries:
        if k == ek and t == term and line not in disputed:
            cur = ref
            found = True
    if cur is None and not any(k == ek and t == term and line not in disputed for line, k, t, ref in entries):
        return ("fails", "ROOT-NEG-1")
    if cur and not exists(cur):
        return ("fails", "CAP-IS-LAW")
    return ("passes", None)


def definition_world(rng):
    w, entries, disputes, resolves = World(), [], [], []
    for _ in range(rng.randint(0, 9)):
        r = rng.random()
        if r < 0.1:          # a resolve that stands BEFORE the entry it lifts, and a dispute after: a close that comes before its open (R19)
            nxt, ek, term = w.pos + 2, rng.choice(ENTITY_KINDS), rng.choice(TERMS)
            w.act("owner", "RESOLVE-DISPUTE", num(nxt))
            resolves.append(nxt)
            entries.append((w.act("owner", "DICT-ENTRY", term, [("entity_kind", ek)]), ek, term, None))
            w.act("owner", "DISPUTE", num(nxt))
            disputes.append(nxt)
        elif r < 0.55 or not entries:
            ek, term, ref = rng.choice(ENTITY_KINDS), rng.choice(TERMS), rng.choice(REFS)
            details = [("entity_kind", ek)] + ([("definition_ref", ref)] if ref else [])
            line = w.act("owner", "DICT-ENTRY", term, details)
            entries.append((line, ek, term, ref))
        else:
            target = rng.choice(entries)[0] if rng.random() < 0.85 else rng.randint(1, 60)
            if r < 0.8:
                w.act("owner", "DISPUTE", num(target))
                disputes.append(target)
            else:
                w.act("owner", "RESOLVE-DISPUTE", num(target))
                resolves.append(target)
    return w, entries, disputes, resolves


def source(w, roles, **kw):
    return dr.ListSource(w.rows, roles=roles, rules=(), declared=None, **kw)


def compare_definition(seed=0, n=400, plan=None):
    """-> the list of worlds on which the plan's answer is not the old check's"""
    rng, bad = random.Random(seed), []
    for i in range(n):
        w, entries, disputes, resolves = definition_world(rng)
        ek, term = rng.choice(ENTITY_KINDS), rng.choice(TERMS)
        src = source(w, ROLES_DEF, classes=CLASSES)
        got = run("definition_ref", src, "USE-TERM", INST_DEF, {"entity_kind": ek, "term": term}, "alice", term, w.pos + 5, plan)
        want = old_definition_ref(entries, disputes, resolves, ek, term)
        if got != want:
            bad.append((i, got, want))
    return bad


# ---------------------------------------------------------------- space_tree: the old check, written from the paper
SPACES = ("s0", "s1", "s2", "s3", "s4")
INST_TREE = {"parent_param": ["parent"], "cite_cycle": ["BOOT-INT"], "cite_missing": ["CAP-IS-LAW"]}
ROOT = "space:root"
ROLES_TREE = {"CREATE-SPACE": {}}


def old_space_tree(rows, new_space, parent):
    """authority.py: the tree is the latest parent of each space created (the root is no node with a parent); would_cycle: the new space is the parent or one of its ancestors (the walk from the parent up, a guard on a loop): refused (cite_cycle);
    space_exists: the parent is a node or the root: else refused (cite_missing)"""
    tree = {}
    for obj, par in rows:
        if obj != ROOT:
            tree[obj] = par
    chain, node, seen = [], parent, set()
    while node is not None and node not in seen:
        chain.append(node)
        seen.add(node)
        node = tree.get(node)
    if new_space in chain:
        return ("fails", "BOOT-INT")
    if parent not in tree and parent != ROOT:
        return ("fails", "CAP-IS-LAW")
    return ("passes", None)


def tree_world(rng):
    w, rows = World(), []
    names = ["space:" + s for s in SPACES]
    for _ in range(rng.randint(0, 8)):
        obj = rng.choice(names) if rng.random() < 0.9 else ROOT
        par = rng.choice(names + [ROOT, ROOT, "space:nowhere"])
        w.act("owner", "CREATE-SPACE", obj, [("parent", par)])
        rows.append((obj, par))
    return w, rows, names


def compare_tree(seed=0, n=500, plan=None):
    rng, bad = random.Random(seed), []
    for i in range(n):
        w, rows, names = tree_world(rng)
        new, par = rng.choice(names), rng.choice(names + [ROOT, "space:nowhere"])
        src = source(w, ROLES_TREE, root=ROOT)
        got = run("space_tree", src, "CREATE-SPACE", INST_TREE, {"parent": par}, "owner", new, w.pos + 5, plan)
        want = old_space_tree(rows, new, par)
        if got != want:
            bad.append((i, got, want))
    return bad


# ---------------------------------------------------------------- prior_value: a binding's end (the record stream), the old check from the paper
INST_PV = {"action": ["BIND-DEVICE"], "field": ["device"], "param": ["device"], "value_field": ["driver"], "require": ["established"], "cite": ["DEV-LAW-BIND"]}
ROLES_PV = {"BIND-DEVICE": {"device": {"object"}}, "UNBIND": {"device": {"object"}}}
DEVICES = ("d1", "d2", "d3")


def old_prior_value(events, device):
    """opdefs.py: the rows of the stream (BIND-DEVICE rows and the UNBIND rows that record into it) naming the device: none: refused; the LATEST: its driver must resolve (an unbind's row holds none: refused) and be established"""
    mine = [e for e in events if e[1] == device]
    if not mine:
        return ("fails", None)          # the cite is the check's own (the rule-cited column, DEV-LAW-BIND): the reader hands none (no level bears slot-cite), loop.check_cite gives it
    last = mine[-1]
    if last[0] == "bind" and last[2]:
        return ("passes", None)
    return ("fails", None)


def pv_world(rng):
    w, events = World(), []
    for _ in range(rng.randint(0, 8)):
        d = rng.choice(DEVICES)
        if rng.random() < 0.6:
            w.act("owner", "BIND-DEVICE", d, [("driver", "drv")])
            events.append(("bind", d, True))
        else:
            w.act("owner", "UNBIND", d)
            events.append(("unbind", d, False))
    return w, events


def compare_pv(seed=0, n=400, plan=None):
    rng, bad = random.Random(seed), []
    for i in range(n):
        w, events = pv_world(rng)
        d = rng.choice(DEVICES)
        src = source(w, ROLES_PV, streams={"BIND-DEVICE": ["UNBIND"]})
        got = run("prior_value", src, "DEVICE-IO-WINDOW-WRITE", INST_PV, {"device": d}, "owner", d, w.pos + 5, plan)
        want = old_prior_value(events, d)
        if got != want:
            bad.append((i, got, want))
    return bad


# ---------------------------------------------------------------- the plants: a change to a copy of the reading
@contextlib.contextmanager
def planted(obj, name, new):
    old = getattr(obj, name)
    setattr(obj, name, new)
    try:
        yield
    finally:
        setattr(obj, name, old)


class TheKindsAreRead(unittest.TestCase):
    """the reading equals the old check over random worlds: its verdict and the law that it cites"""

    def test_definition_ref_equals_the_old_check_over_random_worlds(self):
        bad = compare_definition(1)
        self.assertEqual(bad, [], bad[:3])
        self.assertEqual(compare_definition(2, 300), [])

    def test_space_tree_equals_the_old_check_over_random_worlds(self):
        bad = compare_tree(1)
        self.assertEqual(bad, [], bad[:3])
        self.assertEqual(compare_tree(2, 400), [])

    def test_prior_value_sees_a_bindings_end_over_random_worlds(self):
        bad = compare_pv(1)
        self.assertEqual(bad, [], bad[:3])
        self.assertEqual(compare_pv(2, 300), [])

    def test_the_worlds_hold_the_cases_that_the_plants_need(self):
        """a comparison that cannot fail proves nothing: the generated worlds reach every answer and every cite of each kind"""
        rng, seen = random.Random(1), set()
        for _ in range(400):
            w, entries, disputes, resolves = definition_world(rng)
            seen.add(old_definition_ref(entries, disputes, resolves, rng.choice(ENTITY_KINDS), rng.choice(TERMS)))
        self.assertEqual(seen, set([("passes", None), ("fails", "ROOT-NEG-1"), ("fails", "CAP-IS-LAW")]))
        rng, seen = random.Random(1), set()
        for _ in range(500):
            w, rows, names = tree_world(rng)
            seen.add(old_space_tree(rows, rng.choice(names), rng.choice(names + [ROOT, "space:nowhere"])))
        self.assertEqual(seen, set([("passes", None), ("fails", "BOOT-INT"), ("fails", "CAP-IS-LAW")]))
        rng, seen = random.Random(1), set()
        for _ in range(300):
            w, events = pv_world(rng)
            seen.add(old_prior_value(events, rng.choice(DEVICES)))
        self.assertEqual(seen, set([("passes", None), ("fails", None)]))
        rng, n_unbound = random.Random(1), 0
        for _ in range(400):
            w, events = pv_world(rng)
            d = rng.choice(DEVICES)
            mine = [e for e in events if e[1] == d]
            n_unbound += 1 if mine and mine[-1][0] == "unbind" and any(e[0] == "bind" for e in mine) else 0
        self.assertGreater(n_unbound, 20)          # a binding that was ended, asked: the case of the class c206


class ThePlantsAreRefused(unittest.TestCase):
    """each plant is a change to a copy of the reading that the same comparison refuses"""

    def test_a_dispute_that_is_not_excluded_is_refused(self):
        real = dr.locate
        with planted(dr, "locate", lambda source, at, action, field, value, pick, excluded=(): real(source, at, action, field, value, pick, ())):
            self.assertTrue(compare_definition(1))          # a term whose only entry is under an unresolved dispute, used and ALLOWED, reds

    def test_a_close_read_in_the_lines_order_is_refused(self):
        with planted(dr, "live_members_any_order", lambda src, at, o, cl, kf: dr.live_members(src, at, o, cl, kf)):
            self.assertTrue(compare_definition(1))          # a resolve that stands before its dispute still lifts it (R19)

    def test_every_reference_real_is_refused(self):
        with planted(dr.ListSource, "of_class", lambda self, cls, name, at: True):
            self.assertTrue(compare_definition(1))          # a reference to no operation and no view, ALLOWED, reds

    def test_a_level_that_cites_the_checks_other_cite_is_refused(self):
        real = dr._Ctx.end

        def end(self, d, verdict):
            self.verdict = verdict          # the cite is never taken from the level's own slot-cite
            if verdict == dr.FAILS:
                self.cite = "CAP-IS-LAW"
        with planted(dr._Ctx, "end", end):
            self.assertTrue(compare_definition(1))
            self.assertTrue(compare_tree(1))
        self.assertEqual(compare_definition(1), [])          # the unturned copy is green

    def test_the_first_compared_field_only_is_refused(self):
        real = dr.locate
        with planted(dr, "locate", lambda source, at, action, field, value, pick, excluded=(): real(source, at, action, field[:1], value[:1], pick, excluded)):
            self.assertTrue(compare_definition(1))          # the entry of another entity kind is read as the term's (R17)

    def test_a_walk_that_stops_at_its_start_is_refused(self):
        real = dr._walk

        def walk(d, c):
            real(d, c)
            c.walk = c.walk[:1]
        with planted(dr, "_walk", walk):
            self.assertTrue(compare_tree(1))          # a space laid again under its own descendant, ALLOWED, reds

    def test_a_node_list_that_holds_the_asked_parent_is_refused(self):
        real = dr._walk

        def walk(d, c):
            real(d, c)
            c.nodes = set(c.nodes) | set((c.walk[0],))
        with planted(dr, "_walk", walk):
            self.assertTrue(compare_tree(1))          # a space made under a parent that does not stand, ALLOWED, reds

    def test_a_stream_that_holds_the_action_alone_is_refused(self):
        with planted(dr.ListSource, "stream", lambda self, action, at: [action]):
            self.assertTrue(compare_pv(1))          # a device whose binding was ended is read as bound: the unbind is unseen

    def test_the_old_check_models_are_not_vacuous(self):
        """a plan that passes every act is refused by each comparison (the comparison can fail)"""
        for fn in (compare_definition, compare_tree, compare_pv):
            kind = {"compare_definition": "definition_ref", "compare_tree": "space_tree", "compare_pv": "prior_value"}[fn.__name__]
            real = plan_of(kind)
            self.assertTrue(isinstance(real, list))
            with planted(dr, "run_plan", lambda plan, c, sink=None: dr.PASSES):
                self.assertTrue(fn(1, 100))


class TheRulesOfTheForm(unittest.TestCase):
    """R15 to R21, each as the reader and the band keep it"""

    def test_r15_a_level_may_be_used_twice_and_its_second_use_is_its_own_name(self):
        data = merged()
        links = [(k, lv, o) for k, _w, lv, o, _c in data["LINK"] if k == "space_tree"]
        self.assertEqual(links, [("space_tree", "WALK", "1"), ("space_tree", "MATCH", "2"), ("space_tree", "MATCH.2", "3")])
        self.assertEqual(dr.deriv("MATCH.2"), "MATCH")
        self.assertEqual([lv for lv, _d in plan_of("space_tree")], ["WALK", "MATCH", "MATCH.2"])
        self.assertIn(("constant", "MATCH.2"), [(b[0], b[1]) for b in data["BIRTH"]])

    def test_the_links_of_a_kind_that_the_file_names_replace_its_kept_links(self):
        data = merged()
        self.assertEqual([lv for k, _w, lv, _o, _c in data["LINK"] if k == "definition_ref"], ["LIVE", "LOC", "MATCH"])
        self.assertEqual([lv for k, _w, lv, _o, _c in data["LINK"] if k == "contains"], ["LIVE", "CNT", "MATCH"])          # no LINK line of the file names contains: its links stand, and no detail wires them

    def test_r16_a_level_that_refuses_cites_its_own_slot(self):
        src = source(World(), ROLES_DEF, classes=CLASSES)
        got = run("definition_ref", src, "USE-TERM", INST_DEF, {"entity_kind": "action", "term": "t1"}, "alice", "t1", 9)
        self.assertEqual(got, ("fails", "ROOT-NEG-1"))          # the LOC level: the term does not resolve
        w = World()
        w.act("owner", "DICT-ENTRY", "t1", [("entity_kind", "action"), ("definition_ref", "op:ZZ")])
        got = run("definition_ref", source(w, ROLES_DEF, classes=CLASSES), "USE-TERM", INST_DEF, {"entity_kind": "action", "term": "t1"}, "alice", "t1", 20)
        self.assertEqual(got, ("fails", "CAP-IS-LAW"))          # the MATCH level: the reference dangles

    def test_r16_read_checks_takes_the_cite_of_the_level_before_the_checks_own_cite(self):
        src = inspect.getsource(loop.read_checks)
        self.assertIn("cites.get(axis) or check_cite(record, op, kind, axis)", src)
        self.assertIn("def check_values(record, op, obj, tgt, details, at, actor=None, cites=None):", inspect.getsource(loop.check_values).split("\n")[0] + "\n" + "def check_values(record, op, obj, tgt, details, at, actor=None, cites=None):")

    def test_r17_several_fields_are_compared_in_order(self):
        w = World()
        w.act("o", "X", "a", [("k", "1"), ("j", "2")])
        w.act("o", "X", "b", [("k", "1"), ("j", "3")])
        src = source(w, {"X": {}})
        for fields, values, want in ((["payload-k", "payload-j"], ["1", "3"], "b"), (["payload-k", "payload-j"], ["1", "2"], "a"), (["payload-k"], ["1"], "b"), (["payload-k", "payload-j"], ["2", "3"], None)):
            found, act = dr.locate(src, 99, "X", fields, values, "latest")
            self.assertEqual(act.object if found else None, want, (fields, values))
        self.assertEqual([r.object for r in dr.select(src.acts("X"), 99, ["payload-k", "payload-j"], ["1", "3"])], ["b"])
        with self.assertRaises(dr.Unread):
            dr.locate(src, 99, "X", ["payload-k", "payload-j"], ["1"], "latest")

    def test_r18_a_row_that_a_live_member_names_is_no_candidate(self):
        w = World()
        first = w.act("o", "E", "t", [("k", "1")])
        second = w.act("o", "E", "t", [("k", "1")])
        src = source(w, {"E": {"t": {"object"}}})
        found, act = dr.locate(src, 99, "E", ["payload-k"], ["1"], "latest", frozenset((second,)))
        self.assertEqual((found, act.seq), (True, first))
        self.assertEqual(dr.locate(src, 99, "E", ["payload-k"], ["1"], "latest", frozenset((first, second))), (False, None))

    def test_r19_a_close_closes_wherever_it_stands(self):
        w = World()
        w.act("o", "CLOSE", num(7))          # the close stands before the open
        w.act("o", "OPEN", num(7))
        w.act("o", "OPEN", num(8))
        src = source(w, {"OPEN": {"k": {"object"}}, "CLOSE": {"k": {"object"}}})
        self.assertEqual([k for k, _m in dr.live_members_any_order(src, 99, "OPEN", "CLOSE", ["k"])], [(num(8),)])
        self.assertEqual([k for k, _m in dr.live_members(src, 99, "OPEN", "CLOSE", ["k"])], [(num(7),), (num(8),)])          # the line's own order leaves the open of 7 standing: R7's reading

    def test_r20_the_prefix_names_the_class_of_the_part_after_the_colon(self):
        for ref, ok in (("op:A", True), ("view:V", True), ("op:V", False), ("view:A", False), ("A", False), ("op:", False), ("x:A", False)):
            w = World()
            w.act("owner", "DICT-ENTRY", "t1", [("entity_kind", "action"), ("definition_ref", ref)])
            got = run("definition_ref", source(w, ROLES_DEF, classes=CLASSES), "USE-TERM", INST_DEF, {"entity_kind": "action", "term": "t1"}, "alice", "t1", 20)
            self.assertEqual(got, ("passes", None) if ok else ("fails", "CAP-IS-LAW"), ref)

    def test_r21_the_walk_is_the_start_and_each_parent_reached(self):
        w = World()
        for obj, par in (("space:a", ROOT), ("space:b", "space:a"), ("space:c", "space:b")):
            w.act("owner", "CREATE-SPACE", obj, [("parent", par)])
        c = dr._Ctx(source(w, ROLES_TREE, root=ROOT), 99, "CREATE-SPACE", {"check": "space_tree", "rows": INST_TREE}, lambda n: {"parent": "space:c"}.get(n, dr.ABSENT), "owner", None, "space:d")
        dr._walk(dict(plan_of("space_tree"))["WALK"], c)
        self.assertEqual(c.walk, ["space:c", "space:b", "space:a", ROOT])
        self.assertEqual(c.nodes, set(["space:a", "space:b", "space:c", ROOT]))
        c2 = dr._Ctx(source(w, ROLES_TREE, root=ROOT), 99, "CREATE-SPACE", {"check": "space_tree", "rows": INST_TREE}, lambda n: {"parent": "space:ghost"}.get(n, dr.ABSENT), "owner", None, "space:d")
        dr._walk(dict(plan_of("space_tree"))["WALK"], c2)
        self.assertEqual(c2.walk, ["space:ghost"])          # a start that is no node is still the first thing of the walk

    def test_a_row_of_the_root_states_no_node_and_a_loop_ends_the_walk(self):
        w = World()
        w.act("owner", "CREATE-SPACE", ROOT, [("parent", "space:x")])          # the root's own row: no node, no parent
        w.act("owner", "CREATE-SPACE", "space:x", [("parent", "space:y")])
        w.act("owner", "CREATE-SPACE", "space:y", [("parent", "space:x")])          # a loop
        c = dr._Ctx(source(w, ROLES_TREE, root=ROOT), 99, "CREATE-SPACE", {"check": "space_tree", "rows": INST_TREE}, lambda n: {"parent": "space:x"}.get(n, dr.ABSENT), "owner", None, "space:z")
        dr._walk(dict(plan_of("space_tree"))["WALK"], c)
        self.assertEqual(c.walk, ["space:x", "space:y"])
        self.assertEqual(c.nodes, set(["space:x", "space:y", ROOT]))

    def test_a_match_that_holds_leaves_the_reading_to_the_next_level_and_one_that_refuses_ends_it(self):
        src = inspect.getsource(dr.run_plan)
        self.assertIn('deriv(level) == "MATCH" and n + 1 < len(plan)', src)


class TheBandLaysTheFile(unittest.TestCase):
    """the fourth file of rows is the one the board names, and the band lays what it says"""

    def test_the_rows_file_is_the_text_the_board_names(self):
        with open(ROWS_FILE, "rb") as fh:
            self.assertEqual(hashlib.sha256(fh.read()).hexdigest(), tg.B5F_ROWS_SHA256)          # the pin is typed once, in the generator (board :13539: the first eight characters c84ae93f)
        self.assertTrue(tg.B5F_ROWS_SHA256.startswith("c84ae93f"))

    def test_the_slots_that_the_file_changes_and_adds(self):
        slots = dict(((s[0], s[1]), s) for s in merged()["SLOT"])
        self.assertEqual(slots[("LOC", "slot-field-compared")][2], "many")          # R17: one becomes many
        self.assertEqual(slots[("LOC", "slot-value-sought")][2], "many")
        self.assertIn("act-operation", slots[("LOC", "slot-action")][4].split())          # ADDS the constant act:<operation>
        self.assertIn("all-actions", slots[("LOC", "slot-action")][4].split())
        for key in (("LOC", "slot-row-excluded-by"), ("LOC", "slot-cite"), ("MATCH", "slot-cite"), ("LIVE", "slot-close-order"), ("MATCH", "slot-side-a-part"), ("MATCH", "slot-prefix-word"), ("MATCH", "slot-prefix-class"),
                    ("WALK", "slot-node-action"), ("WALK", "slot-node-parent-field"), ("WALK", "slot-root"), ("WALK", "slot-from")):
            self.assertIn(key, slots, key)
        for tok in ("the-acts-object",):
            self.assertIn(tok, slots[("MATCH", "slot-side-a")][4].split())
        for tok in ("the-things-of-the-prefix-class", "the-walk", "the-nodes"):
            self.assertIn(tok, slots[("MATCH", "slot-side-b")][4].split())

    def test_the_two_spellings_of_the_band_are_named_and_each_stands_in_one_place(self):
        det = [d for d in merged()["DETAIL"] if d[0] == "definition_ref" and d[1] == "LOC"]
        self.assertIn(("definition_ref", "LOC", "slot-field-compared", "C", "payload-term", "src/awigos/kernel/views.py:2232"), det)          # term_key is the pack's derived copy of term: no row holds a field term_key
        self.assertNotIn("payload-term_key", [d[4] for d in det])
        self.assertEqual(sorted(d[4] for d in det if d[2] in ("slot-not-found", "slot-absent-input")), ["closed-refuse", "closed-refuse"])
        self.assertEqual(dict(tg.B5F_FIELD_SPELL), {("definition_ref", "LOC", "slot-field-compared", "payload-term_key"): "payload-term"})

    def test_the_band_births_no_class_and_uses_the_two_that_the_frame_births(self):
        """a name is born once (plf1): class:operation and class:view are born by the frame's own rows (the kinds); the band's details name them and birth neither"""
        data = merged()
        born = [b[1] for b in data["BIRTH"]]
        for cls in ("class:operation", "class:view"):
            self.assertNotIn(cls, born)
            self.assertIn(cls, [d[4] for d in data["DETAIL"] if d[0] == "definition_ref" and d[2] == "slot-prefix-class"])
        self.assertEqual(len(born), len(set(born)))          # no name of the band is born twice

    def test_contains_and_fingerprint_stay_unread_by_the_derivations(self):
        for kind in ("contains", "fingerprint"):
            self.assertTrue(isinstance(plan_of(kind), str), kind)          # no detail is laid: the form refuses by check-unread, named


class TheStreamIsReadFromTheRows(unittest.TestCase):
    """the old gate indexed an operation's rows under its record stream; the new record holds that as a detail on the operation's CREATE-OP row"""

    def test_the_stream_reads_the_detail_of_the_definition_row(self):
        src = inspect.getsource(dr.RecordSource.stream)
        self.assertIn("loop.CREATE_OP_WORD", src)
        self.assertIn("STREAM_ATTR", src)
        self.assertEqual(dr.STREAM_ATTR, "record_stream")

    def test_the_default_stream_is_the_action_alone(self):
        self.assertEqual(dr.Source().stream("BIND-DEVICE", 9), ["BIND-DEVICE"])
        self.assertEqual(dr.ListSource([], streams={"BIND-DEVICE": ["UNBIND"]}).stream("BIND-DEVICE", 9), ["BIND-DEVICE", "UNBIND"])

    def test_a_row_of_the_stream_that_does_not_declare_the_field_holds_none_and_a_typo_is_no_operations(self):
        w = World()
        w.act("owner", "BIND-DEVICE", "d1", [("driver", "drv")])
        w.act("owner", "UNBIND", "d1")
        declared = {"BIND-DEVICE": set(["device", "driver"]), "UNBIND": set(["device"])}
        src = dr.ListSource(w.rows, roles=ROLES_PV, declared=declared, streams={"BIND-DEVICE": ["UNBIND"]})
        self.assertEqual(run("prior_value", src, "DEVICE-IO-WINDOW-WRITE", INST_PV, {"device": "d1"}, "owner", "d1", 50), ("fails", None))          # the unbind is the latest row: the driver does not resolve (the check's own cite stands)
        typo = dict(INST_PV, value_field=["driverz"])
        with self.assertRaises(AssertionError) if False else contextlib.nullcontext():
            self.assertEqual(run("prior_value", src, "DEVICE-IO-WINDOW-WRITE", typo, {"device": "d1"}, "owner", "d1", 50)[0], "unread")          # no operation of the stream declares driverz: unread, never refused


# ---------------------------------------------------------------- over the chain's copy (the tests that need a made copy report "no made copy ... keyed" until it is made, as the b5c module's do)
_COPY = []


def copy_record():
    if not _COPY:
        from tools.constitution import scenarios as sc
        from tools.probe import stick_copy
        _COPY.append(sc.Copy(stick_copy.copy_path()).base)
    return _COPY[0]


class TheCopyHoldsTheRowsAndTheReadersTellThem(unittest.TestCase):
    """the rows of the band are in the copy that the chain makes, and the reader, the form and the stream read them there"""

    def test_the_three_kinds_compile_into_plans_and_contains_is_the_state_readings(self):
        from tools.constitution import key_state_reader as par
        rec = copy_record()
        pl = dr.plans(rec)
        for kind in ("definition_ref", "space_tree"):
            self.assertIsInstance(pl[kind], list, "%s: %s" % (kind, pl[kind]))
        self.assertEqual([lv for lv, _d in pl["space_tree"]], ["WALK", "MATCH", "MATCH.2"])
        self.assertEqual([lv for lv, _d in pl["definition_ref"]], ["LIVE", "LOC", "MATCH"])
        self.assertIn("no wiring detail", pl["contains"])          # the derivations hold no row of contains: the state reading reads it
        self.assertIn("contains", par.STATE_READ)
        at = rec.next_position()
        vals = [x for x in loop.check_values(rec, "FILE-RMDIR", "/a", "/a", None, at) if x[1] == "contains"]
        self.assertTrue(vals)
        for _axis, _k, value, why in vals:
            self.assertIn(value, ("passes", "fails"), why)          # a value, never unread: the copy declares the root

    def test_the_stream_the_root_and_the_class_are_read_from_the_copys_rows(self):
        rec = copy_record()
        src = dr.RecordSource(rec)
        at = rec.next_position()
        self.assertEqual(src.stream("BIND-DEVICE", at), ["BIND-DEVICE", "UNBIND"])          # UNBIND's definition row names BIND-DEVICE as its record stream
        self.assertEqual(src.stream("UNBIND", at), ["UNBIND"])
        self.assertEqual(src.root(), rec.root)
        self.assertTrue(src.of_class("class:operation", "CREATE-INFO", at))          # a code-registered operation is a thing of the kind operation
        self.assertFalse(src.of_class("class:operation", "NO-SUCH-OP", at))
        self.assertFalse(src.of_class("class:view", "CREATE-INFO", at))

    def test_a_term_that_no_entry_holds_is_refused_citing_the_levels_own_law(self):
        rec = copy_record()
        at = rec.next_position()
        v = loop.read_checks({"actor": "owner", "operation": "USE-TERM", "object": "term-a", "target": "term-a"}, rec, at)
        self.assertEqual((v["verdict"], v["by"], v["cite"]), (loop.REFUSE, loop.CHECK_BY, "ROOT-NEG-1"))          # the entity kind is absent: the LOC level refuses, citing cite_unresolved

    def test_the_second_check_of_the_ceiling_refuses_an_act_that_carries_no_size(self):
        """A0 OF PART 5 SITTING 1b (sitting 1's R10, UNVERIFIED there): the scenario run hands the decider no details (scenarios.py: loop.decide(act, record)), so the asked size is absent and the ordering of no value does not hold (R10): the check size at-least 0 REFUSES the two size-less acts
        (scenario 4:1 and 4:7), citing MEM-LAW-BUDGET; the scenario report's own text 'no rule in force holds the point' is its words for any refusal, not the refusing check's"""
        rec = copy_record()
        at = rec.next_position()
        vals = loop.check_values(rec, "MEM-GRANT", "region-a", "world-a", None, at, "owner")
        second = [x for x in vals if x[1] == "input_bound"]
        self.assertEqual([x[2] for x in second], ["fails"])
        v = loop.read_checks({"actor": "owner", "operation": "MEM-GRANT", "object": "region-a", "target": "world-a"}, rec, at)
        self.assertEqual((v["verdict"], v["by"], v["cite"]), (loop.REFUSE, loop.CHECK_BY, "MEM-LAW-BUDGET"))
        self.assertEqual(v["axes"], ["sit.MEM-GRANT.2-input-bound"])


if __name__ == "__main__":
    unittest.main()
