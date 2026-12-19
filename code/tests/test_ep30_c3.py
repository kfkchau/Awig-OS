# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: systems-architecture ·
# Vocabulary is OS-architecture per OS textbooks and the seL4/gVisor literature.
# NON-GOAL: no offensive capability of any kind. Full declaration: SCOPE-STATEMENT.md.
"""EP-30-C3 — HANDING OVER AN OPEN FILE BECOMES AN ACT BETWEEN ENTITIES, RECORDED.

Every row of the plan's §3 and every red world of its §4, each declaring its KIND in its own
docstring (DRIVEN / INSPECTED / ABSENCE), because C0's close found three rows whose text never
said what kind of row they were and every later hand had to re-derive it.

THE RED FACT THIS PASS CURES, stated so a later reader can falsify the claim of cure: the
custody plane held FIFTEEN `FILE-*` actions plus two lock actions, and NOT ONE OF THEM WAS A
TRANSFER BETWEEN PARTIES. The module says what its vocabulary is for in its own comment — the
namespace fold answers what a file IS, the lock fold answers who holds exclusivity over part of
one — and neither can say who holds a handle now. A handover was expressible only as an
attribute mutation on the file, which makes a relation between two parties look like a property
of a third thing that is not a party to it.

WHAT THE FOLD ANSWERS, and it is the thing most likely to be read too widely: WHO HOLDS THIS
HANDLE NOW, for a handle some record has HANDED OVER. A handle opened and never transferred has
no transfer record and the fold says None, which is an answer and not a failure. `FILE-OPEN`
declares no entity, so the opener is not knowable from the record at all — a REAL GAP, RAISED at
this unit's close rather than papered over by inventing a holder here.
"""

import hashlib
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import era_pin                                                   # noqa: E402  (the era-pin home, EP-28Z)

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK_PATH = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")

#: The world's fixed cast. Named once because four rows share it and a literal repeated at four
#: sites is four places for a typo to become a passing row about the wrong subject.
GIVER, TAKER = "E1", "E2"
DEVICE, DRIVER = "virtio1", "virtio-blk"
HANDLE = "/handed-over.txt"

#: `FILE-OPEN` and `FILE-XATTR-SET` declare `provenance_param` in its MANDATORY string form —
#: not FILE-CREATE's `{"param": ..., "when_absent": "default"}` — so they REFUSE a call that
#: supplies none. DRIVEN before this file was written rather than read off a definition: the
#: first draft omitted it and both acts refused with AR-2.
#:
#: THE TRANSFER OP DELIBERATELY DECLARES NO `provenance_param`, and that is a derivation rather
#: than an omission. Provenance answers WHO ACTED as evidence the port asserted; this act names
#: BOTH PARTIES IN ITS OWN PAYLOAD, which is the whole content of its law. A provenance
#: parameter here would add a third, weaker answer to a question the record already answers
#: exactly — the minimality gate refuses it.
PROV = {"asserted_by": "uid:1000", "source": "kernel-port", "could_read": [], "uid": 1000}


def _pack():
    with open(PACK_PATH, encoding="utf-8") as fh:
        return json.load(fh)


def transfer_definition():
    """FILE-CUSTODY-TRANSFER's definition, read out of the founding pack ITSELF.

    Read from the pack rather than from the live registry for the reason EP-30-C1's own reader
    states: the INSPECTED rows are claims about THE LAW AS WRITTEN, and a registry read would
    pass on a definition the pack does not carry."""
    for step in _pack()["steps"]:
        for record in step.get("records", []):
            payload = record.get("payload")
            if isinstance(payload, dict) and payload.get("name") == "FILE-CUSTODY-TRANSFER":
                return payload["definition"]
    raise AssertionError("FILE-CUSTODY-TRANSFER carries no definition in the founding pack")


def founding_version():
    return _pack()["founding_version"]


def sweep(needle):
    """A1's ONE query shape, used for EVERY needle including the controls.

    ONE SHAPE FOR ABSENCE AND CONTROL ALIKE IS THE WHOLE POINT (`:1706`). If the query is
    mis-built, the CONTROL reads zero and the row fails loudly — instead of the absence reading
    zero and the row passing quietly, which is what a mis-built query looks like when the
    controls run through a different code path.

    POPULATION, DECLARED RATHER THAN APPLIED SILENTLY (`:1816`): `src/` and `tests/`,
    recursive, ARCHIVES EXCLUDED BY PATH. Archives are frozen estate-wide and a needle found in
    one would be a fact about history, not about the tree this unit changed.

    CASE-BLIND, because a zero from a case-sensitive needle is not an absence (`:1863`).

    UNIT OF COUNT: MATCHING LINES, reported PER FILE.

    IT RETURNS FILES AND NOT A TOTAL, AND THAT IS THE WHOLE REASON THIS ROW IS SOUND. A file
    that asserts a needle's absence CONTAINS THAT NEEDLE — in the assertion, and in the prose
    saying what is absent. `tests/` is inside the population, so a total would count this file's
    own text and the row would go red on itself. THE ANSWER IS NOT TO EXCLUDE THIS FILE QUIETLY:
    a self-serving exclusion applied inside the query is exactly the shape that makes an
    absence unfalsifiable. The answer is to report per file, so the row can assert the honest
    claim — *no file except this one* — and a reader can see the exception being made."""
    hits = {}
    for root in ("src", "tests"):
        for dirpath, dirnames, filenames in os.walk(os.path.join(REPO, root)):
            dirnames[:] = [d for d in dirnames if d not in ("archive", "__pycache__")]
            for name in filenames:
                path = os.path.join(dirpath, name)
                n = 0
                try:
                    with open(path, encoding="utf-8", errors="ignore") as fh:
                        for line in fh:
                            if needle.lower() in line.lower():
                                n += 1
                except OSError:
                    continue
                if n:
                    hits[os.path.relpath(path, REPO)] = n
    return hits


#: THIS FILE'S OWN PATH INSIDE THE POPULATION. Named once, used by every row that asserts an
#: absence, so the one exception every such row must make is made in ONE place and is visible.
SELF = os.path.relpath(os.path.abspath(__file__), REPO)


def elsewhere(needle):
    """The sweep's hits EXCLUDING this file — the population an absence claim is really about."""
    return {path: n for path, n in sweep(needle).items() if path != SELF}


def total(needle):
    return sum(sweep(needle).values())



# =====================================================================================
# A1 — ABSENCE, WITH THE CONTROL THAT PROVES THE QUERY WORKS
# =====================================================================================

class AbsenceAndControlCase(unittest.TestCase):

    def test_a1_the_unix_port_transfer_verb_is_absent_and_the_query_can_find_things(self):
        """A1 — KIND: ABSENCE, carrying its positive control (`:1706`).

        THE SUBJECT IS THE PLAN'S §1 GROUND: `SCM_RIGHTS` reads ZERO across `src/` and `tests/`,
        case-blind. It is STILL zero after this unit builds, and that is not an oversight —
        the architect's scope fence at `:1875` puts the Unix-port `SCM_RIGHTS` shim on the
        conformance harness's own schedule and rules the `08-ipc-comms` rows out of this unit.
        THIS UNIT LANDS THE RECORD-PLANE SEMANTICS; the syscall spelling is a later unit's.

        THE ONE EXCEPTION IS DECLARED AND NOT HIDDEN: this file names the needle, in this
        docstring and in the assertion below, so the claim is *no file EXCEPT THIS ONE*. Made
        visible through `elsewhere()` rather than applied inside the query, because an exclusion
        buried in a matcher is how an absence stops being falsifiable.

        A ZERO PROVES NOTHING WITHOUT A CONTROL, so the same query runs over two needles known
        PRESENT. If the query is mis-built the controls read zero and this row fails — which is
        the direction a check must be able to fail in."""
        self.assertEqual(elsewhere("SCM_RIGHTS"), {},
                         "the Unix-port transfer verb has entered the tree — this unit's scope "
                         "fence (:1875) says it rides the conformance harness's schedule, so a "
                         "non-zero here is a scope question and not a pass")
        # and the exception itself is asserted, so it cannot silently become a blanket skip
        self.assertGreater(total("SCM_RIGHTS"), 0,
                           "this file no longer names the needle it claims is absent — then "
                           "`elsewhere` is excluding nothing and the row above has quietly "
                           "become an unconditional pass")

        for control in ("FILE-CREATE", "FILE-OPEN"):
            self.assertGreater(len(elsewhere(control)), 0,
                               "the control needle %r found NOTHING outside this file, so the "
                               "query is broken and the emptiness above is a fact about the "
                               "query rather than about the tree" % (control,))

    def test_a1_the_sweep_is_case_blind_and_that_is_shown_moving(self):
        """A1's case-blindness, DRIVEN rather than asserted (`:1863`).

        A row that merely called `.lower()` would be a claim about the code. This shows the
        blindness DOING something: the lowercase spelling of a needle written in upper case in
        the tree is found, and it is found in the same numbers."""
        self.assertGreater(total("file-create"), 0,
                           "the lowercase spelling found nothing, so the sweep is not blind to "
                           "case and every absence it reports is unsound")
        self.assertEqual(sweep("file-create"), sweep("FILE-CREATE"))


# =====================================================================================
# A2 — THE FOUNDING MOVES THROUGH ITS OWN FRONT DOOR
# =====================================================================================

class FoundingMovedCase(unittest.TestCase):
    """The §A57 three-row family, plus the law-level rows that make the version row mean
    something. A version row ALONE would go green on an unrelated founding edit."""

    OPENED = (1, 27, 0)          # read from the pack's own key before the first edit

    #: THE COMMIT WHERE THIS UNIT'S MOVE COMPLETED, and it is pinned BY CONTENT rather than by
    #: version number: the pack at this commit is the FIRST to carry 1.28.0, and it is the
    #: commit at which `FILE-CUSTODY-TRANSFER` enters the founding at all — both driven from
    #: the pack's own bytes at the commit and at its parent, never read off a document.
    #: A COMMIT HASH ALONE IS AN ALIAS. `C3_MOVE_PACK_SHA` is what makes it a pin, and the row
    #: below checks it BEFORE reading any version out of it, exactly as tests/test_ep30_c1.py
    #: :310 does. Without that guard this constant names whatever now sits at that hash and the
    #: arithmetic would be about the wrong world while looking green.
    C3_MOVE_COMMIT = "87beceb9d4a85fb1c0386f0892b8be44b19bef62"
    C3_MOVE_PACK_SHA = "958756519be9f3b0c6e2dfc706d372dc026b3552fe5ddc4472017a08da195303"

    def test_a2_the_version_discriminator_moved_by_minor(self):
        """A2 — KIND: DRIVEN. Read from the pack's own key; never carried.

        THE THREE-ROW FAMILY, and each row fails differently on purpose: MAJOR moving is a STOP
        to the owner, MINOR not moving means the pass landed no new surface, and a PATCH left
        standing means the move was spelled as an amendment when it is a new op family. The
        convention is DIGEST-C2_v3's, adopted at EP-19: a new law flipped and a new op family
        bump MINOR.

        [DOCUMENTED FLIP — EP-30-K1R, 2026-08-26, charter §A57 BY FALSIFICATION. CAUSE: RANGE.
        SUBJECT-ERA: HISTORICAL — EP-30-C3's move is FINISHED, and this row's whole subject is
        what THIS UNIT'S PASS did to the founding version.
        CAUSE, DRIVEN AT THE COMPARISON SITE: the row asserts the founding minor is 28 and read
        30. Two different questions were asked of the history and they do not agree, which is
        the finding rather than a detail. WHEN DID TODAY'S VALUE ARRIVE? At `b64defaa`, which is
        EP-30-K2's move — and that answer names the wrong unit. WHAT FIRST FALSIFIED THE ROW?
        `40fddd9c`, EP-30-K1's move, 1.28.0 -> 1.29.0: THE ROW WAS ALREADY FALSE BEFORE K2
        TOUCHED ANYTHING. K2's move deepened a value that was already wrong; it did not falsify
        a true row.
        ASSERTED: the close end read from `founding_version()` — THE LIVE TREE.
        SUPERSEDED: the close end read from the pack at `C3_MOVE_COMMIT`, verified BY DIGEST
        first. A row that declares itself a reading of what THIS pass did, and then reads the
        live tree, is a MOMENT AT ONE END ONLY — its open end silently makes C3's arithmetic a
        claim about every founding move that arrives afterwards, forever. That is not a guard
        that caught something; it is a guard that reds because somebody else moved, which is
        this campaign's open-range family and MAINT-2's class exactly.
        REMAINS TRUE, carrying both its literals unchanged: EP-30-C3 moved the founding by
        exactly one MINOR, 1.27.0 -> 1.28.0, and reset PATCH. The MAJOR stop is unchanged.
        GIVEN UP: nothing this row ever asserted. What it GAINS is invariance to every later
        founding move — the reason this row is EP-30-K1R's and rows 2 and 4 of the same
        population are EP-30-K2R's, per mtr `:2304`: a re-pin may be authored only once, to the
        population that exists after the LAST move, and a repair that reads no later move at
        all cannot be stale on the day it lands.
        THE TECHNIQUE IS tests/test_ep30_c1.py:310-317's, TAKEN WHOLE AND NOT IN HALF. The sha
        guard is not decoration around the pin; it IS the pin. Copying the commit constant
        without it would build something worse than the live read it replaces, because a live
        read at least fails loudly when the world moves.]"""
        self.assertEqual(
            hashlib.sha256(era_pin.blob_at(self.C3_MOVE_COMMIT,
                                           era_pin.PACK_PATH)).hexdigest(),
            self.C3_MOVE_PACK_SHA,
            "the close-era pack is not the bytes EP-30-C3 moved the founding over, so the "
            "commit above is an alias for something else and the arithmetic below is about "
            "the wrong world")
        now = tuple(int(part) for part
                    in era_pin.pack_at(self.C3_MOVE_COMMIT)["founding_version"].split("."))
        self.assertEqual(now[0], self.OPENED[0],
                         "the founding moved by MAJOR — the plan's §8 says stop, to the owner")
        self.assertEqual(now[1], self.OPENED[1] + 1, "expected a MINOR move")
        self.assertEqual(now[2], 0, "a MINOR move resets PATCH")

    def test_a2_the_law_is_declared_and_the_op_cites_it_by_name(self):
        """A2 — KIND: INSPECTED. The version row's meaning.

        A pass can bump a version and land nothing. This asserts the SURFACE the bump is FOR:
        a rule the founding contains, and an operation whose `law_cited` names it. The estate's
        containment line (EP-25 ADDENDUM 4) is that no refusal path may cite a rule name the
        founding does not contain — so the citation and the rule are checked TOGETHER, never
        one without the other."""
        laws = {r["payload"].get("rule_id")
                for step in _pack()["steps"] for r in step.get("records", [])
                if r.get("action") == "CREATE-RULE"}
        self.assertIn("FS-LAW-CUSTODY-TRANSFER", laws,
                      "the operation would cite a rule the founding does not contain")

        definition = transfer_definition()
        self.assertEqual(definition["law_cited"], "FS-LAW-CUSTODY-TRANSFER")
        for check in definition["checks"]:
            self.assertTrue(check.get("cite"), "a check that cites nothing is unrecordable")

    def test_a2_the_op_names_two_parties_a_handle_and_an_inherited_device(self):
        """A2 — KIND: INSPECTED. Identity, not arity.

        A bare count would pass on four WRONG parameters, which is the defect this row exists to
        bar — EP-30-C1's own A1/A2 split, inherited deliberately.

        [DOCUMENTED FLIP — EP-30-K1R, 2026-08-26, charter §A57 BY FALSIFICATION. CAUSE:
        INDEXING. SUBJECT-ERA: LIVE, and deliberately so — unlike its neighbour above, this
        row's subject is the op the estate SHIPS TODAY, and an era-pin here would assert that
        C3 once landed four checks while saying nothing about what the founding now carries.
        CAUSE, DRIVEN AT THE COMPARISON SITE: `by_param["from_entity"]["action"]` read
        'FILE-CUSTODY-TRANSFER' where it expects 'CREATE-ACCOUNT'. EP-30-K1's founding move
        (`40fddd9c`, 1.28.0 -> 1.29.0) shipped a `bound_field` check ON THIS SAME OP declaring
        `param: from_entity`, and `{c["param"]: c for c in checks}` COLLAPSES two checks on one
        param and silently keeps the LAST one written.
        ASSERTED: a dict from param to THE check on it — a one-check-per-param world that was
        never law and was only ever true by accident of how many rows C3 happened to write.
        SUPERSEDED: a dict from param to ALL its checks, and the establishment claim made
        against the `require_prior` rows specifically, with EXACTLY ONE required per param.
        REMAINS TRUE: every literal this row ever asserted — both parties checked against
        CREATE-ACCOUNT/account_id, the handle against FILE-OPEN, the device against BIND-DEVICE.
        GIVEN UP: nothing. THE ROW IS STRICTLY STRONGER AFTER THIS REPAIR, and that is the
        answer to the only real objection to it. Before, a second `require_prior` on a party
        could be added and this row would report whichever was written last — it asserted the
        LAST check, which is not a property anybody chose. Now it asserts that there is EXACTLY
        ONE, so both a REMOVED establishment check and a DUPLICATED one red here, and neither
        did before.
        THE SHARPER HALF OF THE FINDING, kept because it is the reusable part: the arity
        assertion two lines below the collapse PASSED THROUGHOUT. A dict keyed by param hides a
        second check on that param from the count as well as from the read, so the row whose own
        docstring says "identity, not arity" was blind to exactly the event it names.]"""
        definition = transfer_definition()
        self.assertEqual(sorted(definition["params"].items()),
                         [("device", "required"), ("from_entity", "required"),
                          ("handle", "required"), ("to_entity", "required")])
        self.assertEqual(sorted(definition["payload_from"]),
                         ["device", "from_entity", "handle", "to_entity"])

        # EVERY check on each param, never just the last one written. A param may lawfully
        # carry more than one check row and a later kind may add one; what this row asserts is
        # what each param is CHECKED AGAINST, not how many checks a later unit chose to hang
        # on it.
        by_param = {}
        for check in definition["checks"]:
            by_param.setdefault(check["param"], []).append(check)
        self.assertEqual(sorted(by_param), ["device", "from_entity", "handle", "to_entity"])

        #: the establishment claim lives in the `require_prior` rows, so they are selected BY
        #: KIND rather than by position, and EXACTLY ONE is required per param — a second one
        #: would mean the op checks a param against two different foundings.
        founding_check = {}
        for param, checks in by_param.items():
            prior = [c for c in checks if c["check"] == "require_prior"]
            self.assertEqual(len(prior), 1,
                             "%r carries %d require_prior checks, not one — the parameter is "
                             "founded on two different records or on none, and either way this "
                             "row's claim about what founds it is unanswerable"
                             % (param, len(prior)))
            founding_check[param] = prior[0]

        # both PARTIES are checked against the establishment record, which is what makes them
        # parties rather than strings
        for party in ("from_entity", "to_entity"):
            self.assertEqual(founding_check[party]["action"], "CREATE-ACCOUNT")
            self.assertEqual(founding_check[party]["field"], "account_id")
        # the handle is checked against the grant that opened it
        self.assertEqual(founding_check["handle"]["action"], "FILE-OPEN")
        # THE INHERITANCE, STATED IN THE LAW ITSELF: the device is checked against EP-29's
        # landing, so the transfer cannot name a device no binding founded
        self.assertEqual(founding_check["device"]["action"], "BIND-DEVICE")
        self.assertEqual(founding_check["device"]["field"], "device")


# =====================================================================================
# A3 — A TRANSFER APPENDS A DECISION BETWEEN TWO ENTITIES
# =====================================================================================



# =====================================================================================
# A4 — THE DEVICE IDENTITY IS INHERITED, NEVER RE-DERIVED
# =====================================================================================



# =====================================================================================
# A5 — THE VIEW IS A FOLD
# =====================================================================================



# =====================================================================================
# §4 RED WORLDS — each DIFFERENTIAL, each stating which way its own verdict moves
# =====================================================================================



class R4AbsenceControlCanFailCase(unittest.TestCase):
    """R4 — THE ABSENCE CONTROL CAN FAIL.

    DIRECTION, stated by the row for itself: the SAME query returns ZERO on a coined token and
    NON-ZERO on a needle known present. The 'plant' here is the choice of needle, and the
    verdict moves with it — which is what proves A1's zero is a fact about the tree rather than
    a fact about the query."""

    def test_r4_a_coined_token_reads_zero_and_a_known_needle_does_not(self):
        coined = "ZZ-COINED-TOKEN-NO-HAND-EVER-WROTE-THIS"
        self.assertEqual(elsewhere(coined), {},
                         "a token nobody wrote was FOUND outside this file — the sweep matches "
                         "things that are not there and every absence it reports is void")
        # the coined token IS in this file, which is what makes the exclusion above a real
        # exclusion rather than a no-op dressed as one
        self.assertEqual(sorted(sweep(coined)), [SELF])
        self.assertGreater(len(elsewhere("FILE-CREATE")), 0,
                           "the query found nothing it was meant to find, so its emptiness is "
                           "a fact about the query")



if __name__ == "__main__":
    unittest.main()
