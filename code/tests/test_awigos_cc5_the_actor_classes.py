# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a default-off flag on the new-founding driver that gives each actor class of the candidate its ten readings of the actor
# distinctions as declared values, rows added to a COPY of the candidate: a class is a thing, a reading is a value of a declared dimension, a reading the record does not state is listed open, no term stands on a class, and every pair of classes
# differs on a stated reading or is listed). HOST ONLY: scratch copies, no guest, no boot, no lock; the real pack, the held world and the input files are only read. NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-CC5 - THE ACTOR CLASSES: tools/refound/new_founding.py --actor-classes
(plan sha256 de32a42e029bfc5eedb43fc65941afbb4e0a36d77d1fe5edf875cbab6b34710f, re-cut 1, with the mechanical amends of mtr :9523. The binding read for tests/suite_classes.py is the tool's path: tools/refound/new_founding.py.)

HOST ONLY. No count of the real candidate is typed here: every figure is read from the pack, the ledger and the driver's own files.

  T0  static: the flag is default OFF and needs --by-reference and --ledger-rows; the driver adds no import and holds no spelling the nf1 module forbids
  O1  THE OLD CLASSES read from the pack copy's rows: the category classes, the system class, the counterparty, the seven familiar names respelled, 'none' set apart; the actors each class holds
  R1  THE READINGS: a reading is stated only by the old region (an axis the ten share by name, one value) or the owner's word (A01 by placement); every other reading is open with its reason
  B1  THE BUILD on a synthetic candidate: a class is found by its link into its pack, never by its name; additions only, the cite, no text; every stated reading read back; the membership link added only where absent; a name born twice is refused
  G1  A02 ON THE GRADIENT: a line of numbers set up to the module's basic level; a point between the ends is the module's refusal at measure 1; PLANT 1: a two-choice A02 on a copy is refused by name
  P1  EVERY PAIR APART: the three statuses; the listing is checked both ways; PLANT 2: one class's readings copied onto another, the pair named
  N1  NO TERM STANDS ON A CLASS: a class name or a class id in a built_from is refused (PLANT 3); the term R04 is information; the real ledger and the real expressions are clean
  D1  the dot words are the ledger's or design/79 section 6's own words
  I1  THE DRIVER, flag off and on: every file of the flag-off run equals the same file of the flag-on run, the actor-classes copy equals the ledger copy plus ACTOR-ROWS.lines, the checks are green, two builds are equal
"""
import collections
import gzip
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
PINNED_79 = os.path.join(REPO, "tools", "constitution", "pinned", "design-79-v0.35-98871a1f.md.gz")
PINNED_79_SHA = "98871a1fd076a0fcbd9ef4da284970f3a6ceaf581a3f23ea29e25c3c35fbe085"
SCRATCH = []


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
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


def scratch():
    d = tempfile.mkdtemp(prefix="awigos-cc5-")
    SCRATCH.append(d)
    return d


def tearDownModule():
    for d in SCRATCH:
        shutil.rmtree(d, ignore_errors=True)


NF = load("awigos_cc5_driver_under_test", TOOL)
lf = NF.lf
T3 = "1A72Ui0000000"
RECS = None


def recs():
    global RECS
    if RECS is None:
        doc = json.loads(read(PACK))
        RECS = [r for s in doc["steps"] for r in s["records"]]
    return RECS


def old():
    return NF.ac_old_classes(recs())


LEDGER_ROWS = [{"id": k, "term": "term of " + k, "built_from": ""} for k in NF.AC_IDS]


def synthetic(o, decoy_driver=False, member_links=True, extra_names=()):
    """A tiny candidate holding what the flag reads: the fixed names, A01 to A10, the three packs, the class words (each linked into its pack by an NS link) and the actors. With decoy_driver the name 'driver' is born once
    before the class driver (the real candidate births it twice), so a class found by its name would be the wrong thing."""
    head = [NF.LR_FOUNDER, NF.LR_BIRTH, NF.LR_REL, NF.LR_SEAL, NF.LR_FW, NF.LR_EM, NF.LR_FIELD_PREFIX + "built-from"] + list(NF.AC_IDS) + ["pack:actor-classes", "pack:axis-category", "pack:familiar-names"]
    if decoy_driver:
        head.append("driver")
    cls_names = [c["name"] for c in o["classes"] if c["name"] != "system"] + ["system"]
    names = head + cls_names + ["owner", "SYSTEM"] + list(extra_names)
    ids = {}
    for i, nm in enumerate(names, 1):
        ids.setdefault(nm, lf.id_text(i))
    cls = dict((nm, lf.id_text(len(head) + i)) for i, nm in enumerate(cls_names, 1))
    nm_txt = "".join("%s\t%s\n" % (lf.id_text(i), nm) for i, nm in enumerate(names, 1))
    lines = ["%s %s %s _ _ %s %s %s\n" % (lf.id_text(1), lf.id_text(2), lf.id_text(i), T3, T3, T3) for i in range(1, len(names) + 1)]
    seal, rel = ids[NF.LR_SEAL], ids[NF.LR_REL]
    link = lambda obj, tgt: "%s %s %s %s:NS %s %s %s %s\n" % (ids[NF.LR_FOUNDER], rel, obj, tgt, seal, T3, T3, T3)
    for c in o["classes"]:
        if c["pack"]:
            lines.append(link(cls[c["name"]], ids[c["pack"]]))
    if member_links:
        lines.append(link(ids["owner"], cls["human"]))
        lines.append(link(ids["SYSTEM"], cls["system"]))
    return lines, nm_txt, cls, ids


def build(o, **kw):
    lines, names_txt, cls, ids = synthetic(o, **kw)
    return NF.ac_build(lines, names_txt, {"t3": T3}, o, LEDGER_ROWS), lines, names_txt, cls, ids


class T0Static(unittest.TestCase):
    def test_the_flag_is_default_off_needs_the_two_flags_and_the_driver_adds_no_import(self):
        src = read(TOOL)
        self.assertIn('ap.add_argument("--actor-classes", action="store_true"', src)
        self.assertIn("--actor-classes needs --by-reference and --ledger-rows", src)
        self.assertIn('if getattr(a, "actor_classes", False) else None', src)
        a = NF.parse_args(["--pack", "p", "--held-world", "h", "--obs-stream", "s", "--out", "o"])
        self.assertFalse(a.actor_classes)
        self.assertNotIn("ce" + "ll", src.lower())          # the retired spelling (the nf1 module pins the same)
        self.assertNotIn("awigos", src.replace("awigos_refound_nf1", ""))
        for ln in src.split("\n"):
            m = re.match(r"^(?:import|from) (\w+)", ln)
            if m:
                self.assertIn(m.group(1), ("argparse", "collections", "contextlib", "copy", "hashlib", "importlib", "io", "json", "os", "re", "shutil", "sys"), ln)

    def test_the_flag_without_by_reference_or_the_ledger_flag_is_refused(self):
        a = NF.parse_args(["--pack", "p", "--held-world", "h", "--obs-stream", "s", "--out", "o", "--actor-classes"])
        with self.assertRaises(NF.Refused):
            NF.actor_classes_run(a, "o", None, None, [])


class O1OldClasses(unittest.TestCase):
    def test_the_classes_are_read_from_the_pack_rows(self):
        o = old()
        names = [c["name"] for c in o["classes"]]
        pr = [r for r in recs() if r["action"] == "CREATE-INFO" and r["object"] == "pack:actor-classes"][-1]["payload"]["levels"]
        fam = [r for r in recs() if r["action"] == "CREATE-INFO" and r["object"] == "pack:familiar-names"][-1]["payload"]["levels"]
        for w in pr:
            self.assertIn(w, names)
        for w in fam:
            self.assertIn(NF.L.RESPELL.get(w, w), names)
        self.assertIn("system", names)
        self.assertIn("counterparty", names)
        self.assertNotIn("none", names)
        self.assertEqual([x[0] for x in o["skipped"]], ["none"])
        self.assertEqual(len(set(names)), len(names))
        self.assertNotIn("agentic", names)          # the first pack:actor-classes row's levels are superseded by the second

    def test_the_actors_each_class_holds_come_from_the_actor_rows_and_the_system_actors(self):
        acts = dict(old()["actors"])
        self.assertEqual(acts["owner"], "human")
        self.assertEqual(acts["SYSTEM"], "system")
        self.assertEqual(acts["PC_RUNTIME"], "system")

    def test_a_familiar_class_carries_its_region_and_a_category_class_none(self):
        by = dict((c["name"], c) for c in old()["classes"])
        self.assertIsNone(by["human"]["region"])
        self.assertEqual(by["human"]["ceiling"], ["structured-arm", "unstructured-arm"])
        self.assertEqual(sorted(by["driver"]["region"]), sorted(NF.AC_OLD_AXES))
        self.assertEqual(by["driver"]["relations"], ["bound_to_a_device_by_rows"])

    def test_a_pack_that_lacks_a_row_is_refused(self):
        with self.assertRaises(NF.Refused):
            NF.ac_old_classes([r for r in recs() if r.get("object") != "pack:familiar-names"])


def cl(name, group="familiar", region=None, ceiling=None):
    return {"name": name, "group": group, "pack": "pack:familiar-names", "region": region, "ceiling": ceiling, "relations": []}


def region(cat, tags=("S",), so=("single",), hw=("yes", "no")):
    return {"category": list(cat), "tags": list(tags), "single-or-organisation": list(so), "seen": ["glass"], "ruled": ["yes"], "hardware": list(hw)}


class R1Readings(unittest.TestCase):
    def test_a01_is_written_by_placement_from_the_owners_word(self):
        self.assertEqual(NF.ac_readings(cl("human", "category"))["A01"][0], "asserted")
        self.assertEqual(NF.ac_readings(cl("ai", "category"))["A01"][0], "asserted")
        self.assertEqual(NF.ac_readings(cl("program", "category"))["A01"][0], "observed")
        self.assertEqual(NF.ac_readings(cl("service", region=region(["program"])))["A01"][0], "observed")
        self.assertEqual(NF.ac_readings(cl("human-user", region=region(["human"])))["A01"][0], "asserted")
        self.assertIn("9500", NF.ac_readings(cl("program", "category"))["A01"][1])

    def test_firmware_is_inside_by_his_later_word_though_its_old_category_was_the_counterparty(self):
        r = NF.ac_readings(cl("firmware", region=region(["counterparty"], hw=("yes",))))["A01"]
        self.assertEqual(r[0], "observed")
        self.assertIn("counterparty", r[1])

    def test_a_class_the_owner_does_not_name_has_no_a01_and_the_reason_says_so(self):
        for c in (cl("system", "category"), cl("counterparty", "category"), cl("OS", region=region(["system"], tags=("S", "U", "S+U"), so=("single", "organisation")))):
            dot, why = NF.ac_readings(c)["A01"]
            self.assertIsNone(dot, c["name"])
            self.assertIn("does not name", why)

    def test_a02_and_a04_are_stated_only_by_a_region_that_holds_one_value(self):
        r = NF.ac_readings(cl("x", region=region(["program"], tags=("S",), so=("single",))))
        self.assertEqual((r["A02"][0], r["A04"][0]), ("1", "single"))
        r = NF.ac_readings(cl("x", region=region(["ai"], tags=("U",), so=("organisation",))))
        self.assertEqual((r["A02"][0], r["A04"][0]), ("0", "multiple"))
        r = NF.ac_readings(cl("LLM-model", region=region(["ai"], tags=("U",), so=("organisation",))))          # the one reading the paper's example contradicts: open with both sides, never harmonised
        self.assertIsNone(r["A02"][0])
        self.assertIn("CONFLICT", r["A02"][1])
        self.assertIn("structured", r["A02"][1])
        self.assertIn("[U]", r["A02"][1])
        r = NF.ac_readings(cl("x", region=region(["human"], tags=("S", "U", "S+U"), so=("single", "organisation"))))
        self.assertEqual((r["A02"][0], r["A04"][0]), (None, None))
        self.assertIn("more than one value", r["A02"][1])

    def test_a_category_class_states_neither_because_a_ceiling_is_a_capability_not_a_reading(self):
        r = NF.ac_readings(cl("program", "category", ceiling=["structured-arm"]))
        self.assertIsNone(r["A02"][0])
        self.assertIn("capability", r["A02"][1])
        self.assertIsNone(r["A04"][0])

    def test_a03_and_a05_to_a10_are_open_for_every_class_and_the_hardware_axis_is_named_not_mapped(self):
        for c in old()["classes"]:
            r = NF.ac_readings(c)
            for k in ("A03", "A05", "A06", "A07", "A08", "A09", "A10"):
                self.assertIsNone(r[k][0], (c["name"], k))
        r = NF.ac_readings(cl("firmware", region=region(["counterparty"], hw=("yes",))))
        self.assertIn("hardware", r["A03"][1])
        self.assertIn("RAISE", r["A03"][1])

    def test_w22_is_information_only_and_comes_from_the_seen_axis(self):
        self.assertEqual(NF.ac_w22(cl("x", region=dict(region(["program"]), seen=["glass"]))), "verified")
        self.assertEqual(NF.ac_w22(cl("x", region=dict(region(["program"]), seen=["sealed"]))), "unverified")
        self.assertEqual(NF.ac_w22(cl("x", region=dict(region(["program"]), seen=["glass", "sealed"]))), "-")
        self.assertEqual(NF.ac_w22(cl("x", "category")), "-")


class B1Build(unittest.TestCase):
    def test_additions_only_cite_and_no_text(self):
        o = old()
        res, lines, _n, _c, _i = build(o)
        parsed = NF.lr_parse(res["new_lines"])
        text = [x for x in NF.lr_check_text(parsed, T3) if not x.endswith("the detail 'NS' is not an id or a number")]
        self.assertEqual(text, [])
        self.assertTrue(all(t[6] == res["seal"] for t in parsed))
        self.assertEqual(len(res["new_lines"]), len(res["births"]) + len(res["rels"]))
        self.assertEqual(res["base_n"], len(lines))
        for (nm, _h), (i, nm2) in zip(res["births"], res["new_names"]):          # a thing's id is the position of its birth row
            self.assertEqual(nm, nm2)
            self.assertEqual(lf.parse_id(i), res["base_n"] + [b[0] for b in res["births"]].index(nm) + 1)

    def test_every_stated_reading_reads_back_as_a_value_of_its_dimension_and_nothing_else_is_written(self):
        o = old()
        res, *_ = build(o)
        rb = NF.ac_read_back(res)
        read_ = NF.ac_read_by_class(res, rb)
        for c in o["classes"]:
            for k, (dot, _w) in res["readings"][c["name"]].items():
                self.assertEqual(read_[c["name"]][k], dot, (c["name"], k))
        stated = sum(1 for c in o["classes"] for k, (dot, _w) in res["readings"][c["name"]].items() if dot is not None)
        self.assertEqual(len(rb["readings"]), stated)
        self.assertEqual(sorted(rb["kinds"]), sorted(NF.AC_IDS))
        self.assertEqual(rb["kinds"]["A02"], "line of numbers")
        self.assertTrue(all(v == "injective values" for k, v in rb["kinds"].items() if k != "A02"))
        for k in NF.AC_IDS:
            self.assertEqual(sorted(rb["dots"][k]), sorted(NF.AC_DOTS[k]))

    def test_the_class_is_found_by_its_link_into_its_pack_never_by_its_name(self):
        o = old()
        res, lines, names_txt, cls, ids = build(o, decoy_driver=True)
        by_name = [i for i, n in NF.ac_id_names(names_txt).items() if n == "driver"]
        self.assertEqual(len(by_name), 2)
        self.assertEqual(lf.id_text(res["cls_id"]["driver"]), cls["driver"])
        self.assertNotEqual(cls["driver"], sorted(by_name, key=lf.parse_id)[0])          # the first birth of the name is the decoy: it is not the class
        rb = NF.ac_read_back(res)
        self.assertIn((cls["driver"], "A01"), rb["readings"])
        self.assertNotIn((sorted(by_name, key=lf.parse_id)[0], "A01"), rb["readings"])

    def test_a_class_that_is_not_exactly_one_thing_is_refused(self):
        o = old()
        lines, names_txt, cls, ids = synthetic(o)
        with self.assertRaises(NF.Refused):
            NF.ac_build(lines, names_txt.replace("\tservice\n", "\tservicex\n"), {"t3": T3}, o, LEDGER_ROWS)          # the class word has no link into its pack under that name

    def test_the_membership_link_is_added_only_where_the_candidate_lacks_it(self):
        o = old()
        res, *_ = build(o)
        added = [m for m in res["members"] if m[3] == "added here"]
        self.assertEqual([(a, c) for a, c, _i, _w in added], [("PC_RUNTIME", "system")])
        res2, *_ = build(o, member_links=False)
        self.assertEqual(sorted((a, c) for a, c, _i, w in res2["members"] if w == "added here"), sorted(o["actors"]))
        rb = NF.ac_read_back(res2)
        self.assertEqual(len(rb["members"]), len(o["actors"]))

    def test_a_name_born_twice_among_the_names_the_flag_adds_is_refused(self):
        o = old()
        lines, names_txt, cls, ids = synthetic(o, extra_names=("A01.dim",))
        with self.assertRaises(NF.Refused):
            NF.ac_build(lines, names_txt, {"t3": T3}, o, LEDGER_ROWS)

    def test_the_kind_words_and_fields_of_the_base_are_reused_not_born_again(self):
        o = old()
        res, *_ = build(o)
        born = [nm for nm, _h in res["births"]]
        self.assertIn("injective values", born)
        res2, *_ = build(o, extra_names=("injective values", "field-kind"))
        born2 = [nm for nm, _h in res2["births"]]
        self.assertNotIn("injective values", born2)
        self.assertNotIn("field-kind", born2)
        self.assertIn("line of numbers", born2)

    def test_two_builds_are_byte_equal(self):
        o = old()
        a, *_ = build(o)
        b, *_ = build(o)
        self.assertEqual((a["new_lines"], a["new_names"], a["blobs"], a["readings"]), (b["new_lines"], b["new_names"], b["blobs"], b["readings"]))

    def test_no_text_in_a_row_the_blobs_hold_it(self):
        o = old()
        res, *_ = build(o)
        for ln in res["new_lines"]:
            head, tab, slot = ln.rstrip("\n").partition("\t")
            self.assertEqual(len(head.split(" ")), 8)
            if tab:
                self.assertRegex(slot, r"^sha256:[0-9a-f]{64}$")
                self.assertIn(slot[len("sha256:"):], res["blobs"])


class G1Gradient(unittest.TestCase):
    def test_a02_is_a_line_of_numbers_and_every_reading_is_a_mark_it_names(self):
        res, *_ = build(old())
        rb = NF.ac_read_back(res)
        self.assertEqual(NF.ac_gradient_problems(rb), [])
        a02 = [dot for (_c, k), dot in rb["readings"].items() if k == "A02"]
        self.assertTrue(a02 and set(a02) <= {"0", "1"})

    def test_a_point_between_the_ends_is_the_modules_refusal_at_measure_one(self):
        d = NF.DV.check_definition("line of numbers", NF.AC_A02_SETUP)
        self.assertTrue(d["attached"])
        v, why = NF.DV.check_value(d["dimension"], "0.5")
        self.assertIsNone(v)
        self.assertEqual(why[0].kind, "no-dot")
        d2 = NF.DV.check_definition("line of numbers", {"origin": "0", "measure": "0.5"})
        self.assertIsNotNone(NF.DV.check_value(d2["dimension"], "0.5")[0])          # a finer measure, which the class that reads there declares, names it

    def test_plant_1_a_two_choice_a02_on_a_copy_is_refused_by_name_and_the_control_is_green(self):
        res, *_ = build(old())
        self.assertEqual(NF.ac_gradient_problems(NF.ac_read_back(res)), [])          # the control
        bad = NF.ac_gradient_problems(NF.ac_read_back(NF.ac_plant_two_choice(res)))
        self.assertEqual(len(bad), 1)
        self.assertIn("A02 is declared 'two choices'", bad[0])
        self.assertIn("refused by name", bad[0])

    def test_a_line_of_numbers_with_no_measure_is_not_attached_and_is_refused(self):
        d = NF.DV.check_definition("line of numbers", {"origin": "0"})
        self.assertFalse(d["attached"])
        self.assertEqual(d["missing"], ["measure"])


def fake_read(table):
    return collections.OrderedDict((c, collections.OrderedDict((k, table[c].get(k)) for k in NF.AC_IDS)) for c in table)


class P1Pairs(unittest.TestCase):
    def classes(self, *names):
        return [{"name": n} for n in names]

    def test_the_three_statuses(self):
        full = dict((k, "x") for k in NF.AC_IDS)
        read_ = fake_read({"a": dict(full), "b": dict(full, A03="y"), "c": dict(full, A03=None), "d": dict(full)})
        got = dict(((x, y), s) for x, y, s, _d, _o in NF.ac_pairs(read_, self.classes("a", "b", "c", "d")))
        self.assertEqual(got[("a", "b")], "APART")
        self.assertEqual(got[("a", "c")], "NO-STATED-DIFFERENCE")
        self.assertEqual(got[("a", "d")], "EQUAL")
        self.assertEqual(len(got), 6)

    def test_the_listing_is_checked_both_ways(self):
        full = dict((k, "x") for k in NF.AC_IDS)
        read_ = fake_read({"a": dict(full), "b": dict(full, A03="y"), "d": dict(full)})
        pairs = NF.ac_pairs(read_, self.classes("a", "b", "d"))
        self.assertEqual(NF.ac_pair_problems(pairs, {("a", "d")}), [])
        miss = NF.ac_pair_problems(pairs, set())
        self.assertEqual(len(miss), 1)
        self.assertIn("(a, d)", miss[0])
        self.assertIn("is not in EQUAL-PAIRS.tsv", miss[0])
        stale = NF.ac_pair_problems(pairs, {("a", "d"), ("a", "b")})
        self.assertEqual(len(stale), 1)
        self.assertIn("(a, b)", stale[0])

    def test_plant_2_one_classes_readings_copied_onto_another_names_the_pair(self):
        res, *_ = build(old())
        rb = NF.ac_read_back(res)
        read_ = NF.ac_read_by_class(res, rb)
        pairs = NF.ac_pairs(read_, res["classes"])
        listed = set((x, y) for x, y, s, _d, _o in pairs if s != "APART")
        self.assertEqual(NF.ac_pair_problems(pairs, listed), [])          # the control
        by = dict(((x, y), s) for x, y, s, _d, _o in pairs)
        self.assertEqual(by[("human-user", "firmware")], "APART")
        bad = NF.ac_pair_problems(NF.ac_pairs(NF.ac_plant_copy_readings(read_, "firmware", "human-user"), res["classes"]), listed)
        self.assertTrue(any("(human-user, firmware)" in x and "is not in EQUAL-PAIRS.tsv" in x for x in bad), bad)

    def test_the_old_record_separation_is_information_only(self):
        o = old()
        t = NF.ac_old_separators("driver", "firmware", o["classes"])
        self.assertIn("seen", t)
        self.assertEqual(NF.ac_old_separators("human", "ai", o["classes"]), "-")


class N1NoTermOnAClass(unittest.TestCase):
    def rows(self, **bf):
        base = [dict(r) for r in LEDGER_ROWS]
        for k, v in bf.items():
            [r for r in base if r["id"] == k][0]["built_from"] = v
        return base

    def check(self, ledger, expr=(), extra=()):
        res, lines, *_ = build(old())
        return NF.ac_no_term_on_class(res, ledger, list(expr), lines + res["new_lines"] + list(extra)), res

    def test_a_clean_ledger_and_candidate_have_no_violation(self):
        (bad, info), _r = self.check(self.rows(A01="W22 R04"))
        self.assertEqual(bad, [])
        self.assertIn("R04", info[0])
        self.assertIn("A01", info[0])

    def test_plant_3_a_class_name_or_a_class_id_in_a_built_from_is_refused_by_name(self):
        (bad, _i), res = self.check(self.rows(A01="W22 human"))
        self.assertEqual(len(bad), 1)
        self.assertIn("A01", bad[0])
        self.assertIn("human", bad[0])
        cid = lf.id_text(res["cls_id"]["ai"])
        (bad, _i), _r = self.check(self.rows(A02=cid))
        self.assertEqual(len(bad), 1)
        (bad, _i), _r = self.check(self.rows(), expr=[{"id": "T-X-1", "term": "t", "built_from": "W01 firmware"}])
        self.assertEqual(len(bad), 1)
        self.assertIn("term expressions", bad[0])
        (bad, _i), _r = self.check(self.rows(), expr=[{"id": "T-X-2", "term": "t", "built_from": "W01 user-application"}])
        self.assertEqual(len(bad), 1)

    def test_a_built_from_row_of_the_candidate_that_names_a_class_is_refused(self):
        res, lines, *_ = build(old())
        bfid = res["built_from_field"]
        cid = lf.id_text(res["cls_id"]["program"])
        row = "%s %s %s %s:%s %s %s %s %s\n" % (res["founder"], res["rel"], lf.id_text(1), cid, bfid, res["seal"], T3, T3, T3)
        bad, _info = NF.ac_no_term_on_class(res, self.rows(), [], lines + res["new_lines"] + [row])
        self.assertEqual(len(bad), 1)
        self.assertIn("names the class", bad[0])

    def test_the_real_ledger_and_the_real_expressions_have_no_row_on_a_class(self):
        res, *_ = build(old())
        led = NF.lr_rows(os.path.join(REPO, NF.LR_LEDGER[0]), NF.LR_LEDGER[1], "ledger")
        expr = NF.lr_rows(os.path.join(REPO, NF.AC_TERM_EXPRESSIONS[0]), NF.AC_TERM_EXPRESSIONS[1], "expressions")
        bad, info = NF.ac_no_term_on_class(res, led, expr, [])
        self.assertEqual(bad, [])
        self.assertIn("R04", info[0])
        self.assertEqual(sorted(r["id"] for r in led if "R04" in r["built_from"].split()), sorted(info[0].split(": ")[1].split()))


class D1Words(unittest.TestCase):
    def test_the_dot_words_are_words_of_design_79_section_6_or_the_ledgers_own_clause_names(self):
        data = gzip.open(PINNED_79).read()
        self.assertEqual(hashlib.sha256(data).hexdigest(), PINNED_79_SHA)
        txt = data.decode("utf-8")
        sec = txt[txt.index("## 6. Actor classes"):txt.index("## 7. The twelve kinds")].lower()
        ledger = NF.lr_rows(os.path.join(REPO, NF.LR_LEDGER[0]), NF.LR_LEDGER[1], "ledger")
        clause_words = "touching not originates reacts mediated persists"          # the ledger's A rows name: touching a device, originates, reacts, persists, mediated
        for k, dots in NF.AC_DOTS.items():
            term = [r for r in ledger if r["id"] == k][0]["term"].lower()
            self.assertIn(term, sec, k)
            for d in dots:
                w = d.replace("-", " ")
                if k == "A02":
                    self.assertTrue(w in ("0", "1"))
                    continue
                ok = w in sec or w.split(" ")[0] in sec or w.split(" ")[0] in clause_words
                self.assertTrue(ok, (k, d))

    def test_the_owners_a01_words_are_the_two_dots_of_v0_20(self):
        self.assertEqual(NF.AC_A01_PLACEMENT, {"inside": "observed", "outside": "asserted"})
        self.assertEqual(NF.AC_DOTS["A01"], ("observed", "asserted"))


DRIVER = {}


def driver_run(flag):
    if flag in DRIVER:
        return DRIVER[flag]
    d = scratch()
    pack, held, stream = os.path.join(d, "pack-copy.json"), os.path.join(d, "held-copy.jsonl"), os.path.join(d, "stream-copy.txt")
    shutil.copyfile(PACK, pack)
    shutil.copyfile(HELD_WORLD, held)
    shutil.copyfile(STREAM, stream)
    out = os.path.join(d, "out-on" if flag else "out-off")
    argv = ["--pack", pack, "--held-world", held, "--obs-stream", stream, "--out", out, "--skip-own-checks", "--by-reference", "--ledger-rows"] + (["--actor-classes"] if flag else [])
    res = NF.run(NF.parse_args(argv))
    DRIVER[flag] = (out, res)
    return DRIVER[flag]


def walk(root):
    out = {}
    for dp, _dn, fn in os.walk(root):
        for f in fn:
            p = os.path.join(dp, f)
            out[os.path.relpath(p, root)] = p
    return out


@unittest.skipUnless(os.path.exists(HELD_WORLD) and os.path.exists(STREAM), "the held world copy and the stream are the lab's and are not here")
class I1Driver(unittest.TestCase):
    def test_the_flag_off_leaves_every_file_and_the_flag_on_adds_only_its_folder_and_its_checks(self):
        off, res_off = driver_run(False)
        on, res_on = driver_run(True)
        a, b = walk(off), walk(on)
        extra = sorted(k for k in b if k not in a)
        self.assertTrue(extra and all(k.startswith(NF.AC_DIR + os.sep) for k in extra), extra[:5])
        self.assertEqual(sorted(k for k in a if k not in b), [])
        for k in a:
            if k == "CHECKS.txt":
                continue
            self.assertEqual(readb(a[k]), readb(b[k]), k)
        on_lines, off_lines = read(b["CHECKS.txt"]).splitlines(), read(a["CHECKS.txt"]).splitlines()
        added = [x for x in on_lines if x not in off_lines]
        self.assertTrue(any("(CC5 ii) EVERY CLASS ITS TEN" in x for x in added))
        self.assertEqual([x for x in on_lines if x in off_lines or x in added], on_lines)
        self.assertEqual(res_on["red"], res_off["red"])

    def test_the_copy_is_the_ledger_copy_plus_the_added_rows_and_every_check_is_green(self):
        on, res = driver_run(True)
        led = readb(os.path.join(on, NF.LR_DIR, "candidate-founding.lines"))
        copy_ = readb(os.path.join(on, NF.AC_DIR, "candidate-founding.lines"))
        added = readb(os.path.join(on, NF.AC_DIR, "ACTOR-ROWS.lines"))
        self.assertEqual(copy_, led + added)
        self.assertEqual(readb(os.path.join(on, NF.AC_DIR, "candidate-names.tsv")), readb(os.path.join(on, NF.LR_DIR, "candidate-names.tsv")) + readb(os.path.join(on, NF.AC_DIR, "ACTOR-NAMES.tsv")))
        chk = read(os.path.join(on, "CHECKS.txt"))
        self.assertEqual(res["red"], 0, chk[-1500:])
        for tag in ("(CC5 i)", "(CC5 ii)", "(CC5 iii)", "(CC5 iv)", "(CC5 iv-b)", "(CC5 v)"):
            self.assertRegex(chk, r"PASS  %s" % re.escape(tag))

    def test_ten_readings_a_class_stated_or_open_and_the_pairs_are_all_accounted_for(self):
        on, res = driver_run(True)
        classes = [x.split("\t") for x in read(os.path.join(on, NF.AC_DIR, "CLASSES.tsv")).splitlines()][1:]
        n = len(classes)
        stated = len([x for x in read(os.path.join(on, NF.AC_DIR, "STATED.tsv")).splitlines()][1:])
        opened = len([x for x in read(os.path.join(on, NF.AC_DIR, "OPEN.tsv")).splitlines()][1:])
        self.assertEqual(stated + opened, n * 10)
        pairs = [x.split("\t") for x in read(os.path.join(on, NF.AC_DIR, "PAIRS.tsv")).splitlines()][1:]
        eq = [x.split("\t") for x in read(os.path.join(on, NF.AC_DIR, "EQUAL-PAIRS.tsv")).splitlines()][1:]
        self.assertEqual(len(pairs), n * (n - 1) // 2)
        self.assertEqual(len(eq), len([p for p in pairs if p[2] != "APART"]))
        for r in classes:
            self.assertEqual(len(r), 4 + 10 + 2)
        # the class ids of CLASSES.tsv are the candidate's own: each carries the name the driver's names file gives it
        names = dict(x.split("\t", 1) for x in read(os.path.join(on, "candidate-names.tsv")).splitlines())
        for r in classes:
            self.assertEqual(names[r[1]], r[0])

    def test_two_runs_of_the_flag_are_byte_equal_in_its_folder(self):
        on, _res = driver_run(True)
        d = scratch()
        pack, held, stream = os.path.join(d, "pack-copy.json"), os.path.join(d, "held-copy.jsonl"), os.path.join(d, "stream-copy.txt")
        shutil.copyfile(PACK, pack)
        shutil.copyfile(HELD_WORLD, held)
        shutil.copyfile(STREAM, stream)
        out2 = os.path.join(d, "out-on-2")
        NF.run(NF.parse_args(["--pack", pack, "--held-world", held, "--obs-stream", stream, "--out", out2, "--skip-own-checks", "--by-reference", "--ledger-rows", "--actor-classes"]))
        a, b = walk(os.path.join(on, NF.AC_DIR)), walk(os.path.join(out2, NF.AC_DIR))
        self.assertEqual(sorted(a), sorted(b))
        for k in a:
            self.assertEqual(readb(a[k]), readb(b[k]), k)


if __name__ == "__main__":
    unittest.main()
