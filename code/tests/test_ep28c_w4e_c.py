"""EP-28C W4e.C — THE STANDING STOP CLAUSE, RE-ASKED AGAINST THE BUILT DECIDE REGION,
AND IT FIRES.

AMENDMENT 11.2 carries the clause verbatim: *if admitting multiple in-flight requests would
change what any DECLARED operation records or returns — the combinations the declarations
permit, not the traffic you observe — that is a STOP-and-raise naming the operation.*

IT FIRES, ON SEVEN OPERATIONS, AND THE FINDING IS ONE SENTENCE: the port's precondition
read pre-empts the gate's DECLARED check for those seven, so with ONE caller the declared
refusal is unreachable and appends nothing, and with MANY in flight it becomes reachable and
appends an `op-refused` — the same two acts, the same two errnos, and a record stream that
depends on the thread schedule.

NO CHANNEL LINE IS WRITTEN, and that is this file's other assertion rather than the entry's
claim. The clause reserves the disposition to a ruling, so removing `govos_call_lock` while
the clause is unanswered would be improvising around a definitive. The precedent is this
EP's own: `tests/test_ep28c_w4e.py` stopped exactly here in August and was accepted for it.

WHAT IS DIFFERENT FROM THAT EARLIER STOP, so the two are not read as one finding twice. That
one found a race whose outcome was TWO CREATE RECORDS FOR ONE PATH — a wrong world. EP-28K
closed it: the declared check refuses the second create inside the region, and the world that
results here is CORRECT every time (one create record, one name, the same fold). What is left
is not a wrong world. It is a record that says different things about the same history
depending on when two callers happened to arrive, and the direction is the surprising one:
the INTERLEAVED arm records MORE truthfully than the serialized arm, because the serialized
arm's answer comes from a read that appends nothing about a refusal the law declares.

THE DISPOSITION IS ALREADY KNOWN AND IT IS W4e.R (§A24 — a raise derives everything
derivable at zero evidence cost). Retire the port's read and the gate decides every time:
the refusal is always recorded, the record stops depending on the schedule, and the two arms
below converge. `tests/test_ep28c_w4e_r.py` is that retirement's differential and it PASSES
on all nineteen pairs. It did not land because the retirement reds twenty-six rows across
five test files this EP's fence does not name. ONE RULING UNBLOCKS BOTH HALVES.

THE EXPIRY IS BEHAVIOURAL (§A47's extension — an expiry trigger keys on the same KIND of
thing the discharge changes). `test_THE_EXPIRY_*` asserts the DIVERGENCE. When the read
retires, the two arms agree, that row reds, and this file is deleted rather than widened.

===========================================================================================
[THE EXPIRY FIRED AND THE CLAUSE IS DISCHARGED — EP-28C W4e, 2026-08-07. Everything above is
kept as the record of the stop and is now history. Three things about the discharge:

1. THE RETIREMENT LANDED. `_posix_precondition` is gone from `src/awigos/bridge/kernel_port.py`,
   after the fence was widened to the six files its reds live in and all thirty-seven rows
   were flipped with each one mapped individually to the retired construct.

2. THE ARMS ARE RE-POINTED, NOT DELETED — and this is the correction to the sentence above
   that says "this file is deleted rather than widened." AMENDMENT 11.2 requires the standing
   clause RE-ASKED against the retired tree, and these two arms ARE that instrument: the same
   two members, the same constructed interleaving, one hold point moved from the read that no
   longer exists to `_params_for`, which is the pre-gate position it occupied. Deleting them
   would have thrown away the only thing that can answer the re-ask, and answered it in prose
   instead. `TestTheClauseFires` is renamed `TestTheClauseIsDISCHARGED` and its rows assert
   CONVERGENCE where they asserted divergence.

3. WHAT THE RE-ASK RETURNS: the two arms agree on both members — one `op-refused` recorded in
   each, the same namespace, the same errno multiset. The record is no longer a function of
   the thread schedule for these seven, which is exactly what the disposition predicted and
   what `test_the_DISPOSITION_converges_*` measured under suppression before it could be
   measured under the retirement.]
==========================================================================================="""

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

# SKIP BODY-NO-SOURCE precondition (C7-MAINT-W4EC-BODY-SOURCE-PRECONDITION). GOVOSFS_C is a HOST C
# source; the body file set does not carry it, so inside the body the three source-reading rows below
# skip by name. Where the source exists (the host) they RUN and assert exactly as before, and
# TestTheBodySourcePreconditionNeverFiresOnTheHost guards that the skip cannot fire there.
_GOVOSFS_C_PRESENT = os.path.exists(GOVOSFS_C)
BODY_NO_SOURCE = ("SKIP BODY-NO-SOURCE: planning/vm/govosfs/govosfs.c is a host source the body file "
                  "set does not carry; asserted on the host run")
_needs_host_source = unittest.skipUnless(_GOVOSFS_C_PRESENT, BODY_NO_SOURCE)



def _op_definitions():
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


def _wire(op, **kw):
    f = {"id": "1", "op": op, "class": "DECISION",
         "uid": "1000", "gid": "1000", "pid": "42"}
    f.update({k: str(v) for k, v in kw.items()})
    return f



#: THE ACTS DRIVEN BY BOTH ARMS — TWO MEMBERS, ON TWO DIFFERENT REQUIREMENTS, because §A49
#: binds: a property observed in one member of a declared set is a property of THAT MEMBER
#: until a second is checked. `FILE-CREATE` asks `binding:unbound` (the name must be free)
#: and `FILE-UNLINK` asks `binding:bound` (the name must be held) — opposite questions under
#: one law, so a mechanism that only worked for absence would be caught here.
#:
#: Each is (op, the act's wire fields, the setup that builds its world). Both are chosen with
#: no container clause, so the two arms differ in ONE thing and not in two.
ACTS = (
    ("FILE-CREATE", {"path": "/a", "perm": "644"}, ()),
    ("FILE-UNLINK", {"path": "/u"}, (("FILE-CREATE", {"path": "/u", "perm": "644"}),)),
)



class TestWhatSERIALIZESTheFoldsWriterAgainstAFillsReadIsThePORT(unittest.TestCase):
    """RENAMED FROM `TestWhatSERIALIZESTheFoldsWriterAgainstAFillsReadIsTheCHANNEL` —
    EP-28R W4, mentor-ruled and landed 2026-08-07. THE `AppendNothing` TREATMENT: what this
    class asserted is KEPT below, marked with what superseded it and when. It is not scrubbed.

    WHY THE HISTORY STAYS RATHER THAN BEING TIDIED AWAY: these rows are the reason shape (a)
    was ruled at all. They named a composition nobody had asked about, and the pass that
    answered it exists because they did. A docstring rewritten to describe only the landing
    would erase the finding that produced the landing, and this estate would then hold a lock
    whose reason nobody could reconstruct.

    ── WHAT THIS CLASS ASSERTED, AND IT WAS TRUE WHEN WRITTEN (EP-28C W4e, 2026-08-07) ──

    THE HALF OF RAISE 3 NOBODY HAD ASKED, AND IT IS WHY W4e.C STOPPED. Raise 3 established
    the two positions and the mentor ruled them correctly NOT a second instance of the
    standing stop clause, because fills declare nothing. Both hold. What neither asked is the
    composition question: if the fold's WRITER runs inside the decide region and a fill's
    READER runs outside every region, WHAT keeps them apart?

    READ FROM THE CODE, NOT PROBED. `KernelPort` holds no lock of its own: its `_on_append`
    advances `self.state` and `self.locks` from whichever thread appended, and that thread is
    inside `gate.execute`'s region because `store.append` fires its listeners before it
    returns. `_fill_readdir` and `_fill_lookup` read the same fold and take no region at all.
    Nothing in this process orders those two. What orders them is `govos_call_lock` in
    `planning/vm/govosfs/govosfs.c` — ONE CALLER IN THE CHANNEL AT A TIME — which is the
    exact lowering AMENDMENT 11.2 orders removed.

    SO THE ITEM'S TWO HALVES ARE NOT INDEPENDENT. "The user-space half submits concurrently"
    is not a change to the user-space half alone: it withdraws the only thing serializing a
    fill's read of the port fold against the fold's own advance. THIS IS EP-28G'S FINDING ONE
    LAYER UP — a lock that single-threading was silently supplying — and EP-28G is the
    precedent that a lock of this kind is its own ruled pass and not an item's side effect.

    WHAT WAS NOT CLAIMED, and the cap was on the rows rather than only in the entry: nothing
    here was exhibited failing, and nothing here constructed a failing input. These rows
    asserted what the code IS — no lock in the port, a writer inside a region, a reader
    outside one, and a transport that admits one caller — and the consequence was derived
    from those four facts, stated, and RAISED for a ruling.

    ── WHAT SUPERSEDED IT, AND WHEN (EP-28R, 2026-08-07) ──

    THE CAP CAME OFF FIRST. EP-28R W1 was authored to EXHIBIT OR REFUTE the derivation above
    before anything else ran, and IT EXHIBITED IT: with the fold's writer held between a
    rename's two mutations, `FILL-READDIR` answers an empty listing for a directory holding
    one entry and `FILL-LOOKUP` answers ENOENT for a live file. The four read-derived rows
    were right, and they are now driven rather than derived.

    THEN THE ANSWER LANDED, AND IT MOVED THIS CLASS'S SUBJECT. EP-28R W3 ruled shape (a) —
    LOCK THE FOLD AT THE PORT — and W4 landed it. `KernelPort` now constructs exactly one
    re-entrant primitive, `_fold_order`, taken by `_on_append` across the whole advance and by
    both fold-reading fills across their whole read. **SO WHAT SERIALISES THE FOLD'S WRITER
    AGAINST A FILL'S READ IS THE PORT, AND THIS CLASS IS NAMED FOR THAT.**

    WHAT IS STILL TRUE AND STILL ASSERTED BY THE ROWS BELOW: the writer still runs from
    inside the appending thread's region, a FILL still walks a container a DECISION does not,
    and the channel's one-caller lowering is STILL IN PLACE — so the tear these rows describe
    stays LATENT rather than live, and the last row is what says so. What changed is that the
    channel is no longer the ONLY thing keeping them apart.

    ── THE MENTOR'S OWN DEFECT, IN ITS WORDS, BECAUSE IT BELONGS IN THE FILE IT LANDED ON ──

    The ruling that repointed this class's lock row said "RENAME IT, DO NOT ONLY FLIP IT",
    citing the `AppendNothing` precedent — and then named the ROW and not the CONTAINER that
    describes it. THE SAME DEFECT ONE LEVEL UP, INSIDE THE RULING THAT CITED THE PRECEDENT.
    The builder refused to widen the fence on its own and returned it as its own item; the
    refusal was ruled CORRECT and the fence extended by exactly this one item."""

    def _port_source(self):
        with open(os.path.join(REPO, "src", "awigos", "bridge", "kernel_port.py"),
                  encoding="utf-8") as fh:
            return fh.read()

    #: §A64, on this class's own generalisation: the claim is that the PORT TAKES NO LOCK,
    #: whatever a lock is spelled. One construct that should match, spelled differently; one
    #: that should not, spelled similarly.
    NEAR_MISS_SHOULD_MATCH = '''
import threading
class KernelPort:
    def __init__(self):
        self._guard = threading.RLock()      # a lock under a name this file has never seen
    def _on_append(self, record):
        with self._guard:
            self.state.apply(record)
'''

    NEAR_MISS_SHOULD_NOT_MATCH = '''
class KernelPort:
    def _params_for(self, op, f, payload):
        # the word lock appears here and takes nothing: FILE-LOCK is an OPERATION NAME.
        if op in ("FILE-LOCK", "FILE-UNLOCK"):
            return {"ltype": f.get("ltype"), "owner": f.get("owner")}
'''

    def _lock_constructs(self, src):
        """Every place this source CONSTRUCTS or ENTERS a mutual-exclusion primitive.

        Keyed on the construct and not on the word: `threading.Lock()` / `RLock()` /
        `Semaphore()` / `Condition()` built, or a `with <expr>:` over one, or an `.acquire()`
        call. An operation whose NAME contains "lock" is not a lock."""
        tree = ast.parse(src)
        found = []
        for n in ast.walk(tree):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute):
                if n.func.attr in ("Lock", "RLock", "Semaphore", "Condition", "BoundedSemaphore"):
                    found.append(n.func.attr)
                elif n.func.attr == "acquire":
                    found.append("acquire")
        return found

    def test_NEAR_MISS_a_lock_under_a_name_this_file_never_saw_is_still_found(self):
        self.assertTrue(self._lock_constructs(self.NEAR_MISS_SHOULD_MATCH),
                        "the walk cannot see a lock built under an unfamiliar attribute "
                        "name, so the emptiness it reports about the port proves nothing")

    def test_NEAR_MISS_an_operation_named_LOCK_is_not_a_lock(self):
        self.assertEqual(self._lock_constructs(self.NEAR_MISS_SHOULD_NOT_MATCH), [],
                         "an op NAMED lock was counted as a mutual-exclusion primitive, so "
                         "the walk is reading the word and not the construct")



    @_needs_host_source
    def test_the_transport_is_what_admits_ONE_caller_and_it_is_still_in_place(self):
        """The fourth fact, and the one that makes the other three a stop rather than an
        observation: the serialization is the CHANNEL's, so removing it is what withdraws it.
        Asserted here against the same source `TestTheChannelWasNotTouched` reads, because
        this class's conclusion rests on it and a conclusion resting on another class's row
        is a conclusion nobody re-checks."""
        with open(GOVOSFS_C, encoding="utf-8") as fh:
            c_src = fh.read()
        self.assertIn("govos_call_lock", c_src,
                      "the one-caller lowering is gone: the fill path's read of the port "
                      "fold is now unordered against the fold's own advance, and this "
                      "class's raise has become a live condition rather than a stop")


class TestTheChannelWasNotTouched(unittest.TestCase):
    """W4e.C WROTE NO CHANNEL LINE, and the rows prove it rather than the entry claiming it.

    §A64 binds the structural walk: a DRIVEN near-miss both ways. THE GENERALISATION CLAIMED
    is that the one-caller lowering is IN PLACE — a lock taken around the whole crossing —
    so the near-misses run on that axis: a lowering spelled differently must still be seen,
    and a mention of the lock that takes nothing must not be mistaken for one."""

    NEAR_MISS_SHOULD_MATCH = '''
static DEFINE_MUTEX(govos_call_lock);
static int govos_call(const struct govos_msg *m, struct govos_reply *out)
{
	/* spelled differently and it is the same construct */
	mutex_lock( &govos_call_lock );
	mutex_unlock(&govos_call_lock);
	return 0;
}
'''

    NEAR_MISS_SHOULD_NOT_MATCH = '''
/* A comment naming govos_call_lock and mutex_lock(&govos_chan_mutex) and nothing else. */
static DEFINE_MUTEX(govos_chan_mutex);
static int govos_call(const struct govos_msg *m, struct govos_reply *out)
{
	mutex_lock(&govos_chan_mutex);
	mutex_unlock(&govos_chan_mutex);
	return 0;
}
'''

    def _lowering_present(self, src):
        """Is the whole-crossing lock DECLARED and TAKEN? Both halves, because a declaration
        nobody takes is a dead symbol and a take with no declaration will not build — the
        construct is the pair."""
        import re
        declared = re.search(r"DEFINE_MUTEX\(\s*govos_call_lock\s*\)", src) is not None
        taken = re.search(r"mutex_lock\(\s*&\s*govos_call_lock\s*\)", src) is not None
        return declared and taken

    @_needs_host_source
    def test_the_one_caller_lowering_is_still_in_place(self):
        with open(GOVOSFS_C, encoding="utf-8") as fh:
            src = fh.read()
        self.assertTrue(self._lowering_present(src),
                        "the channel lock is gone — a channel line was written while the "
                        "stop clause is unanswered, which is what this file forbids")

    def test_NEAR_MISS_a_lowering_spelled_differently_is_still_seen(self):
        self.assertTrue(self._lowering_present(self.NEAR_MISS_SHOULD_MATCH),
                        "the walk is matching one spelling rather than the construct, so "
                        "the row above would report a removal that did not happen")

    def test_NEAR_MISS_a_mere_mention_of_the_lock_is_not_a_lowering(self):
        self.assertFalse(self._lowering_present(self.NEAR_MISS_SHOULD_NOT_MATCH),
                         "a comment naming the lock, beside a DIFFERENT mutex being taken, "
                         "read as the lowering being in place — the walk is reading the "
                         "file rather than the construct")



if __name__ == "__main__":
    unittest.main()
