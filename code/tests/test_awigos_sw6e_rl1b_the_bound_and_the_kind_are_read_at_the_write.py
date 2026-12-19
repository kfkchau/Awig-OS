# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the decider of the gate loop reads a class of the law table that lies inside ceilings, by its one member reading, at the act's line, from a rule's own scope rows; the generator
# writes the cell as small classes and lays no member row for it, and a row named as a class the generator makes takes that list's place). HOST ONLY: crafted scratch records and the law table's generator, no guest, no boot. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-RL-1B - THE BOUND AND THE KIND ARE READ AT THE WRITE: tools/constitution/loop.py (Record.read_inside_classes, Record.draft_scope, Record.ceiling_sets, Record.draft_in_a_box, the 'inside' branch of Record.member, Record.grown) and tools/constitution/rules_as_regions.py (the members form
'inside:<axis>:<ceiling class>[;...][|...]', ceiling_cell, ceiling_aux, generated_class_names, a 'less' or 'inside' row named as a class the generator makes). (plan sha256 ed5b7d9e14f3273a15f2c42b8d2c67774baccfa6a7bca64397f12188c6fe46c1; archi :12344, :12360 [A1] [A2], :12459.)
A class of the form lists no member. The ONE member reading holds a rule or a draft in it when, in one box and on EVERY axis the box names, the rule's own scope class on the axis is the same as or lies inside the ceiling class, by region_query.holds over the two member sets (a thing is a region of itself alone); a rule with no scope on
an axis of the box is not inside it. The scope is read at the act's line from the rule's own rows: those below the line, and the rows of the rule's own write when the line is one of the write's. A row named as a class the generator makes (RULES.ordinary, DRAFTS.duty-in-bounds) replaces that class's generated list and nothing else.
Each check is a function that asserts; each plant is a change that the same check must refuse. The binding read for tests/suite_classes.py is the decider's path: tools/constitution/loop.py (rules_as_regions.py is checked here too).
"""
import inspect
import os
import re
import sys
import tempfile
import textwrap
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import loop, scenarios as sc
from tools.constitution import rules_as_regions as rar

lf = loop.line_form
rs = loop.rs
rq = loop.rq
T3 = [sc.TIME] * 3
BODY, OTHER_ACTOR, OP_SET, OP_OTHER = "body", "bob", "set-it", "other-op"
CEIL, IN, SAME, BEYOND, OVERLAP = "CEIL", "IN", "SAME", "BEYOND", "OVERLAP"          # classes on the object axis: the ceiling, a class inside it, one equal to it, one outside it, one that only overlaps it
CLS = "BOUNDED"          # the class that lies inside the ceilings
MEMBERS = {CEIL: ["m1", "m2", "m3"], IN: ["m1", "m2"], SAME: ["m1", "m2", "m3"], BEYOND: ["m1", "m4"], OVERLAP: ["m3", "m4"]}
# the rules: name -> {axis: class}; the first box is the body setting OP_SET on an object class inside CEIL, the second box bob doing OP_OTHER on an object class inside CEIL
SCOPES = {"D-IN": {"actor": BODY, "operation": OP_SET, "object": IN}, "D-SAME": {"actor": BODY, "operation": OP_SET, "object": SAME}, "D-BEYOND": {"actor": BODY, "operation": OP_SET, "object": BEYOND},
          "D-OVERLAP": {"actor": BODY, "operation": OP_SET, "object": OVERLAP}, "D-NOAXIS": {"actor": BODY, "operation": OP_SET}, "D-BOB": {"actor": OTHER_ACTOR, "operation": OP_SET, "object": IN},
          "D-OP": {"actor": BODY, "operation": OP_OTHER, "object": IN}, "D-BOB2": {"actor": OTHER_ACTOR, "operation": OP_OTHER, "object": IN}, "D-ROWLESS": {}}
HELD = ["D-IN", "D-SAME", "D-BOB2"]          # inside box 0 (the first two) or box 1 (the third)
NOT_HELD = ["D-BEYOND", "D-OVERLAP", "D-NOAXIS", "D-BOB", "D-OP", "D-ROWLESS"]
ORDER = ("actor", "operation", "object")


def make(boxes=True, extra=()):
    """-> (Record, at, lines of the draft rows by rule): the scratch record with the classes of the object axis, the two actors, the two operations, the class BOUNDED (no member) and its small classes, and the rules of SCOPES, each written as one write (its draft row, its scope rows).
    `extra` = [(rule, [(axis, class)], decided)] more rules written AFTER every other row (their birth rows too, so the lines of the record without them are a prefix of the lines with them), each as one write. boxes=False writes no small class."""
    rows = sc.scratch_rows(retire=False)
    things = {"actor": [BODY, OTHER_ACTOR], "operation": [OP_SET, OP_OTHER]}
    aux = [(rar.ceiling_aux(CLS, 0, 0), "actor", [BODY]), (rar.ceiling_aux(CLS, 0, 1), "operation", [OP_SET]), (rar.ceiling_aux(CLS, 0, 2), "object", [CEIL]),
           (rar.ceiling_aux(CLS, 1, 0), "actor", [OTHER_ACTOR]), (rar.ceiling_aux(CLS, 1, 1), "operation", [OP_OTHER]), (rar.ceiling_aux(CLS, 1, 2), "object", [CEIL])]
    classes = [(c, "object", m) for c, m in MEMBERS.items()] + [(CLS, "object", [])] + (aux if boxes else [])
    names = [x for xs in things.values() for x in xs] + [c for c, _, _ in classes] + ["m1", "m2", "m3", "m4"] + list(SCOPES) + [loop.DRAFT]
    rows += [{"actor": sc.CREATOR, "action": sc.CREATE, "object": n} for n in names]
    for ax, xs in things.items():
        for x in xs:
            region = rs.region_name(ax, x)
            rows += [{"actor": sc.CREATOR, "action": lf.Detailed(rs.REGION, ax), "object": region, "target": x}, {"actor": sc.CREATOR, "action": lf.Detailed(rs.HOLDS, ax), "object": x, "target": region}]
    for cls, ax, mem in classes:
        region = rs.region_name(ax, cls)
        rows.append({"actor": sc.CREATOR, "action": lf.Detailed(rs.REGION, ax), "object": region, "target": cls})
        rows += [{"actor": sc.CREATOR, "action": lf.Detailed(rs.HOLDS, ax), "object": m, "target": region} for m in [cls] + mem]
    draft_at = {}
    for rule, scope in SCOPES.items():
        draft_at[rule] = len(rows) + 1
        rows.append({"actor": sc.CREATOR, "action": loop.DRAFT, "object": rule})
        rows += [{"actor": sc.CREATOR, "action": lf.Detailed(loop.SCOPE, ax), "object": rule, "target": scope[ax]} for ax in ORDER if ax in scope]
    for rule in [r for r, _, _ in extra]:
        rows.append({"actor": sc.CREATOR, "action": sc.CREATE, "object": rule})
    for rule, scope, decided in extra:
        scope = dict(scope)
        draft_at[rule] = len(rows) + 1
        rows.append({"actor": sc.CREATOR, "action": loop.DRAFT, "object": rule})
        rows += [{"actor": sc.CREATOR, "action": lf.Detailed(loop.SCOPE, ax), "object": rule, "target": scope[ax]} for ax in ORDER if ax in scope]
        if decided:
            rows.append({"actor": sc.CREATOR, "action": loop.DECIDE, "object": rule, "target": rule})
    table, lines = rs.encode(rows)
    return loop.Record(lines, table), len(lines) + 1, draft_at


# ---------------------------------------------------------------- the checks of the decider
def check_the_boxes_are_read_from_the_rows():
    rec, _, _ = make()
    want = {CLS: (tuple((ax, c) for ax, c in (("actor", BODY), ("operation", OP_SET), ("object", CEIL))), tuple((ax, c) for ax, c in (("actor", OTHER_ACTOR), ("operation", OP_OTHER), ("object", CEIL))))}
    assert rec._inside == want, "the classes read as a class inside ceilings: %r" % (rec._inside,)
    for r_ in rec.store.regions.values():
        if r_["term"] == CLS:
            assert [m for m in r_["members"] if m != CLS] == [], "the class lists a member: the form lists none"


def check_a_rule_is_held_when_its_own_scope_is_inside_the_ceilings_of_one_box():
    rec, at, _ = make()
    for rule in HELD:
        assert rec.member(CLS, rule, "object", at=at) is True, "%s is held by no box" % rule
    for rule in NOT_HELD:
        assert rec.member(CLS, rule, "object", at=at) is False, "%s is held: its scope is not inside the ceilings of any box" % rule


def check_a_rule_with_no_small_class_is_held_by_nothing():
    rec, at, _ = make(boxes=False)
    assert rec._inside == {} and not any(rec.member(CLS, r, "object", at=at) for r in SCOPES)


def check_the_scope_is_read_at_the_acts_line_from_the_rules_own_rows():
    """a rule is not read before its rows; the act that is its own write reads the scope rows its write carries; a scope row laid after the line is not read"""
    rec, at, draft_at = make(extra=[("D-MOVE", {"actor": BODY, "operation": OP_SET, "object": IN}, True)])
    first = draft_at["D-IN"]
    assert rec.member(CLS, "D-IN", "object", at=first - 1) is False, "a rule is held before its draft row stands"
    assert rec.member(CLS, "D-IN", "object", at=first) is True, "the act of the rule's own write does not read the scope rows of its own write"
    assert rec.member(CLS, "D-IN", "object", at=at) is True
    # the scope of D-MOVE changes at a later line, after its decision row: a scope row on the object axis that names a class beyond the ceiling, appended by a grown record
    base = rec
    t2 = base.table
    new = [lf.encode_row({"actor": sc.CREATOR, "action": lf.Detailed(loop.SCOPE, "object"), "object": "D-MOVE", "target": BEYOND}, t2, T3)]
    grown = base.grown(new, t2)
    line = len(base.lines) + 1
    assert grown.member(CLS, "D-MOVE", "object", at=line) is True, "a row at the line is not read below it"
    assert grown.member(CLS, "D-MOVE", "object", at=line + 1) is False, "the scope row below the line is not read"


def check_two_boxes_hold_what_either_holds_and_a_box_needs_every_axis():
    rec, at, _ = make()
    assert rec.member(CLS, "D-BOB2", "object", at=at) and rec.member(CLS, "D-IN", "object", at=at)
    assert not rec.member(CLS, "D-OP", "object", at=at), "the actor and the object lie inside box 0 and the operation is not the box's: held by a box that names three axes"
    assert not rec.member(CLS, "D-BOB", "object", at=at), "bob with the first operation lies in neither box"


def check_the_grown_record_reads_the_form_as_a_whole_build_does():
    base, _, _ = make()
    full, end, _ = make(extra=[("D-LATE", {"actor": BODY, "operation": OP_SET, "object": SAME}, True)])
    new = full.lines[len(base.lines):]
    grown = base.grown(new, full.table)
    assert grown.lines == full.lines and grown._inside == full._inside
    for at in range(len(base.lines) + 1, end + 1):
        for rule in ("D-IN", "D-LATE", "D-OP"):
            a, b = grown.member(CLS, rule, "object", at=at), full.member(CLS, rule, "object", at=at)
            assert a == b, "grown and whole build differ at line %d for %s: %s and %s" % (at, rule, a, b)
    t2 = base.table.supplemented({"EXTRA": len(base.lines) + 1})
    rows = [{"actor": sc.CREATOR, "action": sc.CREATE, "object": "EXTRA"},
            {"actor": sc.CREATOR, "action": lf.Detailed(rs.HOLDS, "object"), "object": "EXTRA", "target": rs.region_name("object", rar.ceiling_aux(CLS, 0, 2))}]
    try:
        base.grown([lf.encode_row(r, t2, T3) for r in rows], t2)
    except loop.GrowRefused as e:
        assert e.name == "inside-classes", e.name
    else:
        raise AssertionError("a row that adds a name to a small class of a box was taken by a growth")


# ---------------------------------------------------------------- the checks of the generator
def _law(path):
    return {"law_path": path, "law_sha256": rar.record_sha256(rar.pack_record_at(rar.Pack(), path))}


def table_row(**kw):
    d = dict.fromkeys(rar.LAW_COLUMNS, "-")
    d.update(kw)
    return "\t".join(d[c] for c in rar.LAW_COLUMNS)


def class_row(name, members, path="steps[51].records[0]", cite="OPENNESS-GRANT"):
    return table_row(row="CLASS", name=name, cite=cite, members=members, ruled_by=":12360", **_law(path))


BOXES = "inside:actor:%s;operation:%s;%s:%s|actor:%s;operation:%s;%s:%s" % (rar.BODY_THING, rar.RECORD_OP, rar.RECORD_AXIS, rar.LEVEL_CEILING, rar.BODY_THING, rar.STAMP_OP, rar.DEPTH_AXIS, rar.DEPTH_CEILING)
KIND_ROW = class_row("RULES.ordinary", "less:OBJ.rule:RULES.constitutional")
BOUND_ROW = class_row("DRAFTS.duty-in-bounds", BOXES)
THE_TABLE = (KIND_ROW, BOUND_ROW)
_CACHE = {}


def scratch_table(rows):
    fd, path = tempfile.mkstemp(suffix=".tsv", prefix="rl1b-table-")
    with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
        fh.write("# a scratch table\n" + "\t".join(rar.LAW_COLUMNS) + "\n" + "".join(r + "\n" for r in rows))
    return path


def generated(rows):
    path = scratch_table(rows)
    try:
        return rar.generate(law_table=path)
    finally:
        os.unlink(path)


def refused_on_read(rows):
    path = scratch_table(rows)
    try:
        rar.read_law_table(path)
    except rar.RulesRefused as e:
        return e
    finally:
        os.unlink(path)
    return None


def refused_on_generate(rows):
    try:
        generated(rows)
    except rar.RulesRefused as e:
        return e
    return None


def the_world():
    if "w" not in _CACHE:
        text, model = generated(THE_TABLE)
        table, lines = rs.encode(rar.store_rows(rar.parse_side(text)))
        _CACHE["w"] = (text, model, loop.Record(lines, table))
    return _CACHE["w"]


def rows_of(text, kind):
    return [ln.split("\t") for ln in text.split("\n") if ln.startswith(kind + "\t")]


def check_no_member_row_is_laid_for_the_form(text):
    classes = [r[1] for r in rows_of(text, "class") if re.search(r"\.inside\.0\.0$|\.less\.first$", r[1])]
    assert classes, "the side file holds no class of the form"
    bad = [r for r in rows_of(text, "member") if r[1] in ("DRAFTS.duty-in-bounds", "RULES.ordinary")]
    assert not bad, "a member row is laid for a class a row of the table replaces: %r" % bad[:2]
    for c in [r[1] for r in rows_of(text, "class") if re.search(r"\.inside\.\d+\.\d+$", r[1])]:
        assert len([r for r in rows_of(text, "member") if r[1] == c]) == 1, "the small class %s lists no single name" % c


def check_the_small_classes_stand_on_the_named_axes(text):
    want = {}
    for b_, box in enumerate(rar.ceiling_cell(BOXES.partition(":")[2])):
        for k, (ax, ceiling) in enumerate(box):
            want[rar.ceiling_aux("DRAFTS.duty-in-bounds", b_, k)] = (ax, ceiling)
    got = dict((r[1], r[2]) for r in rows_of(text, "class") if r[1] in want)
    assert got == dict((c, ax) for c, (ax, _) in want.items()), "the small classes stand on the axes the cell names: %r" % got
    for c, (ax, ceiling) in want.items():
        assert [r[3] for r in rows_of(text, "member") if r[1] == c] == [ceiling], c


def check_the_side_is_read_by_the_decider():
    text, model, rec = the_world()
    # RE-CUT ON PURPOSE by AWIG-SW6E PART 4 SITTING 2: DRAFTS.duty-in-bounds is no class the generator makes any more (the classes of drafts left), so the row of the form is a NEW class of this table and has its twin on the target axis, read with the same boxes. was: one entry, the replaced list having no twin
    boxes_ = tuple(tuple(box) for box in rar.ceiling_cell(BOXES.partition(":")[2]))
    assert rec._inside == {"DRAFTS.duty-in-bounds": boxes_, "DRAFTS.duty-in-bounds.target": boxes_}, rec._inside
    assert rec._less.get("RULES.ordinary") == ("OBJ.rule", "RULES.constitutional"), rec._less


def check_the_fixed_drafts_read_by_the_form_equal_the_listing_but_the_two_delegations():
    """A1 (ii): every draft the generator writes, read by the form at the end of the record, equals the generator's own listing of DRAFTS.duty-in-bounds, but the DELEGATIONS inside the owner's setting (their object class lies inside the class: the listing's containment clause); STOP (d) of the plan names them"""
    text, model, rec = the_world()
    at = len(rec.lines) + 1
    listing = set(model.sets[rar.DRAFTS_DUTY])
    differ = sorted(d for d in model.draft_ids if rec.member(rar.DRAFTS_DUTY, d, "object", at=at) != (d in listing))
    assert differ == sorted([rar.DRAFT_DELEG_DEPTH_W1, rar.DRAFT_SUB_DEPTH_W1]), "the drafts the form and the listing answer differently: %r" % differ
    held = [d for d in model.draft_ids if rec.member(rar.DRAFTS_DUTY, d, "object", at=at)]
    assert held and set(held) <= listing, "the form holds a draft the listing does not"


def check_a_class_the_generator_makes_is_replaced_and_a_new_draft_of_the_kind_is_held():
    """A1 (iii): RULES.ordinary = OBJ.rule less RULES.constitutional: its generated list is gone; a new draft that the act's own rows put in the kind rule is held, a rule of the constitution is not"""
    text, model, rec = the_world()
    at = len(rec.lines) + 1
    assert rec.member("RULES.ordinary", "DRAFT-NEW", "object", own=[("DRAFT-NEW", "OBJ.rule")], at=at, new=("DRAFT-NEW",)) is True, "a new draft of the kind rule is not held"
    assert rec.member("RULES.ordinary", "DRAFT-NEW", "object", at=at) is False, "a thing of no kind is held"
    for x in model.root_rule_ids:
        assert rec.member("RULES.ordinary", x, "object", at=at) is False, "the constitution's own rule %s is held" % x
    assert rec.member("RULES.ordinary", "rule-a", "object", at=at) is True, "a rule of the kind that the constitution does not hold is not held"


def check_the_kept_table_lays_no_form():
    text = rar.generate()[0]
    with open(rar.SIDE_PATH, encoding="utf-8") as fh:
        kept = fh.read()
    assert text == kept, "the generator's output over the kept table is not the kept side file"
    # the kept table now holds classes of the forms on purpose (EDIT 5's 'inside' class); the property: a class of a form is laid for exactly the classes the kept table's CLASS rows name by 'inside:' or 'less:' (and the target class that belongs to each), and for no other
    named = set(r["name"] for r in rar.law_table_rows() if r["row"] == rar.ROW_CLASS and r["members"].partition(":")[0] in ("inside", "less"))
    # RE-CUT ON PURPOSE by AWIG-SW6E PART 4 SITTING 1c: the generator lays less classes of its own (the 'less what a made' classes, whose name holds the maker after '~', and the shared operations of each actor class, OPS.shared.<class>); a class of a form that the TABLE names stays the property below. was: every class of a form
    laid = set(re.split(r"\.(?:inside|less)\.", r[1])[0] for r in rows_of(kept, "class") if ".inside." in r[1] or ".less." in r[1])
    own = set(n for n in laid if "~" in n or False)
    assert own, "the generator lays less classes of its own"
    laid = laid - own
    # RE-CUT ON PURPOSE by AWIG-SW6E PART 4 SITTING 2: a class of a form is also laid for a table class met with the owner's view (RULES.retirable@owners, its target twin) and for the target twin that the generator wrote beside a class that a table row replaces (TGT.rules, TGT.owner-tier-ops); the property stays: none for a class that the table does not name. was: the table's classes and their target twins alone
    twins = set(n + ".target" for n in named) | set(rar.REPLACED_TWIN.values())
    laid_ = set(x.partition("@")[0] for x in laid)
    assert laid_ <= named | twins, "a class of a form is laid for a class the kept table does not name: %r" % sorted(laid_ - named - twins)
    assert named <= laid, "a class the kept table names by a form has no small class laid: %r" % sorted(named - laid)


def check_the_reader_refuses_the_cells_of_the_wrong_shape():
    for cell in ("inside:", "inside:actor", "inside:actor:", "inside::SYSTEM", "inside:actor:SYSTEM,operation:X", "inside:actor:SYSTEM;actor:SYSTEM", "inside:actor:SYSTEM|", "inside:actor:A B"):
        e = refused_on_read((class_row("T.bad", cell),))
        assert e is not None and e.name in (rar.INSIDE_BAD, rar.TYPED_MEMBER), "%s: %s" % (cell, e.name if e else "not refused")


def check_a_typed_list_never_replaces_a_class_the_generator_makes():
    e = refused_on_generate((class_row("RULES.ordinary", "names:SYSTEM", "steps[5].records[4]", "SYS-RECORD"),))
    assert e is not None and e.name == rar.TYPED_MEMBER, "a typed list of rule names took the place of RULES.ordinary: %s" % (e.name if e else "not refused")


def check_a_ceiling_the_generator_does_not_hold_and_a_meet_are_refused_by_name():
    e = refused_on_generate((class_row("T.bounded", "inside:actor:no-such-actor"),))
    assert e is not None and e.name == rar.INSIDE_BAD, (e.name if e else "not refused")
    e = refused_on_generate((class_row("T.bounded", "inside:actor:%s" % rar.BODY_THING), table_row(row="RULE", name="T/RULE", actor="CAT.human", operation="HALT-WATCHER", object="T.bounded@human", target="=", outcome="permit",
                                                                                                   cite="WATCHER-BRAKE", narrows="GRANT/HALT-WATCHER/human", ruled_by=":1", **_law("steps[6].records[2]"))))
    assert e is not None and e.name == rar.INSIDE_BAD, "an inside class met with a view: %s" % (e.name if e else "not refused")


def check_a_less_row_names_what_the_generator_makes_and_a_class_that_is_nowhere_is_refused():
    assert refused_on_read((KIND_ROW,)) is None, "the kind row is refused"
    e = refused_on_read((class_row("T.l1", "less:OBJ.rule:T.no-such-class"),))
    assert e is not None and e.name == rar.LESS_BAD, (e.name if e else "not refused")
    for name in ("OWNERS", "T.x.target", "VIEW.human"):
        e = refused_on_read((class_row(name, "less:OBJ.rule:RULES.constitutional"),))
        assert e is not None and e.name in (rar.LESS_BAD, rar.LAW_BAD_ROW, rar.TYPED_MEMBER), "%s: %s" % (name, e.name if e else "not refused")


# ---------------------------------------------------------------- the plants
def plant(obj, method, old, new):
    """a copy of a method (or a function) with `old` changed to `new` in its text: the plant of a fault"""
    src = textwrap.dedent(inspect.getsource(getattr(obj, method)))
    assert old in src, "the plant's text is not in %s: %r" % (method, old)
    ns = dict(vars(sys.modules[obj.__module__] if not inspect.ismodule(obj) else obj))
    exec(compile(src.replace(old, new, 1), "<plant>", "exec"), ns)
    return ns[method]


def red(check, *args, **kw):
    try:
        check(*args, **kw)
    except AssertionError:
        return True
    return False


class TestTheDeciderReadsTheForm(unittest.TestCase):
    def test_the_boxes_are_read_from_the_rows_and_the_class_lists_nothing(self):
        check_the_boxes_are_read_from_the_rows()

    def test_a_rule_is_held_when_its_own_scope_is_inside_the_ceilings_of_one_box(self):
        check_a_rule_is_held_when_its_own_scope_is_inside_the_ceilings_of_one_box()

    def test_a_record_with_no_small_class_reads_as_before(self):
        check_a_rule_with_no_small_class_is_held_by_nothing()

    def test_the_scope_is_read_at_the_acts_line_from_the_rules_own_rows(self):
        check_the_scope_is_read_at_the_acts_line_from_the_rules_own_rows()

    def test_two_boxes_hold_what_either_holds_and_a_box_needs_every_axis(self):
        check_two_boxes_hold_what_either_holds_and_a_box_needs_every_axis()

    def test_the_grown_record_reads_the_form_as_a_whole_build_does(self):
        check_the_grown_record_reads_the_form_as_a_whole_build_does()

    def test_the_form_is_one_branch_of_the_one_reading_and_the_relation_is_the_one_of_region_query(self):
        src = inspect.getsource(loop)
        hits = [h.strip() for h in re.findall(r"(?m)^[ \t]*def _*(?:is_)?(?:member|box|dot|inside|holds|contains|within|nested)\w*", src)]
        self.assertEqual(hits, ["def member"], "no other function of the module reads membership")
        self.assertIn("self._inside[cls]", inspect.getsource(loop.Record.member))
        body = inspect.getsource(loop.Record.draft_in_a_box)
        self.assertIn("rq.holds(", body)
        for other in ("issubset", "issuperset", "<=", ">=", " & ", ".intersection", ".isdisjoint"):
            self.assertNotIn(other, body, "a set relation of the module's own beside region_query's")
        self.assertIn("self.term_set(", inspect.getsource(loop.Record.ceiling_sets))


class TestTheGeneratorWritesTheForm(unittest.TestCase):
    def test_no_member_row_is_laid_for_a_class_the_table_replaces(self):
        check_no_member_row_is_laid_for_the_form(the_world()[0])

    def test_the_small_classes_stand_on_the_named_axes(self):
        check_the_small_classes_stand_on_the_named_axes(the_world()[0])

    def test_the_decider_reads_the_generators_output(self):
        check_the_side_is_read_by_the_decider()

    def test_the_fixed_drafts_read_by_the_form_equal_the_listing_but_the_two_delegations(self):
        check_the_fixed_drafts_read_by_the_form_equal_the_listing_but_the_two_delegations()

    def test_a_class_the_generator_makes_is_replaced_and_a_new_draft_of_the_kind_is_held(self):
        check_a_class_the_generator_makes_is_replaced_and_a_new_draft_of_the_kind_is_held()

    def test_the_kept_table_lays_no_form_and_the_side_file_is_the_kept_one(self):
        check_the_kept_table_lays_no_form()

    def test_a_cell_of_the_wrong_shape_is_refused_by_name(self):
        check_the_reader_refuses_the_cells_of_the_wrong_shape()

    def test_a_typed_list_never_replaces_a_class_the_generator_makes(self):
        check_a_typed_list_never_replaces_a_class_the_generator_makes()

    def test_a_ceiling_nowhere_and_a_meet_are_refused_by_name(self):
        check_a_ceiling_the_generator_does_not_hold_and_a_meet_are_refused_by_name()

    def test_a_less_row_may_name_what_the_generator_makes_and_a_class_nowhere_is_refused(self):
        check_a_less_row_names_what_the_generator_makes_and_a_class_that_is_nowhere_is_refused()

    def test_the_form_needs_no_column_of_the_table(self):
        self.assertEqual(rar.LAW_COLUMNS, ("row", "name", "actor", "operation", "object", "target", "situation", "outcome", "cite", "law_path", "law_sha256", "old_site", "narrows", "members", "reason", "ruled_by"))


class TestThePlants(unittest.TestCase):
    """each plant is a change that the check it belongs to must refuse (A2)"""

    def test_a_draft_held_by_a_listing_the_writer_makes_turns_the_generator_check_red(self):
        real = rar.SideBuilder.add

        def planted(self_, kind, name, axis="-", value="-", note="-"):
            real(self_, kind, name, axis, value, note)
            if kind == "class" and name == "DRAFTS.duty-in-bounds":
                real(self_, "member", name, axis, "DRAFT/duty-record")

        with mock.patch.object(rar.SideBuilder, "add", planted):
            text = generated(THE_TABLE)[0]
        self.assertTrue(red(check_no_member_row_is_laid_for_the_form, text))
        self.assertFalse(red(check_no_member_row_is_laid_for_the_form, the_world()[0]), "the control")

    def test_inside_read_by_a_set_relation_other_than_region_querys_turns_the_reading_red(self):
        planted = plant(loop.Record, "draft_in_a_box", "rq.holds(self.ceiling_sets(axis, ceiling, at), self.ceiling_sets(axis, have, at))", "bool(self.ceiling_sets(axis, ceiling, at) & self.ceiling_sets(axis, have, at))")
        self.assertFalse(red(check_a_rule_is_held_when_its_own_scope_is_inside_the_ceilings_of_one_box), "the control")
        with mock.patch.object(loop.Record, "draft_in_a_box", planted):
            self.assertTrue(red(check_a_rule_is_held_when_its_own_scope_is_inside_the_ceilings_of_one_box))

    def test_a_draft_with_no_scope_on_the_axis_held_turns_the_reading_red(self):
        planted = plant(loop.Record, "draft_in_a_box", "if have is None or not rq.holds(", "if have is not None and not rq.holds(")
        with mock.patch.object(loop.Record, "draft_in_a_box", planted):
            self.assertTrue(red(check_a_rule_is_held_when_its_own_scope_is_inside_the_ceilings_of_one_box))

    def test_a_box_that_reads_one_axis_only_turns_the_every_axis_check_red(self):
        planted = plant(loop.Record, "draft_in_a_box", "for axis, ceiling in box:", "for axis, ceiling in box[-1:]:")
        with mock.patch.object(loop.Record, "draft_in_a_box", planted):
            self.assertTrue(red(check_two_boxes_hold_what_either_holds_and_a_box_needs_every_axis))

    def test_a_scope_read_without_the_acts_own_write_turns_the_line_check_red(self):
        planted = plant(loop.Record, "draft_scope", "if at is None or pos < at or pos in own:", "if at is None or pos < at:")
        with mock.patch.object(loop.Record, "draft_scope", planted):
            self.assertTrue(red(check_the_scope_is_read_at_the_acts_line_from_the_rules_own_rows))

    def test_a_scope_read_at_the_end_and_not_at_the_acts_line_turns_the_line_check_red(self):
        planted = plant(loop.Record, "draft_scope", "if at is None or pos < at or pos in own:", "if True:")
        with mock.patch.object(loop.Record, "draft_scope", planted):
            self.assertTrue(red(check_the_scope_is_read_at_the_acts_line_from_the_rules_own_rows))

    def test_a_growth_that_forgets_the_form_turns_the_grown_equality_red(self):
        planted = plant(loop.Record, "grown", "if g.read_inside_classes() != self._inside:", "if False:")
        with mock.patch.object(loop.Record, "grown", planted):
            self.assertTrue(red(check_the_grown_record_reads_the_form_as_a_whole_build_does))

    def test_a_row_replacing_a_generated_class_with_typed_rule_names_turns_the_refusal_check_red(self):
        planted = plant(rar, "generate", "if (r_[2], r_[1]) in seen_cls_:", "if False:")
        self.assertFalse(red(check_a_typed_list_never_replaces_a_class_the_generator_makes), "the control")
        with mock.patch.object(rar, "generate", planted):
            self.assertTrue(red(check_a_typed_list_never_replaces_a_class_the_generator_makes))

    def test_a_decider_that_cannot_read_the_generators_names_turns_the_end_to_end_check_red(self):
        planted = plant(loop.Record, "read_inside_classes", "INSIDE_AUX.match(rec[\"term\"])", "None")
        with mock.patch.object(loop.Record, "read_inside_classes", planted):
            _text, _model, _rec = the_world()
            table, lines = rs.encode(rar.store_rows(rar.parse_side(_text)))
            seen = loop.Record(lines, table)._inside
        self.assertEqual(seen, {}, "the plant reads no box")
        with mock.patch.object(loop.Record, "read_inside_classes", planted):
            table, lines = rs.encode(rar.store_rows(rar.parse_side(the_world()[0])))
            rec = loop.Record(lines, table)
        at = len(rec.lines) + 1
        self.assertFalse(rec.member(rar.DRAFTS_DUTY, "DRAFT/duty-record", "object", at=at), "with no box read the class holds nobody: the end-to-end reading of the fixed drafts is red")
        self.assertTrue(the_world()[2].member(rar.DRAFTS_DUTY, "DRAFT/duty-record", "object", at=at), "the control")


if __name__ == "__main__":
    unittest.main()
