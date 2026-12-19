# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the one writer of the package of the one decider grows the decider's Record by the rows of each write
# and builds it whole only where the growth refuses by name; a sitting of random writes over a prefix of the kept copy, each Record grown compared to a whole build of the same lines). NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-PART-GR-1 - THE ONE WRITER GROWS ITS RECORD: tools/constitution/one_writer.py (Writer.build and grown_record; loop.Record.grown is called, never edited).

THE MATH (CLAUDE.md line 329; design/88 [L3], the tie). A sitting of random writes is made over a prefix of the kept copy (a record that holds the copy's own rows, seeded, never the clock): a birth with the kind link bare, a birth with one
or two link rows drawn from the pool of rows the form check lets through, the end of a grant and its put back. After EVERY write the Record the writer holds (grown) is compared to a whole build of the same lines and the same names table:
the lines, the readings kept as lists and maps, the decider's whole answer (verdict, cite, by) for random acts of the record at their own line and at the last line, and its readings (term_set, member, inputs_at) at random lines. One
difference stops the sitting and names the reading, the seed and the write. A refusal of Record.grown met in the sitting is counted by its name and followed by a whole build (the count of whole builds equals the count of refusals).
THE PLANTS (A2): a grown Record that differs in one reading; a refusal not followed by a whole build; a taken-back write that keeps the grown Record; a second making of the Record beside the one build function. Each is red with its own
reading named; the unplanted writer is green.
"""
import ast
import collections
import importlib.util
import os
import random
import sys
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
WRITER_PATH = os.path.join(REPO, "tools", "constitution", "one_writer.py")          # tools/constitution/one_writer.py
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.probe import stick_copy          # (BUILD 1B-2) the tree keeps no copy: the finder gives the made copy of the tree's seed (AWIG_SHELL_COPY wins where set)
COPY = stick_copy.copy_path()

from tools.constitution import loop, write_acts as wa            # noqa: E402
from tools.constitution import one_writer as ow                  # noqa: E402
from tools.refound import line_form                              # noqa: E402

SEEDS = (3, 7, 11, 19)          # the fixed list of sittings over the prefix that holds the cut
NO_CUT_SEEDS = (5, 13)          # sittings over the prefix before the cut: the births of the names the Record reads from its table are among them
PREFIX_CUT, PREFIX_NO_CUT = 16000, 8000
ATTEMPTS = 14
N_ACTS, N_READS = 12, 14
CITE = "L21/CREATE-OP"
_CACHE = {}


def world(n):
    """-> (the prefix record of n lines of the kept copy, the pool of rows the form check lets through, the grants of the prefix), made once."""
    if n not in _CACHE:
        lines, names = wa.scn.read_copy(COPY)
        keep = [(i, x) for i, x in names if line_form.parse_id(i) <= n]
        rec = loop.Record(lines[:n], wa.scn.copy_table(keep, lines[:n]), axis_ids=True)
        probe = ow.Writer(rec)
        pool = []
        for p in range((rec.cut or 1), n):
            r = line_form.decode_line(rec.lines[p - 1], rec.table)[0]
            if isinstance(r.get("object"), str) and ow.plain(r.get("action")) == ow.KIND_LINK:
                r = dict((k, v) for k, v in r.items() if k in ("action", "object", "target"))
                r["object"] = "POOL"
                try:
                    probe.check("POOL", [r])
                except ow.WriteRefused:
                    continue
                pool.append(r)
        grants = sorted(k for k in rec.rows if str(k).startswith(ow.GRANT_PREFIX))
        _CACHE[n] = (rec, pool, grants)
    return _CACHE[n]


def whole(w):
    """-> the Record a whole build of the writer's lines gives: the old build function's own making, again from the base table and the names."""
    table = w.base_table
    for name, pos in w.names:
        table = table.supplemented({name: pos})
    return loop.Record(w.base_lines + w.rows, table, axis_ids=True)


def told_of(rec, n):
    sw, sl = wa.words()
    return rec.act_of_write(n, sw, sl)


def answer(rec, told, at):
    try:
        return wa.ask(rec, told, at)
    except Exception as e:                      # an act the decider cannot read: the same fault on both Records is no difference
        return ("fault", type(e).__name__, str(e)[:120])


def readings(rec):
    """-> the readings of the Record kept as lists and maps, each by name."""
    return collections.OrderedDict([("lines", rec.lines), ("cut", rec.cut), ("links", rec.links), ("link_lines", rec.link_lines), ("edges", rec.edges), ("edge_lines", rec.edge_lines),
                                    ("terms", rec.terms), ("axes", rec.axes), ("founded", dict(rec.founded)), ("rows", dict(rec.rows)), ("scope_log", dict(rec.scope_log)),
                                    ("versions", dict(rec.versions)), ("runs", dict(rec.runs)), ("life", dict(rec.life)), ("table births", dict(rec.table.births))])


def differ(grown, full, rng, seed, k, at_new):
    """-> '' where the grown Record equals the whole build in every reading asked; else the name of the first reading that differs, with the seed and the write."""
    where = "seed %s write %s" % (seed, k)
    a, b = readings(grown), readings(full)
    for name in a:
        if a[name] != b[name]:
            return "reading %s differs (%s)" % (name, where)
    last = len(full.lines)
    after_cut = list(range(full.cut or 1, last + 1))
    lines = rng.sample(after_cut, min(N_ACTS, len(after_cut))) + list(at_new)
    for n in lines:
        told = told_of(full, n)
        if told is None or told["form"] in (loop.FORM_UNTOLD, loop.FORM_LISTED, loop.FORM_NO_BIRTH):
            continue
        for at in (n, last):
            if answer(grown, told, at) != answer(full, told, at):
                return "decide differs at line %s asked at %s (%s)" % (n, at, where)
    ops = sorted(full.input_rows)[:40]
    for _ in range(N_READS):
        at = rng.choice([None, rng.randint(full.cut or 1, last), last])
        ax, term = rng.choice(full.axes), rng.choice(full.terms)
        if grown.term_set(ax, term, at) != full.term_set(ax, term, at):
            return "term_set differs for %s on %s at %s (%s)" % (term, ax, at, where)
        thing = rng.choice(full.terms)
        if grown.member(term, thing, ax, (), at) != full.member(term, thing, ax, (), at):
            return "member differs for %s of %s on %s at %s (%s)" % (thing, term, ax, at, where)
        if ops:
            op = rng.choice(ops)
            if grown.inputs_at(op, at or last) != full.inputs_at(op, at or last):
                return "inputs_at differs for %s at %s (%s)" % (op, at, where)
    nxt = {"actor": ow.OWNER, "operation": ow.CREATE_OP, "object": "NEXT-ONE", "target": "NEXT-ONE", "rows": ow.rows_of("NEXT-ONE"), "line": last + 1, "form": None}
    if answer(grown, nxt, last + 1) != answer(full, nxt, last + 1):
        return "the next act's answer differs (%s)" % where
    return ""


def sitting(mod, seed, n, store=None):
    """A sitting of ATTEMPTS random writes through the writer module `mod`: -> (writer, written, the refusals of Record.grown by name, the first difference or '', refused writes). After every write the held Record is compared to a whole build."""
    rec, pool, grants = world(n)
    w = mod.Writer(rec, store)
    rng = random.Random(seed)
    written, refused, ended = 0, 0, []
    for k in range(ATTEMPTS):
        name = "GR-%d-%d" % (seed, k)
        before_rows, before_rec = len(w.rows), w.rec
        try:
            choice = rng.random()
            if choice < 0.2 and grants:
                made, at = w.write_one(rng.choice(grants), CITE, True)
                ended.append(None)
            elif choice < 0.3 and rec.cut is None:
                made, at = w.write("recording-office" if w.rec.table.births.get("recording-office") is None else name, CITE)
            elif choice < 0.65 and pool:
                links = [dict(r, object=name) for r in rng.sample(pool, rng.randint(1, 2))]
                made, at = w.write(name, CITE, links)
            else:
                made, at = w.write(name, CITE)
        except ow.WriteRefused:
            refused += 1
            assert w.rec is before_rec and len(w.rows) == before_rows, "a refused write moved the sitting"
            continue
        written += 1
        full = whole(w)
        d = differ(w.rec, full, rng, seed, k, range(at, at + len(made)))
        if d:
            return w, written, w.refusals, d, refused
    return w, written, w.refusals, "", refused


def plant(old, new, count=1):
    """-> a module of the one writer made from its text with `old` (standing `count` times) replaced by `new`."""
    text = open(WRITER_PATH, encoding="utf-8").read()
    assert text.count(old) == count, "the plant's mark stands %d times in one_writer.py" % count
    mod = types.ModuleType("one_writer_planted")
    mod.__file__ = WRITER_PATH
    exec(compile(text.replace(old, new), WRITER_PATH, "exec"), mod.__dict__)
    return mod


def record_makings(text):
    """-> the (function name, line) of every call of loop.Record in the text of the writer: the one build function makes the Record, and nothing beside it."""
    tree = ast.parse(text)
    found = []
    for fn in ast.walk(tree):
        if isinstance(fn, ast.FunctionDef):
            for node in ast.walk(fn):
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "Record" and isinstance(node.func.value, ast.Name) and node.func.value.id == "loop":
                    found.append((fn.name, node.lineno))
    return sorted(set(found))


class FailingStore(object):
    """A store that keeps nothing: its put raises as a store that reads back other bytes does; the writer takes the write back."""

    def put(self, first, lines):
        raise ow.StoreRefused(ow.READ_BACK_OTHER)


class TestTheGrownRecordEqualsAWholeBuild(unittest.TestCase):
    def test_a_sitting_of_random_writes_grows_a_record_equal_to_a_whole_build_at_every_write(self):
        total, grown, whole_n, names = 0, 0, 0, collections.Counter()
        for n, seeds in ((PREFIX_CUT, SEEDS), (PREFIX_NO_CUT, NO_CUT_SEEDS)):
            for seed in seeds:
                w, written, refusals, d, _refused = sitting(ow, seed, n)
                self.assertEqual(d, "", d)
                self.assertGreaterEqual(written, 3, "seed %s wrote too few rows to prove anything" % seed)
                total += written
                grown, whole_n = grown + w.grown_count, whole_n + w.whole_count
                names.update(refusals)
                self.assertEqual(w.whole_count, len(refusals), "a whole build stood where Record.grown did not refuse (seed %s)" % seed)
                self.assertEqual(w.grown_count + w.whole_count, written, "a record was made some other way (seed %s)" % seed)
        self.assertGreater(grown, 0)
        print("\nGR-1 random sittings: %d writes, %d records grown, %d made whole; refusals of Record.grown by name: %s" % (total, grown, whole_n, dict(names)))

    def test_a_refusal_of_the_growth_is_met_and_followed_by_a_whole_build(self):
        w, written, refusals, d, _r = sitting(ow, NO_CUT_SEEDS[0], PREFIX_NO_CUT)
        self.assertEqual(d, "", d)
        self.assertIn("table-name-read", refusals)
        self.assertEqual(w.whole_count, len(refusals))

    def test_a_write_that_is_taken_back_leaves_the_record_the_writer_held_and_the_next_write_grows_from_it(self):
        rec, _pool, _grants = world(PREFIX_CUT)
        w = ow.Writer(rec, FailingStore())
        before = w.rec
        with self.assertRaises(ow.StoreRefused):
            w.write("GR-TAKEN", CITE)
        self.assertIs(w.rec, before)
        self.assertEqual((w.rows, w.names), ([], []))
        w.store = None
        w.write("GR-AFTER", CITE)
        self.assertEqual((w.grown_count, w.whole_count), (2, 0))          # the taken-back write made its record by growth too: it was held by no one
        self.assertEqual(differ(w.rec, whole(w), random.Random(1), "taken-back", 0, range(len(w.base_lines) + 1, len(w.base_lines) + 3)), "")

    def test_the_one_build_function_makes_the_record_and_nothing_beside_it(self):
        text = open(WRITER_PATH, encoding="utf-8").read()
        self.assertEqual([f for f, _ln in record_makings(text)], ["build"])
        self.assertGreaterEqual(text.count("self.build()[0]"), 4)


class TestThePlants(unittest.TestCase):
    def red(self, mod, seeds, n):
        for seed in seeds:
            w, _written, _refusals, d, _r = sitting(mod, seed, n)
            if d:
                return d
        return ""

    def test_a_grown_record_that_differs_in_one_reading_turns_the_sitting_red_naming_the_reading(self):
        mod = plant("        self.grown_count += 1\n        return rec\n", "        self.grown_count += 1\n        rec.links = list(held.links)\n        return rec\n")
        d = self.red(mod, SEEDS[:1], PREFIX_CUT)
        self.assertIn("reading links differs", d)

    def test_a_refusal_not_followed_by_a_whole_build_turns_the_sitting_red(self):
        mod = plant("            self.refusals.append(e.name)\n            return None\n", "            self.refusals.append(e.name)\n            return held\n")
        d = self.red(mod, NO_CUT_SEEDS[:1], PREFIX_NO_CUT)
        self.assertIn("reading lines differs", d)

    def test_a_taken_back_write_that_keeps_the_grown_record_turns_the_taken_back_case_red(self):
        mod = plant("        self.grown_count += 1\n        return rec\n", "        self.grown_count += 1\n        self.rec = rec\n        return rec\n")
        rec, _pool, _grants = world(PREFIX_CUT)
        w = mod.Writer(rec, FailingStore())
        w.store = None
        w.write("GR-FIRST", CITE)
        w.store = FailingStore()
        before = w.rec
        with self.assertRaises(ow.StoreRefused):
            w.write("GR-TAKEN", CITE)
        self.assertIsNot(w.rec, before, "the plant keeps the grown record of the write that was taken back")

    def test_a_second_making_of_the_record_beside_the_one_build_function_turns_the_search_red(self):
        text = open(WRITER_PATH, encoding="utf-8").read()
        old = "        table = self.rec.table.supplemented(dict(births))\n        when = now or clock()\n"          # RE-CUT ON PURPOSE by SW6E-CO: the write's names are the birth's and, for a created operation, its region's and grants' (births)
        self.assertEqual(text.count(old), 1)
        planted = text.replace(old, old + "        loop.Record(self.base_lines + self.rows, table, axis_ids=True)\n")
        self.assertEqual([f for f, _ln in record_makings(planted)], ["build", "write"])

    def test_the_unplanted_writer_is_green_over_the_same_sitting(self):
        self.assertEqual(self.red(ow, SEEDS[:1], PREFIX_CUT), "")


if __name__ == "__main__":
    unittest.main()
