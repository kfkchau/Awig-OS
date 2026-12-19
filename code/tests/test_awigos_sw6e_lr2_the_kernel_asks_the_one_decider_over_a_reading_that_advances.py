# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the decider asked at the gate's authority step over a reading of the record that grows by each allowed act's own rows).
# HOST ONLY: scratch records and one in-process kernel start in a scratch folder, no guest, no boot. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-PART-LR-2 - THE KERNEL ASKS THE ONE DECIDER OVER A READING THAT ADVANCES BY EACH ACT'S OWN ROWS: tools/constitution/live_reading.py
(load, ask, advance), tools/constitution/scenarios.py (Copy.lay, founded_by_row, class_links: the one rule of the advance) and tools/constitution/sw6e_comparison.py (kind_links_of).
(plan sha256 d217c3e8d3032b911d69fa93ae0ac5b28c42ded58e3f3d14a0ef7ad7588614c3; archi :12597 (1) to (5), :12599.)
Each check is a function that raises on a fault; each plant is the module (or a function of it) made faulty, driven through the SAME check, which must turn red. The six plants of A2: a second copy of the advance;
an act asked at another line than the Record's last; an actor born with no class by an act that states one; a CREATE-OP whose operation is left unborn; a refused act that advances the Record; a module that the
live reading loads and the stick's Python lacks, by name. The kernel-side caller (the test's own, PART SW-1 wires the gate) hooks the authority step of a kernel started in-process.
The binding read for tests/suite_classes.py is the module of the reading: tools/constitution/live_reading.py.
"""
import ast
import contextlib
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
os.environ.setdefault("AWIGOS_GUEST_BLOCKED", "1")
sys.path.insert(0, REPO)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, "src"))
from tools.constitution import scenarios as sc, loop
from tools.constitution import sw6e_comparison as C
from tools.constitution import live_reading as live
from test_awigos_gl1_gate_loop import write_candidate
from test_awigos_sh1_s3a_the_sticks_tree_of_the_shell_and_its_stamp import live_reading_closure

lf = sc.line_form
LIVE_PATH = os.path.join(REPO, "tools", "constitution", "live_reading.py")
STICK_SCRIPT = os.path.join(REPO, "tools", "probe", "make-stick.sh")
# the repository modules that the live reading loads and the stick's tree list does not name, as read when PART LR-2 closed (raised to archi and mgr as stop (f), board line of the close): PART SW-1 closes this gap, and this pin
# turns red the moment the list or the loaded set moves, so that the gap is never left unread.
ABSENT_FROM_THE_STICK_AT_LR2 = frozenset()          # AWIG-SW6E PART STICK-LIST closed the gap: the list names every module the live reading loads, and this pin says so (the module's start modules' own closure is read from the files by s3a's live_reading_closure)


@contextlib.contextmanager
def patched(obj, name, value):
    saved = getattr(obj, name)
    setattr(obj, name, value)
    try:
        yield
    finally:
        setattr(obj, name, saved)


def scratch_dir(extra=()):
    """a candidate copy of the scratch set in the master record's form, with the words that the advance's rows use"""
    d = tempfile.TemporaryDirectory()
    rows = sc.scratch_rows() + [{"actor": sc.CREATOR, "action": sc.CREATE, "object": n} for n in ("CREATE-RELATIONSHIP", "NS", "CREATE-ACCOUNT", "CREATE-OP") + tuple(extra)]
    write_candidate(d.name, rows)
    return d


CLASS_TERM = next(iter(sc.CLASSES["actor"]))          # a class term of the scratch set's actor axis: the act names it by its input


def rows_after(reading, first):
    return [lf.decode_line(ln, reading.record.table)[0] for ln in reading.record.lines[first:]]


# ---------------------------------------------------------------- the checks
def check_one_definition(src):
    """(vi) the module holds no second definition: no call of the Record's growth, of an encoder, of the births' rule, of the class link or of a scaffold; no word of the births' list; its functions are the three and their helpers"""
    tree = ast.parse(src)
    calls = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Call):
            f = n.func
            calls.add(f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", ""))
    banned = set(["grown", "encode_row", "founded_by_row", "class_links", "birth_scaffold", "is_founding_word", "own_founded", "decide", "laid_line", "extra_rows"]) & calls
    assert not banned, "the reading calls what only the advance, the measure or the decider may call: %s" % sorted(banned)
    assert "BIRTH_LINES" not in src, "the births' list is the decider's and the advance's, never the reading's"
    defs = sorted(n.name for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef)))
    assert defs == ["Reading", "ReadingRefused", "_load", "advance", "ask", "load"], "the module holds the three functions and their helpers: %s" % (defs,)


def spy_at(reading, fn):
    """-> the lines at which the measure's own ask was called while `fn` ran"""
    seen = []
    real = C.ask

    def spy(bd, act, births, kind_links=(), place=None):
        seen.append((bd["at"], len(bd["lines"]), bd["record"] is reading.record))
        return real(bd, act, births, kind_links, place)
    with patched(C, "ask", spy):
        fn()
    return seen


def check_asked_at_the_last_line(reading):
    seen = spy_at(reading, lambda: live.ask(reading, "read", "ann", "policy-document", None, {}))
    assert seen, "the measure's own ask was called"
    for at, n, same in seen:
        assert at == len(reading.record.lines) + 1 == n + 1 and same, "the act is asked at the Record's last line (asked at %d, the Record holds %d lines)" % (at, len(reading.record.lines))


def check_a_class_stating_act_births_its_actor_with_its_class(reading):
    n0 = len(reading.record.lines)
    with patched(C, "ACTOR_CLASS_PREFIX", ""):
        g = live.advance(reading, "CREATE-ACCOUNT", "ann", "newbie", None, {"actor_class": CLASS_TERM})
    rows = rows_after(g, n0)
    assert [r["action"] for r in rows] == ["CREATE-ACCOUNT", "CREATE-RELATIONSHIP"], "the act's own row, then the one link: %s" % ([r["action"] for r in rows],)
    assert g.record.table.births["newbie"] == n0 + 1, "the actor is born by the act's own row (line %d), not by a scaffold row: %s" % (n0 + 1, g.record.table.births.get("newbie"))
    link = rows[1]
    assert link["object"] == "newbie" and link["target"].value == CLASS_TERM and link["target"].extra == sc.KIND_WORD, "the actor enters the class that the act states: %s" % (link,)
    assert not any(sc.ACT_CLASS in ln for ln in g.record.lines), "no row leaves the advance with the private key"


def check_an_act_that_states_no_class_lays_no_link(reading):
    n0 = len(reading.record.lines)
    g = live.advance(reading, "CREATE-ACCOUNT", "ann", "plain-newbie", None, {})
    assert [r["action"] for r in rows_after(g, n0)] == ["CREATE-ACCOUNT"], "no class stated, no link laid"


def check_create_op_founds_its_operation(reading):
    n0 = len(reading.record.lines)
    g = live.advance(reading, "CREATE-OP", "ann", "newop", None, {})
    rows = rows_after(g, n0)
    assert [r["action"] for r in rows] == ["CREATE-OP"], "no scaffold row precedes the act's own row: %s" % ([r["action"] for r in rows],)
    assert g.record.table.births["newop"] == n0 + 1, "the operation is born by the CREATE-OP row itself (line %d): %s" % (n0 + 1, g.record.table.births.get("newop"))


def check_a_refused_act_advances_nothing(reading):
    g = live.advance(reading, "CREATE-OP", "ann", "refusedop", None, {}, allowed=False)
    assert g is reading and len(g.record.lines) == len(reading.record.lines) and "refusedop" not in g.record.table.births, "a refused act lays no row and births no name"


def check_a_kind_link_is_laid_by_the_advance(reading):
    """ADDENDUM 10c: the advance lays what the ask bore: the births, then the kind links of the kinds' one reading, then the act's own row"""
    n0 = len(reading.record.lines)
    with patched(C, "kind_links_of", lambda op, obj, tgt, births, bd, res, kinds: [(n, CLASS_TERM) for n in births if n == "brandnew"]):
        g = live.advance(reading, "read", "ann", "brandnew", None, {})
    rows = rows_after(g, n0)
    assert [r["action"] for r in rows][1:] == ["CREATE-RELATIONSHIP", "read"], "birth, kind link, then the act's own row: %s" % ([r["action"] for r in rows],)
    assert rows[1]["object"] == "brandnew" and rows[1]["target"].value == CLASS_TERM, "the link is the kind class's: %s" % (rows[1],)


def check_the_kernel_never_asks_as_a_draft(asked_as_draft):
    assert asked_as_draft and not any(asked_as_draft), "an ask as a draft is the measure's device for a known REFUSED act; the kernel holds no old answer"


def check_stick_holds(loaded, stick_list):
    """a repository module that the live reading loads and the stick's tree list does not name -> raised by name"""
    def named(p):
        return any(p == e or (e.endswith("/") and p.startswith(e)) or (("*" in e) and re.fullmatch(e.replace(".", r"\.").replace("*", "[^/]*"), p)) for e in stick_list)
    absent = sorted(p for p in loaded if not named(p))
    assert not absent, "the stick's tree does not hold: %s" % ", ".join(absent)


def stick_list():
    with open(STICK_SCRIPT, encoding="utf-8") as fh:
        text = fh.read()
    m = re.search(r'^SHELL_TREE_LIST="(.*?)"\n', text, re.S | re.M)
    return m.group(1).replace("\\\n", " ").split()


def loaded_by_the_live_reading(copy_dir):
    """the repository files that a fresh interpreter holds after the module's use on a copy (load, ask, advance; the standard library is the interpreter's own)"""
    prog = ("import sys, os, json; sys.dont_write_bytecode = True; sys.path.insert(0, %r); import tools.constitution.live_reading as L; r = L.load(%r);"
            "L.ask(r, 'read', 'ann', 'policy-document', None, {}); L.advance(r, 'CREATE-OP', 'ann', 'newop', None, {});"
            "print(json.dumps(sorted(os.path.relpath(m.__file__, %r) for m in list(sys.modules.values()) if getattr(m, '__file__', None) and m.__file__.startswith(%r))))") % (REPO, copy_dir, REPO, REPO)
    out = subprocess.run([sys.executable, "-I", "-c", prog], capture_output=True, text=True, timeout=300, cwd=tempfile.gettempdir())
    assert out.returncode == 0, out.stderr[-400:]
    return json.loads(out.stdout.strip().splitlines()[-1])



class TestLiveReading(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.saved = (dict(C.S), dict(C.CFG))
        C.S.clear()
        cls.tmp = scratch_dir()
        cls.reading = live.load(cls.tmp.name)

    @classmethod
    def tearDownClass(cls):
        C.S.clear()
        C.S.update(cls.saved[0])
        C.CFG.clear()
        C.CFG.update(cls.saved[1])
        cls.tmp.cleanup()

    # ---- the three functions on the scratch copy
    def test_load_reads_the_copy_once_into_one_record_and_writes_nothing(self):
        before = sorted(os.listdir(self.tmp.name))
        r = live.load(self.tmp.name)
        self.assertIs(r.record, self.reading.record, "a second load of the same copy reads it again from no file: the one Record")
        self.assertEqual(r.record.lines, sc.Copy(self.tmp.name).lines)
        self.assertEqual(sorted(os.listdir(self.tmp.name)), before, "the reading writes no file and no folder")

    def test_every_case_of_the_scratch_set_asked_through_the_module_gets_the_designs_answer(self):
        cases = [c for c in sc.scratch_cases(self.reading.record) if set(c[1]) == set(("actor", "operation", "object", "target")) and all(c[1].values())]          # a case asked at a line before the last, with a coordinate missing (R14: the act holds a target) or with a situation stated is not an ask of the reading
        self.assertTrue(cases, "the scratch set holds cases that are asked at the end of the record")
        for cid, act, want, want_cite, why in cases:
            v = live.ask(self.reading, act["operation"], act["actor"], act["object"], act.get("target"), {}, as_draft=True)          # the design's cases are drafts: no name is born for them
            self.assertEqual((v["verdict"], v["cite"]), (want, want_cite), "%s: %s" % (cid, why))

    def test_the_module_asks_the_measures_own_ask_with_the_same_act(self):
        seen = []
        real = C.ask

        def spy(bd, act, births, kind_links=(), place=None):
            seen.append((act, births, list(kind_links), place))
            return real(bd, act, births, kind_links, place)
        with patched(C, "ask", spy):
            live.ask(self.reading, "read", "stranger", "policy-document", None, {})
        self.assertEqual([(a["actor"], a["operation"], a["object"], a["target"]) for a, _b, _l, _p in seen], [("stranger", "read", "policy-document", "policy-document")], "R14: no target, the object itself")
        self.assertEqual(seen[0][1], ["stranger"], "the actor that no row bore is born with the act")

    def test_the_two_kind_words_are_one_word(self):
        self.assertEqual(sc.KIND_WORD, C.KIND_WORD)

    def test_one_definition_in_the_module(self):
        with open(LIVE_PATH, encoding="utf-8") as fh:
            check_one_definition(fh.read())

    def test_the_asked_line_is_the_last(self):
        check_asked_at_the_last_line(self.reading)
        g = live.advance(self.reading, "CREATE-OP", "ann", "op-two", None, {})
        check_asked_at_the_last_line(g)

    def test_a_class_stating_act_births_its_actor_with_its_class(self):
        check_a_class_stating_act_births_its_actor_with_its_class(self.reading)
        check_an_act_that_states_no_class_lays_no_link(self.reading)

    def test_create_op_founds_its_operation(self):
        check_create_op_founds_its_operation(self.reading)

    def test_a_refused_act_advances_nothing(self):
        check_a_refused_act_advances_nothing(self.reading)

    def test_the_advance_leaves_the_reading_before_it_as_it_was(self):
        n = len(self.reading.record.lines)
        g = live.advance(self.reading, "CREATE-OP", "ann", "op-three", None, {})
        self.assertEqual(len(self.reading.record.lines), n)
        self.assertEqual((len(g.record.lines), g.advanced), (n + 1, self.reading.advanced + 1))

    # ---- the plants (A2): each fault makes its own check red
    def test_plant_a_second_copy_of_the_advance_turns_the_check_red(self):
        with open(LIVE_PATH, encoding="utf-8") as fh:
            src = fh.read()
        check_one_definition(src)
        for fault in ("\n\ndef advance_again(reading, rows):\n    return reading.record.grown(rows, reading.record.table)\n", "\n\ndef ask_again(reading, act):\n    return loop.decide(act, reading.record)\n"):
            with self.assertRaises(AssertionError):
                check_one_definition(src + fault)

    def test_plant_an_act_asked_at_another_line_turns_the_check_red(self):
        with patched(live.Reading, "last_line", lambda self: 1):
            with self.assertRaises(AssertionError):
                check_asked_at_the_last_line(self.reading)

    def test_plant_an_actor_born_with_no_class_turns_the_check_red(self):
        with patched(C, "actor_class_of", lambda record, op, params, at=None: None):
            with self.assertRaises(AssertionError):
                check_a_class_stating_act_births_its_actor_with_its_class(self.reading)

    def test_plant_a_create_op_whose_operation_is_left_unborn_turns_the_check_red(self):
        with patched(sc, "founded_by_row", lambda record, rows, new: {}):
            with self.assertRaises(AssertionError):
                check_create_op_founds_its_operation(self.reading)
            with self.assertRaises(AssertionError):
                check_a_class_stating_act_births_its_actor_with_its_class(self.reading)

    def test_plant_a_refused_act_that_advances_the_record_turns_the_check_red(self):
        real = live.advance
        with patched(live, "advance", lambda reading, op, actor, obj, tgt=None, params=None, allowed=True, word=None: real(reading, op, actor, obj, tgt, params, True, word)):
            with self.assertRaises(AssertionError):
                check_a_refused_act_advances_nothing(self.reading)

    def test_the_advance_lays_the_kind_links_of_the_births_the_ask_bore(self):
        check_a_kind_link_is_laid_by_the_advance(self.reading)

    def test_plant_an_advance_that_lays_no_kind_link_turns_the_check_red(self):
        real = sc.Copy.lay          # the fault: the advance hands the lay no kind link
        with patched(sc.Copy, "lay", lambda self, record, tuples, kind_links=(), places=None: real(self, record, tuples, (), places)):
            with self.assertRaises(AssertionError):
                check_a_kind_link_is_laid_by_the_advance(self.reading)

    def test_plant_a_module_the_stick_lacks_turns_the_check_red_by_name(self):
        listed = stick_list()
        check_stick_holds(["tools/constitution/loop.py", "tools/refound/line_form.py"], listed)
        lacking = "tools/constitution/math_census.py"          # a repository module that the list does not name (read below, never assumed)
        self.assertTrue(os.path.isfile(os.path.join(REPO, lacking)))
        with self.assertRaises(AssertionError) as cm:
            check_stick_holds(["tools/constitution/loop.py", lacking], listed)
        self.assertIn(lacking, str(cm.exception))
        with self.assertRaises(AssertionError) as cm:
            check_stick_holds(["tools/constitution/loop.py", "tools/constitution/live_reading.py"], [x for x in listed if "loop.py" in x])
        self.assertIn("tools/constitution/live_reading.py", str(cm.exception))

    def test_the_stick_names_every_file_the_live_reading_loads_by_import_or_by_path(self):
        """the files read from the sources (imports, import_module of a tools name, a loader of a file of its folder): each is named by the list. The runtime set below sees the modules in sys.modules only; a file loaded by its path is not one."""
        closure = live_reading_closure()
        check_stick_holds(closure, stick_list())
        self.assertIn("tools/refound/table_gen.py", closure)          # loaded by its path (new_founding): the case the runtime set cannot see
        self.assertEqual(sorted(p for p in closure if not os.path.isfile(os.path.join(REPO, p))), [])

    def test_the_gap_between_the_live_reading_and_the_sticks_tree_is_the_one_raised_at_the_close(self):
        loaded = [p for p in loaded_by_the_live_reading(self.tmp.name) if p.startswith(("tools/constitution/", "tools/refound/"))]
        listed = stick_list()
        try:
            check_stick_holds(loaded, listed)
            absent = frozenset()
        except AssertionError as e:
            absent = frozenset(x.strip() for x in str(e).split(":", 1)[1].split(","))
        self.assertEqual(absent, ABSENT_FROM_THE_STICK_AT_LR2, "the modules the stick's tree does not hold (stop (f) of the plan): this pin moves only when the list or the loaded set moves")



if __name__ == "__main__":
    unittest.main()
