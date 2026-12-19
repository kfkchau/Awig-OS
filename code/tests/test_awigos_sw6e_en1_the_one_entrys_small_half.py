# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the one entry's ask hands the act's object to the readers and names the situations that no reading valued; the one writer lays the place link of a thing that a written act bears). HOST ONLY: stub records and scratch copies, no guest, no boot. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-EN-1 - THE ONE ENTRY's SMALL HALF: tools/constitution/write_acts.py (ask), tools/constitution/one_writer.py (rows_of, place_of, place_link) and experiment/shell/shell_lines.py (after_lines).
(plan sha256 efdc64b14b243ef060463ada1218a59c51e5cec429ddc603b363faf7efaffb71, with archi's [A1] and [A2].)
The binding read for tests/suite_classes.py is the tool's path: tools/constitution/write_acts.py.

(A1 i) BY THE MATH, over RANDOM draws from a fixed seed list (never the clock): a record's rules name random situation axes, a random subset of them valued by a reading; the ask carries what a reading gave and nothing else, never an inside value;
a written act with an unread axis is never written (the decider's default refusal, a stub that holds the decider's one law for an axis: an act that lacks an axis a rule names is refused); with every axis read the verdict equals the decider's on the read values;
the question's unread list EQUALS the axes that a rule names less the axes a reading valued; the place link of a thing that a written act bears is the place that PL-1's one reading gives (the mother space, or the input a place row names), one link beside the kind link.
(A2) PLANTS: an unread axis carried at its inside value again; a written act with an unread axis written; a question answering a plain ALLOWED over an unread axis; a thing borne by a written act with no place row; a second reading of a place beside PL-1's.
Each check is a function; each plant turns one reading and the same check refuses it; the unplanted control is green.
Over the made copy (EN1_MADE=<a folder holding candidate-founding.lines and candidate-names.tsv>): the real decider answers the stick's own acts and a typed CREATE-OP carries its place link and is allowed.
"""
import ast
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

from tools.constitution import write_acts as wa          # noqa: E402
from tools.constitution import one_writer as ow          # noqa: E402
from tools.refound import lift as L                      # noqa: E402

SEEDS = tuple(range(3, 3 + 40 * 8, 8))
SITUATION = "situation:"
WRITE_ACTS = os.path.join(REPO, "tools", "constitution", "write_acts.py")
ONE_WRITER = os.path.join(REPO, "tools", "constitution", "one_writer.py")
SHELL_LINES = os.path.join(REPO, "experiment", "shell", "shell_lines.py")
MADE = os.environ.get("EN1_MADE")


class StubRec(object):
    """A record that holds only what the ask reads of it: the operation's set and the member form of a line."""
    def term_set(self, axis, op, at):
        return frozenset((op,))

    def lists_a_member_at(self, line):
        return False


class StubScn(object):
    """The scenarios' two readings, drawn: `named` = {axis: inside value}, `valued` = {axis: 'passes'|'fails'} for the axes a reading values."""
    def __init__(self, named, valued, seen):
        self.named, self.valued, self.seen = named, valued, seen

    def situation_axes(self, record, op, at, obj=None):
        return dict(self.named)

    def read_prior_axes(self, record, op, obj, at, named=None, tgt=None, details=None):
        return dict((a, v) for a, v in self.valued.items() if a in named)


class StubLoop(object):
    """The decider's one law for an axis, as the checker holds it: an act that lacks an axis that a rule in force names is refused by the law's default (L4); an act that carries every axis is allowed when no axis fails."""
    SITUATION = SITUATION
    ALLOW, REFUSE = "ALLOW", "REFUSE"

    def __init__(self, named, valued=None, seen=None):
        self.named, self.valued, self.seen = named, dict(valued or {}), [] if seen is None else seen

    def decide(self, act, rec, rows, form=None, details=None):
        self.seen.append((act["object"], act["target"]))          # the one reader is handed the act's own object and target
        unread = [ax for ax in self.named if ax not in self.valued and ax not in act]          # BUILD 5C: an axis that no reading values and the caller does not carry is UNREAD: the form refuses by its name
        if unread:
            return {"verdict": "REFUSE", "cite": "form:check-unread", "by": "form", "axes": [unread[0]], "at": act["at"], "unread": unread}
        failed = [ax for ax in self.named if act.get(ax, self.valued.get(ax)) == "fails"]
        return {"verdict": "REFUSE" if failed else "ALLOW", "cite": "R" if failed else "rule", "by": "rule", "axes": sorted(self.named), "at": act["at"]}


def draw(seed):
    rng = random.Random(seed)
    axes = ["%s%d" % (SITUATION, i) for i in range(rng.randint(0, 5))]
    named = dict((a, rng.choice(("inside", "outside"))) for a in axes)
    valued = dict((a, rng.choice(("passes", "fails"))) for a in axes if rng.random() < 0.6)
    return named, valued, "thing-%d" % rng.randint(1, 99)


def ask_with(named, valued, obj, ask=None):
    """-> (answer, the (object, target) pairs the readings were handed): the ask over the drawn readings."""
    seen = []
    scn_, loop_ = StubScn(named, valued, seen), StubLoop(named, valued, seen)
    keep = wa.scn, wa.loop
    wa.scn, wa.loop = scn_, loop_
    try:
        told = {"actor": "owner", "operation": "OP", "object": obj, "target": "tgt-" + obj, "rows": [], "line": 7, "form": None}
        return (ask or wa.ask)(StubRec(), told, 7), seen
    finally:
        wa.scn, wa.loop = keep


# ----------------------------------------------------------------------------------------------------- the checks (each raises on a fault)

def check_unread_list(named, valued, obj, ask=None):
    v, seen = ask_with(named, valued, obj, ask)
    want = [a for a in named if a not in valued]
    if v.get("unread") != want:
        raise AssertionError("the unread list %r is not the named axes less the valued ones %r" % (v.get("unread"), want))
    if seen != [(obj, "tgt-" + obj)]:
        raise AssertionError("the readings were not handed the act's object and target: %r" % (seen,))


def check_unread_is_never_carried_inside(named, valued, obj, ask=None):
    """with an unread axis the act is refused (never written); with every axis read, the verdict equals the decider's on the read values."""
    v, _ = ask_with(named, valued, obj, ask)
    unread = [a for a in named if a not in valued]
    if unread:
        if v["verdict"] != "REFUSE" or v["cite"] != "form:check-unread":
            raise AssertionError("an act with the unread axes %r was answered %s %s" % (unread, v["verdict"], v["cite"]))
    else:
        want = StubLoop(named, valued, []).decide({"object": obj, "target": "tgt-" + obj, "at": 7}, None, [])
        if (v["verdict"], v["cite"]) != (want["verdict"], want["cite"]):
            raise AssertionError("with every axis read the verdict %r differs from the decider's %r" % ((v["verdict"], v["cite"]), (want["verdict"], want["cite"])))


def check_no_plain_allowed(named, valued, obj, ask=None):
    v, _ = ask_with(named, valued, obj, ask)
    if v["verdict"] == "ALLOW" and [a for a in named if a not in valued]:
        raise AssertionError("a question over an unread situation answered a plain ALLOWED")


def written(ask_fn, named, valued, obj):
    """the one writer's rule for a written act: nothing is written unless the answer is ALLOW (one_writer.finish)."""
    v, _ = ask_with(named, valued, obj, ask_fn)
    return v["verdict"] == "ALLOW"


def check_unread_is_not_written(named, valued, obj, ask=None):
    if [a for a in named if a not in valued] and written(ask or wa.ask, named, valued, obj):
        raise AssertionError("a written act with an unread axis was written")


ROOT = "space:root"          # the record's own mother space as loop.py Record.root reads it (the same name the pack's reading gave)


def check_place_rows(rows_of, name, place):
    """a thing that a written act bears has ONE place link beside its kind link, to the place that PL-1's one reading gives."""
    rows = rows_of(name, None, place)
    links = [r for r in rows if r.get("action") == ow.KIND_LINK]
    places = [r for r in links if ow.plain(r.get("target")) != ow.KIND_CLASS]
    if len(places) != 1:
        raise AssertionError("the rows of %s hold %d place links, not one: %r" % (name, len(places), rows))
    if ow.plain(places[0]["target"]) != place or places[0]["object"] != name:
        raise AssertionError("the place link %r is not the place %r that the one reading gives" % (places[0], place))
    if len(links) != 2:
        raise AssertionError("a bare line holds the kind link and the place link: %r" % (rows,))


def source_reads_no_pack(path_text):
    """-> True when the source names no founding pack, imports no lift (or any module of the chain's tools beyond loop, region_query, line_form) and holds no second reading of a payload's 'space' (archi's [A3])."""
    tree = ast.parse(path_text)
    mods = [n.module or "" for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)] + [a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names]
    names = [a.name for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) for a in n.names]
    chain = [m for m in mods if m.endswith(".lift") or m.endswith("authority")] + [x for x in names if x in ("lift", "authority")]
    own = [n for n in ast.walk(tree) if isinstance(n, ast.Constant) and n.value in ("space", "founding-pack.json")]
    return not chain and not own and "PACK_FILE" not in path_text


class TestByTheMath(unittest.TestCase):
    def test_every_draw_passes_the_checks(self):
        cases = 0
        for seed in SEEDS:
            named, valued, obj = draw(seed)
            check_unread_list(named, valued, obj)
            check_unread_is_never_carried_inside(named, valued, obj)
            check_no_plain_allowed(named, valued, obj)
            check_unread_is_not_written(named, valued, obj)
            cases += 1
        self.assertEqual(cases, len(SEEDS))

    def test_the_draws_hold_both_kinds(self):
        kinds = set()
        for seed in SEEDS:
            named, valued, _ = draw(seed)
            kinds.add(bool([a for a in named if a not in valued]))
        self.assertEqual(kinds, {True, False}, "the fixed seeds must draw acts with an unread axis and acts with none")

    def test_a_bare_create_op_lies_in_the_place_of_the_one_reading(self):
        for seed in SEEDS:
            check_place_rows(ow.rows_of, "new-thing-%d" % seed, ROOT)

    def test_the_pack_path_absent_the_place_link_is_still_into_the_records_root(self):
        import builtins
        real = builtins.open

        def no_pack(f, *a, **k):
            if "founding" in str(f):
                raise AssertionError("the one writer opened %s" % (f,))
            return real(f, *a, **k)
        builtins.open = no_pack
        try:
            check_place_rows(ow.rows_of, "plant-thing", ROOT)
        finally:
            builtins.open = real
        self.assertFalse(hasattr(ow, "PACK_FILE"))

    def test_an_input_the_place_row_names_gives_the_place(self):
        self.assertEqual(ow.place_of(ROOT, ("lies_in", None), {"lies_in": "some-space"}), "some-space")
        self.assertEqual(ow.place_of(ROOT, ("lies_in", "dflt"), {}), "dflt")
        self.assertEqual(ow.place_of(ROOT, ("lies_in", None), {}), ROOT)

    def test_links_given_are_the_rows_as_they_stand(self):
        links = [{"action": ow.KIND_LINK, "object": "x", "target": "class:operation"}]
        self.assertEqual(ow.rows_of("x", links), [ow.birth_row("x")] + links)

    def test_the_one_writer_reads_no_pack_and_imports_no_chain_tool(self):
        with open(ONE_WRITER) as f:
            self.assertTrue(source_reads_no_pack(f.read()))

    def test_the_answer_lines_name_each_unread_axis(self):
        sys.path.insert(0, os.path.join(REPO, "experiment", "shell"))
        import importlib.util
        spec = importlib.util.spec_from_file_location("en1_shell_lines", SHELL_LINES)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        shell = mod.ShellLines()
        shell.made_by = lambda cite: []
        v = {"verdict": "ALLOW", "cite": "rule", "by": "rule", "axes": [], "at": 7, "read": [], "unread": [SITUATION + "1", SITUATION + "2"]}
        lines = shell.after_lines(v)
        got = [l for l in lines if l.startswith("  unread:")]
        self.assertEqual(len(got), 1)
        self.assertTrue(all(a in got[0] for a in v["unread"]))
        self.assertEqual([l for l in shell.after_lines(dict(v, unread=[])) if l.startswith("  unread:")], [])


class TestThePlants(unittest.TestCase):
    def test_the_unplanted_control_is_green(self):
        for seed in SEEDS:
            named, valued, obj = draw(seed)
            check_unread_list(named, valued, obj)

    def test_an_unread_axis_carried_at_its_inside_value_reds(self):
        def planted(rec, told, at):
            act = {"actor": "owner", "operation": "OP", "object": told["object"], "target": told["target"], "at": at}
            named = wa.scn.situation_axes(rec, "OP", at)
            read = wa.scn.read_prior_axes(rec, "OP", told["object"], at, named=named, tgt=told["target"])
            act.update(named)
            act.update(read)
            return dict(wa.loop.decide(act, rec, [], None), unread=[a for a in named if a not in read])
        reds = 0
        for seed in SEEDS:
            named, valued, obj = draw(seed)
            try:
                check_unread_is_never_carried_inside(named, valued, obj, planted)
            except AssertionError:
                reds += 1
        self.assertGreater(reds, 0)

    def test_a_written_act_with_an_unread_axis_written_reds(self):
        def planted(rec, told, at):
            v = wa.ask(rec, told, at)
            return dict(v, verdict="ALLOW")
        reds = 0
        for seed in SEEDS:
            named, valued, obj = draw(seed)
            try:
                check_unread_is_not_written(named, valued, obj, planted)
            except AssertionError:
                reds += 1
        self.assertGreater(reds, 0)

    def test_a_question_answering_a_plain_allowed_over_an_unread_axis_reds(self):
        def planted(rec, told, at):
            v = wa.ask(rec, told, at)
            return dict(v, verdict="ALLOW", unread=[])
        reds = 0
        for seed in SEEDS:
            named, valued, obj = draw(seed)
            try:
                check_no_plain_allowed(named, valued, obj, planted)
            except AssertionError:
                reds += 1
        self.assertGreater(reds, 0)

    def test_the_list_that_leaves_an_unread_axis_out_reds(self):
        def planted(rec, told, at):
            return dict(wa.ask(rec, told, at), unread=[])
        reds = 0
        for seed in SEEDS:
            named, valued, obj = draw(seed)
            try:
                check_unread_list(named, valued, obj, planted)
            except AssertionError:
                reds += 1
        self.assertGreater(reds, 0)

    def test_a_thing_borne_by_a_written_act_with_no_place_row_reds(self):
        def planted(name, links=None, root=None):
            return [r for r in ow.rows_of(name, links, root) if ow.plain(r.get("target")) == ow.KIND_CLASS or r.get("action") != ow.KIND_LINK]
        place = ROOT
        with self.assertRaises(AssertionError):
            check_place_rows(planted, "new-thing", place)

    def test_a_pack_read_or_a_lift_import_in_the_one_writer_reds(self):
        base = open(ONE_WRITER).read()
        self.assertFalse(source_reads_no_pack(base + "\n\ndef second(payload):\n    return payload.get(\"space\")\n"))
        self.assertFalse(source_reads_no_pack(base + "\n\ndef second():\n    from tools.refound import lift\n    return lift\n"))
        self.assertFalse(source_reads_no_pack(base + "\n\nPACK_FILE = 'x'\n"))


@unittest.skipUnless(MADE, "EN1_MADE names no made copy")
class TestOverTheMadeCopy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rec = wa.load(MADE)

    def test_a_typed_create_op_carries_the_place_link_and_is_allowed(self):
        n = len(self.rec.lines) + 1
        name = "en1-new-operation"
        told = {"actor": "owner", "operation": ow.CREATE_OP, "object": name, "target": name, "rows": ow.rows_of(name, None, self.rec.root), "line": n, "form": None}
        v = wa.ask(self.rec, told, n)
        self.assertEqual(len(told["rows"]), 3, told["rows"])
        self.assertEqual(v["verdict"], "ALLOW", v)
        self.assertEqual(v["unread"], [], v["unread"])


if __name__ == "__main__":
    unittest.main()
