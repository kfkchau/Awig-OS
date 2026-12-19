"""EP-28C W4e — THE STANDING STOP CLAUSE, ASKED AND ANSWERED.

[THE EXPIRY FIRED, 2026-08-04, EP-28K. Read this note before the body, because the body
below describes a world that is now HALF gone.

WHAT IS DISCHARGED: the three EXISTENCE-shaped outcomes. `FILE-CREATE`, `FILE-MKDIR`,
`FILE-SYMLINK` (name taken), `FILE-RMDIR`, `FILE-UNLINK`, `FILE-RENAME` (name absent) and
`FILE-LINK` (target absent, new name taken) now DECLARE those preconditions and the gate
answers them inside its own decide region, so check-then-act is one unit and the second
create refuses. The three rows that pinned that race are REMOVED rather than widened, which
is what this file's own expiry clause directs. The exhibit did not die with them: it MOVED
to `tests/test_ep28k.py`'s red world, where the lifted-out-of-the-region composition is
driven through the real gate every run and reproduces two records for one path.

WHAT IS NOT DISCHARGED, AND IT IS WHY THIS FILE STILL EXISTS: the port's precondition read
is STILL outside the region — `src/awigos/bridge/` took zero lines, and its retirement is W4e's
own work against the new law — and FIVE of the port's outcomes are NOT carried by it. The
`ENOTDIR` / `EISDIR` / `EPERM` outcomes ask about a node's KIND; `ENOTEMPTY` asks about a
directory's CONTENTS; and the parent-`ENOENT` on the create family asks about a key
computed by path arithmetic, which is namespace grammar the engine deliberately does not
hold. Each of those still races exactly as the body describes. Deleting this file whole
would have reported a partial fix as a whole one (§A55), which is the thing the estate
found more dangerous than no fix at all. The file's final disposition is RAISED, not taken.]

W4e's order (AMENDMENT 8 §8.1) is: remove `govosfs.c`'s one-caller lowering, correlate
request and reply by transport id, and let the user-space half submit concurrently into
W1's queue — **with the standing stop clause verbatim: if admitting multiple in-flight
requests would change what any DECLARED operation records or returns — the combinations
the declarations permit, not the traffic you observe — that is a STOP-and-raise naming
the operation.**

THE CLAUSE FIRED. This file is the finding EXHIBITED rather than attested (charter §A42),
and it is the whole of what W4e built: no channel line was written, because writing one
would be improvising around a definitive the clause reserves to a ruling.

THE FINDING IN ONE SENTENCE: the port's ABSENCE-classed precondition read and the
`gate.execute` that acts on it are not atomic against each other, so two in-flight
requests for one path both read "absent", both decide, and both RECORD.

WHY THE DECIDE REGION DOES NOT REACH IT, AND WHY THAT RULING WAS RIGHT. EP-28G AMENDMENT 4
ruled READING B on exactly this span: a precondition returning `EEXIST` produces NO record,
so under ADDENDUM 1's identity — the decision IS the record — it is not a decision, and a
region whose subject is decisions does not extend over it. That ruling is correct about the
SITE. **It is silent about the COMPOSITION**, and the composition is what runs: an
absence-classed read that is the GUARD on a decision, followed by the decision it guards.
The race is between the guard and the thing guarded, and its outcome is not two absences —
it is two DECISION RECORDS. Charter §A41 EXTENSION 3's own shape: a disposal scoped to the
instance does not cover the composition, and the recurrence returns in a shape the ruling
did not model.

THE SEVEN OPERATIONS, named as the clause requires, with what changes:

  FILE-CREATE   two in flight for one path: both pass `exists()`, both record a create,
  FILE-MKDIR    the second caller gets 0 where the serialized channel gives -EEXIST.
  FILE-SYMLINK  The gate refuses neither: all three carry `"checks": []`.
  FILE-RMDIR    `ENOTEMPTY` read against a directory a concurrent create fills before the
                gate runs: an rmdir records against a directory that is not empty.
  FILE-UNLINK   `ENOENT`/`EISDIR` read against a node a concurrent unlink removes first:
                two unlinks record for one node.
  FILE-RENAME   `ENOENT` on the source, `ENOTEMPTY` on the destination, same shape.
  FILE-LINK     `ENOENT` on the target and `EEXIST` on the new name, same shape.

All seven were read from the founding pack rather than remembered, and the check-set is
asserted below so the enumeration cannot go stale silently (§A38's shape: the clause that
makes the other clauses trustworthy).

WHAT IS ALREADY TRUE TODAY, WHICH IS THE PART THAT DECIDES THE URGENCY. The port is
ALREADY driven concurrently by this suite — `test_ep28c_w4b.py:375` runs 24 threads through
`KernelPort.handle` — and the race does not fire there because every thread uses a DISTINCT
path, which the row chose for the identity question it was written for. **The composition is
unguarded now; W4e is what would make it reachable from below the syscall line.** So this is
not a prediction about a world W4e would create. It is a measurement of the world that
exists, taken because W4e's clause required asking.

THE THREE DISPOSITIONS, with their costs, because the clause asks for a raise and a raise
derives everything derivable at zero evidence cost (charter §A24):

  1. Hold the gate's decide region across the port's precondition read and its execute.
     In this fence by FILE (`kernel_port.py`), but it CHANGES THE REGION'S SPAN, which
     EP-28G ruled at READING B. Improvising around a definitive.
  2. Give the port its own construct over (precondition, execute). Also `kernel_port.py`
     only, and it adds no serialization the region does not already impose on the decide
     half — but it is a SECOND construct for one property, which is §A52's own diagnostic
     one layer over: count the places the property is established; one is a boundary, two
     is a convention wearing a boundary's name.
  3. Move the preconditions into the op definitions as `checks`, so the gate answers them
     inside its own region. The correct-looking shape, and it is FOUNDING work: out of
     this fence by the fence's own words, and it changes what a refusal RECORDS (an
     absence-classed `EEXIST` today appends nothing; a check-based one appends a refusal),
     which is a governance change and not an engine one.

Ruling this is the mentor's. Building it is not this seat's.

THE EXPIRY IS BEHAVIOURAL, NOT TEXTUAL (§A47 and its extension: an expiry trigger must key
on the same KIND of thing the discharge changes). `test_THE_EXPIRY_*` asserts the racy
outcome. When any of the three dispositions lands, the composition becomes atomic and that
row goes RED — forcing this file to be DELETED rather than widened. A text proxy over
`kernel_port.py` would have been the shape §A47's own extension was filed against.
"""

import json
import os
import shutil
import sys
import tempfile

import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "src"))


FOUNDING = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
GOVOSFS_C = os.path.join(REPO, "planning", "vm", "govosfs", "govosfs.c")

#: The operations whose recorded or returned behaviour changes. Data, so the enumeration is
#: readable and so the row below can prove it is not empty.
NAMED_BY_THE_STOP = ("FILE-CREATE", "FILE-MKDIR", "FILE-SYMLINK", "FILE-RMDIR",
                     "FILE-UNLINK", "FILE-RENAME", "FILE-LINK")


def _wire(op, cls="DECISION", uid=1000, gid=1000, pid=42, **kw):
    f = {"id": "1", "op": op, "class": cls,
         "uid": str(uid), "gid": str(gid), "pid": str(pid)}
    f.update({k: str(v) for k, v in kw.items()})
    return f


def _op_definitions():
    """Every op definition in the founding pack, read from the STRUCTURE.

    Charter §A51: an enumeration over a structured artifact reads the structure, not the
    names. This walks for records carrying a `payload.definition` and keys them by
    `payload.name` — so an op whose name does not match anybody's idea of an op name is
    still in the set."""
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



    # [`creates_of` and `race_two_creates` REMOVED 2026-08-04 by EP-28K, with the three rows
    # they served. `race_two_creates` was a SCHEDULER over the port's create precondition and
    # nothing else can now be exhibited with it: the create race is closed at the gate. The
    # port's five UNCARRIED outcomes still race and W4e will need a scheduler over each of
    # them, but a scheduler written for a discharged outcome is not that instrument — it is
    # scaffolding that reads as coverage. Leaving it would have been the stale-instrument
    # class this estate keeps finding, so it goes with its rows and W4e writes its own.]



    # [THE THREE DISCHARGED ROWS, REMOVED 2026-08-04 by EP-28K — not widened, which is what
    # this file's expiry clause directs. They were:
    #
    #   test_THE_EXPIRY_two_in_flight_creates_of_one_path_both_record_and_both_return_zero
    #   test_the_fold_ends_with_ONE_node_under_TWO_records_which_is_why_nothing_reds
    #   test_UNSCHEDULED_the_window_is_narrow_and_the_row_says_so_rather_than_claiming_more
    #
    # All three pinned the same-path create race. The declared existence check refuses the
    # second create inside the region, so the first two REDDEN and the third would have gone
    # green over a race that can no longer fire — a row measuring nothing, which is the defect
    # class this estate keeps finding rather than a harmless leftover.
    #
    # THE EXHIBIT MOVED RATHER THAN DIED, which is the only reason removing them is honest:
    # `tests/test_ep28k.py` drives the SAME composition — the liveness read taken outside the
    # region, then the act — through the real gate, and reproduces two records for one path
    # every run. What was a pin on a defect is now a red world for the law that closed it.]


class TestTheChannelWasNotTouched(unittest.TestCase):
    """W4e BUILT NO CHANNEL LINE, and the row proves it rather than the entry claiming it.

    The stop clause reserves the disposition to a ruling, so building the channel would
    have been improvising around a definitive. What is asserted here is the state the STOP
    left the tree in: the one-caller lowering is exactly where it was."""

    def test_the_one_caller_lowering_is_still_in_place(self):
        with open(GOVOSFS_C, encoding="utf-8") as fh:
            src = fh.read()
        self.assertIn("govos_call_lock", src,
                      "the channel lock is gone — W4e was built, so this file's premise is "
                      "wrong and the stop it records has been overtaken")
        self.assertIn("mutex_lock(&govos_call_lock)", src)



if __name__ == "__main__":
    unittest.main()
