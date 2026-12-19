# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the decider of the gate loop reads a class of the law table that is a class less a class, by its one member reading, at the act's line; the generator writes the class's two names as two small
# classes and lays no member row for it). HOST ONLY: crafted scratch records and the law table's generator, no guest, no boot. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-CL-1 - A CLASS THAT LEAVES A CLASS OUT: tools/constitution/loop.py (Record.read_less_classes, Record.member, Record.grown) and tools/constitution/rules_as_regions.py (the members form 'less:<first class>:<left-out class>', less_cell, less_aux, the two small classes of a
less class, its twin on the target axis and its meet with a view). (plan sha256 a433a70681210987d6c30ae71520d5ba718fdc8667f9178cf0c53c786c65ee9c; archi :12178 (4), :12214 (4), :12273; mtr's two conditions :12180 (2).)
A class of the form lists no member. The ONE member reading holds a value in it when the value is a member of the FIRST class at the act's line and a member of the LEFT-OUT class at none: both sides are read by that same reading, at the same line (condition 1: the chain's end moves with a handover), and the left-out
class is itself a class, never a list (condition 2). One left-out class cannot hold a named thing and a chain word together (a class row has ONE members form), so two less rows NEST: the first class of the outer row is the inner row's class. The form is a narrower membership of a region and never a rule of refusal:
a value outside the class is outside every allowed region that names it, and L4 alone refuses it.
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
T3 = [sc.TIME] * 3
OPS = {"designate": "nominate", "accept": "accept-it", "clear": "withdraw", "move": "pass-on", "work": "work-it", "nest": "nest-it"}          # the scratch names of the four operations of a chain cell and two more (the work of a class that is a class less a class)
START, SUCC, OTHER = "ann", "eve", "bob"          # the chain's end at the start, the successor, a third actor
POLICY = "policy-document"


def aux(cls, word, role):
    return rar.chain_aux(cls, word, role)


def cell_rows(cls, word):
    """the rows that carry a chain class's cell: five small classes (the start on the actor line, each operation's on the operation line) beside the class"""
    out = []
    for role, nm in (("start", START),) + tuple((r, OPS[r]) for r in ("designate", "accept", "clear", "move")):
        out.append((aux(cls, word, role), "actor" if role == "start" else "operation", [nm]))
    return out


def make(seq=(), parts=True):
    """-> (Record, at): the scratch record with the class EVERYONE (ann, eve, bob), the chain class HOLDERS (chain-end, start ann) and its cell, the class BOB, the class NOT-HOLDER that is EVERYONE less HOLDERS, the class NOT-HOLDER-NOR-BOB that is NOT-HOLDER less BOB (the nest: the left-out
    side of the whole is a chain word and a named thing together), and the rules R-WORK (actor NOT-HOLDER, work-it, the policy document) and R-NEST (actor NOT-HOLDER-NOR-BOB, nest-it); then the rows of `seq` (name form, each by its own actor) in order. at = the line after the last row. parts=False writes no small class of a less class."""
    rows = sc.scratch_rows(retire=False)
    classes = [("EVERYONE", "actor", [START, SUCC, OTHER]), ("HOLDERS", "actor", [START]), ("BOB", "actor", [OTHER]), ("NOT-HOLDER", "actor", []), ("NOT-HOLDER-NOR-BOB", "actor", [])] + cell_rows("HOLDERS", loop.CHAIN_WORDS[0])
    if parts:
        classes += [(rar.less_aux("NOT-HOLDER", "first"), "actor", ["EVERYONE"]), (rar.less_aux("NOT-HOLDER", "out"), "actor", ["HOLDERS"]),
                    (rar.less_aux("NOT-HOLDER-NOR-BOB", "first"), "actor", ["NOT-HOLDER"]), (rar.less_aux("NOT-HOLDER-NOR-BOB", "out"), "actor", ["BOB"])]
    names = list(OPS.values()) + [c for c, _, _ in classes] + ["R-WORK", "R-NEST"]
    rows += [{"actor": sc.CREATOR, "action": sc.CREATE, "object": n} for n in names]
    for op in OPS.values():
        region = rs.region_name("operation", op)
        rows += [{"actor": sc.CREATOR, "action": lf.Detailed(rs.REGION, "operation"), "object": region, "target": op}, {"actor": sc.CREATOR, "action": lf.Detailed(rs.HOLDS, "operation"), "object": op, "target": region}]
    for cls, ax, mem in classes:
        region = rs.region_name(ax, cls)
        rows.append({"actor": sc.CREATOR, "action": lf.Detailed(rs.REGION, ax), "object": region, "target": cls})
        rows += [{"actor": sc.CREATOR, "action": lf.Detailed(rs.HOLDS, ax), "object": m, "target": region} for m in [cls] + mem]
    for rule, actor, op in (("R-WORK", "NOT-HOLDER", OPS["work"]), ("R-NEST", "NOT-HOLDER-NOR-BOB", OPS["nest"])):
        scope = {"actor": actor, "operation": op, "object": POLICY, "target": POLICY}
        rows += [{"actor": sc.CREATOR, "action": lf.Detailed(loop.SCOPE, ax), "object": rule, "target": scope[ax]} for ax in ("actor", "operation", "object", "target")]
        rows.append({"actor": sc.CREATOR, "action": loop.DECIDE, "object": rule, "target": rule})
    table, lines = rs.encode(rows)
    lines = lines + [lf.encode_row(r, table, T3) for r in seq]
    return loop.Record(lines, table), len(lines) + 1


def _read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def row(actor, op, obj):
    return {"actor": actor, "action": OPS[op], "object": obj}


def ask(rec, at, actor, op):
    return loop.decide({"actor": actor, "operation": OPS[op], "object": POLICY, "target": POLICY, "at": at}, rec)


NOMINATE, ACCEPT, MOVE = row(START, "designate", SUCC), row(SUCC, "accept", START), row(START, "move", START)
# the chain's end, by the fold, after each prefix of the three acts: ann, ann, ann, then eve
HOLDER_AFTER = ((), (NOMINATE,), (NOMINATE, ACCEPT), (NOMINATE, ACCEPT, MOVE))
HOLDER = (START, START, START, SUCC)


# ---------------------------------------------------------------- the checks of the decider
def check_the_class_is_read_by_the_form(parts=True):
    """the two names are read from the record's own rows, and the class lists nothing of its own"""
    rec, _ = make(parts=parts)
    want = {"NOT-HOLDER": ("EVERYONE", "HOLDERS"), "NOT-HOLDER-NOR-BOB": ("NOT-HOLDER", "BOB")}
    assert rec._less == (want if parts else {}), "the classes read as a class less a class: %r" % (rec._less,)
    for cls in want:
        for rec_ in rec.store.regions.values():
            if rec_["term"] == cls:
                assert [m for m in rec_["members"] if m != cls] == [], "the class %s lists a member: the form lists none" % cls


def check_a_value_is_in_the_class_when_in_the_first_and_in_the_left_out_at_none(seq=(), holder=START):
    rec, at = make(seq)
    for who in (START, SUCC, OTHER):
        in_first = rec.member("EVERYONE", who, "actor", at=at)
        in_out = rec.member("HOLDERS", who, "actor", at=at)
        got = rec.member("NOT-HOLDER", who, "actor", at=at)
        assert in_first and in_out == (who == holder), "the scratch record's own lists: %s first=%s left-out=%s (the holder is %s)" % (who, in_first, in_out, holder)
        assert got == (in_first and not in_out), "NOT-HOLDER holds %s: %s; first %s, left-out %s" % (who, got, in_first, in_out)
    assert rec.member("NOT-HOLDER", "nobody-at-all", "actor", at=at) is False and rec.member("NOT-HOLDER", POLICY, "actor", at=at) is False, "a thing the first class does not hold is no member"


def check_the_three_scenes_of_the_chain_end():
    """before any act, between the acceptance and the handover, after the handover: who is a member of the class, read at the line after each prefix"""
    for seq, holder in zip(HOLDER_AFTER, HOLDER):
        check_a_value_is_in_the_class_when_in_the_first_and_in_the_left_out_at_none(seq, holder)


def check_both_sides_are_read_at_the_acts_line_not_at_the_end():
    """in the record that holds all three acts, a line between the acts reads the chain's end as of that line: the departed holder is in the class only after the handover (condition 1)"""
    rec, end = make(HOLDER_AFTER[-1])
    n = end - 1 - 3
    for k, holder in enumerate(HOLDER):
        at = n + 1 + k
        for who in (START, SUCC):
            got = rec.member("NOT-HOLDER", who, "actor", at=at)
            assert got == (who != holder), "at line %d (after %d of the three acts) %s is %s a member; the chain's end is %s" % (at, k, who, "" if got else "not", holder)


def check_the_acts_of_the_class_and_the_departed_holder():
    """a rule over the class: the holder is refused by L4 alone, every other actor allowed citing the rule; after the handover the departed holder acts and the successor is refused"""
    for seq, holder in zip(HOLDER_AFTER, HOLDER):
        rec, at = make(seq)
        for who in (START, SUCC, OTHER):
            v = ask(rec, at, who, "work")
            if who == holder:
                assert v["verdict"] == loop.REFUSE and v["cite"] == loop.LAW_DEFAULT, "the chain's end %s after %d acts: %s %s" % (who, len(seq), v["verdict"], v["cite"])
            else:
                assert v["verdict"] == loop.ALLOW and v["cite"] == "R-WORK", "%s (not the chain's end %s) after %d acts: %s %s" % (who, holder, len(seq), v["verdict"], v["cite"])


def check_two_less_rows_nest():
    """NOT-HOLDER-NOR-BOB is EVERYONE less the chain's end less bob: the left-out side of the whole is a chain word and a named thing together, by two rows"""
    for seq, holder in zip(HOLDER_AFTER, HOLDER):
        rec, at = make(seq)
        for who in (START, SUCC, OTHER):
            v = ask(rec, at, who, "nest")
            want = who not in (holder, OTHER)
            assert (v["verdict"] == loop.ALLOW) == want, "the nest after %d acts: %s is %s, not %s" % (len(seq), who, v["verdict"], "ALLOW" if want else "REFUSE")
            assert v["cite"] == ("R-NEST" if want else loop.LAW_DEFAULT), (who, v["cite"])


def check_a_record_with_no_small_class_reads_as_before():
    """with no <class>.less.first and <class>.less.out the class lists nothing and holds nobody: every ask of its rule is refused by L4, as a class that lists no member is read today"""
    check_the_class_is_read_by_the_form(parts=False)
    rec, at = make(parts=False)
    for who in (START, SUCC, OTHER):
        v = ask(rec, at, who, "work")
        assert v["verdict"] == loop.REFUSE and v["cite"] == loop.LAW_DEFAULT, (who, v["verdict"], v["cite"])


def check_the_grown_record_reads_the_form_as_a_whole_build_does():
    """the Record grown by the three acts, asked at every line of it, answers as the Record built whole from the same lines (PART D-1's equality); a growth that changes a small class is refused by name"""
    base, _ = make()
    full, end = make(HOLDER_AFTER[-1])
    new = full.lines[len(base.lines):]
    grown = base.grown(new, full.table)
    assert grown.lines == full.lines and grown._less == full._less
    for at in range(len(base.lines) + 1, end + 1):
        for cls in ("NOT-HOLDER", "NOT-HOLDER-NOR-BOB", "HOLDERS"):
            for who in (START, SUCC, OTHER):
                a, b = grown.member(cls, who, "actor", at=at), full.member(cls, who, "actor", at=at)
                assert a == b, "grown and whole build differ at line %d: %s in %s: %s and %s" % (at, who, cls, a, b)
    # a row laid that gives a small class a second name is a change of the form: refused by name, the whole build reads the rows before it by the new form
    t2 = base.table.supplemented({"EXTRA-OUT": len(base.lines) + 1})
    rows = [{"actor": sc.CREATOR, "action": sc.CREATE, "object": "EXTRA-OUT"},
            {"actor": sc.CREATOR, "action": lf.Detailed(rs.HOLDS, "actor"), "object": "EXTRA-OUT", "target": rs.region_name("actor", rar.less_aux("NOT-HOLDER", "out"))}]
    try:
        base.grown([lf.encode_row(r, t2, T3) for r in rows], t2)
    except loop.GrowRefused as e:
        assert e.name == "less-classes", e.name
    else:
        raise AssertionError("a row that adds a name to a small class was taken by a growth")


# ---------------------------------------------------------------- the checks of the generator
def _law(path):
    return {"law_path": path, "law_sha256": rar.record_sha256(rar.pack_record_at(rar.Pack(), path))}


def table_row(**kw):
    d = dict.fromkeys(rar.LAW_COLUMNS, "-")
    d.update(kw)
    return "\t".join(d[c] for c in rar.LAW_COLUMNS)


def class_row(name, members, path="steps[51].records[0]", cite="OPENNESS-GRANT"):
    return table_row(row="CLASS", name=name, cite=cite, members=members, ruled_by=":12273", **_law(path))


SYSTEM_CLASS = class_row("T.system", "names:SYSTEM", "steps[5].records[4]", "SYS-RECORD")
CHAIN_CLASS = class_row("T.chain-end", "chain-end:owner;DESIGNATE-SUCCESSOR;ACCEPT-SUCCESSION;REVOKE-SUCCESSION;HANDOVER", "steps[5].records[15]", "CONST-AUTHORITY-ANCHORED")
ROOT_CLASS = class_row("ROOT.every-thing", "lists:root")
LESS_ROWS = (class_row("T.not-system", "less:ROOT.every-thing:T.system"), class_row("T.watchable", "less:T.not-system:T.chain-end"))
THE_RULE = table_row(row="RULE", name="T/HALT-WATCHER/human", actor="CAT.human", operation="HALT-WATCHER", object="T.watchable@human", target="=", outcome="permit", cite="WATCHER-BRAKE", old_site="src/awigos/kernel/gate.py:1984", narrows="GRANT/HALT-WATCHER/human", ruled_by=":12273", **_law("steps[6].records[2]"))
THE_TABLE = (ROOT_CLASS, SYSTEM_CLASS, CHAIN_CLASS) + LESS_ROWS + (THE_RULE,)
_CACHE = {}


def scratch_table(rows):
    fd, path = tempfile.mkstemp(suffix=".tsv", prefix="cl1-table-")
    with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
        fh.write("# a scratch table\n" + "\t".join(rar.LAW_COLUMNS) + "\n" + "".join(r + "\n" for r in rows))
    return path


def generated(rows):
    path = scratch_table(rows)
    try:
        return rar.generate(law_table=path)[0]
    finally:
        os.unlink(path)


def refused(rows):
    path = scratch_table(rows)
    try:
        rar.read_law_table(path)
    except rar.RulesRefused as e:
        return e
    finally:
        os.unlink(path)
    return None


def the_side():
    if "side" not in _CACHE:
        _CACHE["side"] = generated(THE_TABLE)
    return _CACHE["side"]


LESS_NAMES = ("T.not-system", "T.watchable")


def less_class_names(text):
    """every class of the side that is a less class by its two small classes (a plain one, its twin, its meet with a view)"""
    return sorted(set(m.group(1) for m in re.finditer(r"(?m)^class\t(.+)\.less\.first\t", text)))


def generator_own_less(name):
    """AWIG-SW6E PART 4 SITTING 1c: a less class that the generator lays itself, never a row of the table: a 'less what a made' class (its name holds the maker after '~') or the shared operations of an actor class (OPS.shared.<class>)"""
    return "~" in name or False


def check_no_member_row_is_laid_for_the_form(text):
    names = less_class_names(text)
    assert names, "the side file holds no less class"
    bad = [ln for ln in text.split("\n") if ln.startswith("member\t") and ln.split("\t")[1] in names]
    assert not bad, "a member row is laid for a less class: %r" % bad[:2]
    for n in names:
        for part, ref_ax in (("first", None), ("out", None)):
            mem = [ln.split("\t")[3] for ln in text.split("\n") if ln.startswith("member\t") and ln.split("\t")[1] == "%s.less.%s" % (n, part)]
            assert len(mem) == 1, "the small class %s.less.%s lists %d names, not one" % (n, part, len(mem))


def check_the_form_is_no_rule_of_refusal(text):
    """the form is written as classes and read by the decider's membership: no outcome row of the side says anything but permit, and no rule is named for a less class"""
    names = less_class_names(text)
    outcomes = set(ln.split("\t")[3] for ln in text.split("\n") if ln.startswith("outcome\t"))
    assert outcomes <= {"OUT.permit", "OUT.recorded", "OUT.stamped"}, "an outcome row that is no permit and no obligation: %r" % sorted(outcomes)
    assert not [ln for ln in text.split("\n") if ln.startswith("rule\t") and ln.split("\t")[1] in names], "a rule is named for a less class"


def check_the_side_is_read_by_the_decider(text):
    """the generator's own output, read by the decider (the scratch record of the side file): the two names, the refusals by L4, the handover moving the left-out class"""
    table, lines = rs.encode(rar.store_rows(rar.parse_side(text)))
    rec = loop.Record(lines, table)
    got = rec._less
    assert got.get("T.not-system") == ("ROOT.every-thing", "T.system") and got.get("T.watchable") == ("T.not-system", "T.chain-end"), got
    assert got.get("T.watchable.target") == ("T.not-system.target", "T.chain-end"), "the twin of the target axis: its first class is the twin, the chain class is axis-free"
    assert got.get("T.watchable@human") == ("T.not-system@human", "T.chain-end") and got.get("T.not-system@human") == ("ROOT.every-thing@human", "T.system"), "the meet with the view: the first class met, the left-out class as it is"

    def halt(rec_, actor, obj):
        return loop.decide({"actor": actor, "operation": "HALT-WATCHER", "object": obj, "target": obj, "at": len(rec_.lines) + 1}, rec_)

    for obj, want in (("SYSTEM", loop.REFUSE), ("owner", loop.REFUSE), ("bob", loop.ALLOW), ("alice", loop.ALLOW)):
        v = halt(rec, "alice", obj)
        assert v["verdict"] == want and v["cite"] == ("T/HALT-WATCHER/human" if want == loop.ALLOW else loop.LAW_DEFAULT), (obj, v["verdict"], v["cite"])
    acts = [{"actor": "owner", "action": "DESIGNATE-SUCCESSOR", "object": "alice"}, {"actor": "alice", "action": "ACCEPT-SUCCESSION", "object": "owner"}, {"actor": "owner", "action": "HANDOVER", "object": "alice"}]
    after = loop.Record(lines + [lf.encode_row(r, table, T3) for r in acts], table)
    for obj, want in (("owner", loop.ALLOW), ("alice", loop.REFUSE), ("SYSTEM", loop.REFUSE)):
        v = halt(after, "bob", obj)
        assert v["verdict"] == want, ("after the handover", obj, v["verdict"], v["cite"])


def check_the_reader_refuses_a_left_out_side_that_is_a_typed_list():
    for cell in ("less:ROOT.every-thing:T.system;owner", "less:ROOT.every-thing:alice,bob", "less:ROOT.every-thing", "less::T.system", "less:T.system:T.system"):
        e = refused((ROOT_CLASS, SYSTEM_CLASS, class_row("T.bad", cell)))
        assert e is not None and e.name == rar.TYPED_MEMBER, "%s: %s" % (cell, e.name if e else "not refused")


def check_the_reader_refuses_a_class_it_does_not_hold_a_view_a_cycle_and_a_generator_class():
    base = (ROOT_CLASS, SYSTEM_CLASS, class_row("VIEW.human", "lists:root"))
    cases = (("T.l1", "less:ROOT.every-thing:T.no-such-class", ()), ("T.l2", "less:ROOT.every-thing:VIEW.human", ()), ("T.l3", "less:T.l3:T.system", ()),
             ("T.l4", "less:T.l5:T.system", (class_row("T.l5", "less:T.l4:ROOT.every-thing"),)), ("OWNERS", "less:ROOT.every-thing:T.system", ()), ("T.l6.target", "less:ROOT.every-thing:T.system", ()))
    for name, cell, more in cases:
        e = refused(base + more + (class_row(name, cell),))
        assert e is not None and e.name == rar.LESS_BAD, "%s %s: %s" % (name, cell, e.name if e else "not refused")


def check_the_form_needs_no_column():
    assert rar.LAW_COLUMNS == ("row", "name", "actor", "operation", "object", "target", "situation", "outcome", "cite", "law_path", "law_sha256", "old_site", "narrows", "members", "reason", "ruled_by"), "a column of the table changed"


def check_a_chain_class_is_met_by_no_view():
    path = scratch_table((ROOT_CLASS, CHAIN_CLASS, class_row("T.c", "less:T.chain-end:ROOT.every-thing"),
                          table_row(row="RULE", name="T/HALT-WATCHER/human", actor="CAT.human", operation="HALT-WATCHER", object="T.c@human", target="=", outcome="permit", cite="WATCHER-BRAKE", narrows="GRANT/HALT-WATCHER/human", ruled_by=":1", **_law("steps[6].records[2]"))))
    try:
        rar.generate(law_table=path)
    except rar.RulesRefused as e:
        assert e.name == rar.LESS_BAD, e.name
    else:
        raise AssertionError("a less class whose first class is a chain class was met with a view")
    finally:
        os.unlink(path)


# ---------------------------------------------------------------- the plants
def plant(method, old, new):
    """a copy of a Record method with `old` changed to `new` in its text: the plant of a decider fault"""
    src = textwrap.dedent(inspect.getsource(getattr(loop.Record, method)))
    assert old in src, "the plant's text is not in %s: %r" % (method, old)
    ns = dict(vars(loop))
    exec(compile(src.replace(old, new, 1), "<plant>", "exec"), ns)
    return ns[method]


def red(check, *args, **kw):
    """True when the check REFUSES (raises AssertionError) under the plant in force"""
    try:
        check(*args, **kw)
    except AssertionError:
        return True
    return False


class TestTheDeciderReadsTheForm(unittest.TestCase):
    def test_the_two_names_are_read_from_the_rows_and_the_class_lists_nothing(self):
        check_the_class_is_read_by_the_form()

    def test_a_value_is_in_the_class_when_in_the_first_and_in_the_left_out_at_none(self):
        check_a_value_is_in_the_class_when_in_the_first_and_in_the_left_out_at_none()

    def test_the_three_scenes_of_the_chains_end(self):
        check_the_three_scenes_of_the_chain_end()

    def test_both_sides_are_read_at_the_acts_line_not_at_the_end(self):
        check_both_sides_are_read_at_the_acts_line_not_at_the_end()

    def test_the_departed_holder_acts_and_the_successor_is_refused_by_l4_alone(self):
        check_the_acts_of_the_class_and_the_departed_holder()

    def test_two_less_rows_nest(self):
        check_two_less_rows_nest()

    def test_a_record_with_no_small_class_reads_as_before(self):
        check_a_record_with_no_small_class_reads_as_before()

    def test_the_grown_record_reads_the_form_as_a_whole_build_does(self):
        check_the_grown_record_reads_the_form_as_a_whole_build_does()

    def test_the_decider_has_no_second_membership_function_and_the_form_is_one_branch_of_member(self):
        src = inspect.getsource(loop)
        hits = [h.strip() for h in re.findall(r"(?m)^[ \t]*def _*(?:is_)?(?:member|box|dot|inside|holds|contains|within|nested)\w*", src)]
        self.assertEqual(hits, ["def member"], "the Record's one reading stands, and no other function of the module reads membership")
        body = inspect.getsource(loop.Record.member)
        self.assertIn("self._less[cls]", body)
        # RE-CUT ON PURPOSE by AWIG-SW6E PART 4 SITTING 1c: the meet of two classes (part 4's sitting 1) is a second branch of the same one reading, and it too calls the one reading twice, for its two sides. was: 2 (the less form alone)
        self.assertIn("self._meet[cls]", body)
        self.assertEqual(body.count("self.member("), 4, "each of the two forms calls the one reading twice, for its two sides")


class TestTheGeneratorWritesTheForm(unittest.TestCase):
    def test_no_member_row_is_laid_for_the_form_and_each_small_class_lists_one_name(self):
        check_no_member_row_is_laid_for_the_form(the_side())

    def test_the_form_is_no_rule_of_refusal(self):
        check_the_form_is_no_rule_of_refusal(the_side())

    def test_the_names_are_the_classes_the_table_names_and_the_twin_and_the_meet_follow(self):
        text = the_side()
        names = less_class_names(text)
        # RE-CUT ON PURPOSE by AWIG-SW6E PART 4 SITTING 1c: the generator lays less classes of its own (the 'less what a made' classes and the shared operations of each actor class); the names that the table's rows lay are the eight as before
        self.assertEqual([n for n in names if not generator_own_less(n)], sorted(["T.not-system", "T.not-system.target", "T.not-system@human", "T.not-system.target@human", "T.watchable", "T.watchable.target", "T.watchable@human", "T.watchable.target@human"]))
        self.assertTrue([n for n in names if generator_own_less(n)], "the generator lays less classes of its own")
        self.assertIn("member\tT.watchable.less.out\tactor\tT.chain-end\t-", text.split("\n"), "a chain class stands on the actor axis whatever the axis of the less class")
        self.assertIn("scope\tT/HALT-WATCHER/human\tobject\tT.watchable@human\t-", text.split("\n"))
        self.assertIn("scope\tT/HALT-WATCHER/human\ttarget\tT.watchable.target@human\t-", text.split("\n"))

    def test_the_decider_reads_the_generators_output(self):
        check_the_side_is_read_by_the_decider(the_side())

    def test_the_form_needs_no_column_of_the_table(self):
        check_the_form_needs_no_column()

    def test_a_left_out_side_that_is_a_typed_list_is_refused_by_name(self):
        check_the_reader_refuses_a_left_out_side_that_is_a_typed_list()

    def test_an_unheld_class_a_view_itself_a_cycle_a_generator_class_and_a_twin_name_are_refused_by_name(self):
        check_the_reader_refuses_a_class_it_does_not_hold_a_view_a_cycle_and_a_generator_class()

    def test_a_chain_class_is_met_by_no_view(self):
        check_a_chain_class_is_met_by_no_view()

    def test_a_table_with_no_row_of_the_form_reads_as_before(self):
        side = generated((ROOT_CLASS, SYSTEM_CLASS, CHAIN_CLASS))
        # RE-CUT ON PURPOSE by AWIG-SW6E PART 4 SITTING 1c: the less classes that stand are the generator's own, and the decider reads those and no other. was: none, and the decider read none
        self.assertEqual([n for n in less_class_names(side) if not generator_own_less(n)], [])
        table, lines = rs.encode(rar.store_rows(rar.parse_side(side)))
        self.assertEqual(sorted(loop.Record(lines, table)._less), less_class_names(side))

    def test_the_kept_side_file_holds_no_row_of_the_form_and_the_decider_reads_no_less_class_from_it(self):
        text = _read(rar.SIDE_PATH)
        # RE-CUT ON PURPOSE by AWIG-SW6E PART 4 SITTING 1c: the less classes that stand are the generator's own, and the decider reads those and no other. was: none, and the decider read none
        # RE-CUT ON PURPOSE by AWIG-SW6E PART 4 SITTING 2: the kept table lays the less rows of archi's classes (RULES.not-constitutional, RULES.ordinary, RULES.retirable, DRAFTS.not-record-duty, DRAFTS.decidable, each with its twin on the target axis and its meet with the owner's view), and no other. was: none beyond the generator's own
        table_less = set(r["name"] for r in rar.law_table_rows() if r["row"] == rar.ROW_CLASS and r["members"].partition(":")[0] == rar.LESS)
        own_to_the_table = lambda n: n.partition("@")[0].partition(".target")[0] in table_less or n.partition("@")[0] in ("TGT.rules",) or n.startswith("TGT.rules")
        self.assertEqual([n for n in less_class_names(text) if not generator_own_less(n) and not own_to_the_table(n)], [], "no row of the kept table uses the form but those of the table's own less rows")
        table, lines = rs.encode(rar.store_rows(rar.parse_side(text)))
        self.assertEqual(sorted(loop.Record(lines, table)._less), less_class_names(text))


class TestThePlants(unittest.TestCase):
    """each plant is a change that the check it belongs to must refuse (A2)"""

    def test_the_left_out_class_read_at_a_line_other_than_the_acts_turns_the_handover_scenes_red(self):
        planted = plant("member", "return self.member(first, coord, axis, own, at, new) and not self.member(out, coord, axis, own, at, new)", "return self.member(first, coord, axis, own, at, new) and not self.member(out, coord, axis, own, None, new)")
        self.assertFalse(red(check_both_sides_are_read_at_the_acts_line_not_at_the_end), "the control: the check is green on the real reading")
        with mock.patch.object(loop.Record, "member", planted):
            self.assertTrue(red(check_both_sides_are_read_at_the_acts_line_not_at_the_end))

    def test_a_left_out_class_that_is_not_left_out_turns_the_refusal_of_the_holder_red(self):
        planted = plant("member", "and not self.member(out, coord, axis, own, at, new)", "and True")
        with mock.patch.object(loop.Record, "member", planted):
            self.assertTrue(red(check_the_acts_of_the_class_and_the_departed_holder))
            self.assertTrue(red(check_the_three_scenes_of_the_chain_end))

    def test_a_nest_that_reads_the_inner_class_as_a_list_turns_the_nest_red(self):
        planted = plant("member", "return self.member(first, coord, axis, own, at, new) and not self.member(out, coord, axis, own, at, new)", "return rq.holds(self.term_set(axis, first, at), frozenset((coord,))) and not self.member(out, coord, axis, own, at, new)")
        with mock.patch.object(loop.Record, "member", planted):
            self.assertTrue(red(check_two_less_rows_nest))

    def test_a_growth_that_forgets_the_form_turns_the_grown_equality_red(self):
        src = textwrap.dedent(inspect.getsource(loop.Record.grown))
        old = 'if g.read_less_classes() != self._less:'
        self.assertIn(old, src)
        ns = dict(vars(loop))
        exec(compile(src.replace(old, "if False:", 1), "<plant>", "exec"), ns)
        with mock.patch.object(loop.Record, "grown", ns["grown"]):
            self.assertTrue(red(check_the_grown_record_reads_the_form_as_a_whole_build_does))

    def test_a_member_row_laid_for_the_form_turns_the_generator_check_red(self):
        real = rar.SideBuilder.add

        def planted(self_, kind, name, axis="-", value="-", note="-"):
            real(self_, kind, name, axis, value, note)
            if kind == "class" and name in LESS_NAMES:
                real(self_, "member", name, axis, "alice")

        with mock.patch.object(rar.SideBuilder, "add", planted):
            text = generated(THE_TABLE)
        self.assertTrue(red(check_no_member_row_is_laid_for_the_form, text))
        self.assertFalse(red(check_no_member_row_is_laid_for_the_form, the_side()), "the control")

    def test_the_form_written_as_a_rule_that_answers_refuse_turns_the_check_red(self):
        text = the_side()
        self.assertFalse(red(check_the_form_is_no_rule_of_refusal, text), "the control")
        self.assertTrue(red(check_the_form_is_no_rule_of_refusal, text + "outcome\tT/HALT-WATCHER/human\t-\tOUT.refuse\t-\n"))
        self.assertTrue(red(check_the_form_is_no_rule_of_refusal, text + "rule\tT.watchable\tsteps[6].records[2]\tWATCHER-BRAKE\t-\n"))

    def test_a_left_out_side_given_as_a_typed_list_of_members_turns_the_reader_check_red(self):
        self.assertFalse(red(check_the_reader_refuses_a_left_out_side_that_is_a_typed_list), "the control")
        lax = lambda arg: (arg.split(":")[0], arg.split(":")[-1])          # a reader that takes the last piece of the cell as the left-out side, a list among it
        with mock.patch.object(rar, "less_cell", lax):
            self.assertTrue(red(check_the_reader_refuses_a_left_out_side_that_is_a_typed_list))

    def test_a_decider_that_cannot_read_the_generators_names_turns_the_end_to_end_check_red(self):
        planted = plant("read_less_classes", 'parts[1] == "less"', 'parts[1] == "lesser"')
        with mock.patch.object(loop.Record, "read_less_classes", planted):
            self.assertTrue(red(check_the_side_is_read_by_the_decider, the_side()))


if __name__ == "__main__":
    unittest.main()
