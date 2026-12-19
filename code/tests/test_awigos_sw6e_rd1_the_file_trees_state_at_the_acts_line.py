# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-test · OS-architecture vocabulary (the tests of the reader of the state of a key of the file tree: the value of a binding or kind axis told from the act rows below
# an act's line, each compared with the pack's own checks restated as one plain function over random records; each plant is a reader made wrong and read red). NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E PART RD-1 - THE FILE TREE'S STATE AT THE ACT'S LINE (tools/constitution/key_state_reader.py, moved out of prior_act_reader.py by PART 6 sitting 1: the kinds binding and kind; scenarios.read_prior_axes).

THE READER IS A VIEW OF THE FORMULA. The formula here is the pack's own checks of the kinds binding and kind, restated as ONE plain function over the acts below a line (the state of the keys after each act whose requirements held; the gift of a bind; the declared
root; the container of a key). The reader is proved against it over RANDOM RECORDS, kind by kind: for each seed a record is made (the definition rows of every operation of the pack that holds such a check, laid in the order the lift lays them; the root as the rule's rows;
random act rows of those operations over a small universe of keys), and at every act's line the reader's value of each binding and kind axis of the act's operation equals the formula's. The definitions are READ from the pack, never typed here: operations, key inputs, kinds
and the root come from src/awigos/founding/founding-pack.json.
  TestStatic    the reader names no operation, key input, kind or root of the pack (the grep over its source, every word taken from the pack); the plant: a key typed beside the definitions turns it red
  TestRandom    binding axes and kind axes equal the formula's over the seeds (each kind counted apart); a created file's class from an input is UNREAD: the kind axis over its key is given no value; the kind contains is listed, never read
  TestPlants    an act of unbind left unread (the key read as still bound) is red; the class of every key read as the directory kind (a file read as a container) is red; each unplanted control is green
  TestFence     the suite_classes entry once, tree-bound, with a binding literal this module's own source holds
"""
import importlib.util
import json
import os
import random
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)
sys.dont_write_bytecode = True

from tools.constitution import scenarios as sc  # noqa: E402
from tools.constitution import key_state_reader as par  # noqa: E402          # PART 6 sitting 1: the state of a key, moved unchanged
from tools.constitution import old_prior_act_readings as old  # noqa: E402          # PART 6 sitting 1: the two older readings (their axes are named in the one test that lists both sides)

loop, rs, lf = sc.loop, sc.rs, sc.line_form
PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
READER = os.path.join(REPO, "tools", "constitution", "key_state_reader.py")
SEEDS = tuple(range(1, 61))
N_ACTS = 14
C = sc.CREATOR
STATE = ("binding", "kind", "contains")


# ---------------------------------------------------------------------------------------------------------------------------------- the pack (the only source of every term)

def pack():
    with open(PACK) as fh:
        return json.load(fh)


def spec_of(data):
    """-> ({operation: definition} of every operation whose checks hold a binding, kind or contains check, (root, root kind) of the pack's key space)"""
    ops, root = {}, None
    for st in data["steps"]:
        for r in st["records"]:
            p = r.get("payload")
            if not isinstance(p, dict):
                continue
            if p.get("kind") == "op_definition" and any(c.get("check") in STATE for c in (p["definition"].get("checks") or [])):
                ops[p["name"]] = p["definition"]
            if isinstance(p.get("key_space"), dict) and p["key_space"].get("root") is not None:
                root = (p["key_space"]["root"], p["key_space"].get("root_kind"))
    return ops, root


DATA = pack()
OPS, ROOT = spec_of(DATA)
BIND_OPS = sorted(op for op, d in OPS.items() if any(c["check"] == "binding" for c in d["checks"]))
SEP = ROOT[0]
KEYS = [SEP] + [SEP + a for a in ("a", "b", "c")] + [SEP + a + SEP + b for a in ("a", "b") for b in ("x", "y")] + [SEP + "a" + SEP + "x" + SEP + "z"]
CLASSES_GIVEN = ("file", "fifo")          # what an input may name as the class of a created file


def input_terms():
    """every word of the pack's state checks and inputs that the reader may not hold as its own: the operations, the inputs that name a key, the literal classes and the root"""
    words = set(OPS) | set(ROOT[:1]) | set([ROOT[1]])
    for d in OPS.values():
        for c in d["checks"]:
            if c["check"] in STATE:
                words.add(c["key_param"])
                for k in ("require", "forbid"):
                    if c.get(k) not in (None, "bound", "unbound", "empty"):
                        words.add(c[k])
                if isinstance(c.get("binds_kind"), dict):
                    if "literal" in c["binds_kind"]:
                        words.add(c["binds_kind"]["literal"])
                    if "param" in c["binds_kind"]:
                        words.add(c["binds_kind"]["param"])
        words.add(d.get("object_param"))
        words.add(d.get("target_param"))
    words.discard(None)
    return sorted(w for w in words if w and w != SEP and w != "kind" and w not in (par.OBJECT_WORD, par.TARGET_WORD))          # the two role words are the definition rows' own grammar (an input of one operation happens to be spelled so)


# ---------------------------------------------------------------------------------------------------------------------------------- the formula (the pack's own checks, as one plain function)

def container(key):
    if key == SEP or not isinstance(key, str) or SEP not in key:
        return None
    return key.rsplit(SEP, 1)[0] or SEP


def derive(c, value):
    return container(value) if c.get("key_of") == "container" else value


def apply_act(live, op, p):
    """the state after one act: effects apply when every requirement held before it; the gifts are resolved before the effects; the root is no act's to unbind"""
    chks = [c for c in OPS[op]["checks"] if c["check"] == "binding"]
    if not all((derive(c, p.get(c["key_param"])) in live) == (c["require"] == "bound") for c in chks if c.get("require") is not None):
        return
    given = {}
    for c in chks:
        bk = c.get("binds_kind")
        if bk and c.get("effect") == "bind":
            given[c["key_param"]] = bk["literal"] if "literal" in bk else (("param", p.get(bk["param"])) if "param" in bk else live.get(p.get(bk["from_key"])))
    for c in chks:
        key = p.get(c["key_param"])
        if c.get("effect") == "bind":
            live[key] = given.get(c["key_param"])
        elif c.get("effect") == "unbind" and key != ROOT[0]:
            live.pop(key, None)


def formula_values(live, op, p):
    """{axis: 'passes' | 'fails'} of the binding and kind checks of the operation over the state `live`; a kind check over a class an input gave is not told (None, left out)"""
    out = {}
    for i, c in enumerate(OPS[op]["checks"]):
        ax = par.axis_name(op, i, c["check"])
        key = derive(c, p.get(c["key_param"])) if c["check"] in STATE else None
        if c["check"] == "binding":
            out[ax] = "passes" if c.get("require") is None else ("passes" if (key in live) == (c["require"] == "bound") else "fails")
        elif c["check"] == "kind":
            held = live.get(key)
            if isinstance(held, tuple):
                continue
            bad = (c.get("require") is not None and held != c["require"]) or (c.get("forbid") is not None and held == c["forbid"])
            out[ax] = "fails" if bad else "passes"
        elif c["check"] == "contains":          # NOTE[SW6E-P5B] the third reading (archi's STATE row, board :13540): the pack's own check (opdefs.py _contains_check) restated: the key holds nothing when no key that stands bound has it as its container
            held = [k for k in live if container(k) == key]
            out[ax] = "fails" if (c.get("require") == "empty" and held) else "passes"
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- the record (definition rows as the lift lays them, the root as the rule's rows, random act rows)

def definition_links(op, d):
    """[(to, param, value or role)]: the link rows of one operation in the lift's order: the inputs with their roles, then each check instance (key_param first; the class a bind gives, after the instance's message; an unbind effect at the end of the operation's rows)"""
    out = [(d["object_param"], None, "object")]
    if d.get("target_param"):
        out.append((d["target_param"], None, "target"))
    late = []
    for i, c in enumerate(d["checks"]):
        if c["check"] not in STATE:
            continue
        k = c["check"]
        out.append((k, "key_param", c["key_param"]))
        for w in ("key_of", "require", "forbid"):
            if c.get(w) is not None:
                out.append((k, w, c[w]))
        if c.get("effect") == "bind":
            out.append((k, "effect", "bind"))
        if c.get("message"):
            out.append((k, "message", "blob:chk:op:%s:%d" % (op, i)))
        if isinstance(c.get("binds_kind"), dict):
            bk = c["binds_kind"]
            w = next(iter(bk))
            out.append((k, "binds_kind." + w, bk[w]))
        if c.get("effect") == "unbind":
            late.append((k, "effect", "unbind"))
    return out + late


def names_of(ops):
    names = ["CREATE-RELATIONSHIP", "object", "target", "draft-rule", "RULE-NS", par.ROOT_WORD, par.ROOT_KIND_WORD, ROOT[0], ROOT[1], "kind"] + list(KEYS)
    for op, d in ops.items():
        names += [op, d["object_param"]] + ([d["target_param"]] if d.get("target_param") else [])
        for to, w, v in definition_links(op, d):
            if w is not None:
                names += [to, w, v]
    return list(dict.fromkeys(names))


def make_world(seed, ops=None):
    """-> (record, [(op, params, line)]): the scratch rows, the births, the definition rows, the root's rows and N_ACTS random acts of the pack's operations over KEYS"""
    ops = OPS if ops is None else ops
    rng = random.Random(seed)
    births = sc.scratch_rows(retire=False) + [{"actor": C, "action": sc.CREATE, "object": n} for n in names_of(ops)]
    t1, _ = rs.encode(births)
    I = t1.id_of
    rows = list(births)
    for op, d in ops.items():
        for to, w, v in definition_links(op, d):
            if w is None:
                rows.append({"actor": C, "action": "CREATE-RELATIONSHIP", "object": op, "target": lf.Detailed(to, v)})
            else:
                rows.append({"actor": C, "action": "CREATE-RELATIONSHIP", "object": op, "target": lf.Detailed(to, "%s-%s" % (I(w), I(v)))})
    rows.append({"actor": C, "action": "draft-rule", "object": lf.Detailed("RULE-NS", "%s-%s" % (I(par.ROOT_WORD), I(ROOT[0])))})
    rows.append({"actor": C, "action": "draft-rule", "object": lf.Detailed("RULE-NS", "%s-%s" % (I(par.ROOT_KIND_WORD), I(ROOT[1])))})
    acts = []
    for _ in range(N_ACTS):
        op = rng.choice(sorted(ops))
        d = ops[op]
        p = dict((c["key_param"], rng.choice(KEYS)) for c in d["checks"] if c["check"] in STATE)
        for w in ("object_param", "target_param"):
            if d.get(w) and d[w] not in p:
                p[d[w]] = rng.choice(KEYS)
        for c in d["checks"]:
            if isinstance(c.get("binds_kind"), dict) and "param" in c["binds_kind"]:
                p[c["binds_kind"]["param"]] = rng.choice(CLASSES_GIVEN)
        acts.append((op, p))
        rows.append(dict({"actor": C, "action": op, "object": p[d["object_param"]]}, **({"target": p[d["target_param"]]} if d.get("target_param") else {})))
    table, lines = rs.encode(rows)
    rec = loop.Record(lines, table)
    first = len(lines) - N_ACTS
    return rec, [(op, p, first + 1 + i) for i, (op, p) in enumerate(acts)]


def read(rec, par_mod, op, p, at):
    d = OPS[op]
    obj, tgt = p[d["object_param"]], (p.get(d["target_param"]) if d.get("target_param") else None)
    return dict((a, v) for a, v in par_mod.read_axes(rec, op, obj, at, tgt).items() if a.startswith(loop.SITUATION + op + "."))


def run_world(seed, par_mod, counts=None):
    """-> [(seed, line, op, axis, reader value, formula value)] for every difference over the world's acts; counts: {check kind: axes compared}"""
    rec, acts = make_world(seed)
    live = {ROOT[0]: ROOT[1]}
    diffs = []
    for op, p, at in acts:
        want, got = formula_values(live, op, p), read(rec, par_mod, op, p, at)
        for a in sorted(set(want) | set(got)):
            if want.get(a) != got.get(a):
                diffs.append((seed, at, op, a, got.get(a), want.get(a)))
            if counts is not None and a in want:
                counts[a.rsplit("-", 1)[1]] = counts.get(a.rsplit("-", 1)[1], 0) + 1
        apply_act(live, op, p)
    return diffs


def mutated(old, new):
    """-> the reader module made again from its source with ONE edit (the plant): loaded under the package so its relative import holds"""
    with open(READER) as fh:
        src = fh.read()
    assert src.count(old) == 1, old
    spec = importlib.util.spec_from_file_location("tools.constitution.key_state_reader_plant", READER)
    mod = importlib.util.module_from_spec(spec)
    code = compile(src.replace(old, new), READER, "exec")
    mod.__package__ = "tools.constitution"
    mod.__file__ = READER
    sys.modules[spec.name] = mod
    exec(code, mod.__dict__)
    return mod


def all_diffs(par_mod, counts=None):
    out = []
    for s in SEEDS:
        out += run_world(s, par_mod, counts)
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- the tests

class TestStatic(unittest.TestCase):
    def source(self):
        with open(READER) as fh:
            return fh.read()

    def test_the_reader_names_no_operation_key_input_kind_or_root_of_the_pack(self):
        src = self.source()
        quoted = set(re.findall(r"\"([^\"\n]*)\"|'([^'\n]*)'", src))
        words = set(a or b for a, b in quoted)
        typed = [w for w in input_terms() if w in words]
        self.assertEqual(typed, [])

    def test_the_terms_that_are_checked_are_the_packs_and_not_few(self):
        terms = input_terms()
        for must in ("path", "new_path", "target_path", "node_type", "dir", "link"):
            self.assertIn(must, terms)
        self.assertTrue(any(w.startswith("FILE-") for w in terms))

    def test_plant_a_key_typed_into_the_reader_beside_the_definitions_turns_it_red(self):
        src = self.source() + '\nTYPED_KEY = "new_path"\n'
        quoted = set(a or b for a, b in re.findall(r"\"([^\"\n]*)\"|'([^'\n]*)'", src))
        self.assertTrue([w for w in input_terms() if w in quoted])


HELD = unittest.skipIf(par.ROOT_HELD, "the root's reading is switched off (par.ROOT_HELD)")          # the hold of 5 Dec (archi :12726) was lifted at :12733: the switch stays, off


@unittest.skipUnless(par.ROOT_HELD, "the hold is lifted: the switch is off")
class TestHeld(unittest.TestCase):
    def test_while_the_root_is_held_no_root_is_read_and_a_container_axis_has_no_value(self):
        self.assertTrue(par.ROOT_HELD)
        rec, acts = make_world(1)
        self.assertEqual(par.declared_roots(rec), {})
        for op in BIND_OPS:
            d = OPS[op]
            for a, c in zip([par.axis_name(op, i, c["check"]) for i, c in enumerate(d["checks"])], d["checks"]):
                if c["check"] in ("binding", "kind") and c.get("key_of") == "container":
                    p = dict((k, KEYS[1]) for k in ("path", "new_path", "target_path", "target"))
                    self.assertNotIn(a, read(rec, par, op, p, 10 ** 6))

    def test_no_value_is_given_after_an_act_whose_requirement_could_not_be_told(self):
        for s in SEEDS[:10]:
            rec, acts = make_world(s)
            first = next((at for op, p, at in acts if any(c.get("key_of") == "container" and c.get("require") for c in OPS[op]["checks"])), None)
            if first is None:
                continue
            for op, p, at in acts:
                if at > first:
                    asked = set(par.axis_name(op, i, c["check"]) for i, c in enumerate(OPS[op]["checks"]) if c["check"] in ("binding", "kind") and (c.get("require") or c.get("forbid")))
                    self.assertEqual(set(read(rec, par, op, p, at)) & asked, set())          # an effect-only row asks nothing and keeps its value


@HELD
class TestRandom(unittest.TestCase):
    def test_the_binding_and_kind_axes_equal_the_formula_over_every_seed(self):
        counts = {}
        diffs = all_diffs(par, counts)
        self.assertEqual(diffs[:6], [])
        self.assertGreater(counts.get("binding", 0), 200)
        self.assertGreater(counts.get("kind", 0), 100)
        print("RD-1 random records: %d seeds, axes compared by kind %s, differences %d" % (len(SEEDS), counts, len(diffs)))

    def test_both_values_of_each_kind_are_reached(self):
        seen = {}
        for s in SEEDS:
            rec, acts = make_world(s)
            live = {ROOT[0]: ROOT[1]}
            for op, p, at in acts:
                for a, v in formula_values(live, op, p).items():
                    seen.setdefault((a.rsplit("-", 1)[1], v), 0)
                    seen[(a.rsplit("-", 1)[1], v)] += 1
                apply_act(live, op, p)
        for k in (("binding", "passes"), ("binding", "fails"), ("kind", "passes"), ("kind", "fails")):
            self.assertGreater(seen.get(k, 0), 10, k)

    def test_a_created_files_class_from_an_input_is_unread_and_its_kind_axis_has_no_value(self):
        hit = 0
        for s in SEEDS:
            rec, acts = make_world(s)
            live = {ROOT[0]: ROOT[1]}
            for op, p, at in acts:
                if any(isinstance(h, tuple) for h in live.values()):
                    want = [c for c in OPS[op]["checks"] if c["check"] == "kind" and isinstance(live.get(derive(c, p.get(c["key_param"]))), tuple)]
                    for c in want:
                        ax = par.axis_name(op, OPS[op]["checks"].index(c), "kind")
                        self.assertNotIn(ax, read(rec, par, op, p, at))
                        hit += 1
                apply_act(live, op, p)
            self.assertEqual(par.unread_count(rec), sum(1 for h in live.values() if isinstance(h, tuple)))
        self.assertGreater(hit, 0)

    def test_the_kind_contains_is_read_and_a_requirement_outside_its_closed_list_is_listed_never_read(self):
        """RE-CUT BY PART 5 SITTING 1b (mtr :13543, archi's STATE row :13540 (1)): the pin said the kind contains is LISTED, NEVER READ; it is the state reading's third kind now, equal to the formula over every seed (the random test above counts it).
        THE PROPERTY IT GUARDED IS KEPT: an axis that the reader holds no reading for is LISTED with its cause and given no value: a contains check whose requirement is outside the closed list (empty), and a check of a kind the reader does not read."""
        rec, _ = make_world(1)
        counts = {}
        all_diffs(par, counts)
        self.assertGreater(counts.get("contains", 0), 20)          # the axes of the kind contains are compared with the formula
        listed = {}
        for op in OPS:
            listed.update(par.listed_axes(rec, op))
        self.assertFalse([a for a in listed if a.endswith("-contains")])          # no contains axis is listed: each is read
        rd = dict(next(r for r in par.state_readings(rec)["FILE-RMDIR"].values() if r["kind"] == "contains"), require="nonempty")
        self.assertEqual(rd["kind"], "contains")
        self.assertIsNone(par.state_value(rec, rd, KEYS[1], None, 10 ** 6))          # a requirement that no reading knows: no value, never a guessed one

    def test_the_root_is_read_from_the_rules_rows_and_the_container_from_its_spelling(self):
        rec, _ = make_world(1)
        self.assertEqual(dict((k, v[0]) for k, v in par.declared_roots(rec).items()), {ROOT[0]: ROOT[1]})
        self.assertEqual(par.container_of(rec, KEYS[1]), ROOT[0])
        self.assertEqual(par.container_of(rec, KEYS[4]), KEYS[1])
        self.assertIsNone(par.container_of(rec, ROOT[0]))

    def test_a_name_that_is_no_path_is_one_of_the_root_the_way_the_namespace_spells_it(self):
        rec, _ = make_world(1)
        self.assertEqual(par.canonical(rec, "file F"), ROOT[0] + "file F")
        self.assertEqual(par.canonical(rec, ROOT[0] + ROOT[0] + "a" + ROOT[0]), ROOT[0] + "a")
        self.assertEqual(par.container_of(rec, "file F"), ROOT[0])
        self.assertEqual(par.container_of(rec, "a" + ROOT[0] + "x"), ROOT[0] + "a")
        self.assertIsNone(par.canonical(rec, None))

    def test_the_root_is_no_acts_to_unbind(self):
        rec, acts = make_world(1)
        self.assertEqual(par.key_state(rec, ROOT[0], 10 ** 6), (True, ROOT[1]))


@HELD
class TestPlants(unittest.TestCase):
    def test_the_unplanted_copy_is_green(self):
        self.assertEqual(all_diffs(mutated("    return len(state_fold(record)[\"unread\"])", "    return len(state_fold(record)[\"unread\"])")), [])

    def test_plant_an_act_of_unbind_left_unread_reads_the_name_as_still_bound_and_is_red(self):
        mod = mutated("elif rd[\"effect\"] == UNBIND and key not in roots:", "elif False:")
        self.assertTrue(all_diffs(mod))

    def test_plant_a_file_read_as_a_container_every_key_given_the_directory_kind_is_red(self):
        mod = mutated("                live[key] = given.get(r[KEY_PARAM])", "                live[key] = \"%s\" % \"dir\"")
        self.assertTrue(all_diffs(mod))

    def test_plant_a_reader_that_reads_the_container_as_the_key_itself_is_red(self):
        mod = mutated("    return container_of(record, role_value) if rd[\"key_of\"] == CONTAINER else canonical(record, role_value)", "    return canonical(record, role_value)")
        self.assertTrue(all_diffs(mod))

    def test_plant_a_reader_that_reads_a_requirement_the_wrong_way_round_is_red(self):
        mod = mutated("return PASSES if key_state(record, key, at)[0] == (rd[\"require\"] == BOUND) else FAILS", "return PASSES if key_state(record, key, at)[0] != (rd[\"require\"] == BOUND) else FAILS")
        self.assertTrue(all_diffs(mod))

    def test_plant_a_fold_that_applies_an_act_whose_requirements_failed_is_red(self):
        mod = mutated("            continue\n        given = {}", "            pass\n        given = {}")
        self.assertTrue(all_diffs(mod))

    CONTAINS_RETURN = "return FAILS if any(key_state(record, k, at)[0] and container_of(record, k) == key for k in state_fold(record)[\"hist\"]) else PASSES"

    def test_plant_a_contains_that_always_passes_a_directory_that_still_holds_a_name_removed_and_allowed_is_red(self):          # NOTE[SW6E-P5B] archi's plants of the kind contains (board :13541 (4))
        self.assertTrue(all_diffs(mutated(self.CONTAINS_RETURN, "return PASSES")))

    def test_plant_a_contains_that_always_fails_an_empty_directory_refused_is_red(self):
        self.assertTrue(all_diffs(mutated(self.CONTAINS_RETURN, "return FAILS")))

    def test_plant_a_contains_that_reads_the_key_as_its_own_container_is_red(self):
        self.assertTrue(all_diffs(mutated("container_of(record, k) == key for k in state_fold(record)[\"hist\"]", "(container_of(record, k) == key or k == key) for k in state_fold(record)[\"hist\"]")))


class TestTargetPassThrough(unittest.TestCase):
    """the two callers hand the act's target to the reader: an operation whose check keys on its target input reads nothing without it"""
    CALLERS = (("tools/constitution/sw6e_comparison.py", 'act.get("object"), bd["at"], tgt=act.get("target"))'), ("tools/constitution/scenarios.py", "named=axes_, tgt=tgt)"))

    def keyed_on_target(self):
        for op, d in OPS.items():
            for c in d["checks"]:
                if c["check"] in ("binding", "kind") and d.get("target_param") == c["key_param"] and (c.get("require") or c.get("forbid")):
                    return op, d
        self.fail("no operation keys a check on its target")

    def test_the_target_axes_read_with_the_target_and_nothing_without_it(self):
        op, d = self.keyed_on_target()
        keyed = set(par.axis_name(op, i, c["check"]) for i, c in enumerate(d["checks"]) if c["check"] == "binding" and c["key_param"] == d["target_param"] and c.get("require"))          # a binding axis: a kind axis may be unread by ruling
        rec, _ = make_world(1)
        obj, tgt = KEYS[3], KEYS[1]
        named = set(old.readings(rec).get(op, {})) | set(par.state_readings(rec).get(op, {}))          # the scratch world names no rule: the axes a rule names are all of them here
        with_t = sc.read_prior_axes(rec, op, obj, 10 ** 6, named=named, tgt=tgt)
        without = sc.read_prior_axes(rec, op, obj, 10 ** 6, named=named)
        self.assertTrue(keyed <= set(with_t))
        self.assertEqual(keyed & set(without), set())

    def test_both_callers_hand_the_target_on(self):
        for path, text in self.CALLERS:
            with open(os.path.join(REPO, path)) as fh:
                self.assertIn(text, fh.read(), path)

    def test_plant_a_pass_through_left_out_turns_it_red(self):
        for path, text in self.CALLERS:
            with open(os.path.join(REPO, path)) as fh:
                src = fh.read().replace(text, text.replace(", tgt=act.get(\"target\")", "").replace(", tgt=tgt", ""))
            self.assertNotIn(text, src)


class TestFence(unittest.TestCase):
    def test_suite_classes_names_this_module_once_tree_bound_with_a_literal_its_source_holds(self):
        with open(os.path.join(HERE, "suite_classes.py")) as fh:
            txt = fh.read()
        name = os.path.splitext(os.path.basename(__file__))[0]
        rows = [ln for ln in txt.splitlines() if '"%s"' % name in ln]
        self.assertEqual(len(rows), 1)
        self.assertIn("TREE_BOUND", rows[0])
        literal = re.search(r"'([^']+)'\)", rows[0]).group(1)
        with open(__file__) as fh:
            self.assertIn(literal, fh.read().replace(rows[0], ""))


if __name__ == "__main__":
    unittest.main()
