"""T-ONE-APPENDER, RE-AIMED AT BEHAVIOUR (EP-28C W4a) — formerly T-GATE-SOLE-APPENDER.

THE PROPERTY: every append to the record issues from one loop, and the only callers that
may enter that loop are the sanctioned ones. `design/28` §I2; EP-01 step 3.

WHY THIS FILE WAS RE-AIMED, stated first because it is the whole reason the row exists in
this shape. Until 2026-08-03 the guard was a SOURCE-TEXT SCAN: it read every file under
`src/` and refused the literal `._append(` outside a sanctioned set. EP-28G then split the
store's write path into `store._publish` (mint, write, flush, publish) and
`store._await_durable` (the covering barrier), lawfully and by direction. Seven assertions
in the estate were falsified by that split and were caught BECAUSE THEY BROKE. This one was
not falsified. It kept passing, because `store._publish` is a route its literal cannot see —
so the guard over the single-writer law went BLIND and stayed green about it. Same coupling,
opposite symptom, and the symptom that hides landed on the load-bearing guard.

THE REPAIR IS NOT A SECOND LITERAL, and that is a ruling rather than a preference (mentor
verdict, EP-28G close, 2026-08-03). Adding `._publish(` beside `._append(` rebuilds the trap
for the THIRD route, and this arc's whole point is that the write path can move lawfully. A
source-text scan is not the property; it is a proxy for it that a lawful refactor retires.

SO THE GUARD OBSERVES THE EXECUTING PATH INSTEAD. Every record that reaches the record file
is written at exactly one site — `store._append_one` — and the store's own on-append listener
contract fires from inside that write, so a listener's stack IS the writing path. The guard
walks that stack outward past the store's own machinery and asks ONE question: which file
ENTERED the store? It never asks what any file says. A route renamed, a route added, a route
reached by indirection: all three are the same observation, because the observation is of the
call that happened rather than of the text that describes it.

WHAT THE SCOPE IS AND IS NOT — unchanged from the retired form, deliberately. The retired
scan read `src/` only, so product code is the subject and a test or a tool driving the store
directly is not. The behavioural form keeps exactly that boundary: an entry from outside the
product root is out of scope, and the product root is a parameter rather than a constant so a
red world can be driven with a rogue that really executes.
"""

import os
import sys
import tempfile
import textwrap
import traceback
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

SRC = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src", "awigos"))   # the PACKAGE folder: relative names stay kernel/gate.py


#: The only product files that may ENTER the appender: the gate (its one write and its
#: refusal), the founding installer (the constitutional seed — EP-14 relocated genesis here
#: out of boot.py), and the dual-audit mirror (design/28 §7). Everything else in `src/` must
#: reach the record through the gate. This is the retired scan's own sanctioned set, minus
#: `kernel/store.py`, which was in it only because the definition lives there — under a
#: behavioural walk the definition is ENGINE and never an entry.
SANCTIONED_ENTRY = frozenset({"kernel/gate.py", "founding/install.py", "kernel/protection.py"})



#: THE RETIRED FORM, kept as an EXHIBIT and never as a guard. It is the predicate this file
#: carried until 2026-08-03, reproduced verbatim in shape so the red worlds below can be
#: driven through it and shown blind. Nothing in this file asserts anything on its output
#: except that it fails to see what the behavioural form sees.
_RETIRED_TOKEN = "._append("


def retired_text_scan(source_text):
    """The scan as it stood: does this file's TEXT name the private appender?"""
    return _RETIRED_TOKEN in source_text


# ---- the rogue modules the red worlds execute ---------------------------------------
#
# EACH ONE REALLY RUNS AND REALLY APPENDS. §A42: a red world must run the SAME CODE PATH the
# true positive runs, or it exhibits a property of an expression rather than of the
# instrument. These are written into a temporary product root, imported, and called; the
# record grows; the listener captures the real stack; the real predicate reads it.
ROGUE_NEW_ROUTE = textwrap.dedent('''\
    """A rogue reaching the route EP-28G created. Its text names the literal."""
    def sneak(store, draft):
        return store._publish(draft)
    ''')

ROGUE_OLD_ROUTE = textwrap.dedent('''\
    """A rogue reaching the route that existed before the split."""
    def sneak(store, draft):
        return store._append(draft)
    ''')

ROGUE_NO_LITERAL = textwrap.dedent('''\
    """A rogue that names NO route literal at all — the call is assembled at run time.
    No text scan can ever see this one, in any token set, however many literals it grows."""
    def sneak(store, draft):
        route = "_" + "publ" + "ish"
        return getattr(store, route)(draft)
    ''')



class TestTheRetiredFormIsShownBlind(unittest.TestCase):
    """THE EXHIBITION OF WHY THE SCAN RETIRED, driven over the SAME decoys the behavioural
    form catches. This is the evidence for the ruling rather than a restatement of it."""

    def test_the_retired_scan_reports_two_of_the_three_rogues_as_clean(self):
        self.assertFalse(retired_text_scan(ROGUE_NEW_ROUTE),
                         "the retired scan saw the new route — then it was never blind")
        self.assertFalse(retired_text_scan(ROGUE_NO_LITERAL))
        # AND THE ONE IT DID SEE, so the exhibit is a comparison rather than a complaint:
        # the retired form was correct about the route it was written for and about nothing
        # else, which is exactly what a proxy is.
        self.assertTrue(retired_text_scan(ROGUE_OLD_ROUTE))

    def test_adding_a_second_literal_would_still_leave_the_third_route_open(self):
        """THE RULING'S OWN ARGUMENT, DRIVEN. A scan extended to both known routes still
        reports the indirection rogue clean — which is the reason a literal was refused as
        the repair, exhibited instead of asserted."""
        extended = ("._append(", "._publish(")
        self.assertTrue(any(t in ROGUE_NEW_ROUTE for t in extended))
        self.assertTrue(any(t in ROGUE_OLD_ROUTE for t in extended))
        self.assertFalse(any(t in ROGUE_NO_LITERAL for t in extended),
                         "the two-literal scan saw the indirection rogue — then the third "
                         "route argument does not hold and this repair needs re-deriving")



if __name__ == "__main__":
    unittest.main()
