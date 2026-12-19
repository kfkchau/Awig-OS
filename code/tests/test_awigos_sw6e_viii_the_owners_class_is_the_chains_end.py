# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the decider of the gate loop reads a class of the law table that follows the succession acts, by the fold of the old gate's chain-end, from rows; the generator writes the class's
# cell as five small classes). HOST ONLY: crafted scratch records and the law table's generator, no guest, no boot. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-PVIII (V2) - THE OWNER's CLASS IS THE CHAIN's END, READ FROM THE SUCCESSION ACTS: tools/constitution/loop.py (Record.read_chain_classes, read_chain_row, chain_set, chain_stands, member, decide) and tools/constitution/rules_as_regions.py (the members forms 'chain-end:' and 'chain-next:',
chain_cell, the five small classes of a cell). (plan sha256 c047573efea3ad7162df54ee093ba8962fcb9351ac479e96118bde1fb0dc6672; archi :11961, :12048 (2); mtr's marked lines [M1] [T1] [S2]).
A class with the word chain-end lists ONE thing, the holder (the start until the first allowed move row); a class with chain-next lists the accepted successor that stands, and nothing when none stands. THE FOLD, at a line, over the rows below it: a designate row names the successor as its
object and clears an acceptance; an accept row whose actor is that successor completes it; a clear row clears both; at a move row the holder becomes the accepted successor and the fold clears (a move with none accepted changes nothing). The CODE holds the shape of the fold only: the names of the four operations
and of the actor are in the record's rows (here the scratch names nominate, accept-it, withdraw, pass-on), written there from the row's cell by the generator. A rule's situation axis whose class is a chain-next class passes at the line when that class's list is not empty (mtr's [S2]).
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
OPS = {"designate": "nominate", "accept": "accept-it", "clear": "withdraw", "move": "pass-on", "work": "work-it"}          # the scratch names of the four operations of the cell and one more (the holder's own work); the START is ann
START, SUCC, OTHER = "ann", "eve", "bob"
SAME_AS_REAL_NAMES = ("DESIGNATE-SUCCESSOR", "ACCEPT-SUCCESSION", "REVOKE-SUCCESSION", "HANDOVER")
LAW_PATH = "steps[5].records[15]"          # CONST-AUTHORITY-ANCHORED in the pack; its hash is read from the pack, never typed
CELL_CLASSES = ("OWNERS", "SUCCESSOR.accepted")
CELL = ";".join(["owner", "DESIGNATE-SUCCESSOR", "ACCEPT-SUCCESSION", "REVOKE-SUCCESSION", "HANDOVER"])


def aux(cls, word, role):
    return rar.chain_aux(cls, word, role)


def cell_rows(cls, word, with_member=False):
    """the rows that carry a class's cell: five small classes (the start on the actor line, each operation's on the operation line) beside the class"""
    out = []
    for role, nm in (("start", START),) + tuple((r, OPS[r]) for r in ("designate", "accept", "clear", "move")):
        ax = "actor" if role == "start" else "operation"
        c = aux(cls, word, role)
        out.append((c, ax, [nm]))
    return out


def make(seq=(), stored_next_member=False, cells=True):
    """-> (Record, at): the scratch record with the class HOLDERS (chain-end, start ann) and NEXT (chain-next), their cells, the four scratch operations as things of the operation line, the rule R-WORK (actor HOLDERS, read, the policy document) and the rule R-PASS (actor HOLDERS, the move
    operation, the same thing, and the situation axis sit.accepted whose class is NEXT); then the rows of `seq` (name form, each by its own actor) in order. at = the line after the last row."""
    rows = sc.scratch_rows(retire=False)
    classes = [("HOLDERS", "actor", [START]), ("NEXT", "actor", [SUCC] if stored_next_member else [])] + (cell_rows("HOLDERS", loop.CHAIN_WORDS[0]) + cell_rows("NEXT", loop.CHAIN_WORDS[1]) if cells else [])
    names = list(OPS.values()) + [c for c, _, _ in classes] + ["R-WORK", "R-PASS", "sit.accepted"]
    rows += [{"actor": sc.CREATOR, "action": sc.CREATE, "object": n} for n in names]
    for op in OPS.values():
        region = rs.region_name("operation", op)
        rows += [{"actor": sc.CREATOR, "action": lf.Detailed(rs.REGION, "operation"), "object": region, "target": op}, {"actor": sc.CREATOR, "action": lf.Detailed(rs.HOLDS, "operation"), "object": op, "target": region}]
    for cls, ax, mem in classes:
        region = rs.region_name(ax, cls)
        rows.append({"actor": sc.CREATOR, "action": lf.Detailed(rs.REGION, ax), "object": region, "target": cls})
        rows += [{"actor": sc.CREATOR, "action": lf.Detailed(rs.HOLDS, ax), "object": m, "target": region} for m in [cls] + mem]
    pol = "policy-document"
    for rule, ops, sit in (("R-WORK", OPS["work"], None), ("R-PASS", OPS["move"], "NEXT")):
        scope = {"actor": "HOLDERS", "operation": ops, "object": pol, "target": pol}
        rows += [{"actor": sc.CREATOR, "action": lf.Detailed(loop.SCOPE, ax), "object": rule, "target": scope[ax]} for ax in ("actor", "operation", "object", "target")]
        if sit:
            rows.append({"actor": sc.CREATOR, "action": lf.Detailed(loop.SCOPE, "sit.accepted"), "object": rule, "target": sit})
        rows.append({"actor": sc.CREATOR, "action": loop.DECIDE, "object": rule, "target": rule})
    table, lines = rs.encode(rows)
    lines = lines + [lf.encode_row(r, table, T3) for r in seq]
    return loop.Record(lines, table), len(lines) + 1


def row(actor, op, obj):
    return {"actor": actor, "action": OPS[op], "object": obj}


def ask(rec, at, actor, op, obj="policy-document"):
    return loop.decide({"actor": actor, "operation": OPS.get(op, op), "object": obj, "target": obj, "at": at}, rec)["verdict"]


NOMINATE = row("ann", "designate", SUCC)
ACCEPT = row(SUCC, "accept", "ann")
MOVE = row("ann", "move", "ann")
SCENES = (          # (the rows, the chain-end list, the chain-next list) at the line after them
    ((), {START}, set()),
    ((NOMINATE,), {START}, set()),
    ((NOMINATE, ACCEPT), {START}, {SUCC}),
    ((NOMINATE, ACCEPT, MOVE), {SUCC}, set()),
    ((NOMINATE, row(OTHER, "accept", "ann")), {START}, set()),                                  # an acceptance by another actor than the one named
    ((NOMINATE, ACCEPT, row("ann", "clear", "ann")), {START}, set()),                           # a clear row clears both
    ((MOVE,), {START}, set()),                                                                  # a move with none designated
    ((NOMINATE, MOVE), {START}, set()),                                                         # a move with none accepted
    ((NOMINATE, ACCEPT, row("ann", "designate", OTHER)), {START}, set()),                      # a later designation clears the acceptance
    ((NOMINATE, ACCEPT, row("ann", "designate", OTHER), row(OTHER, "accept", "ann")), {START}, {OTHER}),
    ((NOMINATE, ACCEPT, MOVE, MOVE), {SUCC}, set()),                                            # the fold cleared at the move: a second move moves nothing
    ((NOMINATE, ACCEPT, MOVE, row("eve", "designate", OTHER), row(OTHER, "accept", "eve"), row("eve", "move", "eve")), {OTHER}, set()),   # the chain goes on from the new holder
)


# ---------------------------------------------------------------- the checks
def check_the_fold(scenes=SCENES):
    for seq, end, nxt in scenes:
        rec, at = make(seq)
        got_end, got_next = set(rec.chain_set("HOLDERS", at)), set(rec.chain_set("NEXT", at))
        assert got_end == end, "chain-end after %d rows: %s, not %s" % (len(seq), sorted(got_end), sorted(end))
        assert got_next == nxt, "chain-next after %d rows: %s, not %s" % (len(seq), sorted(got_next), sorted(nxt))


def check_the_class_is_read_by_the_fold_at_the_line_asked():
    rec, at = make((NOMINATE, ACCEPT, MOVE))
    n = len(rec.lines) - 3
    assert rec.member("HOLDERS", START, "actor", at=n + 1) and not rec.member("HOLDERS", SUCC, "actor", at=n + 1), "before any row the holder is the start"
    assert rec.member("HOLDERS", START, "actor", at=n + 3) and not rec.member("HOLDERS", SUCC, "actor", at=n + 3), "between the acceptance and the move the holder is the start"
    assert rec.member("HOLDERS", SUCC, "actor", at=at) and not rec.member("HOLDERS", START, "actor", at=at), "after the move the holder is the successor and the departed holder is no member"
    assert rec.member("NEXT", SUCC, "actor", at=n + 3) and not rec.member("NEXT", SUCC, "actor", at=at), "chain-next lists the accepted successor from the acceptance to the move"


def check_the_acts_of_the_departed_holder_and_the_successor():
    rec, at = make(())
    assert ask(rec, at, START, "work") == loop.ALLOW and ask(rec, at, SUCC, "work") == loop.REFUSE, "before the move the start acts, the successor does not"
    rec, at = make((NOMINATE, ACCEPT, MOVE))
    assert ask(rec, at, START, "work") == loop.REFUSE, "after the move the departed holder is refused"
    assert ask(rec, at, SUCC, "work") == loop.ALLOW, "after the move the successor acts"


def check_a_move_needs_an_accepted_successor_by_the_rules_situation():
    for seq, want in (((), loop.REFUSE), ((NOMINATE,), loop.REFUSE), ((NOMINATE, ACCEPT), loop.ALLOW)):
        rec, at = make(seq)
        got = ask(rec, at, START, "move")
        assert got == want, "the move by the holder after %d rows reads %s, not %s" % (len(seq), got, want)
    rec, at = make((NOMINATE, ACCEPT, MOVE))
    assert ask(rec, at, SUCC, "move") == loop.REFUSE, "after the move none stands: the new holder's next move reads REFUSE until he designates and one accepts"


def check_a_class_of_another_word_is_read_as_before():
    rec, at = make(())
    assert rec.chain_stands("workforce", at) is False and rec.member("workforce", "ann", "actor", at=at), "a class that follows no succession acts is read as before"
    rec, at = make((NOMINATE, ACCEPT, MOVE), cells=False)
    assert rec._succ_classes == {} and not rec.member("HOLDERS", SUCC, "actor", at=at) and rec.member("HOLDERS", START, "actor", at=at), "with no cell in the record the class is read by its rows alone"


def check_a_member_row_is_never_stored_for_the_successor():
    rec, at = make((NOMINATE, ACCEPT))
    stored = rec.term_set("actor", "NEXT", at)
    assert stored is None or SUCC not in stored, "the list is read from the fold, no member row of the class holds the successor"
    assert set(rec.chain_set("NEXT", at)) == {SUCC}


# the generator: the cell written, the rows read
def table_text(rows_text, base_path=None):
    with open(base_path or rar.LAW_TABLE_PATH, encoding="utf-8") as fh:
        t = fh.read()
    f = tempfile.NamedTemporaryFile("w", suffix=".tsv", delete=False, encoding="utf-8")
    f.write(t + rows_text)
    f.close()
    return f.name


def anchored_sha():
    return rar.record_sha256(rar.pack_record_at(real_pack(), LAW_PATH))


def class_row(name, members, reason="a class of this part's test"):
    return "\t".join(["CLASS", name, "-", "-", "-", "-", "-", "-", "CONST-AUTHORITY-ANCHORED", LAW_PATH, anchored_sha(), "-", "-", members, reason, "-"]) + "\n"


_PACK = []


def real_pack():
    if not _PACK:
        _PACK.append(rar.Pack())
    return _PACK[0]


def refusal(rows_text, pack=None):
    base = kept_less(CELL_CLASSES)          # the kept law less the cell's two classes: a row of this part that names one stands in its place
    path = table_text(rows_text, base)
    try:
        rar.read_law_table(path, pack or real_pack())
    except rar.RulesRefused as e:
        return e.name
    finally:
        os.unlink(path)
        os.unlink(base)
    return None


def kept_less(names):
    """A scratch copy of the kept law table without its CLASS rows of these names (the kept table now holds the cell's two classes, laid 30 Nov by edit 1a, draft 5; this part's own rows put them back, so a name is not twice in the table). Returns the path; the caller removes it."""
    f = tempfile.NamedTemporaryFile("w", suffix=".tsv", delete=False, encoding="utf-8")
    with open(rar.LAW_TABLE_PATH, encoding="utf-8") as fh:
        f.write("".join(ln for ln in fh.read().splitlines(True) if not (ln.split("\t")[0] == "CLASS" and ln.split("\t")[1] in names)))
    f.close()
    return f.name


def side_of(rows_text, less=()):
    base = kept_less(less) if less else None
    path = table_text(rows_text, base)
    try:
        return rar.generate(law_table=path)[0]
    finally:
        os.unlink(path)
        if base:
            os.unlink(base)


def member_rows_of(side, cls):
    return [l.split("\t")[3] for l in side.split("\n") if l.startswith("member\t%s\t" % cls)]


def check_the_cell_is_written_as_five_small_classes_and_owners_keeps_its_one_member(side, base_side):
    gained = [l for l in side.split("\n") if l not in set(base_side.split("\n"))]
    assert not [l for l in base_side.split("\n") if l not in set(side.split("\n"))], "no line of the kept side file is lost"
    for role, nm in zip(rar.CHAIN_ROLES, CELL.split(";")):
        c = aux("OWNERS", "chain-end", role)
        assert "member\t%s\t%s\t%s\t-" % (c, "actor" if role == "start" else "operation", nm) in gained, "the %s of the cell is written as a member of its small class" % role
        assert "link\tmembers-told-by\t%s\tset-by-listing\t-" % c in gained, "each small class is told by listing"
    assert member_rows_of(side, "OWNERS") == ["owner"], "OWNERS keeps its one member row: the start (the list moves by the fold, never by a stored member)"
    assert member_rows_of(side, "SUCCESSOR.accepted") == [], "chain-next lists nothing by rows"


def check_the_next_class_has_no_member_row(side):
    assert member_rows_of(side, "SUCCESSOR.accepted") == [] and "class\tSUCCESSOR.accepted\tactor" in side


def check_the_code_names_no_operation_and_no_actor(sources):
    names = SAME_AS_REAL_NAMES + ("owner", "alice", "bob", "carol", "sue")
    for label, src in sources:
        bare = re.sub(r'#[^\n]*', "", src)
        bare = re.sub(r'""".*?"""', "", bare, flags=re.S)
        for n in names:
            assert not re.search(r'["\'](op:)?%s["\']' % re.escape(n), bare), "%s writes the name %r in a string of its code: the names are the row's" % (label, n)


def the_decider_sources():
    return [("loop.Record.%s" % m, textwrap.dedent(inspect.getsource(getattr(loop.Record, m)))) for m in ("read_chain_classes", "read_chain_row", "chain_set", "chain_stands", "plain_name")]


def the_generator_sources():
    return [("rules_as_regions.%s" % f.__name__, textwrap.dedent(inspect.getsource(f))) for f in (rar.chain_aux, rar.chain_cell, rar.pack_actor_names)]


def plant(method, old, new):
    """a copy of a Record method with `old` changed to `new` in its text: the plant of a decider fault"""
    src = textwrap.dedent(inspect.getsource(getattr(loop.Record, method)))
    assert old in src, "the plant's text is not in %s: %r" % (method, old)
    ns = dict(vars(loop))
    exec(compile(src.replace(old, new, 1), "<plant>", "exec"), ns)
    return ns[method]


class TestTheFoldAndTheReading(unittest.TestCase):
    def test_the_fold_by_the_twelve_scenes(self):
        check_the_fold()

    def test_the_class_is_read_by_the_fold_at_the_line_asked(self):
        check_the_class_is_read_by_the_fold_at_the_line_asked()

    def test_the_departed_holder_is_refused_and_the_successor_acts(self):
        check_the_acts_of_the_departed_holder_and_the_successor()

    def test_a_rules_situation_on_a_chain_next_class_passes_while_one_is_accepted(self):
        check_a_move_needs_an_accepted_successor_by_the_rules_situation()

    def test_every_other_class_and_a_record_with_no_cell_read_as_before(self):
        check_a_class_of_another_word_is_read_as_before()

    def test_no_member_row_is_stored_for_the_successor(self):
        check_a_member_row_is_never_stored_for_the_successor()

    def test_the_laid_world_keeps_no_fold_of_another_world(self):
        rec, at = make((NOMINATE, ACCEPT))
        base_fold = set(rec.chain_set("NEXT", at))
        table = rec.table
        more = [lf.encode_row(MOVE, table, T3)]
        laid = object.__new__(loop.Record)
        for k in rec.__dict__:
            laid.__dict__[k] = rec.__dict__[k]
        laid.lines = rec.lines + more
        laid.found_from(len(rec.lines) + 1)
        self.assertEqual(base_fold, {SUCC})
        self.assertEqual(set(laid.chain_set("HOLDERS", len(laid.lines) + 1)), {SUCC}, "the world laid forward reads its own move row")
        self.assertEqual(set(rec.chain_set("HOLDERS", at)), {START}, "the record it was laid on is not moved")
        self.assertEqual(set(rec.chain_set("NEXT", at)), {SUCC})

    def test_the_plant_a_holder_that_does_not_move_at_an_allowed_move_row(self):
        with mock.patch.object(loop.Record, "chain_set", plant("chain_set", "holder, named, accepted = named, None, False", "named, accepted = None, False")):
            with self.assertRaises(AssertionError):
                check_the_fold()

    def test_the_plant_a_move_with_no_accepted_successor_that_moves_it(self):
        with mock.patch.object(loop.Record, "chain_set", plant("chain_set", 'elif role == "move" and accepted and named is not None:', 'elif role == "move" and named is not None:')):
            with self.assertRaises(AssertionError):
                check_the_fold()

    def test_the_plant_a_clear_row_that_does_not_clear(self):
        with mock.patch.object(loop.Record, "chain_set", plant("chain_set", 'elif role == "clear":\n' + " " * 16 + 'named, accepted = None, False', 'elif role == "clear":\n' + " " * 16 + 'pass')):
            with self.assertRaises(AssertionError):
                check_the_fold()

    def test_the_plant_an_acceptance_by_another_actor_that_counts(self):
        with mock.patch.object(loop.Record, "chain_set", plant("chain_set", "accepted or (named is not None and actor == named)", "accepted or (named is not None)")):
            with self.assertRaises(AssertionError):
                check_the_fold()

    def test_the_plant_a_chain_next_that_lists_the_successor_before_an_acceptance(self):
        with mock.patch.object(loop.Record, "chain_set", plant("chain_set", "frozenset((named,)) if accepted else", "frozenset((named,)) if named is not None else")):
            with self.assertRaises(AssertionError):
                check_the_fold()

    def test_the_plant_a_chain_next_that_lists_the_successor_after_the_move(self):
        with mock.patch.object(loop.Record, "chain_set", plant("chain_set", "holder, named, accepted = named, None, False", "holder, accepted = named, True")):
            with self.assertRaises(AssertionError):
                check_the_fold()

    def test_the_plant_a_rule_situation_that_passes_with_no_accepted_successor(self):
        with mock.patch.object(loop.Record, "chain_stands", lambda self, cls, at=None: True):
            with self.assertRaises(AssertionError):
                check_a_move_needs_an_accepted_successor_by_the_rules_situation()

    def test_the_plant_a_member_row_stored_for_the_successor(self):
        rec, at = make((NOMINATE, ACCEPT), stored_next_member=True)
        stored = rec.term_set("actor", "NEXT", at)
        with self.assertRaises(AssertionError):
            assert stored is None or SUCC not in stored, "the list is read from the fold, no member row of the class holds the successor"


class TestTheGeneratorWritesTheCell(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = side_of("", CELL_CLASSES)          # the kept law less the two classes of the cell: the kept table without a cell
        cls.side = side_of(class_row("OWNERS", "chain-end:" + CELL, "the chain's end") + class_row("SUCCESSOR.accepted", "chain-next:" + CELL, "the accepted successor"), CELL_CLASSES)

    def test_the_kept_table_writes_no_cell(self):
        self.assertNotIn(".chain-", self.base)

    def test_the_cell_is_five_small_classes_and_owners_keeps_its_one_member(self):
        check_the_cell_is_written_as_five_small_classes_and_owners_keeps_its_one_member(self.side, self.base)
        check_the_next_class_has_no_member_row(self.side)

    def test_the_plant_a_member_row_stored_for_the_successor_in_the_side_file(self):
        bad = self.side.replace("member\tOWNERS\tactor\towner\t-\n", "member\tOWNERS\tactor\towner\t-\nmember\tOWNERS\tactor\talice\t-\n", 1)
        self.assertNotEqual(bad, self.side)
        with self.assertRaises(AssertionError):
            check_the_cell_is_written_as_five_small_classes_and_owners_keeps_its_one_member(bad, self.base)

    def test_a_cell_naming_an_operation_the_pack_does_not_hold_is_refused_by_name(self):
        self.assertEqual(refusal(class_row("OWNERS", "chain-end:owner;DESIGNATE-SUCCESSOR;ACCEPT-SUCCESSION;REVOKE-SUCCESSION;NO-SUCH-OPERATION")), rar.CHAIN_NOT_HELD)

    def test_a_cell_naming_a_start_the_pack_makes_no_actor_of_is_refused_by_name(self):
        self.assertEqual(refusal(class_row("OWNERS", "chain-end:nobody;DESIGNATE-SUCCESSOR;ACCEPT-SUCCESSION;REVOKE-SUCCESSION;HANDOVER")), rar.CHAIN_NOT_HELD)

    def test_a_cell_of_the_wrong_shape_is_refused(self):
        for cell in ("owner;DESIGNATE-SUCCESSOR;ACCEPT-SUCCESSION;HANDOVER", "owner;HANDOVER;HANDOVER;REVOKE-SUCCESSION;DESIGNATE-SUCCESSOR;ACCEPT-SUCCESSION", "owner;DESIGNATE-SUCCESSOR;;REVOKE-SUCCESSION;HANDOVER", "owner;DESIGNATE-SUCCESSOR;DESIGNATE-SUCCESSOR;REVOKE-SUCCESSION;HANDOVER"):
            self.assertEqual(refusal(class_row("OWNERS", "chain-end:" + cell)), rar.TYPED_MEMBER, cell)

    def test_a_chain_row_citing_no_law_text_or_a_moved_one_is_refused(self):
        bad = class_row("OWNERS", "chain-end:" + CELL).replace(anchored_sha(), "0" * 64)
        self.assertEqual(refusal(bad), rar.LAW_TEXT_MOVED)

    def test_a_chain_row_over_another_class_of_the_generator_or_a_view_is_refused(self):
        for name in ("RULE-MAKERS", "EXTERNAL-SENDERS", "VIEW.owners", "CAT.human", "OWNERS.chain-end.move"):
            self.assertIn(refusal(class_row(name, "chain-next:" + CELL)), (rar.LAW_BAD_ROW, rar.TYPED_MEMBER), name)

    def test_the_plant_a_cell_naming_an_unheld_operation_that_is_not_refused(self):
        class Any(dict):
            def __contains__(self, k):
                return True
        pack = rar.Pack()
        pack.op_by_name, pack.code_op_by_name = Any(), Any()
        bad = class_row("OWNERS", "chain-end:owner;DESIGNATE-SUCCESSOR;ACCEPT-SUCCESSION;REVOKE-SUCCESSION;NO-SUCH-OPERATION")
        with self.assertRaises(AssertionError):
            self.assertEqual(refusal(bad, pack), rar.CHAIN_NOT_HELD)

    def test_the_plant_a_cell_naming_an_unmade_start_that_is_not_refused(self):
        bad = class_row("OWNERS", "chain-end:nobody;DESIGNATE-SUCCESSOR;ACCEPT-SUCCESSION;REVOKE-SUCCESSION;HANDOVER")
        with mock.patch.object(rar, "pack_actor_names", lambda pack: ["nobody"]):
            with self.assertRaises(AssertionError):
                self.assertEqual(refusal(bad), rar.CHAIN_NOT_HELD)


class TestNoNameInTheCode(unittest.TestCase):
    def test_the_decider_and_the_generator_write_no_operation_and_no_actor_name_for_this_form(self):
        check_the_code_names_no_operation_and_no_actor(the_decider_sources() + the_generator_sources())

    def test_the_plant_an_operation_name_written_in_the_decider(self):
        src = textwrap.dedent(inspect.getsource(loop.Record.chain_set)).replace('role == "move"', 'role == "move" or actor == "HANDOVER"', 1)
        with self.assertRaises(AssertionError):
            check_the_code_names_no_operation_and_no_actor([("plant", src.replace("role == \"move\" or actor == \"HANDOVER\"", "obj in (\"HANDOVER\",)"))])

    def test_the_plant_an_actor_name_written_in_the_generator(self):
        src = textwrap.dedent(inspect.getsource(rar.chain_cell)) + '\n    start = "owner"\n'
        with self.assertRaises(AssertionError):
            check_the_code_names_no_operation_and_no_actor([("plant", src)])


if __name__ == "__main__":
    unittest.main()
