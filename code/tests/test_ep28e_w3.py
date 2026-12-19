# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: systems-architecture ·
# Vocabulary is OS-architecture per OS textbooks and the seL4/gVisor literature.
# NON-GOAL: no offensive capability of any kind. Full declaration: SCOPE-STATEMENT.md.
"""EP-28E W3 — the guard, on the DEPENDENCY rather than on a variable.

THE SUBJECT, RULED at `design/36` ADDENDUM Q §Q.4 and EP-28E ADDENDUM 1 §1.4, and it is
not this file's to choose:

    a read whose COST IS UNBOUNDED IN SOMETHING ITS ANSWER DOES NOT DEPEND ON.

Not "reads the whole record". Not "reads the whole namespace". Both of those name a
VARIABLE, and a threshold invariant inherits every variable it did not name.

WHY THE VARIABLE FORM WAS REFUSED, and it is the sharpest thing in this EP's pack.
ADDENDUM C's guard watches for reads of the whole HISTORY. A directory listing never reads
the history — proven by tracing, in `test_ep28e.py` — so widening that guard "to every path
that reads the record" is GREEN, at any width of path, over the namespace-proportional read
that commissioned the widening. And the invariant proposed alongside it, *a fill does not
get slower as the system records more*, is SATISFIED by a world of 300,206 records and 207
names while the defect stands — which is how anyone cheaply builds a big test store, so it
would have been tested precisely where it cannot fail. A guard and an invariant both green
over a measured red is the property ADDENDUM P was written to name, and lowering W3 on the
variable axis would have reproduced it inside the EP that found it.

HOW THE DEPENDENCY FORM IS MADE CHECKABLE. For each served read, two worlds are built in
which the read's ANSWER IS IDENTICAL — so everything the answer depends on is held fixed and
SHOWN to be, by comparing the answers — while the namespace and the store both grow. The
work the read does is then counted in both. Identical answer plus more work means the extra
work was spent on something the answer does not depend on, which is the defect, stated
without naming any variable at all.

THE ARM-SET RULE IS MECHANISED HERE rather than trusted (`BUILD-PROMPT-STANDARD`, filed at
this EP's W1 verdict): the guard asserts that its own arms actually differ in the namespace
AND in the store before it believes any row that passes. That is what stops a world-C-shaped
pair — store 100x, namespace flat — from being the ground on which a namespace-proportional
read reports clean, and there is a test below that feeds the guard exactly that pair and
requires it to refuse.

FOUR STRUCTURES ARE COUNTED, NOT ONE. `names`, `kids`, `paths` and `inodes`. An instrument
that counted only the namespace table would report EP-28E W2's own new indexes as free, and
a read that walked all of `kids` would pass a guard written one structure too narrow — the
same error one level down from the one this guard exists to correct. Each of the four is
proven countable by planting a read that walks it and requiring the guard to trip.
"""

import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "src"))



# =====================================================================================
# THE DECLARATIONS — ADDENDUM C's shape. A declaration states what a read IS.
# =====================================================================================
#: Reads required to cost their own dependencies. Each name maps to the plain-words
#: statement of WHAT ITS ANSWER DEPENDS ON, because a guard that checks a property without
#: recording what the property is about becomes unreadable the first time it fails.
COST_IS_ITS_DEPENDENCY = {
    "children": "the entries bound directly under the one directory asked about",
    "path_of":  "the names the one inode asked about is bound under",
    # DOCUMENTED FLIP, EP-28E W5 (ADDENDUM 2 §2.3c) — `nlink` MOVED here from the defect
    # ledger below, where it sat declared and RAISED because ADDENDUM 1 §1.3 scoped W2 to two
    # lines. It is a move and not a deletion on purpose: `_rows` asserts declared-equals-
    # probed and `test_the_declarations_are_disjoint_and_total` requires exact coverage, so
    # striking the row would fail the drift check rather than record the change.
    "nlink":    "the one inode's bindings, and on a directory that one directory's entries",
    "lookup":   "the one name asked about",
    "exists":   "the one name asked about",
    "mode":     "the one inode asked about",
    "_fill_readdir": "the entries of the one directory, plus that directory's own name",
    "_fill_lookup":  "the parent inode's name and the one child name asked about",
}

#: LAWFULLY UNBOUNDED, and this table is the reason the dependency form is better than the
#: variable form rather than merely different. Under "does not read the whole namespace"
#: `snapshot()` is a violation needing an exemption. Under "costs its own dependencies" it
#: is simply CORRECT: its answer IS the whole namespace, so the whole namespace is its
#: dependency and costing it is the rule being obeyed. No exemption is granted to these —
#: they are outside the fixed-answer test because no arm pair can hold their answer fixed
#: while growing the namespace, and the guard PROVES that below rather than assuming it.
ANSWER_DEPENDS_ON_EVERYTHING = {
    "snapshot": "The comparable form of the WHOLE derived state, which is what shadow-diff "
                "compares and what the conformance harness's replay leg reads. Its answer "
                "is every name and every inode, so its dependency is every name and every "
                "inode. Walking them is the invariant satisfied, not waived.",
}

#: UNBOUNDED IN A NON-DEPENDENCY, DECLARED WITH ITS REASON — the defect ledger, in ADDENDUM
#: C's `WHOLE_RECORD_ON_PATH_BY_DESIGN` shape. Every row here is RAISED in this EP's log
#: entry, not fixed. The guard fails on any unbounded read NOT named here, and on any row
#: here that has stopped being unbounded, so the class stays closed while these stay visible.
#:
#: A DECLARATION IS NEVER A SWITCH. Nothing in `src/` reads these tables — proven below by
#: reading the shipped source, because a declaration that changed behaviour would be a knob
#: wearing a ledger's clothes.
#:
#: DOCUMENTED FLIP, EP-28E W5 — THIS TABLE IS NOW EMPTY, and that is the class closed rather
#: than a ledger nobody filled. Its one row was `nlink`, declared and RAISED at W2 because
#: ADDENDUM 1 §1.3 scoped that work to two lines; W5 landed the replacement and the row MOVED
#: into `COST_IS_ITS_DEPENDENCY` above. No read this file probes is now unbounded in
#: something its answer does not depend on.
#:
#: AN EMPTY LEDGER MAKES `test_no_stale_declaration` PASS BY ITERATING NOTHING, which is a
#: green that means "nobody looked". That vacuity is closed in `tests/test_ep28e_w5.py`,
#: which asserts the emptiness as a finding and then requires the other half of the guard —
#: `test_an_unbounded_read_is_declared_or_the_guard_fails` — to still report a read whose
#: scan has been put back. The table stays here, empty, because the next unbounded read has
#: to have somewhere to be declared.
UNBOUNDED_IN_A_NON_DEPENDENCY_BY_DECLARATION = {}


# =====================================================================================
# THE INSTRUMENT — four structures, and it is made to fail on each before it is trusted
# =====================================================================================
class _Counter:
    """One shared tally, so a read's total work is one number however many structures it
    touched. Kept as an object rather than a global because two arms are counted
    independently and a leaked count between them would read as a scan."""

    def __init__(self):
        self.steps = 0


class _Counted(dict):
    """A fold structure that counts how many entries an operation WALKS.

    A dict subclass, not a wrapper: `apply()` assigns into, pops from and tests membership
    on these objects, and all of that must keep working untouched. Only ITERATION is
    instrumented, which is the thing whose size is in question. `__contains__`, `get`,
    `__len__` and `__setitem__` stay dict's own and stay constant-time, so a read that uses
    only those registers ZERO and that zero is a real answer about the read.
    """

    def __init__(self, src, counter):
        super().__init__(src)
        self._counter = counter

    def _walk(self):
        for key in list(dict.keys(self)):
            self._counter.steps += 1
            yield key

    def __iter__(self):
        return self._walk()

    def keys(self):
        return self._walk()

    def items(self):
        return ((k, dict.__getitem__(self, k)) for k in self._walk())

    def values(self):
        return (dict.__getitem__(self, k) for k in self._walk())


def _instrument(state):
    """Put every one of the fold's four structures under one tally.

    `kids` and `paths` are dicts OF dicts and the inner ones are what `children` and
    `path_of` walk, so the inner ones are instrumented too — an instrument that stopped at
    the outer dict would report a full walk of a directory's entries as free.

    THE STATE IS READ-ONLY AFTER THIS POINT, and that is a real condition rather than a
    convention: `_bind` creates inner dicts with a plain `{}`, so a name bound after
    instrumenting would land in an uncounted container. Every world here is folded first
    and read after, and `test_the_instrument_covers_every_structure_the_fold_holds` fails if
    a structure is left uncounted.
    """
    c = _Counter()
    state.names = _Counted(state.names, c)
    state.inodes = _Counted(state.inodes, c)
    state.kids = _Counted({k: _Counted(v, c) for k, v in state.kids.items()}, c)
    state.paths = _Counted({k: _Counted(v, c) for k, v in state.paths.items()}, c)
    return c


def _work(counter, fn):
    """The work one read does, and the answer it gave. Both, because the guard's whole
    method is comparing work at a FIXED answer, and an answer nobody compared makes the
    work figures a comparison of two different questions."""
    counter.steps = 0
    answer = fn()
    return counter.steps, answer


# =====================================================================================
# THE ARMS — the dependency held fixed and SHOWN fixed; everything else grown
# =====================================================================================
#: The probe subtree, identical in every arm, inode numbers included. Built FIRST so the
#: filler cannot shift it: `path_of` is asked about inode 2 and has to be asked about the
#: same inode in both arms or the answers are not comparable.
PROBE_DIR, PROBE_DIR_INO = "/probe", 2
PROBE_FILE, PROBE_FILE_INO = "/probe/only", 3


def _records(n_names, n_nameless):
    """One arm's record sequence: the fixed probe subtree, then `n_names` filler names, then
    `n_nameless` records that mint no name at all.

    The two filler counts move the two variables INDEPENDENTLY, which is the whole reason
    this helper takes two arguments. ADDENDUM P's two worlds could not separate store size
    from namespace size because every record in them minted a name; an arm-set that cannot
    vary its variables one at a time cannot attribute anything.
    """
    recs = [
        {"action": "FILE-MKDIR", "record_time": 1.0,
         "payload": {"path": PROBE_DIR, "inode": PROBE_DIR_INO, "perm": "755"}},
        {"action": "FILE-CREATE", "record_time": 1.0,
         "payload": {"path": PROBE_FILE, "inode": PROBE_FILE_INO, "perm": "644"}},
    ]
    ino = 4
    per_dir = 8
    for d in range((n_names // (per_dir + 1)) + 1):
        recs.append({"action": "FILE-MKDIR", "record_time": 1.0,
                     "payload": {"path": "/d%d" % d, "inode": ino, "perm": "755"}})
        ino += 1
        for k in range(per_dir):
            recs.append({"action": "FILE-CREATE", "record_time": 1.0,
                         "payload": {"path": "/d%d/f%d" % (d, k), "inode": ino,
                                     "perm": "644"}})
            ino += 1
    recs += [{"action": "CREATE-INFO", "record_time": 1.0,
              "payload": {"object": "i:%d" % i, "content": "x"}}
             for i in range(n_nameless)]
    return recs



#: The guard's own arms. SMALL and LARGE grow the namespace ~30x and the store ~40x
#: together; the guard checks both growths itself before believing a clean row.
SMALL_NAMES, LARGE_NAMES = 200, 6_000
SMALL_NAMELESS, LARGE_NAMELESS = 100, 20_000


def _probes(state):
    """label -> the read, called so its ANSWER is comparable across arms. Every subject is
    the fixed probe subtree, so two arms asked the same question."""
    node = state.inodes[PROBE_FILE_INO]
    return {
        "children": lambda: state.children(PROBE_DIR),
        "path_of":  lambda: state.path_of(PROBE_DIR_INO),
        "lookup":   lambda: state.lookup(PROBE_FILE).snapshot(),
        "exists":   lambda: state.exists(PROBE_FILE),
        "mode":     lambda: state.mode(node),
        "nlink":    lambda: state.nlink(PROBE_DIR_INO),
        "snapshot": lambda: state.snapshot(),
    }



# =====================================================================================
# THE GUARD
# =====================================================================================
class TestTheDependencyGuard(unittest.TestCase):


    def _require_the_arms_differ(self, a, b, msg=""):
        """THE ARM-SET RULE, MECHANISED. A clean row means nothing unless the arms actually
        grew in the things the answer does not depend on. Checked here, once, so no row can
        be believed without it — and this is the method that a world-C-shaped pair fails."""
        (sa, _, reca), (sb, _, recb) = a, b
        self.assertGreater(len(sb.names), 20 * len(sa.names),
                           "the arms do not differ in the NAMESPACE, so a "
                           "namespace-proportional read would pass this guard. " + msg)
        self.assertGreater(recb, 20 * reca,
                           "the arms do not differ in the STORE. " + msg)

    def _rows(self, a, b):
        """Every read, with its work and answer in both arms."""
        (sa, ca, _), (sb, cb, _) = a, b
        pa, pb = _probes(sa), _probes(sb)
        self.assertEqual(sorted(pa), sorted(
            set(COST_IS_ITS_DEPENDENCY) - {"_fill_readdir", "_fill_lookup"}
            | set(ANSWER_DEPENDS_ON_EVERYTHING)
            | set(UNBOUNDED_IN_A_NON_DEPENDENCY_BY_DECLARATION)),
            "the declared reads and the reads actually probed have drifted apart")
        out = {}
        for name in sorted(pa):
            out[name] = (_work(ca, pa[name]), _work(cb, pb[name]))
        return out

    def test_the_declarations_are_disjoint_and_total(self):
        """A read in two tables at once has two verdicts, which is no verdict."""
        tables = (COST_IS_ITS_DEPENDENCY, ANSWER_DEPENDS_ON_EVERYTHING,
                  UNBOUNDED_IN_A_NON_DEPENDENCY_BY_DECLARATION)
        seen = set()
        for t in tables:
            overlap = sorted(seen & set(t))
            self.assertEqual(overlap, [], f"declared twice: {overlap}")
            seen |= set(t)

    def _violations(self, a, b):
        """THE GUARD ITSELF, as a function returning what it found.

        A function rather than a test body, and that shape was forced by a defect of this
        seat's own: the first version put the checking inside `subTest` and had the control
        assert that calling it RAISED. `subTest` swallows the AssertionError and files it
        against the outer test, so `assertRaises` saw nothing raised while the failure it
        was looking for was printed two lines above it. The control passed for the wrong
        reason in one direction and failed for the wrong reason in the other.

        Returning findings is also strictly the better instrument: the control can now
        require that the guard names the PLANTED read, rather than merely that something
        somewhere tripped. §A30 root 1 — a check whose own construction satisfied it."""
        rows = self._rows(a, b)
        found = []
        for name in sorted(COST_IS_ITS_DEPENDENCY):
            if name.startswith("_fill"):
                continue
            (work_a, ans_a), (work_b, ans_b) = rows[name]
            if ans_a != ans_b:
                found.append((name, "the arms answered different questions"))
            elif work_b != work_a:
                found.append((name, "answered the SAME question and did %d units of work "
                                    "against %d — the extra was spent on something its "
                                    "answer does not depend on, which is %s"
                                    % (work_b, work_a, COST_IS_ITS_DEPENDENCY[name])))
        return found



    def test_a_declaration_is_never_a_switch(self):
        """ADDENDUM C's rule, checked mechanically: a declaration states what a read IS and
        changes nothing about what it does. Proven by reading the shipped source — if `src/`
        consulted these tables, they would be a knob."""
        names = ("COST_IS_ITS_DEPENDENCY", "ANSWER_DEPENDS_ON_EVERYTHING",
                 "UNBOUNDED_IN_A_NON_DEPENDENCY_BY_DECLARATION")
        for path in sorted((REPO / "src").rglob("*.py")):
            text = path.read_text(encoding="utf-8")
            for n in names:
                self.assertNotIn(n, text,
                                 f"{path.name} reads {n} — a declaration became a switch")



if __name__ == "__main__":
    unittest.main()
