# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the tool that lifts the translated scratch output of the rule table to the new written form: here the
# rows that say which input of an operation names the place where the thing it founds lies). HOST ONLY: scratch copies, no guest, no boot, no lock; the real pack and the held world are only read. NON-GOAL: no offensive
# capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-PIV-B - THE DEFINITION SAYS WHERE A FOUNDED THING LIES: tools/refound/lift.py (the resolve of a place word), tools/refound/table_gen.py (the place lines and their band) and
tools/refound/new_founding.py (the part's check of the combined table). (plan sha256 04c26385473f22e79b9224031fd9298ad48ae482c04bf8034225fa072e8af954, archi's ruling :12047.
The binding read for tests/suite_classes.py is the tool's path: tools/refound/lift.py.)

HOST ONLY. Two kinds of input. (1) The REAL input: the driver (tools/refound/new_founding.py, loaded as a program and never edited) runs once over COPIES of the founding pack and the held world with the
chain's step-1 flags; the folder read is the step's FINAL folder (actor-classes/), the one step 2 of the chain reads. The place rows are read BY COMMAND from that copy: a row of the act CREATE-OP whose object carries
the detail <the place word's id>-<an input's id>. THE SET OF OPERATIONS THE ROWS OWE IS MADE AGAIN FROM THE PACK BY THIS MODULE (pack_places), never listed. (2) Crafted rows through the lift's own function alone.
The plants: a place row whose input is not the pack's; a place row written for a definition whose payload names no 'space'; a list of the operations in code (the test makes the set again from a pack that
gained a fourth definition and compares); the resolve and the band turned off.
"""
import collections
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TOOLS = os.path.join(REPO, "tools", "refound")
sys.dont_write_bytecode = True

import importlib.util


def _load(name, fname):
    spec = importlib.util.spec_from_file_location(name, os.path.join(TOOLS, fname))
    mod = importlib.util.module_from_spec(spec)
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = keep
    return mod


L = _load("awigos_sw6e_ivb_lift", "lift.py")
TG = _load("awigos_sw6e_ivb_table_gen", "table_gen.py")

PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
HELD = os.path.join(REPO, "planning", "method", "AWIG-HELD-WORLD-COPY-govos-w4-rec-2026-09-10.jsonl")
STREAM = os.path.join(REPO, "planning", "evidence", "C9-P5c0-THE-COPIER-WALK-SPIKE", "Q1-hash-acts.txt")
FLAGS = ["--round", "--by-reference", "--held-world-candidate", "--skip-own-checks", "--ledger-rows", "--definitions", "--actor-classes"]
LANDINGS = ("object", "target", "content", "payload", "time")          # the words after the colon of a declaration row's target (the field the input lands in)
FIELD = "space"          # the key of a payload that the pack gives the founded thing: where it lies (the pack's own word)


def pack_places(doc):
    """THE SET AGAIN, FROM THE PACK'S OWN ROWS, by this module's own reading (not the tool's): operation -> the input that gives the founded thing its 'space'."""
    got = collections.OrderedDict()
    for s in doc["steps"]:
        for r in s["records"]:
            if r.get("action") != "CREATE-OP":
                continue
            d = r["payload"]["definition"]
            pd = d.get("payload_derive") or {}
            if isinstance(pd.get(FIELD), dict) and "copy" in pd[FIELD]:
                got[r["object"]] = pd[FIELD]["copy"]
            elif FIELD in (d.get("payload_from") or []):
                got[r["object"]] = FIELD
    return got


def read_places(folder, want, lines=None):
    """-> (problems, found, rows, names). folder: step 1's final folder. want: operation -> input (the pack's). lines: the rows to read instead of the file's (a plant)."""
    names = {}
    with open(os.path.join(folder, "candidate-names.tsv"), encoding="utf-8") as fh:
        for ln in fh:
            a, b = ln.rstrip("\n").split("\t")
            names[a] = b
    by = collections.defaultdict(list)
    for k, v in names.items():
        by[v].append(k)
    if lines is None:
        with open(os.path.join(folder, "candidate-founding.lines"), encoding="utf-8") as fh:
            lines = [x for x in fh.read().split("\n") if x]
    rows = [x.split("\t")[0].split(" ") for x in lines]
    co, rel = by["CREATE-OP"][0], by["op:CREATE-RELATIONSHIP"][0]
    place = by.get("lies_in", [])
    inputs, defaults, found = collections.defaultdict(set), collections.defaultdict(set), []
    for pos, r in enumerate(rows):
        if r[1] == rel and ":" in r[3] and r[3].partition(":")[2] in LANDINGS:
            inputs[r[2]].add(r[3].partition(":")[0])
        if r[1] == co and ":" in r[2]:
            op, _, det = r[2].partition(":")
            p, _, v = det.partition("-")
            if names.get(r[3]) == "field-default":
                defaults[op].add(p)
            if p in place:
                found.append((pos, op, names[op], names[p], v, names[v]))
    problems = []
    if len(place) != 1:
        problems.append("the place word is born %d times, it owes exactly once" % len(place))
    got = collections.Counter(f[2] for f in found)
    for op in want:
        if got.get(op, 0) != 1:
            problems.append("%s carries %d place rows, it owes exactly one" % (op, got.get(op, 0)))
    for pos, op, opname, pname, vid, vname in found:
        if opname not in want:
            problems.append("%s carries a place row and the pack gives its payload no %s" % (opname, FIELD))
            continue
        if vname != want[opname]:
            problems.append("%s: its place row names %s, the pack names the input %s" % (opname, vname, want[opname]))
        elif vid not in inputs[op] and vid not in defaults[op]:
            problems.append("%s: its value %s is no input of the operation itself" % (opname, vname))
    return problems, found, rows, names


class TestThePlaceRows(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(PACK, encoding="utf-8") as fh:
            cls.want = pack_places(json.load(fh))
        cls.tmp = tempfile.mkdtemp(prefix="awigos-sw6e-ivb-")
        cls.d = os.path.join(cls.tmp, "D")
        os.makedirs(cls.d)
        shutil.copy(PACK, os.path.join(cls.d, "pack-copy.json"))
        shutil.copy(HELD, os.path.join(cls.d, "held-copy.jsonl"))
        shutil.copy(STREAM, os.path.join(cls.d, "stream-copy.txt"))
        cls.run1 = os.path.join(cls.tmp, "run")
        cls.args = ["--pack", cls.d + "/pack-copy.json", "--held-world", cls.d + "/held-copy.jsonl", "--obs-stream", cls.d + "/stream-copy.txt", "--out", cls.run1] + FLAGS
        p = subprocess.run([sys.executable, "-I", os.path.join(TOOLS, "new_founding.py")] + cls.args, cwd=REPO, capture_output=True, text=True)
        assert p.returncode in (0, 3), p.stderr[-2000:]
        cls.out = os.path.join(cls.run1, "actor-classes")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def _plant_run(self, snippet, name):
        """The driver once more, in a child process, with `snippet` run on the loaded module nf before main. -> the final folder."""
        out = os.path.join(self.tmp, name)
        code = ("import sys, importlib.util\nsys.dont_write_bytecode = True\n"
                "spec = importlib.util.spec_from_file_location('nf', %r)\nnf = importlib.util.module_from_spec(spec); spec.loader.exec_module(nf)\n%s\n"
                "nf.main(%r)\n" % (os.path.join(TOOLS, "new_founding.py"), snippet, [a if a != self.run1 else out for a in self.args]))
        p = subprocess.run([sys.executable, "-I", "-c", code], cwd=REPO, capture_output=True, text=True)
        self.assertIn(p.returncode, (0, 3), p.stderr[-2000:])
        return os.path.join(out, "actor-classes")

    def _lines(self):
        with open(os.path.join(self.out, "candidate-founding.lines"), encoding="utf-8") as fh:
            return [x for x in fh.read().split("\n") if x]

    # ---- A1: the three place rows stand
    def test_the_pack_gives_three_places_read_by_this_module(self):
        self.assertEqual(dict(self.want), {"op:CREATE-SPACE": "parent", "op:CREATE-ROLE": "space", "op:GRANT": "space"})

    def test_the_three_place_rows_stand(self):
        problems, found, rows, names = read_places(self.out, self.want)
        self.assertEqual(problems, [])
        self.assertEqual(len(found), 3)
        self.assertEqual(sorted((f[2], f[5]) for f in found), [("op:CREATE-ROLE", "space"), ("op:CREATE-SPACE", "parent"), ("op:GRANT", "space")])

    def test_each_place_row_stands_after_its_operations_mints_row(self):
        problems, found, rows, names = read_places(self.out, self.want)
        by = collections.defaultdict(list)
        for k, v in names.items():
            by[v].append(k)
        mints = by["mints"][0]
        co = by["CREATE-OP"][0]
        pos_mints = {}
        for pos, r in enumerate(rows):
            if r[1] == co and ":" in r[2]:
                op, _, det = r[2].partition(":")
                if det.partition("-")[0] == mints:
                    pos_mints[names[op]] = pos
        for f in found:
            self.assertIn(f[2], pos_mints)
            self.assertGreater(f[0], pos_mints[f[2]])

    def test_the_place_word_is_born_once_and_the_held_list_holds_no_place_row(self):
        with open(os.path.join(self.run1, "HELD-INTERIM.tsv"), encoding="utf-8") as fh:
            held = fh.read().split("\n")
        self.assertEqual([x for x in held if "param:lies_in" in x], [])
        problems, found, rows, names = read_places(self.out, self.want)
        self.assertEqual(len([k for k, v in names.items() if v == "lies_in"]), 1)

    def test_the_combined_table_holds_the_band_and_the_checks_are_green(self):
        NF = _load("awigos_sw6e_ivb_new_founding", "new_founding.py")
        a = NF.parse_args(["--pack", self.d + "/pack-copy.json", "--held-world", self.d + "/held-copy.jsonl", "--obs-stream", self.d + "/stream-copy.txt", "--out", self.tmp + "/outc", "--skip-own-checks"] + FLAGS[:2])
        ctx = NF.Context(a)
        build = NF.build_pack_table(ctx, os.path.join(self.tmp, "drv"))
        self.assertIn("PL1", build["pieces"])
        self.assertEqual(build["problems"], [])
        self.assertEqual([ln["op"] for ln in build["plans"]["PL1"]["lines"]], ["op:CREATE-SPACE", "op:CREATE-SPACE", "op:CREATE-ROLE", "op:GRANT"])
        self.assertTrue(9633 < TG.PL1_FIRST < 9640 and TG.PL1_FIRST > TG.VW1_FIRST)          # the band between VW1's line and the levels'

    # ---- A2: the plants (each turns the reading red)
    def test_plant_a_place_row_whose_input_is_not_the_packs(self):
        problems, found, rows, names = read_places(self.out, self.want)
        lines = self._lines()
        victim = [f for f in found if f[2] == "op:CREATE-SPACE"][0]
        other = [k for k, v in names.items() if v == "name"]
        self.assertTrue(other)
        parts = lines[victim[0]].split("\t")
        row = parts[0].split(" ")
        op, _, det = row[2].partition(":")
        row[2] = "%s:%s-%s" % (op, det.partition("-")[0], other[0])
        parts[0] = " ".join(row)
        lines[victim[0]] = "\t".join(parts)
        bad, _f, _r, _n = read_places(self.out, self.want, lines)
        self.assertTrue(any("op:CREATE-SPACE: its place row names name" in p for p in bad), bad)

    def test_plant_a_place_row_for_a_definition_whose_payload_names_no_space(self):
        problems, found, rows, names = read_places(self.out, self.want)
        lines = self._lines()
        src = [f for f in found if f[2] == "op:CREATE-SPACE"][0]
        mem = [k for k, v in names.items() if v == "op:MEM-GRANT"]
        self.assertTrue(mem)
        parts = lines[src[0]].split("\t")
        row = parts[0].split(" ")
        row[2] = "%s:%s" % (mem[0], row[2].partition(":")[2])
        parts[0] = " ".join(row)
        lines.append("\t".join(parts))
        bad, _f, _r, _n = read_places(self.out, self.want, lines)
        self.assertTrue(any("op:MEM-GRANT carries a place row" in p for p in bad), bad)

    def test_plant_one_place_row_taken_out(self):
        problems, found, rows, names = read_places(self.out, self.want)
        lines = self._lines()
        victim = [f for f in found if f[2] == "op:GRANT"][0][0]
        bad, found2, _r, _n = read_places(self.out, self.want, lines[:victim] + lines[victim + 1:])
        self.assertEqual(len(found2), 2)
        self.assertTrue(any("op:GRANT carries 0 place rows" in p for p in bad), bad)

    def test_plant_the_band_turned_off(self):
        out = self._plant_run("nf.tg.PL1_PLACE = False", "plant-noband")
        bad, found, _r, names = read_places(out, self.want)
        self.assertTrue(bad)
        self.assertEqual(len(found), 0)

    def test_plant_the_resolve_turned_off(self):
        out = self._plant_run("nf.L.OWN_INPUT_VALUE_TARGETS = ('param:mints', 'param:mints_from')", "plant-off")
        bad, found, _r, names = read_places(out, self.want)
        self.assertTrue(bad)
        self.assertLess(len(found), 3)

    def test_plant_a_list_of_the_operations_in_code(self):
        """A coded list reads the same on today's pack and turns red on a pack that gained a fourth definition: the set the tool writes is compared with the set this module makes again from that pack."""
        with open(PACK, encoding="utf-8") as fh:
            doc = json.load(fh)
        doc4 = json.loads(json.dumps(doc))
        for s in doc4["steps"]:
            for r in s["records"]:
                if r.get("object") == "op:REVOKE":
                    r["payload"]["definition"]["payload_from"] = list(r["payload"]["definition"].get("payload_from") or []) + [FIELD]
        self.assertEqual(sorted(pack_places(doc4)), ["op:CREATE-ROLE", "op:CREATE-SPACE", "op:GRANT", "op:REVOKE"])
        self.assertEqual(sorted(TG.pl1_plan(doc4, {})["ops"]), sorted(pack_places(doc4)))          # the tool reads the pack
        keep = TG.pl1_place_of
        listed = {"op:CREATE-SPACE", "op:CREATE-ROLE", "op:GRANT"}
        rows4 = TG.all_rows(doc4)
        try:
            def coded(d, _keep=keep):
                for r in rows4:
                    if r.get("action") == "CREATE-OP" and r["payload"]["definition"] is d:
                        return _keep(d) if r["object"] in listed else None
                return None
            TG.pl1_place_of = coded
            self.assertNotEqual(sorted(TG.pl1_plan(doc4, {})["ops"]), sorted(pack_places(doc4)))          # a list in code is found red
        finally:
            TG.pl1_place_of = keep

    def test_the_tool_refuses_a_place_that_is_no_input(self):
        with open(PACK, encoding="utf-8") as fh:
            doc = json.load(fh)
        for s in doc["steps"]:
            for r in s["records"]:
                if r.get("object") == "op:CREATE-SPACE":
                    r["payload"]["definition"]["payload_derive"]["space"] = {"copy": "no_such_input"}
        with self.assertRaises(TG.Refusal):
            TG.pl1_plan(doc, {})


class TestTheLiftsPlaceResolve(unittest.TestCase):
    """Crafted rows, the lift's function alone (no driver)."""

    def rows(self):
        return [
            {"actor": "A", "action": "found-name", "object": "param:parent"},                                               # 0
            {"actor": "A", "action": "found-name", "object": "param:space"},                                                # 1
            {"actor": "A", "action": "declare-input", "object": "op:X", "target": "param:parent"},                        # 2
            {"actor": "A", "action": "parameter", "object": "op:X", "target": "param:lies_in", "payload": {"value": "parent"}},    # 3 own input, declared
            {"actor": "A", "action": "parameter", "object": "op:Y", "target": "param:lies_in", "payload": {"value": "parent"}},    # 4 an input of ANOTHER operation
            {"actor": "A", "action": "parameter", "object": "op:Z", "target": "param:default", "payload": {"on": "param:space", "value": "space:root"}},     # 5 a default on the input, no declaration
            {"actor": "A", "action": "parameter", "object": "op:Z", "target": "param:lies_in", "payload": {"value": "space"}},      # 6 own input by its default row
            {"actor": "A", "action": "parameter", "object": "op:X", "target": "param:copied_to", "payload": {"value": "parent"}},  # 7 not a routing target
            {"actor": "A", "action": "parameter", "object": "op:W", "target": "param:mints", "payload": {"value": "space"}},      # 8 a default of ANOTHER operation does not stand for mints' declaration
        ]

    def call(self, rows, i):
        byobj = collections.defaultdict(list)
        for j, r in enumerate(rows):
            byobj[r["object"]].append(j)
        births = {}
        for j, r in enumerate(rows):
            births.setdefault(r["object"], j)
        return L.own_input_of_value(rows, i, byobj, lambda n: n if n in births else None)

    def test_the_place_of_a_declared_input_resolves(self):
        self.assertEqual(self.call(self.rows(), 3), "param:parent")

    def test_the_place_of_an_input_with_a_default_row_resolves(self):
        self.assertEqual(self.call(self.rows(), 6), "param:space")

    def test_an_input_of_another_operation_does_not_resolve(self):
        self.assertIsNone(self.call(self.rows(), 4))

    def test_only_the_routing_targets_read_it(self):
        self.assertIsNone(self.call(self.rows(), 7))

    def test_the_default_row_stands_for_a_declaration_of_the_place_only(self):
        rows = self.rows()
        rows[8]["object"] = "op:Z"          # the same operation as the default row: still no resolve for mints (a declare-input row is the only declaration it reads)
        self.assertIsNone(self.call(rows, 8))

    def test_the_declaration_must_come_before_the_row(self):
        rows = self.rows()
        rows[2], rows[3] = rows[3], rows[2]
        self.assertIsNone(self.call(rows, 2))

    def test_the_constant_without_the_place_restores_the_earlier_resolve(self):
        keep = L.OWN_INPUT_VALUE_TARGETS
        try:
            L.OWN_INPUT_VALUE_TARGETS = ("param:mints", "param:mints_from")
            self.assertIsNone(self.call(self.rows(), 3))
        finally:
            L.OWN_INPUT_VALUE_TARGETS = keep


class TestThePlaceLines(unittest.TestCase):
    def test_the_lines_are_read_from_the_pack_and_hold_on_one_row_each(self):
        with open(PACK, encoding="utf-8") as fh:
            doc = json.load(fh)
        plan = TG.pl1_plan(doc, {})
        self.assertEqual(dict((o, v[0]) for o, v in plan["ops"].items()), dict(pack_places(doc)))
        self.assertEqual([ln["kind"] for ln in plan["lines"]], ["PL1-BIRTH", "PL1-PLACE", "PL1-PLACE", "PL1-PLACE"])
        self.assertEqual([ln["lid"] for ln in plan["lines"]], ["R%d" % (TG.PL1_FIRST + k) for k in range(4)])
        self.assertEqual(plan["lines"][0]["op"], "op:CREATE-SPACE")
        self.assertEqual(TG.pl1_generation_conservation(plan), [])
        self.assertEqual(plan["last_id"], TG.PL1_FIRST + 3)
        self.assertLess(plan["last_id"], 9640)


if __name__ == "__main__":
    unittest.main()
