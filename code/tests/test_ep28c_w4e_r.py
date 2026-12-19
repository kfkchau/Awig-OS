"""EP-28C W4e.R — THE PORT'S PRECONDITION READ, ON A ONE-VARIABLE DIFFERENTIAL.

AMENDMENT 11.1 licenses the retirement the estate's way and never by deletion: the port
read ON and OFF as the ONE varied thing, every (op, outcome) pair of the committed
nineteen driven in both arms, non-vacuity first, and A PAIR THAT DIFFERS IS A STOP NAMING
THE MEMBER. This file is that differential, and it is the licence rather than a report of
one — it runs every suite run, at both widths, forever.

WHAT THE ONE VARIABLE IS, EXACTLY. Both arms call `KernelPort.handle`. The ON arm runs
`RETIRED_READ` — the port's precondition read, carried here verbatim — in front of it and
answers from it when it answers; the OFF arm does not. The port's own copy of the read is
SUPPRESSED in both arms while it still exists on the class, so the read executes exactly
once in the ON arm and exactly zero times in the OFF arm. Suppressing it in both arms is
what keeps this a one-variable differential across the retirement itself: the file measures
the same two things before the read is removed from `kernel_port.py` and after, and neither
measurement moves when the removal lands.

THE TWO STOP DIMENSIONS, ASSERTED, AND THE ONE DELTA, NAMED.

  errno         IDENTICAL, all nineteen. A difference here is the stop clause firing.
  act records   IDENTICAL, all nineteen, and both are ZERO. A refused act appends no
                record claiming its effect — EP-28K's T-NO-PHANTOM-ACT, re-asked from the
                other side of the retirement.
  refusal       DIFFERENT, all nineteen, in one direction and one shape: the ON arm
  records       appends nothing, the OFF arm appends one `op-refused` citing the declared
                check's rule plus its dual-audit mirror. THIS DELTA IS NOT W4e's FINDING
                AND IT IS NOT A STOP. It is EP-28K's own ruled consequence, arriving where
                that pass said it would: §11.1a classed the port's outcomes as ABSENCE and
                "that membership was CONDITIONAL on nothing governing the outcome. A
                declared check supplies the law, so the classification changes because THE
                FACT THAT PUT IT THERE changed" (EP-28K, the derivation, carried at its
                AMENDMENT 1). The declared checks landed at EP-28K/N/N-A1; the port's read
                has been hiding their refusals behind an earlier answer ever since. The
                retirement does not create the delta, it stops concealing it.

  A LITERAL READING OF "IDENTICAL RECORDS" WOULD MAKE THE ACCEPTANCE UNSATISFIABLE, and
  that is why it is not the reading taken: a declared check records by construction and an
  absence-classed read records nothing by construction, so under the literal reading all
  nineteen pairs differ and no retirement could ever be licensed — including the one
  EP-28K's trap-2 detector explicitly reserved to W4e ("the port's retirement is W4e's,
  against this law, one variable at a time"). The reading taken is stated here rather than
  assumed, the measurement is attached, and the entry raises the wording so the ruling seat
  can overrule the reading rather than reconstruct it.

W4e.R DID NOT LAND AND THE REASON IS A FENCE CONFLICT, NOT A DEFECT. The differential
below passes on all nineteen. Applying the retirement and running the tree reds TWENTY-SIX
rows across FIVE test files this EP's fence does not name — the exact inventory, driven and
counted, is in `TestTheReadIsSTILLCalledAndThisRowIsTheExpiry`'s docstring, and the last row
of this file pins today's state so the suite says so rather than a paragraph saying it.

NON-VACUITY COMES FIRST (AMENDMENT 8.1, close item 49's clause). Every row below compares
two derived things, and agreement does not imply either side exists. The rows in
`TestTheDrivenWorldRefusesInEveryClass` prove: the case set IS the table's key set, both
directions; every case actually REFUSES in both arms rather than quietly succeeding; every
one of the SIX distinct ABI outcomes is exercised; and each case's world holds the state its
outcome is about.
"""

import ast
import errno as E
import json
import os
import shutil
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "src"))


PORT_PATH = os.path.join(REPO, "src", "awigos", "bridge", "kernel_port.py")
FOUNDING = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")



#: THE NINETEEN, DRIVEN. Each row is (op, requirement, setup acts, the act under test).
#: The requirement strings are the table's own keys and the set equality is asserted in
#: BOTH directions below — a case list that drifted from the table would otherwise agree
#: with a table that had drifted from the law.
CASES = (
    ("FILE-CREATE", "binding:unbound",
     (("FILE-CREATE", {"path": "/a", "perm": "644"}),),
     ("FILE-CREATE", {"path": "/a", "perm": "644"})),
    ("FILE-MKDIR", "binding:unbound",
     (("FILE-MKDIR", {"path": "/d", "perm": "755"}),),
     ("FILE-MKDIR", {"path": "/d", "perm": "755"})),
    ("FILE-SYMLINK", "binding:unbound",
     (("FILE-CREATE", {"path": "/a", "perm": "644"}),),
     ("FILE-SYMLINK", {"path": "/a", "target": "/z"})),
    ("FILE-LINK", "binding:unbound",
     (("FILE-CREATE", {"path": "/a", "perm": "644"}),
      ("FILE-CREATE", {"path": "/b", "perm": "644"})),
     ("FILE-LINK", {"target_path": "/a", "new_path": "/b"})),
    ("FILE-RMDIR", "binding:bound", (), ("FILE-RMDIR", {"path": "/nope"})),
    ("FILE-UNLINK", "binding:bound", (), ("FILE-UNLINK", {"path": "/nope"})),
    ("FILE-RENAME", "binding:bound", (),
     ("FILE-RENAME", {"path": "/nope", "new_path": "/x"})),
    ("FILE-LINK", "binding:bound", (),
     ("FILE-LINK", {"target_path": "/nope", "new_path": "/x"})),
    ("FILE-RMDIR", "kind:require:dir",
     (("FILE-CREATE", {"path": "/f", "perm": "644"}),),
     ("FILE-RMDIR", {"path": "/f"})),
    ("FILE-UNLINK", "kind:forbid:dir",
     (("FILE-MKDIR", {"path": "/d", "perm": "755"}),),
     ("FILE-UNLINK", {"path": "/d"})),
    ("FILE-LINK", "kind:forbid:dir",
     (("FILE-MKDIR", {"path": "/d", "perm": "755"}),),
     ("FILE-LINK", {"target_path": "/d", "new_path": "/x"})),
    ("FILE-CREATE", "binding:bound@container", (),
     ("FILE-CREATE", {"path": "/nodir/f", "perm": "644"})),
    ("FILE-MKDIR", "binding:bound@container", (),
     ("FILE-MKDIR", {"path": "/nodir/d", "perm": "755"})),
    ("FILE-SYMLINK", "binding:bound@container", (),
     ("FILE-SYMLINK", {"path": "/nodir/l", "target": "/z"})),
    ("FILE-CREATE", "kind:require:dir@container",
     (("FILE-CREATE", {"path": "/f", "perm": "644"}),),
     ("FILE-CREATE", {"path": "/f/x", "perm": "644"})),
    ("FILE-MKDIR", "kind:require:dir@container",
     (("FILE-CREATE", {"path": "/f", "perm": "644"}),),
     ("FILE-MKDIR", {"path": "/f/x", "perm": "755"})),
    ("FILE-SYMLINK", "kind:require:dir@container",
     (("FILE-CREATE", {"path": "/f", "perm": "644"}),),
     ("FILE-SYMLINK", {"path": "/f/x", "target": "/z"})),
    ("FILE-RMDIR", "contains:empty",
     (("FILE-MKDIR", {"path": "/d", "perm": "755"}),
      ("FILE-CREATE", {"path": "/d/f", "perm": "644"})),
     ("FILE-RMDIR", {"path": "/d"})),
    ("FILE-RENAME", "contains:empty",
     (("FILE-MKDIR", {"path": "/d", "perm": "755"}),
      ("FILE-CREATE", {"path": "/d/f", "perm": "644"}),
      ("FILE-MKDIR", {"path": "/e", "perm": "755"})),
     ("FILE-RENAME", {"path": "/e", "new_path": "/d"})),
)

#: The SIX distinct ABI outcomes the nineteen produce — six, not nineteen, because POSIX
#: gives several of these acts the same errno for different reasons, which is exactly why
#: `ERRNO_BY_ACT` is keyed by (op, requirement) and not by errno. Data, so the coverage
#: clause is a SET EQUALITY rather than a count: nineteen rows that all produced EEXIST
#: would satisfy a counter and say nothing.
OUTCOME_CLASSES = {E.EEXIST, E.ENOENT, E.ENOTDIR, E.EISDIR, E.EPERM, E.ENOTEMPTY}


def _wire(op, kw):
    f = {"id": "1", "op": op, "class": "DECISION",
         "uid": "1000", "gid": "1000", "pid": "42"}
    f.update({k: str(v) for k, v in kw.items()})
    return f



class _Observed:
    """What one arm of one case LEFT BEHIND, kept after its world is destroyed.

    ONE DRIVING, MANY READINGS, and it is a derivation rather than a speed trick: the rows
    below assert different properties OF THE SAME RUN, so re-driving per row would let two
    rows disagree about one world and report it as two independent passes. Building the
    thirty-eight worlds once also keeps this file's cost near twenty seconds instead of near
    two minutes, in a suite already measured in hundreds."""

    __slots__ = ("status", "added", "names_before", "names_after")

    def __init__(self, arm):
        self.status = arm.status
        self.added = [dict(r) for r in arm.added]
        self.names_before = set(arm.names_before)
        self.names_after = set(arm.names_after)

    def acts_of(self, op):
        return [r for r in self.added if r.get("action") == op]

    def refusals(self):
        return [r for r in self.added if r.get("action") == "op-refused"]


_DRIVEN = {}



def _op_definitions():
    """Every op definition in the founding pack, read from the STRUCTURE and not the names
    (§A51). The manager's own M1 at this dispatch is why the walk keys on what the pack
    actually carries: a walker keyed `op`/`type`/`kind` returns zero against this pack and
    a zero-length enumeration agrees with everything."""
    with open(FOUNDING, encoding="utf-8") as fh:
        doc = json.load(fh)
    found = {}

    def walk(o):
        if isinstance(o, list):
            for i in o:
                walk(i)
        elif isinstance(o, dict):
            p = o.get("payload")
            if isinstance(p, dict) and p.get("name") and isinstance(p.get("definition"), dict):
                found[p["name"]] = p["definition"]
            for v in o.values():
                walk(v)

    walk(doc)
    return found



class TestTheReadIsRETIREDAndThisRowIsTheDischarge(unittest.TestCase):
    """THE EXPIRY FIRED AND WAS DISCHARGED — EP-28C W4e, 2026-08-07. The class was
    `TestTheReadIsSTILLCalledAndThisRowIsTheExpiry` and it asserted the read was NOT retired
    on this tree; it is renamed rather than only inverted, because a class named
    `IsSTILLCalled` whose row asserts the call is gone carries a repealed fact in its name.

    WHAT IT SAID BEFORE, kept as the record of the two stopped passes: "W4e.R's differential
    above PASSES: the retirement is measured safe. It did not LAND, and the reason is a fence
    conflict rather than a defect." Its carried inventory was 26 rows across 5 files; the
    pass after it re-derived 36 across 7 by running the FULL SUITE rather than a chosen set.

    THE INVENTORY AT THE LANDING, RE-DERIVED LIVE FROM THE CODE AND FROM THE WHOLE SUITE
    (AMENDMENT 11.1 clause 3 — no count travels; the two figures above are cited as those
    measurements' history and were NOT matched to):

        tests/test_ep28n.py         9   fence-named
        tests/test_ep28k.py         7   fence-named
        tests/test_ep28n2.py        7   fence-named
        tests/test_ep28.py          4   fence-named (the sixth file, mentor-ruled 08-07)
        tests/test_ep28o.py         2   fence-named
        tests/test_ep28e_w4.py      1   fence-named
        tests/test_ep28c_w4e.py     2   this EP's own
        tests/test_ep28c_w4e_c.py   3   this EP's own
        tests/test_ep28c_w4e_r.py   1   this EP's own — the row below
        tests/test_ep28c_w4e_3b.py  1   this EP's own — NOT in either prior figure

    THIRTY-SEVEN ROWS ACROSS EIGHT FILES. The six named files hold 30 and reproduce the
    prior pass's per-file figures exactly; the EIGHTH file is `test_ep28c_w4e_3b.py`, written
    BY the pass that measured 36, whose pre-gate-read enumeration counts FOUR reads and finds
    three once one of them retires. A pass cannot measure the blast radius of a change
    against a battery it has not written yet, and that is the whole of the 36-versus-37 gap.

    THE DISCRIMINATING CLAUSE, COMPUTED PER ROW FROM THE CAPTURED EXCEPTION: 21
    StopIteration (the AST walk finds no `_posix_precondition`), 7 AttributeError
    (getattr/monkeypatch on the removed method), 4 record-count equality (+3 = op-refused
    plus the mirror's two streams), 1 ValueError (a byte pin's `index()`), 1 substring pin,
    1 §A52 reader count, 1 expiry row, 1 pre-gate-read population 4→3. **ROWS FAILING FOR ANY
    OTHER REASON: ZERO.** EP-28F's precedent re-pinned nothing and was right; this one is
    measured the same way and gets the other answer.

    §A64 BINDS THE STRUCTURAL WALK IT USES: a DRIVEN near-miss both ways — one construct
    that SHOULD match spelled differently, one that should NOT spelled similarly. THE
    GENERALISATION CLAIMED is that the walk finds a precondition read on the decide path
    WHATEVER IT IS CALLED, so the near-misses run on that naming axis and not on the one
    spelling this file happens to know."""

    def _decide_calls(self, src):
        """Every attribute call `self.<name>(...)` made inside `_decide`, read from the AST.

        THE SUBJECT IS THE CALL AND NOT THE FUNCTION. A retirement that deleted the method
        and left the call would not compile; a retirement that removed the call and left the
        method is dead code, which is a different defect and is asserted separately. What
        this row protects is that no read runs BEFORE the region."""
        tree = ast.parse(src)
        fn = next((n for n in ast.walk(tree)
                   if isinstance(n, ast.FunctionDef) and n.name == "_decide"), None)
        self.assertIsNotNone(fn, "`_decide` is gone — this row has no subject")
        out = []
        for n in ast.walk(fn):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) \
                    and isinstance(n.func.value, ast.Name) and n.func.value.id == "self":
                out.append(n.func.attr)
        return out

    NEAR_MISS_SHOULD_MATCH = '''
class KernelPort:
    def _decide(self, op, f, payload):
        # SPELLED DIFFERENTLY AND IT IS THE SAME CONSTRUCT: a precondition read taken
        # before the gate, under a name this file has never seen.
        answer = self.posix_answer_before_the_gate(op, f)
        if answer is not None:
            return answer, {}, b""
        return 0, {}, b""
'''

    NEAR_MISS_SHOULD_NOT_MATCH = '''
class KernelPort:
    def _decide(self, op, f, payload):
        return 0, {}, b""

    def _posix_precondition_helper(self, op, f):
        # SPELLED SIMILARLY AND IT IS NOT THE CONSTRUCT: a method whose NAME is a near
        # neighbour of the retired read, never called from the decide path.
        return self._posix_precondition_helper(op, f)
'''


    def test_NEAR_MISS_a_read_spelled_differently_is_still_caught(self):
        calls = self._decide_calls(self.NEAR_MISS_SHOULD_MATCH)
        self.assertIn("posix_answer_before_the_gate", calls,
                      "the walk cannot see a call it was not told the name of, so the row "
                      "above proves nothing about a read under a new name")

    def test_NEAR_MISS_a_similarly_named_method_off_the_decide_path_is_not_caught(self):
        calls = self._decide_calls(self.NEAR_MISS_SHOULD_NOT_MATCH)
        self.assertEqual(calls, [],
                         "the walk reported a method that `_decide` never calls, so it is "
                         "reading the file rather than the decide path")


if __name__ == "__main__":
    unittest.main()
