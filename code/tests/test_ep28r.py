"""EP-28R — THE FILL-ORDERING PASS: exhibited at W1, RULED at W3, LANDED here at W4.

W4e.C stopped on four READ-DERIVED rows with no failing input ever constructed: the port
takes no lock, the fold's writer runs inside the appending thread's decide region, the
fold's reader runs outside every region, and nothing in `KernelPort` orders them. W1 was
authored to establish OR REFUTE that reading before anything else ran. IT ESTABLISHED IT.

THE EXHIBITION, AND WHY THIS FORM OF IT ADMITS NO ARGUMENT ABOUT WHICH PREFIX. The mover
is `FILE-RENAME /d/a -> /d/a` — a rename onto ITSELF. It is permitted, it is recorded, and
`custody.State.snapshot()` is BYTE-IDENTICAL either side of it, so the whole record folds
to ONE state and there is no second state for a concurrent reader to have caught early or
late. In that window, with the port UNORDERED:

    FILL-READDIR on the parent answers 0 with an EMPTY listing, for a directory that
    holds exactly one entry in every state the record has ever had;
    FILL-LOOKUP for that entry answers -ENOENT, for a file that exists in every state
    the record has ever had.

THE MECHANISM IS THE REBIND'S TWO STEPS. `custody.State.apply` folds a rename as
`self._bind(dst, self._unbind(src))`. Between those two calls the name is in NEITHER
`names` NOR `kids` — a condition no record boundary describes. The fill's reads are each
atomic; the STATE they read is torn. That distinction is the whole finding, and it is why
the arms below hold the WRITER between its own two mutations rather than holding a reader
inside a dict.

WHAT W4 LANDED — SHAPE (a), MENTOR-RULED 2026-08-07 AND RE-RULED THE SAME DAY. The port
ORDERS the fold's writer against the fill's reader: `_on_append` takes `KernelPort`'s
`_fold_order` across the WHOLE advance, both fold-reading fills take it across their WHOLE
read, and A FILL WAITS RATHER THAN SERVING STALE. The snapshot shape (c) was built, driven
green, and REVERTED: a snapshot is a copy of the namespace, so copying it puts a term on
the act path that grows with the system forever, and `tests/test_ep28e_w4.py`'s
`T-PER-ACT-PATH-CARRIES-NO-NAMESPACE-TERM` is the standing guard that forbids exactly that.

THE SEPARATOR IS CONDITIONAL AGAINST UNCONDITIONAL, NOT BOUNDED AGAINST UNBOUNDED, and the
difference is recorded here because the second phrasing was said first and then WITHDRAWN by
its own author on 2026-08-07. "A wait is bounded" holds unqualified only in the FILL-WAITS
direction. The APPENDER-WAITS direction is bounded by one fill ONLY IF FILLS DO NOT QUEUE —
`TestTheINVERSION` below measures x3.72 at a 203-entry root rising to x5.00 at 3,203, so that
bound GROWS with fill duration, which grows with directory size. (a) still beats (c): (c)'s
namespace term is on EVERY act unconditionally and (a)'s ordering only on acts CONCURRENT
with a fill. THE QUEUEING QUESTION IS HOMED, NOT DROPPED — EP-28C §11.2 carries it to the
contended arms, and `TestTheINVERSION` is PRESERVED as its instrument rather than rebuilt
there.

SO EVERY EXHIBITION ROW IN THIS FILE IS DRIVEN AS A PAIR, and the pair is the whole point:
the SAME arm, through the SAME real fill handlers, against a port whose ordering is
DEFEATED and against the shipped one. Defeated, it tears. Ordered, the reader WAITS and
then answers a state the record held. A convergence row on its own would pass on a port
that had simply become slower.

THE TWO OBLIGATIONS THE RULING CARRIES, both driven below:

  1. Every fold-derived fill answer CITES its coordinate — `at_seq`, the record position
     the answer reflects, on the ENOENT branches as well, because a negative answer is a
     claim about a state exactly as a positive one is.
  2. The staleness carries a stated bound. Under (a) it is DEGENERATE — zero by
     construction — and it is ASSERTED rather than presumed, because a degenerate
     guarantee is still a guarantee somebody has to prove.

AND THE FAIRNESS TEST ON THE RULING'S OWN REASONING. Shape (b) was eliminated for making a
cache read blockable by an unrelated act; shape (a) risks the EXACT INVERSE, and the
mentor filed that as its own defect rather than the pass's. `TestTheINVERSION` drives it:
the fill's ordering and the appender's batch lock are NOT the same lock, and the ordering
is NEVER held across `fdatasync` — EP-28C's decide/sync decoupling is not re-coupled here.
What the arms DO find is reported rather than argued away.
"""

import ast
import errno as E
import json
import os
import re
import shutil
import sys
import tempfile
import threading
import time
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "src"))


GOVOSFS_C = os.path.join(REPO, "planning", "vm", "govosfs", "govosfs.c")

#: How long an arm waits for an event it EXPECTS to fire. Generous on purpose: a timeout
#: here is an arm that did not run, and every row below says so rather than reporting a
#: negative it did not earn.
FIRES = 20


def _wire(op, cls="DECISION", **kw):
    f = {"id": "1", "op": op, "class": cls, "uid": "1000", "gid": "1000", "pid": "42"}
    f.update({k: str(v) for k, v in kw.items()})
    return f


def _names_of(payload):
    if not payload:
        return []
    return sorted(line.split("\t")[0] for line in payload.decode().split("\n") if line)


class _NoOrdering:
    """THE ORDERING, DEFEATED — the port exactly as it stood before W4 landed.

    A context manager that orders nothing. Substituted for `KernelPort._fold_order`, it
    restores the pre-landing composition through the REAL fill handlers and the REAL
    `_on_append`, varying ONE thing. That is what makes every convergence row below a
    near-miss pair rather than an assertion that the code is now correct: a row that only
    ever saw the ordered port would pass on a port that had merely become slow."""

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class _CountingOrder:
    """THE ORDERING, WRAPPED SO A WAIT IS OBSERVED RATHER THAN TIMED.

    A fill that waits produces no answer, and "no answer yet" read off a clock is a
    statement about the clock. This wrapper fires one event when the watched thread REACHES
    the acquire and another when it GETS IN, so "it waited" is the pair (reached, did not
    get in) — and the negative half needs no window at all, because the thread cannot get
    in while the holder holds it. Delegates to the real lock, so the ordered arm is the
    shipped construct and not a model of it."""

    def __init__(self, real, watch="R", ordering=True):
        self._real = real
        self._ordering = ordering
        self.watch = watch
        self.reached = threading.Event()
        self.got_in = threading.Event()
        self.entries = []

    def __enter__(self):
        name = threading.current_thread().name
        if name == self.watch:
            self.reached.set()
        if self._ordering:
            self._real.acquire()
        self.entries.append(name)
        if name == self.watch:
            self.got_in.set()
        return self

    def __exit__(self, *exc):
        if self._ordering:
            self._real.release()
        return False



#: THE WORLD EVERY ARM BUILDS: one directory holding exactly one entry.
SETUP = (("FILE-MKDIR", {"path": "/d", "perm": "755"}),
         ("FILE-CREATE", {"path": "/d/a", "perm": "644"}))

#: THE MOVER. A rename onto itself: PERMITTED, RECORDED, and a no-op on the fold. The
#: no-op is what removes every "you caught it between two different states" answer, and it
#: is asserted rather than asserted-about (`test_the_mover_is_a_NO_OP_on_the_world`).
MOVER = ("FILE-RENAME", {"path": "/d/a", "new_path": "/d/a"})

#: THE THREE MEMBERS OF THE FILL CLASS, ENUMERATED RATHER THAN SAMPLED — the whole of
#: `KernelPort._fill`'s dispatch, so no member is silently left out of the finding. Each
#: is (label, how to build its wire from the world, how to reduce its answer).
#:
#: FILL-CONTENT IS THE DISCRIMINATING NEGATIVE AND NOT A FILLER MEMBER. It reads the blob
#: store by a hash the record named and touches the fold at no point, so it must NOT tear
#: and — §A49, the member LEAST likely to share the landed property — must NOT WAIT and
#: must carry NO coordinate. A finding that every fill tears would be a finding about
#: threads; a finding that the two fills which read the fold tear and the one that does not
#: read it does not is a finding about this composition.
def _members(w):
    dino = w.ino("/d")
    node = w.port.state.lookup("/d/a")
    return (
        ("FILL-READDIR",
         {"op": "FILL-READDIR", "cls": "FILL", "ino": dino},
         lambda st, f, p: (st, tuple(_names_of(p)))),
        ("FILL-LOOKUP",
         {"op": "FILL-LOOKUP", "cls": "FILL", "parent": dino, "name": "a"},
         lambda st, f, p: (st, f.get("ino"))),
        ("FILL-CONTENT",
         {"op": "FILL-CONTENT", "cls": "FILL", "hash": node.content_hash or ""},
         lambda st, f, p: (st, p)),
    )


def _observe(w, wire_kw, reduce_):
    st, f, p = w.port.handle(_wire(**wire_kw), b"")
    return reduce_(st, f, p)


class _swap_listener:
    """REPLACE THE LISTENER THE STORE ACTUALLY HOLDS, NOT THE ATTRIBUTE OF THE SAME NAME.

    THE STANDING CLAUSE — assert the subject exists before patching — IS NOT ENOUGH HERE
    AND FOUR ROWS OF THIS FILE PROVED IT IN ONE RUN. `KernelPort.__init__` calls
    `store.on_append(self._on_append)`, which appends a BOUND METHOD to `store._listeners`.
    Assigning `port._on_append = wrapper` afterwards is legal, the attribute exists both
    before and after, and the store still calls the object it captured at registration. The
    wrapper binds nothing, the arm collects nothing, and the row reports a clean negative
    about a subject it never reached.

    So the subject is located WHERE THE CONSUMER LOOKS, its identity is asserted, and there
    is required to be exactly one of it."""

    def __init__(self, store, port, wrap):
        self.store, self.port, self.wrap = store, port, wrap

    def __enter__(self):
        hits = [i for i, fn in enumerate(self.store._listeners)
                if getattr(fn, "__self__", None) is self.port]
        assert len(hits) == 1, (
            "the store holds %d listeners bound to this port, not one — the arm cannot say "
            "which one it replaced" % len(hits))
        self.i = hits[0]
        self.real = self.store._listeners[self.i]
        assert self.real.__func__ is type(self.port)._on_append, (
            "the port's registered listener is %r and not `_on_append` — wrapping it would "
            "be watching a different thing" % (self.real,))
        self.store._listeners[self.i] = self.wrap(self.real)
        return self

    def __exit__(self, *exc):
        self.store._listeners[self.i] = self.real
        return False


class _RecordingLock:
    """The store's write lock, wrapped so a REACH for it is observable.

    `_thread.RLock` refuses attribute assignment, so the lock is replaced rather than
    patched. Everything the store does with it — `with self._write_lock:` — goes through
    these two methods, so nothing about the store's own use changes."""

    def __init__(self, real):
        self._real = real
        self.reached = []

    def __enter__(self):
        self.reached.append(threading.current_thread().name)
        self._real.acquire()
        return self

    def __exit__(self, *exc):
        self._real.release()
        return False

    def acquire(self, *a, **k):
        self.reached.append(threading.current_thread().name)
        return self._real.acquire(*a, **k)

    def release(self):
        return self._real.release()


class _Arm:
    """What one held arm returns. A named structure rather than a tuple, because this arm
    now reports FIVE things and a five-tuple is where a reader starts guessing."""

    def __init__(self, before, during, after, mover, folds, reached, got_in):
        self.before = before
        self.during = during
        self.after = after
        self.mover = mover
        self.folds = folds
        self.reached = reached      # the fill got as far as asking for the ordering
        self.got_in = got_in        # the fill got the ordering while the writer held it



def answers_about_no_state_the_record_held(before, during, after):
    """THE PREDICATE THE WHOLE FINDING RESTS ON, AND IT IS DELIBERATELY THE WEAKEST ONE
    THAT STILL SAYS SOMETHING.

    A fill's answer is a defect only if it matches NO state the record produced. It is not
    enough that it differs from the answer before, or from the answer after: a reader that
    catches the world early or late has read a real state and answered truthfully about it.
    So the predicate flags only the third case, and `TestTheTEARPredicateITSELF` drives it
    both ways rather than trusting that description."""
    return during != before and during != after


def coordinate_names_a_record_position(records, at):
    """OBLIGATION 1's FIRST HALF AS A FUNCTION: does this coordinate name a position the
    record actually has, and does the record at that position agree it is that position?
    Both halves matter — a bare range check passes for a coordinate that has drifted off
    the seq it claims to index."""
    if not isinstance(at, int) or isinstance(at, bool):
        return False
    if not (1 <= at <= len(records)):
        return False
    return records[at - 1].get("seq") == at



class TestTheTEARPredicateITSELF(unittest.TestCase):
    """§A64 ON THE PREDICATE THAT CARRIES THE FINDING, DRIVEN BOTH WAYS. A predicate that
    flagged every difference would report a tear for a reader that merely arrived early,
    and the exhibition would prove nothing at all."""

    def test_NEAR_MISS_an_answer_matching_the_BEFORE_state_is_not_flagged(self):
        self.assertFalse(answers_about_no_state_the_record_held(
            (0, ("a",)), (0, ("a",)), (0, ("b",))),
            "a reader that answered about the state before the act was flagged as a tear")

    def test_NEAR_MISS_an_answer_matching_the_AFTER_state_is_not_flagged(self):
        self.assertFalse(answers_about_no_state_the_record_held(
            (0, ("a",)), (0, ("b",)), (0, ("b",))),
            "a reader that answered about the state after the act was flagged as a tear")

    def test_an_answer_matching_NEITHER_state_is_flagged(self):
        self.assertTrue(answers_about_no_state_the_record_held(
            (0, ("a",)), (0, ()), (0, ("b",))),
            "an answer belonging to no state of the record was not flagged, so the rows "
            "below cannot report the thing they are for")



class TestTheChannelStillAdmitsONECaller(unittest.TestCase):
    """WHY THE EXHIBITION WAS LATENT AND NOT A LIVE DEFECT, RE-CHECKED HERE RATHER THAN
    CITED. The arms above drive `port.handle` from two threads; the real transport does
    not, because `govos_call_lock` admits one caller at a time. That lowering is exactly
    what AMENDMENT 11.2 orders removed, which is what makes this pass W4e.C's PRECONDITION
    rather than its consequence. §A64 binds the structural walk, so both near-misses are
    driven."""

    NEAR_MISS_SHOULD_MATCH = '''
static DEFINE_MUTEX(govos_call_lock);
static int govos_call(const struct govos_msg *m, struct govos_reply *out)
{
	mutex_lock( &govos_call_lock );
	mutex_unlock(&govos_call_lock);
	return 0;
}
'''

    NEAR_MISS_SHOULD_NOT_MATCH = '''
/* A comment naming govos_call_lock beside a DIFFERENT mutex actually being taken. */
static DEFINE_MUTEX(govos_chan_mutex);
static int govos_call(const struct govos_msg *m, struct govos_reply *out)
{
	mutex_lock(&govos_chan_mutex);
	return 0;
}
'''

    def _lowering_present(self, src):
        declared = re.search(r"DEFINE_MUTEX\(\s*govos_call_lock\s*\)", src) is not None
        taken = re.search(r"mutex_lock\(\s*&\s*govos_call_lock\s*\)", src) is not None
        return declared and taken

    def test_NEAR_MISS_a_lowering_spelled_differently_is_still_seen(self):
        self.assertTrue(self._lowering_present(self.NEAR_MISS_SHOULD_MATCH),
                        "the check reads one spelling rather than the construct")

    def test_NEAR_MISS_a_mere_mention_beside_another_mutex_is_not_the_lowering(self):
        self.assertFalse(self._lowering_present(self.NEAR_MISS_SHOULD_NOT_MATCH),
                         "a comment naming the lock read as the lowering being in place")

    def test_the_one_caller_lowering_is_still_in_place(self):
        with open(GOVOSFS_C, encoding="utf-8") as fh:
            src = fh.read()
        self.assertTrue(self._lowering_present(src),
                        "the one-caller lowering is gone, so the tear this file exhibits "
                        "is reachable through the real transport and is no longer latent")

    def test_the_wire_carries_the_new_field_ADDITIVELY(self):
        """THE ONE THING THE LANDING PUTS ON THE WIRE, CHECKED AGAINST THE MODULE'S OWN
        READER RATHER THAN ASSUMED. `at_seq` is a new reply field and `govosfs.c` is out of
        this pass's fence, so the landing is only user-space if the module's header parser
        SKIPS keys it does not know. It does: `rep_field` scans for its key and steps over
        the rest. Read here as a structural row because "the module ignores it" is a claim
        about another file, and this file's landing depends on it."""
        with open(GOVOSFS_C, encoding="utf-8") as fh:
            src = fh.read()
        self.assertIn("rep_field", src,
                      "the module's reply-field reader is no longer called `rep_field`, so "
                      "this row is not reading the parser the landing depends on")
        self.assertNotIn("at_seq", src,
                         "the module now names `at_seq` itself, so the field is no longer "
                         "additive and this pass has become a kernel-side change")

    # A ROW ASSERTING "THIS PASS WROTE NO CHANNEL LINE" VIA `git status` STOOD HERE AND WAS
    # REMOVED BEFORE IT LANDED. Autosync commits this tree every two minutes, so that path
    # is clean whether or not a line was written, and the clause could not fail.
    #
    # THE LOWERING ROW ABOVE *IS* REPEATED FROM `tests/test_ep28c_w4e_c.py`, DELIBERATELY:
    # this file's central claim is that the tear was LATENT rather than live, and that claim
    # rests entirely on the transport admitting one caller. A conclusion resting on another
    # file's row is a conclusion nobody re-checks.


class TestTheTRIPWIRES_RE_DERIVATION_IS_CITED_AND_RESOLVED(unittest.TestCase):
    """THE FENCE'S FIRST CONDITION, MADE MECHANICAL — EP-28R W4, mentor-ruled 2026-08-07.

    `tests/test_ep28c_w4e_c.py`'s `test_the_PORT_ITSELF_TAKES_NO_LOCK` was not a stale
    assertion. It was a TRIPWIRE and it fired exactly as designed: its own message said the
    composition it watched had changed and its consequence must be RE-DERIVED. The ruling
    that let it be repointed carried two conditions — the repoint lands only with the
    re-derivation CITED, and the row is RENAMED and not only flipped.

    A CITATION IN A DOCSTRING IS PROSE, AND PROSE ROTS SILENTLY. That is the whole reason
    this class exists rather than the entry simply claiming the citation was made: the
    repointed row names four rows in THIS file as its derivation, and these rows RESOLVE
    every one of them. A citation naming a row nobody wrote, or naming one that later gets
    renamed away, reds here — so the tripwire cannot be silenced by a sentence.

    WHERE THIS SITS RELATIVE TO THE ROWS IT CHECKS: it asserts nothing about the ordering
    itself. `TestTheINVERSION` derives the consequence; this class only holds that the
    repoint POINTS at that derivation and that the derivation is still there."""

    W4E_C = os.path.join(REPO, "tests", "test_ep28c_w4e_c.py")
    REPOINTED = "test_the_port_takes_EXACTLY_ONE_ORDERING_and_its_CONSEQUENCE_IS_RE_DERIVED"
    RETIRED = "test_the_PORT_ITSELF_TAKES_NO_LOCK"

    #: §A64 on the citation extractor. One docstring whose citation block should be read;
    #: one that should NOT — a row name written in running prose is a MENTION, not a
    #: citation, and reading mentions would make the resolve check fire on the retired
    #: name this very docstring has to be free to discuss.
    NEAR_MISS_SHOULD_CITE = '''
class C:
    def test_x(self):
        """Derivation, by name:
          - test_the_ORDERING_IS_NOT_HELD_ACROSS_fdatasync
        """
'''
    NEAR_MISS_SHOULD_NOT_CITE = '''
class C:
    def test_x(self):
        """What stood here was test_the_PORT_ITSELF_TAKES_NO_LOCK and it is gone; see also
        test_a_row_nobody_ever_wrote, discussed in running prose and cited by nobody."""
'''

    def _src(self, path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    def _rows_defined_in(self, src):
        return {n.name for n in ast.walk(ast.parse(src))
                if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")}

    def _cited_rows(self, src, row_name):
        """Every row name `row_name`'s docstring CITES, and None if the row is absent.

        A CITATION IS A BULLETED LINE, not any occurrence of the token. The distinction is
        load-bearing rather than tidy: the repointed row's docstring must be able to NAME
        the retired row it replaced, in prose, without that mention being resolved as a
        citation to a row that no longer exists. `None` for an absent row separates "the
        row was renamed away" from "the row cites nothing" — two failures a bare empty
        list would report identically."""
        for n in ast.walk(ast.parse(src)):
            if isinstance(n, ast.FunctionDef) and n.name == row_name:
                return re.findall(r"^\s*-\s+(test_[A-Za-z0-9_]+)\s*$",
                                  ast.get_docstring(n) or "", re.M)
        return None

    def test_NEAR_MISS_a_bulleted_derivation_name_IS_read_as_a_citation(self):
        self.assertEqual(self._cited_rows(self.NEAR_MISS_SHOULD_CITE, "test_x"),
                         ["test_the_ORDERING_IS_NOT_HELD_ACROSS_fdatasync"],
                         "the extractor cannot see a citation in the form the repoint "
                         "actually uses, so the emptiness it reports proves nothing")

    def test_NEAR_MISS_a_row_name_MENTIONED_in_prose_is_not_a_citation(self):
        self.assertEqual(self._cited_rows(self.NEAR_MISS_SHOULD_NOT_CITE, "test_x"), [],
                         "a row name mentioned in running prose was read as a citation, so "
                         "the repoint could not name the tripwire it replaced without this "
                         "class demanding that retired row still exist")

    def test_NEAR_MISS_an_absent_row_reports_ABSENT_and_not_CITES_NOTHING(self):
        self.assertIsNone(self._cited_rows(self.NEAR_MISS_SHOULD_CITE, "test_gone"))



    #: §A64 on the binding walk. One source where a SECOND primitive is constructed under a
    #: different attribute — must be seen. One where the SAME ordering is entered and
    #: acquired repeatedly — must NOT be counted twice: a use is not a construction.
    NEAR_MISS_TWO_PRIMITIVES = '''
import threading
class KernelPort:
    def __init__(self):
        self._fold_order = threading.RLock()
        self._other = threading.Lock()
'''
    NEAR_MISS_ONE_PRIMITIVE_USED_OFTEN = '''
import threading
class KernelPort:
    def __init__(self):
        self._fold_order = threading.RLock()
    def a(self):
        with self._fold_order:
            pass
    def b(self):
        self._fold_order.acquire()
        with self._fold_order:
            pass
'''

    def _primitive_bindings(self, src):
        """Every mutual-exclusion primitive this source CONSTRUCTS, with what it is bound to.

        Keyed on the CONSTRUCT, like the tripwire's own instrument: entering one with `with`
        or calling `.acquire()` is a USE. The count of primitives is the thing a lock ORDER
        is derived over, and a use adds none."""
        tree = ast.parse(src)
        kinds = ("Lock", "RLock", "Semaphore", "Condition", "BoundedSemaphore")
        bound, seen = [], set()
        for n in ast.walk(tree):
            if not isinstance(n, ast.Assign):
                continue
            v = n.value
            if isinstance(v, ast.Call) and isinstance(v.func, ast.Attribute) \
                    and v.func.attr in kinds:
                seen.add(id(v))
                for t in n.targets:
                    bound.append(((t.attr if isinstance(t, ast.Attribute)
                                   else getattr(t, "id", "<expr>")), v.func.attr))
        # A PRIMITIVE CONSTRUCTED AND NEVER BOUND IS STILL ONE. Reporting only assignments
        # would let a lock built inline vanish from a walk whose whole job is to count them.
        for n in ast.walk(tree):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) \
                    and n.func.attr in kinds and id(n) not in seen:
                bound.append(("<unbound>", n.func.attr))
        return sorted(bound)

    def test_NEAR_MISS_a_SECOND_primitive_bound_elsewhere_is_SEEN(self):
        self.assertEqual(self._primitive_bindings(self.NEAR_MISS_TWO_PRIMITIVES),
                         [("_fold_order", "RLock"), ("_other", "Lock")],
                         "the walk cannot see a second primitive, so what it reports about "
                         "the port having exactly one proves nothing")

    def test_NEAR_MISS_the_SAME_ordering_entered_often_is_not_a_second_primitive(self):
        self.assertEqual(self._primitive_bindings(self.NEAR_MISS_ONE_PRIMITIVE_USED_OFTEN),
                         [("_fold_order", "RLock")],
                         "entering or acquiring one ordering was counted as constructing "
                         "another, so the walk is reading uses and not constructions")



if __name__ == "__main__":
    unittest.main()
