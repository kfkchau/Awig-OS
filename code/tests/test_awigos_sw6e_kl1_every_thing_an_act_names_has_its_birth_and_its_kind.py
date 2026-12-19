# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a thing that an old act names is laid in the copy with its birth and its kind, the kind read from the operation's own definition; the generator writes the kind class of every operation's object kind and lists it in the sets of the kind).
# HOST ONLY: scratch records, no guest, no boot. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-PART-KL-1 - EVERY THING AN ACT NAMES HAS ITS BIRTH AND ITS KIND: tools/constitution/sw6e_comparison.py (op_kinds, thing_kinds, row_kind_links, lay, ask_and_classify)
and tools/constitution/rules_as_regions.py (Model.own_kind_classes, Model.with_kind_class, the side file's kind-class rows).
(plan sha256 bd2e791912c4460d77d0d4fe4f7ab0eada4b2ee1fe122161ea915977aec7e48d; archi :12573 (1), :12574, :12578 rule (E).)
A thing that an act names and the copy does not hold is born by the measure's scaffold WITH ONE KIND LINK into the kind class of the kind that the operation's own definition states (Op.obj_kind for the object, Op.tgt_kind for a target that is another thing),
so that the form reads it as a thing of its axis; the same reading lays the things of the earlier acts of a later class. No operation and no kind is typed in the reading. Each check is a function that asserts; each plant is a change that the same check must refuse.
The binding read for tests/suite_classes.py is the comparison tool: tools/constitution/sw6e_comparison.py (the generator's rows are checked here too).
"""
import ast
import inspect
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import loop, scenarios as sc
from tools.constitution import sw6e_comparison as C
from tools.constitution import rules_as_regions as rar

lf = loop.line_form
rs = sc.rs
KC, OP, THING, OTHER = "class:widget", "WIDGET-MAKE", "w1", "w2"
SIDE = os.path.join(REPO, "planning", "method", "AWIG-RULES-AS-REGIONS-v0.1-2026-11-06.tsv")


def make():
    """-> (lines, table, Record): the scratch record with the kind class `class:widget` (a thing of the object axis and of the target axis, with ONE link into the mark that lists the kind classes)"""
    rows = sc.scratch_rows()
    rows += [{"actor": sc.CREATOR, "action": sc.CREATE, "object": n} for n in (loop.MARK, KC, "CREATE-RELATIONSHIP", "NS")]
    for ax in ("object", "target"):
        reg = rs.region_name(ax, KC)
        rows.append({"actor": sc.CREATOR, "action": lf.Detailed(rs.REGION, ax), "object": reg, "target": KC})
        rows.append({"actor": sc.CREATOR, "action": lf.Detailed(rs.HOLDS, ax), "object": KC, "target": reg})
    rows.append({"actor": sc.CREATOR, "action": "CREATE-RELATIONSHIP", "object": KC, "target": lf.Detailed(loop.MARK, "NS")})
    table, lines = rs.encode(rows)
    return lines, table, loop.Record(lines, table)


def lay_act(kinds, extra_row=None):
    """lay one act row of the operation OP on THING after the scratch record, with `kinds` as the definitions' kinds {operation: (object kind, target kind)}; -> (Record after the lay, lines, the names the scaffold bore)"""
    C._load()
    lines, table, rec = make()
    saved = C.S.get("op_kinds")
    C.S["op_kinds"] = kinds
    try:
        row = {"actor": "ann", "action": OP, "object": THING}
        if extra_row:
            row.update(extra_row)
        _r, out, tbl, new, _first, _sk, _mp = C.lay(lines, table, sc.CREATOR, [row], build=False, record=rec)
    finally:
        if saved is None:
            C.S.pop("op_kinds", None)
        else:
            C.S["op_kinds"] = saved
    return loop.Record(out, tbl), out, new


def form_of(rec, lines, thing=THING):
    at = len(lines) + 1
    return loop.read_form({"actor": "ann", "operation": "read", "object": thing, "target": thing, "at": at}, rec, at)


# ---------------------------------------------------------------- the checks
def check_a_borne_thing_has_its_kind_and_is_a_thing_of_its_axes(kinds):
    rec, lines, new = lay_act(kinds)
    assert THING in new, "the thing that the act names is born by the scaffold: %s" % (new,)
    f = form_of(rec, lines)
    assert f is None, "the form reads the borne thing as a thing of its axes (kind link into its kind class): %s" % (f,)
    n0 = len(make()[0])
    links = [lf.decode_line(ln, rec.table)[0] for ln in lines[n0:]]
    ks = [r for r in links if r.get("action") == "CREATE-RELATIONSHIP" and r.get("object") == THING]
    assert len(ks) == 1 and ks[0]["target"].value == KC, "ONE kind link of the thing, into %s: %s" % (KC, ks)


def check_a_thing_the_act_names_is_born(kinds):
    rec, lines, new = lay_act(kinds)
    assert THING in rec.table.births, "the thing the act names has a birth in the copy"
    assert form_of(rec, lines) is None


def check_a_target_that_is_another_thing_has_the_targets_kind(kinds):
    rec, lines, new = lay_act(kinds, {"target": OTHER})
    n0 = len(make()[0])
    ks = dict((lf.decode_line(ln, rec.table)[0].get("object"), lf.decode_line(ln, rec.table)[0]["target"].value) for ln in lines[n0:] if lf.decode_line(ln, rec.table)[0].get("action") == "CREATE-RELATIONSHIP")
    assert ks.get(THING) == KC and ks.get(OTHER) == KC, "each of the two things has its kind link: %s" % (ks,)
    at = len(lines) + 1
    f = loop.read_form({"actor": "ann", "operation": "read", "object": THING, "target": OTHER, "at": at}, rec, at)
    assert f is None, "the form reads both: %s" % (f,)


def constants_of(src, names):
    """the string constants of the functions `names` in `src`, those used as a subscript key or a dict key left out"""
    tree = ast.parse(src)
    skip = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Subscript):
            skip.update(id(c) for c in ast.walk(n.slice) if isinstance(c, ast.Constant))
        if isinstance(n, ast.Dict):
            skip.update(id(k) for k in n.keys if isinstance(k, ast.Constant))
    out = set()
    for fn in [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]:
        doc = ast.get_docstring(fn, clean=False)
        for c in ast.walk(fn):
            if isinstance(c, ast.Constant) and isinstance(c.value, str) and id(c) not in skip and c.value != doc:
                out.add(c.value)
    return out


def check_no_kind_and_no_operation_is_typed(src):
    """every kind is read from a definition: the reading names no operation of the definitions and no kind of an object or target"""
    C._load()
    words = set(C.op_kinds())
    for k in C.op_kinds().values():
        words.update(x for x in k if x)
    words -= set(["record", "at", "a", "on", "name", "object", "system", "scope", "term", "rel", "role", "entity", "path"])          # words of the language that the code uses for other things
    found = sorted(constants_of(src, ("thing_kinds", "row_kind_links")) & words)
    assert not found, "the reading holds typed words of the definitions: %s" % (found,)


def check_the_two_special_cases_are_folded(src):
    fn = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "ask_and_classify")
    seg = ast.get_source_segment(src, fn)
    assert "thing_kinds(" in seg, "the asked act's things have their kind by the one reading"
    assert 'S["founding"][g["op"]]' not in seg, "no second reading of the founding operation's kind"


# ---------------------------------------------------------------- the generator
def side_rows():
    with open(SIDE, encoding="utf-8") as fh:
        return [ln.rstrip("\n").split("\t") for ln in fh if ln and not ln.startswith("#") and not ln.startswith("kind\t")]


def check_every_kind_class_is_a_kind_class_and_listed(rows, own):
    links = set(r[2] for r in rows if r[0] == "link" and r[1] == rar.NESTING_LINK and r[3] == loop.MARK)
    members = set((r[1], r[3]) for r in rows if r[0] == "member")
    classes = set(r[1] for r in rows if r[0] == "class")
    for k, kc in own.items():
        assert kc in links, "%s has its link into the mark that lists the kind classes" % kc
        assert ("OBJ." + k, kc) in members, "OBJ.%s lists %s" % (k, kc)
        assert "TGT." + k not in classes or ("TGT." + k, kc) in members, "TGT.%s (a set the side file holds) lists %s" % (k, kc)


class TestEveryThingAnActNamesHasItsBirthAndItsKind(unittest.TestCase):
    KINDS = {OP: ("widget", None)}

    # ---- the measure
    def test_a_borne_thing_has_its_kind_link_and_the_form_reads_it_as_a_thing_of_its_axes(self):
        check_a_borne_thing_has_its_kind_and_is_a_thing_of_its_axes(self.KINDS)

    def test_a_thing_the_act_names_is_born(self):
        check_a_thing_the_act_names_is_born(self.KINDS)

    def test_a_target_that_is_another_thing_has_the_kind_the_definition_states_for_a_target(self):
        check_a_target_that_is_another_thing_has_the_targets_kind({OP: ("widget", "widget")})

    def test_a_definition_that_states_no_target_kind_gives_the_target_none(self):
        C.S["op_kinds"] = {OP: ("widget", None)}
        try:
            self.assertEqual(C.thing_kinds(OP, THING, OTHER), [(THING, "widget")], "the target is no thing of a kind where the definition states none")
            self.assertEqual(C.thing_kinds(OP, THING, THING), [(THING, "widget")], "a target that is the object is the object")
            self.assertEqual(C.thing_kinds("NO-SUCH-OP", THING, THING), [], "an operation no definition holds names no kind")
        finally:
            C.S.pop("op_kinds", None)

    def test_the_kind_is_the_generators_own_reading_of_each_definition(self):
        C._load()
        ops = dict((o.name, o) for o in rar.Pack().ops)
        self.assertEqual(sorted(C.op_kinds()), sorted(ops))
        for n, o in ops.items():
            self.assertEqual(C.op_kinds()[n], (o.obj_kind if o.states_obj_kind() else None, o.tgt_kind), n)
            self.assertEqual(C.thing_kinds(n, "x1", "x1"), [("x1", o.obj_kind)] if o.states_obj_kind() else [], n)

    def test_the_reading_types_no_operation_and_no_kind(self):
        check_no_kind_and_no_operation_is_typed(inspect.getsource(C))

    def test_the_founding_and_the_frame_cases_are_the_one_reading(self):
        check_the_two_special_cases_are_folded(inspect.getsource(C))

    # ---- the generator
    def test_the_generator_gives_every_kind_without_a_frame_class_its_class_and_lists_it(self):
        m = rar.Model(rar.Pack())
        frame = set(kc for kcs in m.founding_sets.values() for kc in kcs)
        kinds = set(o.obj_kind for o in m.ops if o.states_obj_kind() and o.obj_kind)
        self.assertEqual(sorted(m.own_kind_classes), sorted(k for k in kinds if "class:" + k not in frame and k not in rar.SET_KIND_CLASS))
        for k, kc in m.own_kind_classes.items():
            self.assertEqual(kc, "class:" + k)
            self.assertIn(kc, m.with_kind_class(k), "the kind's sets list its kind class")
            self.assertIn(kc, m.view_members["VIEW.owners"], "the kind class stands in every view as the frame's do")
        check_every_kind_class_is_a_kind_class_and_listed(side_rows(), m.own_kind_classes)

    def test_the_kept_side_file_is_the_generators_own_text(self):
        import io
        import contextlib
        p = os.path.join(os.environ.get("TMPDIR", "/tmp"), "kl1-side-check-%d.tsv" % os.getpid())
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                rar.main(["rules_as_regions.py", "--write-side", p])
            with open(p, "rb") as a, open(SIDE, "rb") as b:
                self.assertEqual(a.read(), b.read(), "the side file differs from what the generator writes: run its --write-side")
        finally:
            if os.path.exists(p):
                os.remove(p)

    # ---- A2: the plants (each turns its check red)
    def _red(self, check, *a):
        with self.assertRaises((AssertionError, lf.LineFormRefused)):
            check(*a)

    def test_plant_a_borne_thing_left_without_its_kind_reads_not_a_thing_of_its_axis_again(self):
        saved = C.row_kind_links
        C.row_kind_links = lambda rows, new, rec, at=None: []
        try:
            self._red(check_a_borne_thing_has_its_kind_and_is_a_thing_of_its_axes, self.KINDS)
            rec, lines, _new = lay_act(self.KINDS)
            f = form_of(rec, lines)
            self.assertTrue(f is not None and f["cite"] == "form:" + loop.NOT_A_THING and f["axes"] == ["object"], "the old reading: %s" % (f,))
        finally:
            C.row_kind_links = saved
        check_a_borne_thing_has_its_kind_and_is_a_thing_of_its_axes(self.KINDS)

    def test_plant_no_definition_states_the_kind_then_the_thing_has_none(self):
        self._red(check_a_borne_thing_has_its_kind_and_is_a_thing_of_its_axes, {})

    def test_plant_a_kind_typed_for_one_operation_beside_the_definitions(self):
        src = inspect.getsource(C)
        check_no_kind_and_no_operation_is_typed(src)
        typed = src.replace('    k = op_kinds().get(op) or op_kinds().get(bare(op))\n', '    if op == "CREATE-RULE":\n        return [(obj, "holder")]\n    k = op_kinds().get(op) or op_kinds().get(bare(op))\n', 1)
        self.assertNotEqual(typed, src, "the plant changed the source")
        self._red(check_no_kind_and_no_operation_is_typed, typed)

    def test_plant_a_second_reading_of_the_founding_kind(self):
        src = inspect.getsource(C)
        planted = src.replace("thing_kinds(g[\"op\"], obj, tgt)", "[(obj, S[\"founding\"][g[\"op\"]][0])]", 1)
        self.assertNotEqual(planted, src)
        self._red(check_the_two_special_cases_are_folded, planted)

    def test_plant_a_thing_the_act_names_left_unborn(self):
        saved = C.new_names
        C.new_names = lambda table, rows: []
        try:
            self._red(check_a_thing_the_act_names_is_born, self.KINDS)
        finally:
            C.new_names = saved
        check_a_thing_the_act_names_is_born(self.KINDS)

    def test_plant_a_kind_class_missing_its_link_or_its_list(self):
        m = rar.Model(rar.Pack())
        rows = side_rows()
        check_every_kind_class_is_a_kind_class_and_listed(rows, m.own_kind_classes)
        k, kc = sorted(m.own_kind_classes.items())[0]
        no_link = [r for r in rows if not (r[0] == "link" and r[2] == kc)]
        self._red(check_every_kind_class_is_a_kind_class_and_listed, no_link, m.own_kind_classes)
        no_list = [r for r in rows if not (r[0] == "member" and r[1] == "OBJ." + k and r[3] == kc)]
        self._red(check_every_kind_class_is_a_kind_class_and_listed, no_list, m.own_kind_classes)


if __name__ == "__main__":
    unittest.main()
