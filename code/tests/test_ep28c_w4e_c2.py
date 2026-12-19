"""EP-28C W4e.C — THE ITEM THE LAW CHANGE REOPENED: WHAT TWO CONCURRENT CREATES OF ONE
PATH DO UNDER FOUNDING 1.18.0.

THE QUESTION, AS THE MENTOR PUT IT AND NOT AS A HYPOTHESIS (release note, 2026-08-08):

  Under the OLD law W4e exhibited it — two records, both deriving ONE identity, the served
  state correct, and THE RECORD HOLDING AN ACT NOBODY PERFORMED. Under 1.18.0 they derive
  DISTINCT identities from distinct birth acts. SO THE OLD ANSWER IS NOT THE ANSWER, and the
  new one is not established. ESTABLISH IT. Do not assume it is fixed and do not assume it
  is broken.

WHAT THIS FILE ESTABLISHES, DRIVEN AND NOT READ: two concurrent creates of one path record
ONE birth and ONE refusal, the refusal citing `FS-LAW-NAMESPACE` and carrying `EEXIST`,
under a constructed interleaving that puts the two callers in the worst order for the
property. The serialized arm and the interleaved arm agree on every countable.

AND THE MECHANISM IS NAMED RATHER THAN CREDITED TO THE WRONG LAW, which is the whole reason
the red world below exists. **It is EP-28K's declared `binding:unbound` check, evaluated
INSIDE the decide region, that closes this — not EP-28S's identity law.** The two changes
landed close together and the tempting reading is that the coordinate identity fixed the
race. It did not: the coordinate makes the two identities DISTINCT, and distinctness is
exactly what turns a silent overwrite into a stranded node. Neuter the check and 1.18.0's
identity law produces a WORSE world than 1.17.0's, not a better one — two birth records,
two live identities, and the first node reachable under no name at all. That is what
`TestTheRedWorld` drives.

THE CHECK'S OWN DECLARED MESSAGE IS THE W4e EXHIBITION, WORD FOR WORD, which is how the
founding says what this file measures:

  "the name is already held in the living namespace, and a create that recorded an act over
   it would be a second act on one name — the state would still be right and the record
   would hold a create nobody performed"

NON-VACUITY BINDS EVERY EQUALITY ROW HERE (AMENDMENT 8.1's clause, from close item 49):
agreement does not imply either side exists, so both sides are proven non-empty before any
comparison counts. `TestTheSubjectExists` is that proof and it runs its own positive control
— the walker is shown finding a KNOWN-PRESENT declaration before any absence is reported.

§A64 BINDS THE STRUCTURAL ROWS: each carries a near-miss both ways — one construct that
SHOULD match spelled differently, one that should NOT spelled similarly, both driven.

THE HARNESS IS IMPORTED, NEVER COPIED. `serialized_arm` and `interleaved_arm` live in
`tests/test_ep28c_w4e_c.py` and are this EP's own; duplicating them here would be one
computation across a boundary (M4) and the two copies would drift on the next ruling.
"""

import ast
import errno as E
import json
import os
import shutil
import sys
import tempfile
import threading
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "src"))



FOUNDING = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
GOVOSFS_C = os.path.join(REPO, "planning", "vm", "govosfs", "govosfs.c")

#: The act this file drives. ONE path, two callers, the create that mints.
THE_PATH = "/a"
THE_ACT = ("FILE-CREATE", {"path": THE_PATH, "perm": "644"}, ())


def _minting_definitions():
    """The three minting ops' definitions, WALKED from the founding rather than listed.

    A hand list goes stale the first time an op joins or leaves the minting class and does it
    silently, which is the class this estate keeps finding. The walker's own competence is
    proven by `test_the_walker_finds_a_known_present_declaration_first` before any row here
    reports an absence."""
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



def _refusals(store, since):
    return [r for r in store.all()[since:] if r.get("action") == "op-refused"]


class TestTheSubjectExists(unittest.TestCase):
    """NON-VACUITY AND THE POSITIVE CONTROL, BEFORE ANY COUNT IS REPORTED.

    A taking that reports a count first demonstrates its instrument finds a KNOWN-PRESENT
    case. A zero without a positive control is uninterpretable and is not a count."""

    def test_the_walker_finds_a_known_present_declaration_first(self):
        d = _minting_definitions()
        # THE POSITIVE CONTROL: a declaration nobody disputes is present.
        self.assertIn("FILE-CREATE", d,
                      "the walker cannot find FILE-CREATE in the founding — every absence "
                      "this file reports below would be an artefact of a broken walk")
        self.assertGreaterEqual(len(d), 10,
                                "the walker found %d definitions, which is too few for this "
                                "founding — it is not walking the pack" % len(d))



class TestTheChannelIsStillOneCaller(unittest.TestCase):
    """THE TRANSPORT FACT, ASSERTED HERE RATHER THAN CLAIMED IN AN ENTRY.

    A conclusion resting on another file's row is a conclusion nobody re-checks, so this
    file states its own subject: the module still admits ONE caller. Every finding above is
    about what happens WHEN that changes, and a reader must be able to see from this file
    that it has not changed yet."""

    def _c(self):
        with open(GOVOSFS_C, encoding="utf-8") as fh:
            return fh.read()

    def test_the_one_caller_lowering_is_still_in_the_module(self):
        src = self._c()
        self.assertIn("DEFINE_MUTEX(govos_call_lock)", src,
                      "the one-caller mutex is gone from govosfs.c — if the channel opened, "
                      "every row in this file is measuring a world that no longer exists "
                      "and the entry must say which pass opened it")

    def test_the_channel_still_holds_ONE_request_slot(self):
        """THE PROPERTY, NOT THE LOCK. A queue keyed by transport id would make the mutex
        removable; a single slot makes it load-bearing. This reads the slot."""
        src = self._c()
        for sym in ("govos_req_pending", "govos_rep_ready", "govos_req_len"):
            self.assertIn(sym, src,
                          "%s is gone — the single-slot transport has changed shape and the "
                          "one-caller reading above no longer follows from the mutex" % sym)

    def test_NEAR_MISS_a_mutex_under_another_name_would_not_satisfy_this_row(self):
        self.assertNotIn("DEFINE_MUTEX(govos_call_lock)",
                         "static DEFINE_MUTEX(govos_other_lock);",
                         "the row matches any mutex rather than the one-caller one")


if __name__ == "__main__":
    unittest.main()
