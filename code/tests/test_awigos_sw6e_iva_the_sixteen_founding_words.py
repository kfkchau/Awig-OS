# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the tool that lifts the translated scratch output of the rule table to the new written form: here the sixteen
# rows that state the law's word for 'this act founds a thing'). HOST ONLY: scratch copies, no guest, no boot, no lock; the real pack and the held world are only read. NON-GOAL: no offensive capability.
# Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-PIV-A - THE SIXTEEN ROWS THAT SAY AN OPERATION FOUNDS A THING STAND IN THE CREATOR'S BLOCK: tools/refound/lift.py (the resolve of a mints or mints_from value),
tools/refound/table_gen.py (the birth of the one value word no input names) and tools/refound/new_founding.py (the part's piece of the combined table).
(plan sha256 5cfdbe73a272a94e3facc511a449593cc49d5cfbf925a3b5a4295efba49027fa, with [S0], [B1], [T1], and the board line :12018. The binding read for tests/suite_classes.py is the tool's path: tools/refound/lift.py.)

HOST ONLY. Two kinds of input. (1) Crafted rows, run through the lift's own function alone. (2) The REAL input: the driver (tools/refound/new_founding.py, loaded as a program and never edited) runs once over COPIES of the
founding pack and the held world with the chain's step-1 flags; the output read is the step's FINAL folder (actor-classes/), the one step 2 of the chain reads. The sixteen rows are read BY COMMAND from that copy:
a row of the act CREATE-OP whose object carries the detail <mints or mints_from id>-<value id>. Each of the 13 mints rows names an INPUT of its own operation (a declaration row of the same operation carries the
value's id as its target); each of the 3 mints_from rows names the ONE born name record_coordinate. The plants: one row taken out of a scratch copy; a value that is an input of ANOTHER operation; the constant
DF_OBSERVED_CHOICES set to True (the writer's own switch, which places every held value and so moves the whole output); the constant that turns the new resolve off; the constant that turns the birth off.
"""
import collections
import hashlib
import os
import re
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


L = _load("awigos_sw6e_iva_lift", "lift.py")
TG = _load("awigos_sw6e_iva_table_gen", "table_gen.py")

PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
HELD = os.path.join(REPO, "planning", "method", "AWIG-HELD-WORLD-COPY-govos-w4-rec-2026-09-10.jsonl")
STREAM = os.path.join(REPO, "planning", "evidence", "C9-P5c0-THE-COPIER-WALK-SPIKE", "Q1-hash-acts.txt")
FLAGS = ["--round", "--by-reference", "--held-world-candidate", "--skip-own-checks", "--ledger-rows", "--definitions", "--actor-classes"]

# the sixteen of pre-flight ADD6 section 1: operation -> (routing attribute, the value word)
SIXTEEN = collections.OrderedDict([
    ("op:REGISTER-CAPABILITY", ("mints", "driver")), ("op:MEM-GRANT", ("mints", "region")), ("op:COMMS-OPEN", ("mints", "channel")), ("op:MOUNT", ("mints", "mount_point")),
    ("op:CREATE-OBLIGATION", ("mints", "rule_id")), ("op:CREATE-ACCOUNT", ("mints", "account_id")), ("op:CREATE-SPACE", ("mints", "name")), ("op:CREATE-ROLE", ("mints", "name")),
    ("op:GRANT", ("mints", "grant_id")), ("op:SEAL-SECRET", ("mints", "name")), ("op:MAP-UID", ("mints", "uid")), ("op:SESSION-OPEN", ("mints", "session_id")),
    ("op:SOCKET-OPEN", ("mints", "socket")),
    ("op:FILE-CREATE", ("mints_from", "record_coordinate")), ("op:FILE-MKDIR", ("mints_from", "record_coordinate")), ("op:FILE-SYMLINK", ("mints_from", "record_coordinate"))])
LANDINGS = ("object", "target", "content", "payload", "time")          # the words after the colon of a declaration row's target (the field the input lands in)
# AWIG-SW6E PART LF-1 STEP 1 (pins4): the figures 14015 (the lines of step 1's final candidate) and 274 (the held list) are no longer typed. They are READ from the same driver run once more with the lift's own switch CHECK_WORD_ROWS off
# (the lift before the check keys became rows), and the live run must differ from it by exactly what the switch writes: every check-key row that the held list lets go is one more line, and every name it births is one more line.


def read_sixteen(folder, lines=None):
    """-> (problems, rows). folder: step 1's final folder (candidate-founding.lines, candidate-names.tsv). lines: the rows to read instead of the file's (a plant)."""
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
            lines = fh.read().split("\n")
            lines = [x for x in lines if x]
    rows = [x.split("\t")[0].split(" ") for x in lines]
    co, rel, mints, mf = by["CREATE-OP"][0], by["op:CREATE-RELATIONSHIP"][0], by["mints"][0], by["mints_from"][0]
    inputs, found = collections.defaultdict(set), []
    for pos, r in enumerate(rows):
        if r[1] == rel and ":" in r[3] and r[3].partition(":")[2] in LANDINGS:
            inputs[r[2]].add(r[3].partition(":")[0])
        if r[1] == co and ":" in r[2]:
            op, _, det = r[2].partition(":")
            p, _, v = det.partition("-")
            if p in (mints, mf):
                found.append((pos, op, names[op], names[p], v, names[v]))
    problems = []
    got = collections.Counter(f[2] for f in found)
    for op, (attr, word) in SIXTEEN.items():
        if got.get(op, 0) != 1:
            problems.append("%s carries %d rows of its %s, it owes exactly one" % (op, got.get(op, 0), attr))
    if len(found) != len(SIXTEEN):
        problems.append("%d rows carry the mints or mints_from id, the plan owes %d" % (len(found), len(SIXTEEN)))
    births = [i for i, r in enumerate(rows) if r[1] == by["CREATE-INFO"][0] and r[2] in by.get("record_coordinate", [])]
    for pos, op, opname, pname, vid, vname in found:
        attr, word = SIXTEEN.get(opname, (None, None))
        if attr is None:
            problems.append("%s is no operation of the sixteen" % opname)
            continue
        if pname != attr or vname != word:
            problems.append("%s: its detail is %s-%s, the plan owes %s-%s" % (opname, pname, vname, attr, word))
        if word == "record_coordinate":
            # NOTE[P6-PINS] PART P6 declares record_coordinate as an input (landing object) of each of the three operations, so the word has two names: the one the birth line makes (the one the row names) and the input's own. The row's name is born exactly once before the row; the other name is the operation's declared input.
            own = [i for i, r in enumerate(rows) if r[1] == by["CREATE-INFO"][0] and r[2] == vid]
            others = [x for x in by.get("record_coordinate", []) if x != vid]
            if vid not in by.get("record_coordinate", []) or len(own) != 1 or own[0] >= pos:
                problems.append("%s: record_coordinate is not born exactly once before its row" % opname)
            if len(others) != 1 or others[0] not in inputs[op]:
                problems.append("%s: record_coordinate is not declared as an input of the operation (PART P6)" % opname)
        elif vid not in inputs[op]:
            problems.append("%s: its value %s (%s) is no input of the operation itself" % (opname, vid, vname))
    return problems, found, rows, names


class TestTheSixteen(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="awigos-sw6e-iva-")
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

    def ref_figures(self):
        """-> (candidate lines, names lines, held-list lines) of the reference run (the lift's check-key switch off), made once."""
        cls = type(self)
        if not hasattr(cls, "_ref"):
            out = self._plant_run("nf.L.CHECK_WORD_ROWS = False", "ref-off")
            def n(path):
                with open(path, encoding="utf-8") as fh:
                    return len([x for x in fh.read().split("\n") if x])
            cls._ref = self.figures_of(out)
            cls._ref_out = out
        return cls._ref

    @staticmethod
    def figures_of(out):
        """-> (candidate lines, names lines, held-list lines) of the run whose final folder is `out`."""
        def n(path):
            with open(path, encoding="utf-8") as fh:
                return len([x for x in fh.read().split("\n") if x])
        return n(os.path.join(out, "candidate-founding.lines")), n(os.path.join(out, "candidate-names.tsv")), n(os.path.join(os.path.dirname(out), "HELD-INTERIM.tsv")) - 1

    @staticmethod
    def read_run(out):
        """-> (the set of the names, a Counter of the lines, the lines) of a run's final folder, each line with its ids decoded to the names (the first column of the line: the three times are the same on every line)."""
        names = {}
        with open(os.path.join(out, "candidate-names.tsv"), encoding="utf-8") as fh:
            for ln in fh.read().split("\n"):
                p = ln.split("\t")
                if len(p) >= 2:
                    names[p[0]] = p[1]
        with open(os.path.join(out, "candidate-founding.lines"), encoding="utf-8") as fh:
            raw = [x.split("\t")[0] for x in fh.read().split("\n") if x]
        dec = [re.sub(r"z\.[0-9A-Za-z]+", lambda m: "<%s>" % names.get(m.group(0), m.group(0)), x) for x in raw]
        return set(names.values()), collections.Counter(dec), dec

    def twin_term(self, ref_out, live_out):
        """THE ONE TERM OF BUILD 5B-1 (mtr's condition, board line of mgr): the band's rows name check parameters as values (the thing check-key:<name>). With the switch OFF the check part holds the rows that would birth check-key:action and
        check-key:operator, so the reference run holds each of them as a separate name SPELLED check-key:... (born by the names part, with the class-link lines of a typed name), and the live run holds the bare name that the check part births, which
        carries fewer of those lines. -> (the term, its words). Counted from the two runs' own files, never typed: the names of the band's P-form values that the reference run spells check-key:... and the live run does not; their lines in the reference run;
        less the names themselves (names_ref counts them once each, and the equality counts a name as one line); plus the lines that the live run holds for the same shapes under the bare spelling and the reference run does not (the twin's lines)."""
        band_named = set(e[4] for e in TG.b5b1_read()["DETAIL"] if e[3] == "P")
        ref_names, ref_count, ref_lines = self.read_run(ref_out)
        live_names, live_count, _l = self.read_run(live_out)
        stray = sorted(x for x in band_named if x in ref_names and x not in live_names)
        lines = [l for l in ref_lines if any("<%s>" % x in l for x in stray)]
        shapes = collections.Counter(l.replace("<check-key:", "<") for l in lines)
        twin = sum(min(c, max(0, live_count[t] - ref_count[t])) for t, c in shapes.items())
        return -(len(lines) - len(stray) - twin), "the term %d: the reference run spells %s as separate names (%d lines, %d names), the live run holds the bare names (%d of the same lines)" % (-(len(lines) - len(stray) - twin), stray or "no name", len(lines), len(stray), twin)

    def live_figures(self):
        def n(path):
            with open(path, encoding="utf-8") as fh:
                return len([x for x in fh.read().split("\n") if x])
        return n(os.path.join(self.out, "candidate-founding.lines")), n(os.path.join(self.out, "candidate-names.tsv")), n(os.path.join(self.run1, "HELD-INTERIM.tsv")) - 1

    def test_the_figures_of_the_final_candidate_and_the_held_list_move_by_what_the_check_key_switch_writes(self):
        (rows_ref, names_ref, held_ref), (rows, names, held) = self.ref_figures(), self.live_figures()
        self.assertGreater(held_ref, held, "the switch lets held check-key rows go")
        self.assertGreater(names, names_ref, "the switch births the words those rows name")
        term, why = self.twin_term(type(self)._ref_out, self.out)
        self.assertEqual(rows - rows_ref, (held_ref - held) + (names - names_ref) + term, "each row let go is one line and each name born is one line, less BUILD 5B-1's one term (%s) %r %r" % (why, (rows_ref, names_ref, held_ref), (rows, names, held)))

    def test_plant_the_band_taken_out_of_both_runs_the_term_is_zero_and_the_old_equality_holds(self):
        ref_out = self._plant_run("nf.L.CHECK_WORD_ROWS = False\nnf.tg.B5B1_ON = False", "ref-noband")
        live_out = self._plant_run("nf.tg.B5B1_ON = False", "live-noband")
        term, why = self.twin_term(ref_out, live_out)
        self.assertEqual(term, 0, why)
        (rows_ref, names_ref, held_ref), (rows, names, held) = self.figures_of(ref_out), self.figures_of(live_out)
        self.assertEqual(rows - rows_ref, (held_ref - held) + (names - names_ref), "each row let go is one line and each name born is one line (the old equality, the band out of both runs)")

    # ---- A1: the sixteen rows stand
    def test_the_sixteen_rows_stand(self):
        problems, found, rows, names = read_sixteen(self.out)
        self.assertEqual(problems, [])
        self.assertEqual(len(found), 16)
        self.assertEqual(sum(1 for f in found if f[3] == "mints"), 13)
        self.assertEqual(sum(1 for f in found if f[3] == "mints_from"), 3)
        self.assertEqual(len(rows), self.live_figures()[0])          # the lines read back by the sixteen's own reader are the file's lines; the figure itself is tested against the reference run above

    def test_the_held_list_holds_none_of_the_sixteen(self):
        with open(os.path.join(self.run1, "HELD-INTERIM.tsv"), encoding="utf-8") as fh:
            held = fh.read().split("\n")
        self.assertEqual([x for x in held if "param:mints" in x], [])
        self.assertEqual(len([x for x in held if x]) - 1, self.live_figures()[2])          # the held list is read from the run's own file; its figure against the reference run is tested above (the switch lets held check-key rows go)
        self.assertLessEqual(len([x for x in held if x]) - 1, self.ref_figures()[2])

    def test_the_driver_and_the_socket_rows_name_the_input_not_the_thing(self):
        """The two rows that stood at the base named the THING of the same bare spelling (a second birth of the name); they name the input now."""
        problems, found, rows, names = read_sixteen(self.out)
        for f in found:
            if f[2] in ("op:REGISTER-CAPABILITY", "op:SOCKET-OPEN"):
                born = [k for k, v in names.items() if v == f[5]]
                self.assertEqual(len(born), 2)          # the bare name is born twice (the thing and the input): the row must name the one that is an input of the operation
                self.assertIn(f[4], born)

    # ---- A2: the plants (each turns the reading red)
    def test_plant_one_row_taken_out(self):
        problems, found, rows, names = read_sixteen(self.out)
        with open(os.path.join(self.out, "candidate-founding.lines"), encoding="utf-8") as fh:
            lines = [x for x in fh.read().split("\n") if x]
        victim = [f for f in found if f[2] == "op:MEM-GRANT"][0][0]
        cut = lines[:victim] + lines[victim + 1:]
        bad, found2, _r, _n = read_sixteen(self.out, cut)
        self.assertEqual(len(found2), 15)
        self.assertTrue(any("op:MEM-GRANT carries 0 rows" in p for p in bad), bad)

    def test_plant_a_value_that_is_an_input_of_another_operation(self):
        problems, found, rows, names = read_sixteen(self.out)
        with open(os.path.join(self.out, "candidate-founding.lines"), encoding="utf-8") as fh:
            lines = [x for x in fh.read().split("\n") if x]
        mem = [f for f in found if f[2] == "op:MEM-GRANT"][0]
        other = [f for f in found if f[2] == "op:COMMS-OPEN"][0]          # the input 'channel' of COMMS-OPEN
        parts = lines[mem[0]].split("\t")
        row = parts[0].split(" ")
        op, _, det = row[2].partition(":")
        row[2] = "%s:%s-%s" % (op, det.partition("-")[0], other[4])
        parts[0] = " ".join(row)
        lines[mem[0]] = "\t".join(parts)
        bad, _f, _r, _n = read_sixteen(self.out, lines)
        self.assertTrue(any("op:MEM-GRANT" in p for p in bad), bad)

    def test_plant_df_observed_choices_true(self):
        out = self._plant_run("nf.DF_OBSERVED_CHOICES = True", "plant-df")
        with open(os.path.join(out, "candidate-founding.lines"), "rb") as fh:
            moved = len([x for x in fh.read().split(b"\n") if x])
        self.assertNotEqual(moved, self.live_figures()[0])          # the writer's switch places every held value: the whole output moves, the figure of this part turns red

    def test_plant_the_resolve_turned_off(self):
        out = self._plant_run("nf.L.OWN_INPUT_VALUE_TARGETS = ()", "plant-off")
        bad, found, _r, _n = read_sixteen(out)
        self.assertTrue(bad)
        self.assertEqual(len(found), 5)          # the two the earlier resolve found (they name the THING, not the input) and the three of record_coordinate, which the birth line makes resolvable
        self.assertTrue(any("is no input of the operation itself" in p for p in bad), bad)

    def test_plant_the_birth_turned_off(self):
        out = self._plant_run("nf.tg.VW1_BIRTHS = False\nnf.L.DECLARE_EVERY_NAME = False", "plant-nobirth")          # NOTE[P6-PINS] the lift of PART P6 now declares record_coordinate (landing object) on its own; the plant turns that switch off with the birth, so the premise of the plant (no input of the word) holds as it did
        bad, found, _r, names = read_sixteen(out)
        self.assertTrue(bad)
        self.assertNotIn("record_coordinate", names.values())


class TestTheLiftsOwnInputResolve(unittest.TestCase):
    """Crafted rows, the lift's function alone (no driver)."""

    def rows(self):
        return [
            {"actor": "A", "action": "found-name", "object": "param:region"},                                              # 0
            {"actor": "A", "action": "found-name", "object": "param:size"},                                                # 1
            {"actor": "A", "action": "declare-input", "object": "op:X", "target": "param:region"},                       # 2
            {"actor": "A", "action": "parameter", "object": "op:X", "target": "param:mints", "payload": {"value": "region"}},    # 3 own input
            {"actor": "A", "action": "parameter", "object": "op:Y", "target": "param:mints", "payload": {"value": "region"}},    # 4 an input of ANOTHER operation
            {"actor": "A", "action": "parameter", "object": "op:X", "target": "param:copied_to", "payload": {"value": "region"}}, # 5 not a routing target
            {"actor": "A", "action": "parameter", "object": "op:X", "target": "param:mints_from", "payload": {"value": "record_coordinate"}},    # 6 no input of that word
            {"actor": "A", "action": "declare-input", "object": "op:X", "target": "param:size"},                         # 7 declared AFTER row 3's twin below
            {"actor": "A", "action": "parameter", "object": "op:X", "target": "param:mints", "payload": {"value": "size"}},     # 8
        ]

    def call(self, rows, i):
        byobj = collections.defaultdict(list)
        for j, r in enumerate(rows):
            byobj[r["object"]].append(j)
        births = {}
        for j, r in enumerate(rows):
            births.setdefault(r["object"], j)
        return L.own_input_of_value(rows, i, byobj, lambda n: n if n in births else None)

    def test_an_own_input_resolves_to_the_input(self):
        self.assertEqual(self.call(self.rows(), 3), "param:region")
        self.assertEqual(self.call(self.rows(), 8), "param:size")

    def test_an_input_of_another_operation_does_not_resolve(self):
        self.assertIsNone(self.call(self.rows(), 4))

    def test_only_the_two_targets_read_it(self):
        self.assertIsNone(self.call(self.rows(), 5))

    def test_a_word_no_input_names_does_not_resolve(self):
        self.assertIsNone(self.call(self.rows(), 6))

    def test_the_declaration_must_come_before_the_row(self):
        rows = self.rows()
        rows[2], rows[3] = rows[3], rows[2]          # the parameter row now stands before the declaration
        self.assertIsNone(self.call(rows, 2))

    def test_the_constant_empty_restores_the_earlier_resolve(self):
        keep = L.OWN_INPUT_VALUE_TARGETS
        try:
            L.OWN_INPUT_VALUE_TARGETS = ()
            self.assertIsNone(self.call(self.rows(), 3))
        finally:
            L.OWN_INPUT_VALUE_TARGETS = keep


class TestTheBirthLine(unittest.TestCase):
    def test_one_line_for_the_one_word(self):
        import json
        with open(PACK, encoding="utf-8") as fh:
            doc = json.load(fh)
        plan = TG.vw1_plan(doc, {})
        self.assertEqual([ln["name"] for ln in plan["lines"]], ["record_coordinate"])
        ln = plan["lines"][0]
        self.assertEqual((ln["lid"], ln["op"], ln["where"]), ("R%d" % TG.VW1_FIRST, "op:FILE-CREATE", "BEFORE"))
        self.assertEqual(plan["words"]["record_coordinate"], ["op:FILE-CREATE", "op:FILE-MKDIR", "op:FILE-SYMLINK"])
        self.assertEqual(TG.vw1_generation_conservation(plan), [])
        self.assertTrue(9633 < TG.VW1_FIRST < 9640)          # the band between TH1B's landing lines and the levels'


def composer_calls(src_text, fn_name):
    """-> problems: the function `fn_name` of the source text must call compose_pack_table( and must not render the VW1 block itself (one table, one composer)."""
    import re
    m = re.search(r"^def %s\(.*?(?=^def |\Z)" % fn_name, src_text, re.S | re.M)
    if not m:
        return ["%s not found" % fn_name]
    body, out = m.group(0), []
    if "compose_pack_table(" not in body:
        out.append("%s does not call compose_pack_table" % fn_name)
    if "render_vw1_table(" in body:
        out.append("%s composes the value-words block itself" % fn_name)
    return out


class TestOneTableOneComposer(unittest.TestCase):
    """Board :12030 (mtr): the driver (new_founding.build_pack_table) and the tool (table_gen.th1_pack_table) call ONE function, table_gen.compose_pack_table, so they compose the same bytes."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="awigos-sw6e-iva-oc-")
        for n, src in (("pack-copy.json", PACK), ("held-copy.jsonl", HELD), ("stream-copy.txt", STREAM)):
            shutil.copy(src, os.path.join(cls.tmp, n))
        cls.NF = _load("awigos_sw6e_iva_new_founding", "new_founding.py")
        a = cls.NF.parse_args(["--pack", cls.tmp + "/pack-copy.json", "--held-world", cls.tmp + "/held-copy.jsonl", "--obs-stream", cls.tmp + "/stream-copy.txt", "--out", cls.tmp + "/out", "--skip-own-checks"] + FLAGS[:2])
        cls.ctx = cls.NF.Context(a)
        cls.a = a
        cls.driver = cls.NF.build_pack_table(cls.ctx, os.path.join(cls.tmp, "drv"))
        cls.tool = TG.th1_pack_table(cls.ctx.doc, cls.ctx.t2_entries, cls.ctx.app_rows, cls.ctx.table2, a.table2, cls.ctx.pack, a.inventory, os.path.join(cls.tmp, "tool"))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_the_driver_and_the_tool_compose_the_same_bytes(self):
        self.assertEqual(self.driver["text"], self.tool)
        self.assertIn("R%d " % TG.VW1_FIRST, self.tool, "the value-words block is in the one table")
        self.assertEqual(self.driver["problems"], [])

    def test_both_call_the_one_function_and_neither_renders_the_block(self):
        import inspect
        self.assertEqual(composer_calls(inspect.getsource(self.NF), "build_pack_table"), [])
        self.assertEqual(composer_calls(inspect.getsource(TG), "th1_pack_table"), [])

    def test_plant_a_tool_table_without_the_block_is_not_the_drivers(self):
        lines = self.tool.split("\n")
        cut = [x for x in lines if not x.startswith("R%d " % TG.VW1_FIRST)]
        self.assertNotEqual(len(cut), len(lines), "the plant removes the block's line")
        self.assertNotEqual(self.driver["text"], "\n".join(cut))

    def test_plant_a_second_composer_is_found_by_the_structural_check(self):
        import inspect
        src = inspect.getsource(TG).replace("return compose_pack_table(doc, app_rows", "return render_vw1_table(doc, app_rows", 1)
        self.assertTrue(composer_calls(src, "th1_pack_table"))
        src2 = inspect.getsource(self.NF).replace("tg.compose_pack_table(", "tg.render_v1_table(", 1)
        self.assertTrue(composer_calls(src2, "build_pack_table"))


if __name__ == "__main__":
    unittest.main()
