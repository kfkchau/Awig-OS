# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the decider of the gate loop reads a class that is the meet of two classes, and a class of the things whose own rows state a named fact, by its one member reading at the act's line;
# the generator lays the classes that a view meets as meets and lists no member for them). HOST ONLY: crafted scratch records and the law table's generator, no guest, no boot. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-P4A - THE MEETS OF THE VIEWS ARE COMPUTED (part 4, sitting 1): tools/constitution/loop.py (Record.read_meet_classes, Record.read_fact_classes, Record.states_fact, Record.member, Record.grown) and tools/constitution/rules_as_regions.py (the classes
that a view meets, the 'less what a made' classes, the kind links of the case fixtures). (plan AWIG-SW6E-PART-4-THE-MEETS-ARE-COMPUTED-THE-DRAFTS-FAMILY-AND-THE-FIXTURES-LISTS-LEAVE.md sha256 e01e9a2b098007d6f52a83132ac1f2e27b30c908ee516ec872ba1a303587af01; archi :13381, :13394 [A1].)
A class of the form <class>.meet.first / <class>.meet.second lists no member: the ONE member reading holds a value in it when the value is a member of BOTH classes at the act's line, each by that same reading. A class of the form <class>.fact.word [/ .fact.value] lists no member: the reading holds a value in
it when a row of the record, below the act's line, whose object is the value and whose word (and target) is the named one, stands. The generator lays each class of a view with a listing as a meet (the list leaves), each 'less what a made' class as a class less the fact 'made by a', and each case fixture with ONE kind link at its birth.
Each check is a function that asserts; each plant is a change that the same check must refuse. The binding read for tests/suite_classes.py is the decider's path: tools/constitution/loop.py (rules_as_regions.py is checked here too).
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import loop, scenarios as sc
from tools.constitution import rules_as_regions as rar

lf = loop.line_form
rs = loop.rs
T3 = [sc.TIME] * 3
WORD = "made-by"


def make(classes, facts=(), seq=()):
    """-> (Record, at): the scratch record with the classes (name, axis, [members]), the rows of the facts (a row of the word `made-by`: object, target) and then the rows of `seq` (name form), in order. at = the line after the last row."""
    rows = sc.scratch_rows(retire=False)
    names = [WORD] + [c for c, _, _ in classes] + [m for _, _, mem in classes for m in mem] + [x for x, _ in facts] + [y for _, y in facts]
    names = list(dict.fromkeys(n for n in names if n not in [r.get("object") for r in rows if r.get("action") == sc.CREATE]))
    rows += [{"actor": sc.CREATOR, "action": sc.CREATE, "object": n} for n in names]
    for cls, ax, mem in classes:
        region = rs.region_name(ax, cls)
        rows.append({"actor": sc.CREATOR, "action": lf.Detailed(rs.REGION, ax), "object": region, "target": cls})
        rows += [{"actor": sc.CREATOR, "action": lf.Detailed(rs.HOLDS, ax), "object": m, "target": region} for m in [cls] + list(mem)]
    rows += [{"actor": sc.CREATOR, "action": WORD, "object": x, "target": y} for x, y in facts]
    table, lines = rs.encode(rows)
    lines = lines + [lf.encode_row(r, table, T3) for r in seq]
    return loop.Record(lines, table), len(lines) + 1


def meet_classes(first_members, second_members, parts=True):
    classes = [("FIRST", "object", list(first_members)), ("SECOND", "object", list(second_members)), ("BOTH", "object", [])]
    if parts:
        classes += [(rar.meet_aux("BOTH", "first"), "object", ["FIRST"]), (rar.meet_aux("BOTH", "second"), "object", ["SECOND"])]
    return classes


# ---------------------------------------------------------------- the checks of the decider
def check_a_meet_is_read_from_its_two_small_classes():
    rec, _ = make(meet_classes(["a", "b"], ["b", "c"]))
    assert rec._meet == {"BOTH": ("FIRST", "SECOND")}, "the classes read as a meet: %r" % (rec._meet,)
    for rec_ in rec.store.regions.values():
        if rec_["term"] == "BOTH":
            assert [m for m in rec_["members"] if m != "BOTH"] == [], "the meet lists a member: the form lists none"


def check_a_value_is_in_a_meet_when_in_both_classes_at_the_line():
    rec, at = make(meet_classes(["a", "b"], ["b", "c"]))
    got = dict((x, rec.member("BOTH", x, "object", at=at)) for x in ("a", "b", "c", "d"))
    assert got == {"a": False, "b": True, "c": False, "d": False}, "a thing is in the meet only when in both: %r" % (got,)
    assert rec.member("BOTH", "b", "object") is True, "no line: the whole record reads the same"


def check_a_class_with_no_small_classes_is_no_meet():
    rec, at = make(meet_classes(["a", "b"], ["b", "c"], parts=False))
    assert rec._meet == {} and not rec.member("BOTH", "b", "object", at=at), "without its two small classes the class is a class with no member"


def check_a_meet_reads_a_class_less_a_class_inside_it():
    """the two forms nest: the meet's first class may itself be a class less a class (the made-by classes: the kind held by a view, less what an actor made)"""
    classes = meet_classes(["a", "b"], ["a", "b", "c"]) + [("LESSB", "object", []), (rar.less_aux("LESSB", "first"), "object", ["BOTH"]), (rar.less_aux("LESSB", "out"), "object", ["B-ONLY"]), ("B-ONLY", "object", ["b"])]
    rec, at = make(classes)
    assert [rec.member("LESSB", x, "object", at=at) for x in ("a", "b", "c")] == [True, False, False]


def fact_classes(value=True):
    out = [("MADE-BY.alice", "object", []), (rar.fact_aux("MADE-BY.alice", "word"), "object", [WORD])]
    if value:
        out.append((rar.fact_aux("MADE-BY.alice", "value"), "object", ["alice"]))
    return out


def check_a_fact_class_holds_the_things_whose_own_rows_state_the_fact():
    rec, at = make(fact_classes(), facts=[("x2", "alice"), ("x3", "bob")])
    assert rec._fact == {"MADE-BY.alice": (WORD, "alice")}, "the fact read from the small classes: %r" % (rec._fact,)
    got = dict((x, rec.member("MADE-BY.alice", x, "object", at=at)) for x in ("x2", "x3", "alice", "x4"))
    assert got == {"x2": True, "x3": False, "alice": False, "x4": False}, "the fact holds the thing that alice made and no other: %r" % (got,)


def check_a_fact_class_without_a_value_holds_any_value_of_the_word():
    rec, at = make(fact_classes(value=False), facts=[("x2", "alice"), ("x3", "bob")])
    assert rec._fact == {"MADE-BY.alice": (WORD, None)}
    assert [rec.member("MADE-BY.alice", x, "object", at=at) for x in ("x2", "x3", "x4")] == [True, True, False]


def check_a_fact_stands_for_an_act_only_below_its_line():
    rec, at = make(fact_classes(), facts=[("x2", "alice")])
    stated = rec._worded[WORD][0][0]          # the line of the row of the fact
    assert rec.member("MADE-BY.alice", "x2", "object", at=stated) is False, "the row of the fact stands AT the line, not below it"
    assert rec.member("MADE-BY.alice", "x2", "object", at=stated + 1) is True


# ---------------------------------------------------------------- the checks of the generator's side file
def side_rows():
    text, model = rar.generate()
    return rar.parse_side(text), model


def check_no_class_that_a_view_meets_lists_a_member(side, model):
    """a class with '@' that is a meet lists no member row of its own; the generator names each as laid by lay_meet (meet_listing)"""
    laid = set(model.meet_listing)
    bad = [r[1] for r in side if r[0] == "member" and r[1] in laid]
    assert not bad, "a meet lists a member: %r" % (sorted(set(bad))[:6],)
    parts = set(r[1] for r in side if r[0] == "class")
    for c in laid:
        if "~" in c:
            continue          # a 'less what a made' class: a class less a class, no meet of its own
        assert rar.meet_aux(c, "first") in parts and rar.meet_aux(c, "second") in parts, "the meet %s has no two small classes" % c


def check_no_kind_class_lies_in_a_class_with_an_at_sign(side, model):
    bad = [(r[1], r[3]) for r in side if r[0] == "member" and "@" in r[1] and r[3].startswith(rar.KIND_CLASS_PREFIX)]
    assert not bad, "a kind class lists in a class with '@': %r" % (bad[:6],)


def check_the_kind_rows_that_stay_are_the_things_a_pack_record_bears(side, model):
    kept = [x for x in model.kind_kept]
    assert kept and all(isinstance(x[2], str) and "record" in x[2] for x in kept), "a kept row names the record that tells its kind"
    assert all("a record of the pack bears" in x[2] for x in kept), "a kept row names the record of the pack that bears the thing"
    fixtures = set(rar.case_fixture_names(model)) - set(x[1] for x in kept)
    kind_sets = set(r[1] for r in side if r[0] == "member" and r[1].split(".", 1)[0] in ("OBJ", "TGT") and r[1] not in rar.CONDITION_CLASSES and r[3] == rar.KIND_CLASS_PREFIX + r[1].split(".", 1)[1])          # the kind sets: a set that lists the kind class of its own name
    left = [r for r in side if r[0] == "member" and r[1] in kind_sets and r[3] in fixtures]
    assert not left, "a case fixture that no pack record bears is listed in a kind set: %r" % (left[:4],)


def check_every_less_what_a_made_class_reads_the_fact_class_of_its_maker(side, model):
    less = dict((r[1], r) for r in side if r[0] == "member" and r[1].endswith(".less.out") and "~" in r[1])
    makers = [a for c in rar.CATS for a in rar.ACTORS_BY_CAT[c]]
    assert sorted(a.split("~", 1)[1].rsplit(".less.out", 1)[0] for a in less) == sorted(makers), "one 'less what a made' class for each actor of the case world"
    for aux_name, r in less.items():
        maker = aux_name.split("~", 1)[1].rsplit(".less.out", 1)[0]
        assert r[3] == rar.FACT_CLASS_PREFIX + maker, "%s leaves out %s: the fact class of its maker" % (aux_name, r[3])
    word = [r for r in side if r[0] == "member" and r[1].startswith(rar.FACT_CLASS_PREFIX) and r[1].endswith(".fact.word")]
    assert len(word) == len(makers) and all(r[3] == rar.MADE_BY_WORD for r in word)


def check_the_decider_reads_each_meet_as_the_list_it_replaced(side, model):
    """the frozen listing of the meets, in the repository: the decider's reading of each class that the generator laid as a meet or a 'less what a made' class holds what the class held before it was computed (its own name apart: a class holds itself by its own holds row, a computed class has none)"""
    text, _ = rar.generate()
    rec0, rows, lines, _s = rar.build_record(text)
    rec, _at = rar.loop_world_of(rec0.lines, rec0.table)
    for name, held in sorted(model.meet_listing.items()):
        things = set(rec.things("object"))
        got = set(x for x in things if rec.member(name, x, "object"))
        want = set(held) & things          # a kind class (class:object, ...) that the old list held is the name of no thing of the axis: the 15 kind-class rows of the plan leave with the lists
        assert got == want, "%s: only the list %r, only the reading %r" % (name, sorted(want - got)[:5], sorted(got - want)[:5])


def check_a_thing_listed_in_the_kind_sets_of_two_kinds_is_refused_by_name():
    rows = [("class", "OBJ.a", "object", "-", "-"), ("class", "OBJ.b", "object", "-", "-"), ("member", "OBJ.a", "object", "class:a", "-"), ("member", "OBJ.b", "object", "class:b", "-"), ("member", "OBJ.a", "object", "thingx", "-"), ("member", "OBJ.b", "object", "thingx", "-")]
    try:
        rar.kind_statements(rows, set(), {}, set(), [])
    except rar.RulesRefused as e:
        assert e.name == rar.TYPED_MEMBER and "ONE kind" in e.reason
        return
    raise AssertionError("a thing of two kinds was laid")


# ---------------------------------------------------------------- the plants: each must be refused by the check it targets
def refused(check, *args):
    try:
        check(*args)
    except AssertionError:
        return True
    return False


class TestMeetForm(unittest.TestCase):
    def test_the_two_small_classes_are_read(self):
        check_a_meet_is_read_from_its_two_small_classes()

    def test_both_or_nothing(self):
        check_a_value_is_in_a_meet_when_in_both_classes_at_the_line()

    def test_a_class_with_no_two_small_classes_is_no_meet(self):
        check_a_class_with_no_small_classes_is_no_meet()

    def test_a_meet_nests_a_class_less_a_class(self):
        check_a_meet_reads_a_class_less_a_class_inside_it()

    def test_plant_a_thing_in_one_class_only_is_no_member(self):
        rec, at = make(meet_classes(["a", "b"], ["b", "c"]))
        self.assertFalse(rec.member("BOTH", "a", "object", at=at))          # only in the first
        self.assertFalse(rec.member("BOTH", "c", "object", at=at))          # only in the second
        self.assertFalse(refused(check_a_value_is_in_a_meet_when_in_both_classes_at_the_line))

    def test_plant_a_meet_that_reads_one_class_only_reds(self):
        keep = loop.Record.member

        def one_side(self, cls, coord, axis, own=(), at=None, new=()):
            if cls in self._meet:
                return keep(self, self._meet[cls][0], coord, axis, own, at, new)          # the plant: the second class is never asked
            return keep(self, cls, coord, axis, own, at, new)
        loop.Record.member = one_side
        try:
            self.assertTrue(refused(check_a_value_is_in_a_meet_when_in_both_classes_at_the_line))
        finally:
            loop.Record.member = keep
        self.assertFalse(refused(check_a_value_is_in_a_meet_when_in_both_classes_at_the_line))

    def test_plant_a_member_row_in_a_meet_is_a_member_of_a_class_that_lists_one(self):
        """a member row laid in a class told by a meet is refused by the generator's check (the class lists none): the check is asked of a side with one such row added"""
        side, model = side_rows()
        name = sorted(model.meet_listing)[0]
        side = list(side) + [("member", name, "object", "x2", "-", 0)]
        self.assertTrue(refused(check_no_class_that_a_view_meets_lists_a_member, side, model))

    def test_plant_a_kind_class_in_a_class_with_an_at_sign_reds(self):
        side, model = side_rows()
        self.assertFalse(refused(check_no_kind_class_lies_in_a_class_with_an_at_sign, side, model))
        side = list(side) + [("member", "OBJ.object@human", "object", rar.KIND_CLASS_PREFIX + "object", "-", 0)]
        self.assertTrue(refused(check_no_kind_class_lies_in_a_class_with_an_at_sign, side, model))


class TestFactForm(unittest.TestCase):
    def test_the_fact_holds_the_things_that_state_it(self):
        check_a_fact_class_holds_the_things_whose_own_rows_state_the_fact()

    def test_a_fact_without_a_value_holds_any_value(self):
        check_a_fact_class_without_a_value_holds_any_value_of_the_word()

    def test_a_fact_stands_below_its_line_only(self):
        check_a_fact_stands_for_an_act_only_below_its_line()

    def test_plant_a_fact_read_as_a_list_reds(self):
        keep = loop.Record.states_fact
        loop.Record.states_fact = lambda self, told, thing, at=None: False          # the plant: no row is ever read
        try:
            self.assertTrue(refused(check_a_fact_class_holds_the_things_whose_own_rows_state_the_fact))
        finally:
            loop.Record.states_fact = keep
        self.assertFalse(refused(check_a_fact_class_holds_the_things_whose_own_rows_state_the_fact))

    def test_plant_the_fact_of_another_maker_is_not_the_fact(self):
        rec, at = make(fact_classes(), facts=[("x3", "bob")])
        self.assertFalse(rec.member("MADE-BY.alice", "x3", "object", at=at))


class TestGenerator(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.side, cls.model = side_rows()

    def test_no_meet_lists_a_member(self):
        check_no_class_that_a_view_meets_lists_a_member(self.side, self.model)

    def test_no_kind_class_lies_in_a_class_with_an_at_sign(self):
        check_no_kind_class_lies_in_a_class_with_an_at_sign(self.side, self.model)

    def test_the_kind_rows_that_stay_are_the_things_a_pack_record_bears(self):
        check_the_kind_rows_that_stay_are_the_things_a_pack_record_bears(self.side, self.model)

    def test_every_less_what_a_made_class_reads_the_fact_of_its_maker(self):
        check_every_less_what_a_made_class_reads_the_fact_class_of_its_maker(self.side, self.model)

    def test_the_decider_reads_each_meet_as_the_list_it_replaced(self):
        check_the_decider_reads_each_meet_as_the_list_it_replaced(self.side, self.model)

    def test_a_thing_of_two_kinds_is_refused_by_name(self):
        check_a_thing_listed_in_the_kind_sets_of_two_kinds_is_refused_by_name()

    def test_plant_a_made_by_class_that_leaves_out_nothing_reds(self):
        keep = rar.FACT_CLASS_PREFIX
        side = [r for r in self.side if not (r[0] == "member" and r[1].endswith(".less.out") and "~" in r[1])]
        self.assertTrue(refused(check_every_less_what_a_made_class_reads_the_fact_class_of_its_maker, side, self.model))
        self.assertEqual(rar.FACT_CLASS_PREFIX, keep)

    def test_plant_the_class_that_a_view_meets_read_as_its_old_list_with_one_thing_missing_reds(self):
        """the frozen listing is the proof: take one thing out of what the generator says the class held, and the decider's reading no longer equals it"""
        model = self.model
        name = sorted(model.meet_listing, key=lambda n: -len(model.meet_listing[n]))[0]
        saved = model.meet_listing[name]
        model.meet_listing[name] = tuple(saved[1:])
        try:
            self.assertTrue(refused(check_the_decider_reads_each_meet_as_the_list_it_replaced, self.side, model))
        finally:
            model.meet_listing[name] = saved
        self.assertFalse(refused(check_the_decider_reads_each_meet_as_the_list_it_replaced, self.side, model))


# AWIG-SW6E PART 4, SITTING 1b (archi :13464 to :13468; mtr :13482, :13483 (D)): the fact cell, the two facts of each grant, and the merged rule over OPS.shared = OPS.opened less OPS.own-region, per actor class. Written RED FIRST (before the generator's change).
CATS4 = ("human", "ai", "program", "system")
OWN_OPS = ("AMEND-PACK", "ACCEPT-SUCCESSION", "COMMS-SEND", "FILE-LINK", "FILE-RENAME", "FILE-SYMLINK", "SHM-GRANT", "TICK")
SHARED_COUNT = 104
NO_RULE_COUNT = 31
OWN_OTHER_COUNT = 7
GRANT_RULE_COUNT = 445


def record_of_text(text):
    rec0, _rows, _lines, _side = rar.build_record(text)
    rec, _at = rar.loop_world_of(rec0.lines, rec0.table)
    return rec


def shared_of(rec, c):
    return [x for x in rec.things("operation") if rec.member("OPS.shared." + c, x, "operation")]


def drop_line(text, prefix):
    lines = text.split("\n")
    hit = [i for i, ln in enumerate(lines) if ln.startswith(prefix)]
    if len(hit) != 1:
        raise AssertionError("the plant finds %d lines with the prefix %r; one is needed" % (len(hit), prefix))
    del lines[hit[0]]
    return "\n".join(lines)


def add_line_after(text, prefix, new):
    lines = text.split("\n")
    hit = [i for i, ln in enumerate(lines) if ln.startswith(prefix)]
    if len(hit) != 1:
        raise AssertionError("the plant finds %d lines with the prefix %r; one is needed" % (len(hit), prefix))
    lines.insert(hit[0] + 1, new)
    return "\n".join(lines)


class TestMergedRuleAndFactCell(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text, cls.model = rar.generate()
        cls.rec = record_of_text(cls.text)

    def test_the_fact_cell_is_read_as_a_word_and_a_value(self):
        self.assertEqual(rar.fact_cell("fact:opened-for:CAT.human"), ("opened-for", "CAT.human"))
        self.assertEqual(rar.fact_cell("fact:made-by"), ("made-by", None))

    def test_plant_another_spelling_of_a_fact_cell_is_refused(self):
        for bad in ("fact-of:opened-for:CAT.human", "fact:opened-for:CAT.human:x", "fact:", "facts:opened-for"):
            with self.assertRaises(rar.RulesRefused):
                rar.fact_cell(bad)

    def test_the_grants_stay_one_rule_for_each_operation_and_class_no_merged_rule_is_written(self):
        # mgr's default R1 (board :13488, sitting 1c): the per-operation grants stay; the merged rule is written only on archi's word, with the lt tests that read the grant ids by name
        grants = [r[1] for r in rar.parse_side(self.text) if r[0] == "rule" and r[1].startswith("GRANT/")]
        self.assertEqual(len(grants), GRANT_RULE_COUNT)
        self.assertEqual([g for g in grants if g.startswith("GRANT/*/")], [])
        for c in CATS4:
            own_grants = [g for g in grants if g.endswith("/" + c) and g.split("/")[1] in OWN_OPS]
            self.assertTrue(own_grants, c)


# AWIG-SW6E PART 4, SITTING 1c (stop (d); archi :13466 to :13468): no actor class's sight reaches a rule or a grant BY ITS KIND (SIGHT-IS-LAW; CAP-IS-LAW). A view that the generator lists holds the kind classes of the frame beside its things (FR1A); the decider reads a class's members by a thing's chain (its kind step, then its nesting steps), so a rule or a grant would reach such a view by its kind class or by a kind class that its kind is nested in (class:record). A meet of that view reads the view's THINGS by name (the class SIGHT.<view>: no kind class); a thing of the two kinds that the view lists by name stays in it. A view that the law table names is told by its world and is its own second class.


def default_world_text():
    """the generator's own world: a table of no rows, so that the generator lists each view itself (the world of the lt module's scratch table of archi's rows four and five, where the leak was seen)"""
    import tempfile
    fd, path = tempfile.mkstemp(suffix=".tsv", prefix="p4a-table-")
    with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
        fh.write("# a scratch table\n" + "\t".join(rar.LAW_COLUMNS) + "\n")
    try:
        return rar.generate(rar.Pack(), law_table=path)
    finally:
        os.unlink(path)


def second_class_of(side, meet):
    """the name that the meet's second small class lists"""
    hits = [r[3] for r in side if r[0] == "member" and r[1] == rar.meet_aux(meet, "second")]
    assert len(hits) == 1, "the meet %s has %d second classes" % (meet, len(hits))
    return hits[0]


def kind_classes_a_rule_or_a_grant_is_a_member_of(text, names):
    """archi's MEND (ADDENDUM 43 (3), the SIGHT form): the kind classes among NAMES that a rule or a grant is a member of, found from the kind links: the nesting-link rows whose thing is a rule or a grant, closed upward over the nesting-link rows"""
    rows = rar.parse_side(text)
    rules = set(r[1] for r in rows if r[0] == "rule")
    links = [(r[2], r[3]) for r in rows if r[0] == "link" and len(r) > 3 and r[1] == "nesting-link"]
    held = set(c for x, c in links if x in rules or x.startswith("GRANT/"))
    grew = True
    while grew:
        grew = False
        for x, c in links:
            if x in held and c not in held:
                held.add(c)
                grew = True
    return sorted(k for k in names if k in held)


def check_a_meet_of_a_listed_view_reads_the_things_the_view_lists_and_no_kind_class(side, model, text):
    """each meet's second class is either a view the table names (world-told: no entry) or a SIGHT class that lists the things its view lists, each by name, and no kind class that a rule or a grant is a member of (archi's MEND, ADDENDUM 43 (3))"""
    meets = sorted(c for c in model.meet_listing if "~" not in c)
    assert meets, "the generator laid no meet"
    sights = {}
    for c in meets:
        second = second_class_of(side, c)
        if second.startswith(rar.SIGHT_PREFIX + "."):
            sights.setdefault(second, []).append(c)
    assert sights, "no meet of a view that the generator lists: the check below would prove nothing"
    kinds = sorted(set(r[3] for r in side if r[0] == "member" and r[3].startswith(rar.KIND_CLASS_PREFIX)))
    holders = kind_classes_a_rule_or_a_grant_is_a_member_of(text, kinds)
    for name in sights:
        listed = [r[3] for r in side if r[0] == "member" and r[1] == name]
        assert listed, "%s lists no thing" % name
        assert not [x for x in listed if x in holders], "%s lists a kind class that a rule or a grant is a member of: %r" % (name, [x for x in listed if x in holders][:4])
        view = "VIEW." + name.split(".", 2)[1]
        axis_rows = [r for r in side if r[0] == "class" and r[1] == name]
        assert len(axis_rows) == 1, "%s is laid %d times" % (name, len(axis_rows))
        viewed = [r[3] for r in side if r[0] == "member" and r[1] == view and r[2] == axis_rows[0][2]]
        if viewed:          # a view the table lists itself in the side file (the OS's own): the same things, less its kind classes
            assert sorted(listed) == sorted(x for x in viewed if x not in holders), "%s is not the things that %s lists, less the kind classes that a rule or a grant is a member of" % (name, view)


def check_no_class_that_a_view_meets_holds_a_rule_or_a_grant_by_its_kind(text, model):
    """in the world the text lays, no meet holds a grant rule that the generator births (a thing of kind grant that no view lists by name)"""
    rec0, _rows, _lines, side = rar.build_record(text)
    rec, _at = rar.loop_world_of(rec0.lines, rec0.table)
    sides = rar.parse_side(text)
    grants = [r[1] for r in sides if r[0] == "rule" and r[1].startswith("GRANT/")]
    assert grants
    names = sorted(c for c in model.meet_listing if "~" not in c)
    things = set(rec.things("object"))
    bad = [(c, g) for c in names for g in grants if g in things and rec.member(c, g, "object")]
    assert not bad, "a meet holds a grant rule by its kind: %r" % (bad[:4],)
    return len(names) * len(grants)


def plain_view_text(text):
    """the plant: every SIGHT class that a meet reads as its second class is replaced by its plain view (the form before this sitting)"""
    out = []
    for ln in text.split("\n"):
        cells = ln.split("\t")
        if len(cells) >= 4 and cells[0] == "member" and cells[1].endswith(".meet.second") and cells[3].startswith(rar.SIGHT_PREFIX + "."):
            cells[3] = "VIEW." + cells[3].split(".", 2)[1]
            ln = "\t".join(cells)
        out.append(ln)
    return "\n".join(out)


class TestTheSecondClassOfAMeetHoldsNoKindClassEntry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text, cls.model = default_world_text()
        cls.side = rar.parse_side(cls.text)
        cls.kept_text, cls.kept_model = rar.generate()
        cls.kept_side = rar.parse_side(cls.kept_text)

    def test_in_the_generators_own_world_each_meet_reads_the_things_its_view_lists_and_no_kind_class(self):
        check_a_meet_of_a_listed_view_reads_the_things_the_view_lists_and_no_kind_class(self.side, self.model, self.text)

    def test_in_the_kept_world_the_listed_view_does_and_the_views_the_table_names_do_not(self):
        check_a_meet_of_a_listed_view_reads_the_things_the_view_lists_and_no_kind_class(self.kept_side, self.kept_model, self.kept_text)
        named = set(r["name"] for r in rar.law_table_rows() if r["row"] == rar.ROW_CLASS and r["name"] in rar.VIEW_NAMES)
        self.assertTrue(named)
        for c in sorted(c for c in self.kept_model.meet_listing if "~" not in c):
            second = second_class_of(self.kept_side, c)
            self.assertTrue(second in named or second.startswith(rar.SIGHT_PREFIX + "."), (c, second))

    def test_in_the_generators_own_world_no_meet_holds_a_grant_rule_by_its_kind(self):
        self.assertGreater(check_no_class_that_a_view_meets_holds_a_rule_or_a_grant_by_its_kind(self.text, self.model), 0)

    def test_plant_the_plain_view_as_the_second_class_lets_a_grant_rule_in_and_reds(self):
        planted = plain_view_text(self.text)
        self.assertNotEqual(planted, self.text)
        with self.assertRaises(AssertionError):
            check_no_class_that_a_view_meets_holds_a_rule_or_a_grant_by_its_kind(planted, self.model)

    def test_plant_a_kind_class_entry_back_in_the_listing_reds(self):
        sights = sorted(set(r[1] for r in self.side if r[0] == "class" and r[1].startswith(rar.SIGHT_PREFIX + ".")))
        self.assertTrue(sights)
        axis = [r for r in self.side if r[0] == "class" and r[1] == sights[0]][0][2]
        planted = self.text.rstrip("\n") + "\n" + "\t".join(("member", sights[0], axis, "class:grant", "-")) + "\n"
        with self.assertRaises(AssertionError):
            check_a_meet_of_a_listed_view_reads_the_things_the_view_lists_and_no_kind_class(rar.parse_side(planted), self.model, planted)

    def test_a_thing_of_the_two_kinds_that_the_class_and_the_view_list_by_name_stays_a_member(self):
        # the hand fixtures of kind grant and rule (grant-a, rule-a) that ACTIVITIES lists and the OS's view lists: members of ACTIVITIES@system, as the list it replaced held them
        rec0, _rows, _lines, _s = rar.build_record(self.kept_text)
        rec, _at = rar.loop_world_of(rec0.lines, rec0.table)
        for x in ("grant-a", "rule-a"):
            self.assertTrue(rec.member("ACTIVITIES@system", x, "object"), x)
        grants = [r[1] for r in self.kept_side if r[0] == "rule" and r[1].startswith("GRANT/")]
        self.assertFalse([g for g in grants if rec.member("ACTIVITIES@system", g, "object")])


if __name__ == "__main__":
    unittest.main()
