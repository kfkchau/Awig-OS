# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the decider's form reads the details of the asked act: a coordinate input stands in its field and is no detail; the arms that read an input's landing, value and presence read the qualifying inputs only). HOST ONLY: generated scratch records, no guest, no boot.
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-PAR-1 - THE FORM's ARMS READ QUALIFYING INPUTS ONLY: tools/constitution/loop.py (read_details). Plan sha256 6fbf617f8a8151b07c5a54417a28f50b638e3d8da0e4ae7e1e8146e97896a092; design/87 ADDENDUM 3 (K1, K2) and ADDENDUM 9.
THE MATH, NOT HAND CASES: over generated records (a fixed list of seeds, never the clock; the way tests/test_awigos_laws_over_random_records.py makes its records) each of which states a random set of inputs of one operation (a random landing, a random optional or default
mark, a stamped name, two parameters with a definition), and random acts that carry details. The law is written below from the paper alone (`model`) and is compared with the decider's reading, act by act: cite, axis and the names the refusal holds.
  (1) a COORDINATE input (a landing in the object or the target) stands in its field: no arm (b), (c) or (e) reads it as a detail; a detail that names one is refused under arm (b)'s name (input-on-wrong-field), after (d) and (a);
  (2) arms (b), (c), (e) read QUALIFYING inputs only (a landing in the content, the payload or the detail); the landings occurrence-time and kind are no details: no arm reads one;
  (3) arms (a) and (d) read every detail handed; (4) an act that carries no key 'details' is asked no input, byte for byte; (5) an act whose coordinate field is empty is refused by the field's own question (missing-coordinate), never by arm (e).
THE PLANTS (each turned on a copy of read_details, the same law red; the unturned copy green): a coordinate read by (e); a qualifying input skipped by (e); a coordinate read by (b) or (c); an act with no key asked an input.
The binding read for tests/suite_classes.py is the decider's path: tools/constitution/loop.py.
"""
import inspect
import os
import random
import sys
import textwrap
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import loop, scenarios as sc

lf = loop.line_form
rs = loop.rs
OP = "read"
CREATE_REL = "CREATE-RELATIONSHIP"
COORD = ("object", "target")
QUAL = ("content", "payload", "detail")
NO_DETAIL = ("occurrence-time", "kind")
LANDING_CHOICES = [("object",), ("target",), ("content",), ("payload",), ("detail",), ("occurrence-time",), ("kind",), ("made",), ("object", "payload"), ("payload", "kind"), ("target", "content"), ("kind", "occurrence-time")]
INPUTS = ["i0", "i1", "i2", "i3", "i4", "i5", "size", "dim"]          # size and dim have a definition: small and large, never other
DEFINED = ("size", "dim")
EXTRA = ["who", "ghost", "KINDINJ", "SHAPEONE", "NS", "field-kind", "field-shape", "optional", "yes", "stamp_actor", "field-default", "small", "large", "other", CREATE_REL, "CREATE-OP"]
SPACED = {"KINDINJ": "injective values", "SHAPEONE": "one dot"}
SEEDS = list(range(1, 41))
N_ACTS = 14


def world(rng):
    """-> (Record, table, at, spec, stamped): the scratch record with the inputs of OP stated as rows, each with a random landing set, a random optional or default mark; who stamped (or not)."""
    rows = sc.scratch_rows()
    rows += [{"actor": sc.CREATOR, "action": sc.CREATE, "object": n} for n in INPUTS + EXTRA]
    table0, lines = rs.encode(rows)
    i = table0.id_of
    times = [sc.TIME] * 3
    decl = lambda n, landing: {"actor": sc.CREATOR, "action": CREATE_REL, "object": OP, "target": lf.Detailed(n, landing)}
    spec, more = {}, []
    for n in INPUTS:
        land = rng.choice(LANDING_CHOICES)
        opt, dflt = rng.random() < 0.2, rng.random() < 0.15
        spec[n] = {"landings": land, "optional": opt, "default": dflt}
        more += [decl(n, w) for w in land]
        if opt:
            more += [{"actor": sc.CREATOR, "action": CREATE_REL, "object": OP, "target": lf.Detailed(n, "%s-%s" % (i("optional"), i("yes")))}]
        if dflt:
            more += [{"actor": sc.CREATOR, "action": "CREATE-OP", "object": lf.Detailed(OP, "%s-%s" % (i(n), i("small"))), "target": "field-default"}]
    stamped = frozenset(["who"]) if rng.random() < 0.7 else frozenset()
    if stamped:
        more += [{"actor": sc.CREATOR, "action": "CREATE-OP", "object": lf.Detailed(OP, "%s-%s" % (i("stamp_actor"), i("who"))), "target": OP}]
    for p in DEFINED:
        more += [{"actor": sc.CREATOR, "action": CREATE_REL, "object": p, "target": lf.Detailed("KINDINJ", i("field-kind"))},
                 {"actor": sc.CREATOR, "action": CREATE_REL, "object": p, "target": lf.Detailed("SHAPEONE", i("field-shape"))}]
        more += [{"actor": sc.CREATOR, "action": CREATE_REL, "object": c, "target": lf.Detailed(p, i("NS"))} for c in ("small", "large")]
    at = len(lines) + len(more) + 1
    lines = list(lines) + [lf.encode_row(r, table0, times) for r in more]
    table = sc.copy_table([(lf.id_text(p), SPACED.get(n, n)) for n, p in table0.births.items()], ())
    return loop.Record(lines, table), table, at, spec, stamped


def make_acts(rng, table, at, spec):
    """random acts: a key 'details' (or none), details of a random field, a random name (declared, the stamped one, one no row declares), a good or a bad value; the coordinate fields hold a value (or are empty)."""
    acts = []
    names = list(spec) + ["who", "ghost"]
    fields = ["object", "target", "content", "payload", "detail", "occurrence-time", "kind"]
    for _ in range(N_ACTS):
        a = {"actor": "bob", "operation": OP, "object": "policy-document", "target": "policy-document", "at": at}
        k = rng.random()
        if k < 0.12:
            a["object"] = ""
        elif k < 0.2:
            a["target"] = ""
        if rng.random() < 0.88:
            details, fresh = [], rng.sample(names, rng.randint(0, len(names)))
            for n in fresh:
                fld = rng.choice(fields) if rng.random() < 0.4 else (rng.choice(spec[n]["landings"]) if n in spec else rng.choice(fields))
                if n in ("who", "ghost") and rng.random() < 0.7:
                    continue
                v = "other" if (n in DEFINED and rng.random() < 0.3) else "small"
                details.append((fld, "%s-%s" % (table.id_of(n), table.id_of(v)), n, v))
            a["details"] = [(f, t) for f, t, _n, _v in details]
            a["_plain"] = [(f, n, v) for f, _t, n, v in details]
        acts.append(a)
    return acts


def model(plain, spec, stamped):
    """the law, from the paper alone (design/87 ADDENDUM 3, [A1], [A3]): -> (cite name, axis, names) of the refusal, or None. Written apart from loop.py; it reads no function of it."""
    carried = set()
    for field, n, v in plain:
        if n in stamped:
            return ("stamped-field-supplied", field, (n,))
        if n not in spec:
            return ("undeclared-input", field, (n,))
        land = spec[n]["landings"]
        if "made" in land:
            return ("made-input-told", field, (n,))
        if set(land) & set(COORD):
            return ("input-on-wrong-field", field, (n,))
        qual = [w for w in land if w in QUAL]
        if not qual:
            continue
        if field not in qual:
            return ("input-on-wrong-field", field, (n,))
        if n in DEFINED and v == "other":
            return ("input-value-outside-parameter", field, (n,))
        carried.add(n)
    miss = sorted(n for n, s in spec.items() if not s["optional"] and not s["default"] and n not in carried and not set(s["landings"]) & set(COORD) and set(s["landings"]) & set(QUAL))
    if miss:
        first = next(w for w in spec[miss[0]]["landings"] if w in QUAL)
        return ("required-input-missing", first, tuple(miss))
    return None


def clean(act):
    return dict((k, v) for k, v in act.items() if k != "_plain")


def law(fn=None):
    """the five laws over every seed's world and acts; AssertionError names the seed. `fn` = the reading under test (default: the decider's), installed for the run."""
    saved = loop.read_details
    if fn is not None:
        loop.read_details = fn
    try:
        for seed in SEEDS:
            rng = random.Random(seed * 10 + 1)
            rec, table, at, spec, stamped = world(rng)
            for act in make_acts(random.Random(seed * 10 + 2), table, at, spec):
                a = clean(act)
                v = loop.read_form(a, rec, at)
                empty = a.get("object") == "" or a.get("target") == ""
                where = "seed %d act %r" % (seed, a)
                if empty:
                    assert v is not None and v["cite"] == "form:" + loop.MISSING, (where, v)          # (5) the field's own question, never arm (e)
                    continue
                if "details" not in a:
                    assert v is None, (where, "(4) an act that carries no key is asked no input", v)
                    continue
                want = model(act["_plain"], spec, stamped)
                if want is None:
                    assert v is None, (where, "an act the law reads sound is refused", v)
                    continue
                assert v is not None, (where, "an act the law refuses is let through", want)
                assert v["cite"] == "form:" + want[0] and v["axes"] == [want[1]], (where, want, v["cite"], v["axes"])
                if want[0] == "required-input-missing":          # (1) (2) the names that arm (e) holds are the qualifying inputs and no coordinate input
                    held = [x.strip() for x in v["detail"].split("input(s) ")[1].split(" and the act")[0].split(",")]
                    assert tuple(held) == want[2], (where, held, want)
                else:
                    assert any(x in v["detail"] for x in want[2]), (where, v["detail"], want)
    finally:
        loop.read_details = saved


def planted(*pairs):
    """a copy of read_details with the texts turned ((old, new) pairs); -> the function, in the decider's own namespace."""
    src = textwrap.dedent(inspect.getsource(loop.read_details))
    for old, new in pairs:
        assert old in src, "the plant's anchor is not in read_details: " + old
        src = src.replace(old, new, 1)
    ns = dict(vars(loop))
    exec(src, ns)
    return ns["read_details"]


class TestTheArmsReadQualifyingInputsOnly(unittest.TestCase):
    def test_the_laws_over_random_records(self):
        law()

    def test_the_generator_reaches_each_case(self):
        """the law is able to fail: the seeds hold every landing, an optional and a default input, a stamped name, an empty coordinate and an act with no key"""
        seen = set()
        refused = set()
        for seed in SEEDS:
            rng = random.Random(seed * 10 + 1)
            rec, table, at, spec, stamped = world(rng)
            for n, s in spec.items():
                seen.add(tuple(sorted(s["landings"])))
            for act in make_acts(random.Random(seed * 10 + 2), table, at, spec):
                if "details" not in act:
                    seen.add("nokey")
                if act["object"] == "":
                    seen.add("emptyobject")
                if "_plain" in act:
                    m = model(act["_plain"], spec, stamped)
                    refused.add(m[0] if m else None)
        for land in LANDING_CHOICES:
            self.assertIn(tuple(sorted(land)), seen, land)
        for c in ("nokey", "emptyobject"):
            self.assertIn(c, seen)
        self.assertEqual(refused, {None, "stamped-field-supplied", "undeclared-input", "made-input-told", "input-on-wrong-field", "input-value-outside-parameter", "required-input-missing"})

    def test_a_coordinate_detail_is_refused_under_arm_bs_name_after_d_and_a(self):
        rec, table, at, spec, stamped = world(random.Random(11))
        coord = next(n for n, s in spec.items() if set(s["landings"]) & set(COORD) and "made" not in s["landings"])
        d = lambda n, fld="object": (fld, "%s-%s" % (table.id_of(n), table.id_of("small")))
        act = {"actor": "bob", "operation": OP, "object": "policy-document", "target": "policy-document", "at": at, "details": [d(coord, next(w for w in spec[coord]["landings"] if w in COORD))]}
        v = loop.read_form(act, rec, at)
        self.assertEqual(v["cite"], "form:" + loop.WRONG_FIELD, v)
        act["details"] = [d("ghost"), d(coord)]
        self.assertEqual(loop.read_form(act, rec, at)["cite"], "form:" + loop.UNDECLARED_INPUT, "(a) comes first")

    # --- the plants of the plan's A2: the same law, red on each turned copy; green on the unturned copy
    def _red(self, fn):
        with self.assertRaises(AssertionError):
            law(fn)

    def test_the_unturned_copy_is_green(self):
        law(planted(("details = act.get(\"details\")", "details = act.get(\"details\")")))

    def test_plant_a_coordinate_input_read_by_arm_e(self):
        self._red(planted(("not any(w in ACT_AXES for w in i[\"landings\"]) and any(w in QUALIFYING for w in i[\"landings\"])", "any(w in ACT_AXES or w in QUALIFYING for w in i[\"landings\"])"),
                          ("first = next(w for w in inputs[missing[0]][\"landings\"] if w in QUALIFYING)", "first = next(w for w in inputs[missing[0]][\"landings\"] if w in ACT_AXES or w in QUALIFYING)")))

    def test_plant_a_qualifying_input_skipped_by_arm_e(self):
        self._red(planted(("and any(w in QUALIFYING for w in i[\"landings\"])", "and any(w in QUALIFYING for w in i[\"landings\"]) and False")))

    def test_plant_a_coordinate_input_read_by_arm_b_or_c(self):
        self._red(planted(("if any(w in ACT_AXES for w in landings):", "if False:")))

    def test_plant_a_detail_with_no_key_asked_an_input(self):
        self._red(planted(("    if details is None:\n        return None\n", "    if details is None:\n        details = []\n")))


if __name__ == "__main__":
    unittest.main()
