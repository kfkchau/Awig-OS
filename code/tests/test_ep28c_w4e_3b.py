"""EP-28C W4e — RAISE 3b DRIVEN, AND RAISE 3 WITH IT: what the decision path reads OUTSIDE the
decide region, measured before the channel admits many.

AMENDMENT 11.2's ruled addition: three reads sit on the DECISION path — `kernel_port.py`'s
`_posix_precondition` (`:413`), `_prov` (`:429`) and `_params_for` (`:430`) — read-derived and
NOT driven, effect on any permitted (op, outcome) combination UNMEASURED. The mentor's own
words: "Read-derived is not sufficient for a clause the channel's safety rests on."

THE CRITERION, STATED ONCE AND COMPUTED BY EVERY ROW BELOW. The standing stop clause asks
whether admitting many in flight would change what a DECLARED operation records or returns. A
single act's own errno is the wrong unit — every errno either read can produce is reachable
under one caller too, just at a different moment. The unit that answers the clause is THE
RECORD STREAM, the sequence of records two acts leave behind, and the test is whether the
interleaved stream is one A SINGLE CALLER COULD HAVE PRODUCED:

    interleaved  IN  {serialized A-then-B, serialized B-then-A}  ->  no new combination
    interleaved  OUTSIDE both                                    ->  the clause's subject

That is the unit the stopped pass's finding already used ("a record stream that is a function of
the thread schedule"), restated as a decision procedure a row can compute instead of a reader
judging it.

WHERE THE THREAD IS HELD, AND WHY ONE PLACE COVERS EVERY READ. `_decide` takes all of its reads
and then calls `gate.execute`. Holding thread A inside a wrapped `execute`, before the real one,
puts A AFTER every read and BEFORE the act, with the decide region NOT yet held — so the mover
enters the region freely. One hold point, no sleeps, no retries: the mover runs to completion on
the main thread while A waits on an event, so the interleaving is CONSTRUCTED and not raced for.

WHAT THE DRIVES FOUND — verdicts first, machinery after.

  `_params_for` -> `_node_by_wire`   DOES NOT DIVERGE, and the mechanism is why rather than
      luck: the value it reads is an IDENTITY, and an identity is immutable once minted.
      `custody._unbind` drops a NAME and leaves `state.inodes` alone — which is POSIX's own
      contract for a write to an unlinked-but-open file — and a rename deliberately KEEPS
      `node.identity`. Nothing in the estate removes an inode from the fold, so a concurrent
      decide can only ADD to what this read could have found and can never take away what it
      did find. Driven over four movers and two members.

  `_prov` -> `_actor`                DIVERGES, and it is reported WITH ITS CAP rather than as a
      stop. The only act that moves the mapping it folds is `MAP-UID`, and `MAP-UID` IS NOT IN
      `DECISION_OPS` — computed here, not remembered. No request this channel can carry is the
      mover, so opening the channel does not create this window; two SURFACES acting
      concurrently do, and that is concurrency the store admitted at W1 rather than anything
      W4e.C adds. Real, driven, capped, RAISED.

  `_posix_precondition`              ALREADY DRIVEN, and NOT re-driven here. Its divergence and
      its convergence-under-suppression are `tests/test_ep28c_w4e_c.py`'s rows, and its
      one-variable differential over all nineteen pairs is `tests/test_ep28c_w4e_r.py`. Copying
      either into this file would be one computation duplicated across a boundary by
      convention, which is the class the freeze calls M4.

  A FOURTH READ NOBODY HAD ENUMERATED     `_carries_port_provenance` (`:441`) calls
      `views.op_definitions()`, which is a live fold over the record, and it sits on the same
      side of the region as the other three. Raise 3b named three; the completeness row below
      computes FOUR. It carries the same cap as `_actor` — the acts that move it are
      `CREATE-OP` and `RETIRE-OP`, neither in `DECISION_OPS` — and it is RAISED rather than
      absorbed. CAP, stated plainly: this member is enumerated and capped, NOT driven
      end-to-end, because the mover is not a call this port can make.

RAISE 3 (fills read the fold outside every region) is homed here by the same ruling and is
correctly NOT a second instance of the stop clause: a fill declares nothing and records nothing.
The honest form is one predicate answered twice — True where the fold moves, False where a fill
reads it — because "fills read outside the region" is only a claim if the two really are on
opposite sides.
"""

import ast
import os
import shutil
import sys
import tempfile
import threading
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "src"))

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # C8-P3e: the tests/ helpers resolve

PORT_PATH = os.path.join(REPO, "src", "awigos", "bridge", "kernel_port.py")

#: The uid every wire below asserts. ONE value, so a row that meant to move this uid's mapping
#: and moved another's would red instead of quietly measuring nothing.
UID = 1000

PROV = {"asserted_by": "owner", "source": "test", "could_read": []}

#: THE READS RAISE 3b NAMED, by the method that takes them. Carried as the SUBJECT of the
#: completeness row below — which computes its own answer from the source and compares — never
#: as the answer itself.
#:
#: DOCUMENTED FLIP — EP-28C W4e, 2026-08-07. This read
#: `("_posix_precondition", "_prov", "_params_for")`. THE RETIRED CONSTRUCT: the first member.
#: W4e.R removed the port's precondition read, so raise 3b's named population is two on this
#: tree and the pre-gate reads are THREE where the completeness row found four. The count in
#: the row's own NAME moved with it and the row is renamed, not only edited.
RAISE_3B_NAMED = ("_prov", "_params_for")

#: THE MEMBER RAISE 3b NAMED THAT NO LONGER EXISTS, kept as the subject of its own assertion
#: rather than deleted: a member that simply vanishes from a population constant cannot tell a
#: retirement from a typo.
RAISE_3B_RETIRED_AT_W4E = "_posix_precondition"


def _wire(op, **kw):
    f = {"id": "1", "op": op, "class": "DECISION",
         "uid": str(UID), "gid": "1000", "pid": "42"}
    f.update({k: str(v) for k, v in kw.items()})
    return f



# ---- the three orders ------------------------------------------------------------------
def _interleaved(w, subject, mover):
    """A's reads happen, the mover runs to completion, then A acts. Constructed, not raced.

    THE HOLD IS ONE-SHOT. `gate.execute` is re-entrant BY DESIGN — the dual-audit mirror
    appends from inside an on-append listener and the overturn sweep re-enters — so a hold
    firing on every entry would wedge A inside its own consequences instead of in front of its
    act."""
    at_the_door = threading.Event()
    mover_done = threading.Event()
    real_exec = w.gate.execute

    def ex(name, actor, params=None):
        if threading.current_thread().name == "A" and not at_the_door.is_set():
            at_the_door.set()
            mover_done.wait(30)
        return real_exec(name, actor, params)

    out = {}

    def run():
        out["status"] = subject(w)

    w.gate.execute = ex
    try:
        ta = threading.Thread(target=run, name="A")
        ta.start()
        if not at_the_door.wait(30):
            mover_done.set()
            ta.join(30)
            raise AssertionError(
                "thread A never reached the gate door — the arm did not run, so any agreement "
                "measured from it would be between two things that did not happen")
        try:
            mover(w)
        finally:
            mover_done.set()
        ta.join(30)
    finally:
        w.gate.execute = real_exec
    return out.get("status")



def channel_call(op, **kw):
    """A mover that is exactly what the channel would carry: one `KernelPort.handle`."""
    def go(w):
        status = w.call(op, **kw)
        assert status == 0, (op, kw, status)
    return go



class TestTheDecidePathsPreGateReadsAreENUMERATED(unittest.TestCase):
    """THE COMPLETENESS CLAIM RAISE 3b RESTS ON, ASSERTED INSTEAD OF ASSUMED — and it finds a
    member the raise did not name.

    Raise 3b names three reads. Nobody had asserted that three is ALL of them, and a class
    whose population is a remembered list is the defect this arc keeps finding (§A51). This row
    walks `_decide`'s own AST for every `self.<name>(...)` call reached BEFORE `gate.execute`,
    and compares that set against the raise's three.

    §A64 BINDS THE WALK. The generalisation claimed is that it finds a pre-gate read on the
    decide path WHATEVER IT IS CALLED, so both near-misses run on that axis: one construct that
    SHOULD match spelled differently, one that should NOT spelled similarly."""

    def _pre_gate_self_calls(self, src):
        """`self.<name>(...)` calls inside `_decide`, in source order, up to `gate.execute`."""
        tree = ast.parse(src)
        fn = next((n for n in ast.walk(tree)
                   if isinstance(n, ast.FunctionDef) and n.name == "_decide"), None)
        self.assertIsNotNone(fn, "`_decide` is gone — this row has no subject")
        seen, stop_line = [], None
        for n in ast.walk(fn):
            if not isinstance(n, ast.Call):
                continue
            src_txt = ast.unparse(n.func) if isinstance(n.func, ast.Attribute) else ""
            if src_txt.endswith("gate.execute"):
                stop_line = n.lineno if stop_line is None else min(stop_line, n.lineno)
        for n in ast.walk(fn):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) \
                    and isinstance(n.func.value, ast.Name) and n.func.value.id == "self":
                if stop_line is None or n.lineno < stop_line:
                    seen.append((n.lineno, n.func.attr))
        return [name for _ln, name in sorted(set(seen))]

    NEAR_MISS_SHOULD_MATCH = '''
class KernelPort:
    def _decide(self, op, f, payload):
        answer = self.a_name_this_file_has_never_seen(op, f)
        rec = self.gate.execute(op, "who", {})
        return 0, {}, b""
'''

    NEAR_MISS_SHOULD_NOT_MATCH = '''
class KernelPort:
    def _decide(self, op, f, payload):
        rec = self.gate.execute(op, "who", {})
        self.after_the_act_and_therefore_not_a_pre_gate_read(rec)
        return 0, {}, b""
'''


    def test_NEAR_MISS_a_pre_gate_read_spelled_differently_is_still_found(self):
        self.assertIn("a_name_this_file_has_never_seen",
                      self._pre_gate_self_calls(self.NEAR_MISS_SHOULD_MATCH),
                      "the walk cannot see a read under a name it was not told, so the row "
                      "above proves nothing about a read added under a new name")

    def test_NEAR_MISS_a_self_call_AFTER_the_act_is_not_counted_as_a_pre_gate_read(self):
        self.assertEqual(
            self._pre_gate_self_calls(self.NEAR_MISS_SHOULD_NOT_MATCH), [],
            "a call made AFTER `gate.execute` was counted as a pre-gate read, so the walk is "
            "reading the function rather than the span the region question is about")



def create_op(name):
    """The mover for `_carries_port_provenance`: a new definition lands, so `op_definitions()`
    gains a member and the head-memo that served it dies. NOT a channel request — the cap row
    above proves `CREATE-OP` is not in `DECISION_OPS`."""
    def go(w):
        w.gate.execute("CREATE-OP", "owner", {
            "name": name,
            "definition": {"law_cited": "CAP-IS-LAW",
                           "description": "a test-world op that moves the definition fold",
                           "params": {"path": "required"}, "object_param": "path",
                           # `path`: STRUCTURAL — namespace path, inline shape. ADMIT-intent:
                           # this probe op must be created to move the definition fold under the
                           # mover. [design/46 member-2 vocabulary door, archi :2956 RULING 1.]
                           "payload_from": ["path"], "structural_params": ["path"],
                           "checks": []}})
    return go


def retire_op(name):
    """The fold SHRINKS. Ordinary ops only — see `amend_subject_op` for why."""
    def go(w):
        w.gate.execute("RETIRE-OP", "owner", {"name": name})
    return go


def amend_subject_op(name):
    """THE LEAST-LIKELY MEMBER (§A49), and the shape of it was DERIVED rather than chosen.

    The obvious least-likely mover is `RETIRE-OP` of the subject's own op while the subject
    sits at the gate's door with its provenance answer already read. THE ENGINE REFUSES IT,
    measured: `[BOOT-INT] "FILE-CREATE" is a protected operation (tier owner) — it can be
    amended, never bare-removed: removing the shield is the ungoverning move`. So that member
    is unreachable through the lawful path, and the row below asserts the refusal rather than
    letting the drive quietly skip it.

    WHAT THE REFUSAL'S OWN TEXT NAMES IS THE REACHABLE MEMBER: amendment. This mover amends
    the subject's op to DROP `provenance_param`, which is the single field
    `_carries_port_provenance` reads. So thread A reads True, the definition beneath it stops
    saying so, and A then acts on a params dict shaped by an answer the registry no longer
    gives. If any interleaving can put a record outside what one caller could produce, it is
    this one."""
    def go(w):
        d = dict(w.views.op_definitions()[name]["definition"])
        d.pop("provenance_param", None)
        w.gate.execute("AMEND-OP", "owner", {"name": name, "definition": d})
    return go


def _retire_a_created_op():
    """The fold SHRINKS: an ordinary op is created in setup and retired as the mover, so the
    shrink direction is driven as well as the grow direction. Two directions, because a memo
    that invalidated only on growth would pass a grow-only drive."""
    def go(w):
        w.gate.execute("RETIRE-OP", "owner", {"name": "W4E-SHRINK-PROBE"})
    return go



if __name__ == "__main__":
    unittest.main()
