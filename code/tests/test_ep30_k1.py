"""EP-30-K1 — THE SIXTEENTH CHECK KIND: `bound_field`, binding the record so a holder can
be asked about.

THE ONE SENTENCE THIS UNIT EXISTS FOR: the estate could ask whether a record EXISTS with a
field equal to a parameter. It could not ask whether *THIS* record — the one this parameter
names — has its field equal to *THAT* parameter. THE MISSING CAPABILITY IS BINDING THE
RECORD, NOT COMPARING TO IT.

EVERY VERIFICATION PROBE THIS UNIT RAN LANDS HERE AS A REGRESSION ROW (charter). The rows
are named for the plan's own acceptance and red-world ids so a reader can pair them with
`planning/evidence/EP-30-K1/`.

SELF-READING, and it is named at authoring per EP-SHAPE's amended definition (`:1867`):
several rows below read THIS FILE and the engine's SOURCE rather than only its behaviour —
the minimality gate is a claim about what the arms ASK, and a claim about what code asks
cannot be discharged by calling it.
"""

import ast
import copy
import json
import os
import re
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

import evidence_out                                                # noqa: E402 — C9-MAINT-66 (tests/evidence_out.py)

PACK_PATH = os.path.join(ROOT, "src/awigos/founding/founding-pack.json")
REAL = json.load(open(PACK_PATH, encoding="utf-8"))

OP = "FILE-CUSTODY-TRANSFER"
DEVICE, DRIVER = "dev:sda1", "drv:block"
GIVER, TAKER, THIRD, STRANGER = "ent:giver", "ent:taker", "ent:third", "ent:stranger"
H1, H2 = "/mnt/one", "/mnt/two"


def op_definition(pack, name):
    for step in pack["steps"]:
        for r in step["records"]:
            if r.get("action") == "CREATE-OP" and r["payload"].get("name") == name:
                return r["payload"]["definition"]
    raise AssertionError("%s carries no definition in the founding pack" % name)


class WorldCase(unittest.TestCase):
    """A kernel built from a pack amended IN A TEMP TREE. The repo pack is never written.

    THE AMENDMENT IS PROVEN LANDED BY READING `checks` BACK OUT OF THE FOUNDED RECORD, never
    out of the file that produced it. A world built from a pack the installer silently ignored
    would green every row below while testing the shipped shape — the failure that makes a
    whole file's worth of evidence worthless without anyone seeing a red.
    """


    def stand_up(self, handles=(H1,)):
        for e in (GIVER, TAKER, THIRD, STRANGER):
            self.gate.execute("CREATE-ACCOUNT", "owner",
                              {"account_id": e, "actor_class": "program"})
        self.gate.execute("REGISTER-CAPABILITY", "owner",
                          {"driver": DRIVER, "device_class": "block"})
        self.gate.execute("BIND-DEVICE", "owner", {"device": DEVICE, "driver": DRIVER})
        for h in handles:
            self.gate.execute("FILE-OPEN", "owner", {"path": h, "provenance": "test"})

    def hand(self, handle=H1, frm=GIVER, to=TAKER, device=DEVICE):
        return self.gate.execute(OP, "owner", {"handle": handle, "from_entity": frm,
                                               "to_entity": to, "device": device})


    def shipped_checks(self, op=OP):
        return copy.deepcopy(op_definition(copy.deepcopy(REAL), op)["checks"])



# =====================================================================================
# A1 — THE MINIMALITY GATE, DISCHARGED AGAINST THE ARMS AND NOT AGAINST THE RULING
# =====================================================================================



# =====================================================================================
# A2 — THE KIND EXISTS, IS REFUSED-IF-UNKNOWN, AND IS DISPATCHED
# =====================================================================================



# =====================================================================================
# A3 / A4 — ONE ROW IN TWO DIRECTIONS. NEITHER ALONE IS EVIDENCE.
# =====================================================================================



# =====================================================================================
# A5 — GRANTER-HOLDS IS EXPRESSIBLE, AND THIS ROW LANDS NOTHING
# =====================================================================================



# =====================================================================================
# A6 — THE VOCABULARY CLAIM. EVERY DECLARED KIND IS ACCOUNTED FOR.
# =====================================================================================

#: THE ONE MEMBER UNDER A LIVE RAISE, NAMED HERE RATHER THAN FILTERED SILENTLY.
#:
#: `sight` HAS ZERO USERS and A6's sweep computes RETIREMENT for it — but this unit did NOT
#: retire it, and the reason is the plan's OWN stop 7: *a candidate user that is arguable
#: rather than plain is a raise, not a judgement call; retirement removes an implemented arm
#: and is not undone cheaply.* FIVE shipped ops declare `target_param`, which is sight's own
#: input (COMMS-SEND, SHM-GRANT, FILE-LINK, FILE-SYMLINK, FILE-RENAME); none ASKS a
#: read-permission question, and that gap between "could carry it" and "asks it" is exactly
#: the arguable case stop 7 reserves to the mentor.
#:
#: THE EXCEPTION IS A NAMED SINGLETON AND NOT A PREDICATE, deliberately. A predicate — "skip
#: kinds with no users" — would swallow the next unowned kind silently, which is the failure
#: this claim exists to prevent. R4 plants exactly that kind and this row still reds on it.
SIGHT_RAISED_PENDING_MENTOR_RULING = ("sight",)


def kinds_with_users(pack):
    """Which declared kinds any shipped op actually declares. COMPUTED from the pack, never
    listed here — a literal list would stop reporting the day a kind lost its last user."""
    used = set()
    for step in pack["steps"]:
        for r in step["records"]:
            if r.get("action") == "CREATE-OP":
                for c in (r["payload"]["definition"].get("checks") or []):
                    used.add(c.get("check"))
    return used


#: THE PLAN LIST IS THE ONLY HOME OF SCHEDULE DATA. EP-30-C4's A6 takes its schedule from this
#: file's plan list and from nowhere else (`:1970`), and the plan list's own closing row says the
#: schedule data any rider row reads takes its content from that list and nowhere else. A rider
#: whose data is RESTATED in the file that checks it is a claim checking its own copy (`:1793`) —
#: so no kind name reaches the branch below as a literal. The path is data; the CONTENT is not.
PLAN_LIST = os.path.join(ROOT, "design", "36-CAMPAIGN-3-DEPTH.md")

#: The plan list is one section of that document, bounded by its own heading and the next one.
#: Anchored on the HEADING TEXT rather than on any coordinate: a line number is a ROLE and a
#: name is an IDENTITY, and this unit's sibling moved seven live coordinates by doing its job.
_PLAN_LIST_OPENS = re.compile(r"(?m)^## 6\. ")
_PLAN_LIST_CLOSES = re.compile(r"(?m)^## 7\. ")

#: A schedule row names the kind it schedules BY ITS PERMANENT NAME, in backticks. Both of the
#: rows that carry the quantifier say so in those words, and they say so because the `:2282`
#: repair replaced a DESCRIPTION ("the kind K2 mints") with the name: a description resolves only
#: while someone remembers what it described. THE BACKTICK IS THE WHOLE DISCRIMINATOR — §4's R3
#: drives the description form and requires that it NOT resolve.
_PERMANENT_NAME = re.compile(r"`([a-z][a-z0-9_]*)`")

#: MAINT-3. A SCHEDULE ROW IS A RECORD, AND RECORD MEMBERSHIP IS THE WHOLE DISCRIMINATOR —
#: NEVER SENTENCE SHAPE. The plan list carries pipe-delimited records wrapped across many
#: lines, and it carries ordinary prose at the SAME indent, immediately adjacent, with no
#: blank line between them. `every_member`'s backtick at design/36:686 falls mid-sentence
#: inside a record; `fingerprint`'s at :367 falls mid-sentence inside a markdown bullet. THEY
#: READ EQUALLY LIKE PROSE. Nothing about the sentence separates them and a predicate that
#: tried to would narrow past its target — so the question asked below is only ever "is this
#: backtick inside a record", never "does this look like a row".
#:
#: A record OPENS with its identifier followed by a pipe, and CLOSES on its terminating STATUS
#: field — the tuple's last field, which may sit on a line of its own carrying no pipe at all
#: (design/36:881 is the bare word PENDING). The status is matched STRUCTURALLY, as a single
#: capitalised token optionally trailed by a board citation, rather than against a list of
#: status words: a vocabulary would be narrowed to today's data and would stop seeing a row
#: the day someone wrote a status nobody had written before.
_ROW_OPENS = re.compile(r"^\s{0,4}[A-Za-z][A-Za-z0-9_-]*\s+\|")
_ROW_CLOSES = re.compile(r"(?:\||^)\s*[A-Z][A-Z-]*(?:\s+:\d+)?\s*$")


def schedule_rows(span):
    """The plan list's schedule records, each as (first_line, last_line, lines).

    THE TERMINATOR SEARCH IS BOUNDED BY THE NEXT OPENER, and that bound is not decoration —
    it was put here by a near-miss control that found the defect regrowing through a second
    door. Unbounded, a line that merely LOOKS like an opener (an identifier and a pipe) with
    no terminator after it swallows every line of prose between itself and the next genuine
    record's status field. Driven at this unit's build: one such line planted above
    design/36:367 put `fingerprint` back into the answer with the row-shaped predicate
    otherwise intact. The repair would have passed every other row in this unit while the
    hole it exists to close was still open two hundred lines further up.

    HONEST CAP, and it fails in the safe direction. A record whose continuation line begins
    with a bare capitalised token and a pipe, carrying no status on that line, is read as a
    new opener and its record is not seen. No row in design/36 is written that way — all
    fourteen parse, including the two whose terminator is split across lines (:714/:715 and
    :880/:881). Were such a row ever written, the kind it schedules would stop resolving and
    A6 would RED on it, loudly. The unbounded alternative fails the other way: a mention
    resolves and every claim above it stays green. A guard that goes silent is worse than one
    that shouts, so the bound stays and its cost is stated rather than discovered."""
    rows, lines, i = [], span.splitlines(), 0
    while i < len(lines):
        if _ROW_OPENS.search(lines[i]):
            nxt = next((k for k in range(i + 1, len(lines))
                        if _ROW_OPENS.search(lines[k])), len(lines) - 1)
            close = next((k for k in range(i, nxt + 1)
                          if _ROW_CLOSES.search(lines[k])), None)
            if close is not None:
                rows.append((i, close, lines[i:close + 1]))
                i = close + 1
                continue
        i += 1
    return rows


def kinds_named_anywhere_in_the_plan_list(path=PLAN_LIST):
    """THE PRE-MAINT-3 BEHAVIOUR, RETAINED ON PURPOSE AS A CONTROL AND NOT AS A LEFTOVER.

    This is what the scheduled branch used to be: every backticked name anywhere in the span,
    row or prose alike. It is kept because MAINT-3's A3 compares the branch's answer BEFORE
    and AFTER the narrowing BY SET DIFFERENCE OVER MEMBERS, and a comparison whose earlier
    half is a number typed into a file has stopped being a comparison. Keeping the old
    predicate executable means the difference is recomputed from the document every time the
    suite runs, so the row keeps answering after the schedule moves.

    NOTHING IN THE SHIPPED CLAIM CALLS THIS. A6 asks `kinds_with_scheduled_users`."""
    return set(_PERMANENT_NAME.findall(plan_list_text(path)))


def plan_list_text(path=PLAN_LIST):
    """The plan list's own text, read from disk AT CALL TIME. Never cached: a branch that
    answers from a value captured at import has stopped reading the source it claims to read.

    REFUSES rather than guesses. If either boundary is absent the section has been renamed or
    removed, and BOTH silent answers are wrong in the direction that hides it — a whole-file
    read over-resolves every kind mentioned anywhere, an empty read resolves none and reds on
    kinds that ARE scheduled. §4's R2 exists because a predicate that answers the same on an
    emptied source is reading something else; a predicate that answers ANYTHING on a source it
    could not find is the same defect one step earlier."""
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    opens, closes = _PLAN_LIST_OPENS.search(text), _PLAN_LIST_CLOSES.search(text)
    if opens is None or closes is None or closes.start() <= opens.start():
        raise RuntimeError(
            "the plan list's section boundaries are not readable in %s — this branch reads a "
            "SECTION of that document and will not fall back to the whole file or to nothing, "
            "because both answers look like a working predicate" % path)
    return text[opens.start():closes.start()]


def kinds_with_scheduled_users(path=PLAN_LIST):
    """THE SCHEDULED-USER BRANCH: the set of kinds named in the plan list's schedule rows.

    A PREDICATE OVER DECLARED DATA, not a second singleton and not a literal list. The claim A6
    makes (`:1965`) is that every declared kind has a user, A NAMED SCHEDULED USER, or a recorded
    retirement — and until this function existed the third of those four branches had no
    implementation at all, so a kind whose only users are scheduled read as unowned.

    IT DOES NOT FILTER BY `opdefs.OP_CHECKS`, and that is §4's R4: a branch that only ever
    returns names the engine already declares is reading the ENGINE, not the schedule, and would
    resolve exactly the kinds that need no resolving. What it returns is what the plan list
    NAMES; A6 is what asks whether a declared kind is among them. A name here that is not a check
    kind is inert — nothing consults this set except by asking after a kind it already holds.

    IT IS NOT A "SKIP KINDS WITH NO USERS" PREDICATE. The singleton's own comment refuses that
    shape because it would swallow the next unowned kind silently. This one resolves a kind only
    where the schedule EARNS it by naming it, and §4's R1 is the row that proves the difference:
    a declared kind with no pack user, no plan-list entry and no raise still reds.

    MAINT-3 NARROWED THIS TO SCHEDULE ROWS. It used to read the whole span, so a kind was
    resolved as SCHEDULED by a sentence that merely MENTIONED it — design/36:367 describes
    what EP-23 already shipped and scheduled nothing, and `fingerprint` resolved off it. The
    hole that mattered was not the wrong answer it gave (nothing consulted it for that kind)
    but the RED IT COULD NO LONGER GIVE: the day `fingerprint` lost its last pack user, A6
    would have resolved it off that sentence and stayed green, and the claim would have
    stopped being able to fail on the one case it exists for."""
    names = set()
    for _, _, body in schedule_rows(plan_list_text(path)):
        names |= set(_PERMANENT_NAME.findall("\n".join(body)))
    return names



# =====================================================================================
# §4 RED WORLDS
# =====================================================================================



class R4TheVocabularyClaimCanFailCase(unittest.TestCase):
    """R4 — A6 MUST BE SHOWN REFUSING SOMETHING OR IT IS A CLAIM THAT CANNOT FAIL.

    DIRECTION: A6's claim moves from GREEN (plant removed) to RED, NAMING THE PLANT (plant
    present). The plant is a sixteenth-and-a-half name in the vocabulary with no user, no
    schedule and no retirement."""

    PLANT = "a_kind_nobody_uses"



    def test_r4_the_named_exception_does_not_swallow_the_plant(self):
        """THE SHAPE OF THE EXCEPTION IS ITSELF THE RISK. A predicate-shaped exception ('skip
        kinds with no users') would swallow the plant and A6 would never red again. This row
        proves the exception is a NAMED SINGLETON."""
        self.assertNotIn(self.PLANT, SIGHT_RAISED_PENDING_MENTOR_RULING)
        self.assertEqual(len(SIGHT_RAISED_PENDING_MENTOR_RULING), 1)


# =====================================================================================
# EP-30-K2R §4 — THE SCHEDULED BRANCH'S OWN RED WORLDS
#
# The rows above green because a branch resolves a kind. These rows drive the branch against
# sources it must answer DIFFERENTLY on, because a predicate that returns the same answer
# whatever its source is reading something other than its source. Each mutation is made on a
# COPY; design/36 is this unit's MUST-NOT-TOUCH and a check that edits its own data source is
# the defect being repaired (`:1793`), not a test of it.
# =====================================================================================



# =====================================================================================
# THE DEFINITION-TIME LEASH — the policy arrives in the same round the kind does
# =====================================================================================



# =====================================================================================
# THE STRUCTURAL PROPERTIES THE PREVIOUS SIX ARRIVALS EACH RE-PROVED
# =====================================================================================



# =====================================================================================
# MAINT-3 — THE BRANCH THAT RESOLVES A MENTION AS A SCHEDULE
#
# A6's scheduled branch could not tell a SCHEDULE from a MENTION. It resolved any backticked
# lowercase identifier anywhere in design/36's plan-list span, and one such identifier sits in
# a sentence describing what a DIFFERENT EP already shipped. The rows below drive the
# narrowing and, more importantly, drive what the narrowing must NOT take with it.
# =====================================================================================

# C9-MAINT-66: the four files of a run are this run's own output. They go to the scratch folder tests/evidence_out.py names (a fresh
# temp folder, or $AWIGOS_EVIDENCE_OUT/MAINT-3), made on the first write and kept for the rest of the process; the closed unit's filed
# folder (planning/evidence/MAINT-3) is no longer written by a run.
_MAINT3_OUT = None


def maint3_out():
    global _MAINT3_OUT
    if _MAINT3_OUT is None:
        _MAINT3_OUT = evidence_out.out_dir("MAINT-3")
    return _MAINT3_OUT


class Maint3TheMentionIsNotAScheduleCase(unittest.TestCase):
    """MAINT-3's A1-A4 and R1-R4.

    EVERY KIND NAME HERE IS COMPUTED, never typed, with one stated exception class: the
    COINED fixtures below, which are control data planted into COPIES and are named as
    fixtures precisely because a name typed into a test that asserts about the schedule is a
    check reading its own copy. THE SUBJECT of A2 is computed too — it is whatever the
    narrowing removed, and the rows assert that this equals the mention site rather than
    assuming it."""

    #: FIXTURE, NOT SCHEDULE DATA. Coined names this estate does not declare and design/36
    #: does not carry. Their ABSENCE from the document is asserted before use, so a row that
    #: greens by finding nothing is told apart from a row that greens by discriminating.
    COINED_CONTROL = "a_name_no_document_carries"
    COINED_IN_PROSE = "a_coined_kind_planted_in_prose"
    COINED_ON_A_ROW = "a_coined_kind_planted_on_a_row"

    #: THE MENTION SITE, as text rather than as a line number. A coordinate is a ROLE and
    #: this text is an IDENTITY: design/36 has had seven live coordinates moved under it by
    #: its own siblings, and a row pinned to :367 would silently start asserting about a
    #: different sentence the next time a line was inserted above it.
    THE_MENTION = "whole-context version pinning, and the `fingerprint` check kind"

    def setUp(self):
        with open(PLAN_LIST, encoding="utf-8") as fh:
            self.document = fh.read()
        self.span = plan_list_text()
        self.narrow = kinds_with_scheduled_users()
        self.wide = kinds_named_anywhere_in_the_plan_list()

    # -- helpers ----------------------------------------------------------------------

    def line_of(self, needle, text=None):
        """The 1-based line number of `needle` in design/36, asserted UNIQUE. A site this
        unit reports must be the only one, or the number names one of several things."""
        text = self.document if text is None else text
        self.assertEqual(text.count(needle), 1,
                         "%r occurs %d times, so a line number for it names one of several "
                         "sites" % (needle[:50], text.count(needle)))
        return 1 + text[:text.index(needle)].count("\n")

    def copy_with_span(self, mutated):
        """The whole document copied with only its plan-list span replaced, written to a temp
        file so the branch reads it through its own file-opening path. THE WHOLE DOCUMENT is
        copied because the branch finds its section by that document's OWN headings — a file
        holding the bare span has no closing boundary and the branch REFUSES it, which would
        red every row below from the fixture rather than from the mutation."""
        self.assertIn(self.span, self.document,
                      "the span is not a contiguous slice of its document")
        fd, path = tempfile.mkstemp(suffix=".md", prefix="awigos_maint3_")
        os.close(fd)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(self.document.replace(self.span, mutated, 1))
        self.addCleanup(os.remove, path)
        return path

    def bank(self, name, lines):
        with open(os.path.join(maint3_out(), name), "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")

    # -- A1 ---------------------------------------------------------------------------

    def test_a1_the_determination_driven_or_refuted(self):
        """A1 — THE ROW THAT MAY END THIS UNIT, and it stays live rather than being a probe
        that was deleted after answering once. The plan's author could execute nothing and
        labelled the claim DETERMINED-BY-READING; this row drives it.

        BOTH PREDICATES ARE DRIVEN HERE, and that is what keeps A1 reproducible after the
        repair. The pre-MAINT-3 behaviour is `kinds_named_anywhere_in_the_plan_list`; the
        determination is a claim about THAT function, and it is confirmed or refuted every
        time the suite runs instead of being frozen into a text file on one afternoon."""
        self.assertNotIn(self.COINED_CONTROL, self.document,
                         "the coined control is IN design/36, so its absence from an answer "
                         "says nothing about the predicate")
        self.assertNotIn(self.COINED_CONTROL, self.wide,
                         "the control name is in the returned set, so this query is not "
                         "reading the plan list and its answer about anything else is void")
        self.assertTrue(self.wide,
                        "the pre-repair predicate returned nothing at all — an empty query "
                        "cannot confirm or refute a determination about what it contains")

        confirmed = "fingerprint" in self.wide
        site = self.line_of(self.THE_MENTION)
        span_start = 1 + self.document[:self.document.index(self.span)].count("\n")
        sites = {n: sorted(1 + m.start() and 1 + self.document[:m.start()].count("\n")
                           for m in re.finditer(re.escape("`%s`" % n), self.document))
                 for n in sorted(self.wide)}

        self.bank("A1-THE-DETERMINATION-DRIVEN-OR-REFUTED.txt", [
            "MAINT-3 A1 — THE DETERMINATION, DRIVEN. NOT READ.",
            "",
            "THE VERDICT, in the plan's own words:",
            "    THE AUTHOR'S DETERMINATION IS %s" % ("CONFIRMED" if confirmed else "REFUTED"),
            "",
            "The determination (plan §2): the pre-MAINT-3 scheduled branch resolves",
            "`fingerprint` off a sentence that merely mentions it.",
            "",
            "PRE-REPAIR predicate  kinds_named_anywhere_in_the_plan_list()",
            "    returns : %s" % sorted(self.wide),
            "    contains `fingerprint` : %s" % confirmed,
            "",
            "POST-REPAIR predicate kinds_with_scheduled_users()",
            "    returns : %s" % sorted(self.narrow),
            "    contains `fingerprint` : %s" % ("fingerprint" in self.narrow),
            "",
            "THE CONTROL — a coined name this estate does not declare and design/36 does",
            "not carry. Without it an absent subject cannot be told from an empty query.",
            "    coined control       : %r" % self.COINED_CONTROL,
            "    in design/36 at all  : %s" % (self.COINED_CONTROL in self.document),
            "    in the pre-repair set: %s" % (self.COINED_CONTROL in self.wide),
            "",
            "THE SPAN THE BRANCH READ:",
            "    opens at design/36 line : %d" % span_start,
            "    characters              : %d" % len(self.span),
            "    schedule records found  : %d" % len(schedule_rows(self.span)),
            "",
            "THE MENTION SITE, located by its TEXT and asserted unique, never by coordinate:",
            "    design/36 line %d" % site,
            "    %r" % self.THE_MENTION,
            "",
            "EVERY SITE OF EVERY PRE-REPAIR NAME, across the whole document, so a site",
            "inside the span can be told from one outside it:",
        ] + ["    %-16s %s" % (n, s) for n, s in sites.items()])

        self.assertTrue(confirmed,
                        "A1 REFUTES THE PLAN: `fingerprint` is NOT in the pre-repair set, so "
                        "the branch is narrower than its source reads and the hole this unit "
                        "was authored to repair does not exist — plan §8.1, STOP")

    # -- A2 ---------------------------------------------------------------------------

    def test_a2_a_mention_does_not_resolve(self):
        """A2 — THE FLIP. `fingerprint` must no longer be resolved on the strength of the
        sentence at design/36:367, which describes what EP-23 landed and schedules nothing."""
        site = self.line_of(self.THE_MENTION)
        self.assertIn(self.THE_MENTION, self.span,
                      "the mention is not inside the plan-list span, so this row's subject "
                      "was never one the branch could have resolved")
        inside_a_record = any(self.THE_MENTION in "\n".join(body)
                              for _, _, body in schedule_rows(self.span))

        self.bank("A2-a-mention-does-not-resolve.txt", [
            "MAINT-3 A2 — A MENTION DOES NOT RESOLVE.",
            "",
            "THE SITE THAT NO LONGER RESOLVES:",
            "    design/36-CAMPAIGN-3-DEPTH.md line %d" % site,
            "    %r" % self.THE_MENTION,
            "    located by TEXT and asserted unique in the document, never by coordinate",
            "",
            "    inside the plan-list span     : True   (so it WAS reachable before)",
            "    inside a schedule record      : %s" % inside_a_record,
            "    enclosing structure           : a markdown bullet, '- **EP-23 — ...**'",
            "",
            "THE ANSWER AFTER THE REPAIR:",
            "    kinds_with_scheduled_users() : %s" % sorted(self.narrow),
            "    contains `fingerprint`       : %s" % ("fingerprint" in self.narrow),
            "",
            "AND THE ANSWER BEFORE IT, driven in the same run so the pair is one taking:",
            "    kinds_named_anywhere_in_...  : %s" % sorted(self.wide),
            "    contained `fingerprint`      : %s" % ("fingerprint" in self.wide),
        ])

        self.assertFalse(inside_a_record,
                         "the mention IS inside a schedule record, so it is a row after all "
                         "and A2 is asking the branch to stop resolving a real schedule")
        self.assertNotIn("fingerprint", self.narrow,
                         "the scheduled branch still resolves `fingerprint`, which the plan "
                         "list only MENTIONS at line %d" % site)

    # -- A3 ---------------------------------------------------------------------------

    def test_a3_every_real_schedule_row_still_resolves(self):
        """A3 — THE LOAD-BEARING ROW, AND A2's CONTROL. A2 WITHOUT IT IS INDISTINGUISHABLE
        FROM BREAKING THE BRANCH: a predicate narrowed until it resolves nothing passes A2
        perfectly. THE WHOLE HAZARD OF THIS UNIT IS NARROWING PAST THE TARGET.

        COMPARED BY SET DIFFERENCE OVER MEMBERS, NEVER BY CARDINALITY (`:2263`). Two sets of
        the same size can differ in both directions at once and a count sees neither."""
        removed, added = sorted(self.wide - self.narrow), sorted(self.narrow - self.wide)
        survivors = sorted(self.narrow)
        sites = {n: sorted(1 + self.document[:m.start()].count("\n")
                           for m in re.finditer(re.escape("`%s`" % n), self.document))
                 for n in survivors}

        self.bank("A3-every-real-schedule-row-still-resolves.txt", [
            "MAINT-3 A3 — EVERY REAL SCHEDULE ROW STILL RESOLVES.",
            "",
            "THE SET DIFFERENCE, BY MEMBERS, NEVER BY CARDINALITY (:2263).",
            "Both sets are driven in ONE run, from the same document, in this test.",
            "",
            "    BEFORE  kinds_named_anywhere_in_the_plan_list() : %s" % sorted(self.wide),
            "    AFTER   kinds_with_scheduled_users()            : %s" % sorted(self.narrow),
            "",
            "    REMOVED (before - after) : %s" % removed,
            "    ADDED   (after - before) : %s" % added,
            "",
            "EXPECTED: removed == ['ceiling', 'fingerprint'] exactly; added == [] exactly.",
            "",
            "THE SURVIVORS AND THEIR SITES — the members that MUST NOT have left:",
        ] + ["    %-16s design/36 lines %s" % (n, s) for n, s in sites.items()] + [
            "",
            "THE COMMAND THAT PRODUCED THEM, kept per the extent rule:",
            "    PYTHONPATH=tests python3 -m unittest \\",
            "      tests.test_ep30_k1.Maint3TheMentionIsNotAScheduleCase\\",
            ".test_a3_every_real_schedule_row_still_resolves",
            "",
            "SCHEDULE RECORDS PARSED: %d" % len(schedule_rows(self.span)),
        ])

        # [DOCUMENTED FLIP — MAINT-EP29-K1-REPIN, 2026-09-02, charter §A57 era-stabilization
        # (board :2706, AUTHORISED-BY :2664). CAUSE: FOUNDING GROWTH, not a narrowing regression.
        # EP-31's lawful MEM-LAW-BUDGET founding create (1.30.0 -> 1.31.0) added the `ceiling`
        # check kind to opdefs.OP_CHECKS, and design/36's §6 plan-list prose describes it at its
        # own bullet ("exists as the `ceiling` kind ... EP-31 COMPLETES ceiling"). So `ceiling`
        # now appears in `kinds_named_anywhere_in_the_plan_list` (a backticked mention) while
        # NOT appearing in any schedule RECORD — the same shape `fingerprint` has always had.
        # CONFIRMED before this flip, per plan §8.2's STOP: `ceiling` is in OP_CHECKS, is
        # backticked inside the plan-list span, and is inside NO schedule record — the narrowing
        # predicate dropped no real schedule row. Its arrival in `removed` is a mention of a
        # lawfully-added kind, not the repair narrowing past its target.
        # ASSERTED: removed == ['ceiling', 'fingerprint'] — the lawful post-1.31.0 value.
        # SUPERSEDED: removed == ['fingerprint'].
        # REMAINS TRUE, AND STILL RED-CAPABLE: a THIRD member entering `removed` — a real
        # schedule row the predicate stops resolving — still reds and names itself, and `added`
        # staying [] still reds the moment the narrowing gains a member.]
        self.assertEqual(removed, ["ceiling", "fingerprint"],
                         "the narrowing removed %s — plan §8.2: any member other than the two "
                         "prose-mentioned kinds `ceiling` (EP-31, MEM-LAW-BUDGET) and "
                         "`fingerprint` leaving the set means the repair narrowed past its "
                         "target, STOP" % removed)
        self.assertEqual(added, [],
                         "the narrowing ADDED %s, so it is not a narrowing" % added)

    # -- A4 ---------------------------------------------------------------------------

    def test_a4_the_boundary_refusal_survives(self):
        """A4 — THE REPAIR MUST NOT REACH THE GUARD ONE STEP EARLIER. `plan_list_text`
        REFUSES when either boundary is missing rather than falling back to the whole file or
        to nothing, and both silent answers are wrong in the direction that hides it. A
        repair that quietly replaced it with a fallback would have removed a working guard
        while fixing a different one."""
        verdicts = []
        for label, mutate in (
                ("opening boundary removed", lambda d: d.replace("## 6. ", "## SIX ", 1)),
                ("closing boundary removed", lambda d: d.replace("## 7. ", "## SEVEN ", 1))):
            fd, path = tempfile.mkstemp(suffix=".md", prefix="awigos_maint3_bound_")
            os.close(fd)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(mutate(self.document))
            self.addCleanup(os.remove, path)
            with self.assertRaises(RuntimeError) as caught:
                plan_list_text(path)
            verdicts.append((label, str(caught.exception)[:70]))
            with self.assertRaises(RuntimeError):
                kinds_with_scheduled_users(path)

        control = self.copy_with_span(self.span)
        self.assertEqual(kinds_with_scheduled_users(control), self.narrow,
                         "an UNMUTATED copy does not answer as the original does, so the "
                         "refusals above may come from the fixture and not the mutation")

        self.bank("A4-the-boundary-refusal-survives.txt", [
            "MAINT-3 A4 — THE BOUNDARY REFUSAL SURVIVES THE REPAIR.",
            "",
            "Driven on COPIES with a boundary removed. The tracked design/36 is never",
            "written by this unit — plan §6, and a unit that edits its own source is a",
            "check writing its own answer (:1793).",
            "",
            "REFUSALS OBSERVED — RuntimeError, not a fallback and not an empty answer:",
        ] + ["    %-26s %s..." % (l, m) for l, m in verdicts] + [
            "",
            "AND THE SAME REFUSAL REACHES THE NARROWED BRANCH, not only the text reader:",
            "    kinds_with_scheduled_users(copy) raised RuntimeError in both worlds",
            "",
            "THE CONTROL, and it is the half that proves the refusals came from the",
            "mutation rather than from the fixture: an UNMUTATED copy, written through",
            "the same temp-file path, answers exactly as the tracked document does.",
            "    copy answers : %s" % sorted(self.narrow),
        ])

    # -- R1 ---------------------------------------------------------------------------

    def test_r1_the_description_still_must_not_resolve(self):
        """R1 — EP-30-K2R's R3, RE-DRIVEN AFTER THIS REPAIR. Replacing a kind's backticked
        name with the pre-`:2282` wording must still stop it resolving. A row-shaped
        predicate that resolved a description would have traded one over-resolution for
        another, and this unit would have moved the defect rather than closed it."""
        described = self.span
        for kind in sorted(self.narrow):
            backticked = "`%s`" % kind
            self.assertIn(backticked, described,
                          "%r is not backticked in the span, so the substitution below "
                          "would test nothing" % kind)
            described = described.replace(backticked, "the kind K2 mints")
        self.assertNotEqual(described, self.span)
        answered = kinds_with_scheduled_users(self.copy_with_span(described))
        self.assertEqual(answered, set(),
                         "the branch still resolves %s when the plan list only DESCRIBES "
                         "the kinds — a description-resolver has regrown" % sorted(answered))

    # -- R2 ---------------------------------------------------------------------------


    # -- R3 ---------------------------------------------------------------------------

    def test_r3_a_planted_row_must_resolve(self):
        """R3 — A PREDICATE THAT CANNOT ADMIT A NEW SCHEDULE ROW IS NARROWED TO TODAY'S DATA
        AND WILL RED ON TOMORROW'S. Both wrapping shapes design/36 actually uses are driven:
        the terminator on the row's last line, and the terminator SPLIT so its status sits
        alone on a line carrying no pipe at all (design/36:880-881 is written that way)."""
        self.assertNotIn(self.COINED_ON_A_ROW, self.document)
        anchor = "  C6 | THE GROUP BATTERY AND CLOSE"
        self.assertIn(anchor, self.span, "the anchor row is not in the span")

        shapes = {
            "terminator on the row's own last line":
                "  C9 | A PLANTED ROW — wires `%s` by its permanent\n"
                "  name | XHIGH | order 9 | PENDING\n" % self.COINED_ON_A_ROW,
            "terminator split, status alone and pipeless":
                "  C9 | A PLANTED ROW — wires `%s` by its\n"
                "  permanent name | XHIGH | order 9 |\n  PENDING\n" % self.COINED_ON_A_ROW,
        }
        for label, row in shapes.items():
            planted = self.span.replace(anchor, row + anchor, 1)
            self.assertNotEqual(planted, self.span, "the row did not land (%s)" % label)
            answered = kinds_with_scheduled_users(self.copy_with_span(planted))
            self.assertEqual(sorted(answered - self.narrow), [self.COINED_ON_A_ROW],
                             "a NEW schedule row (%s) added %s to the answer — a predicate "
                             "that cannot admit a new row is pinned to today's document"
                             % (label, sorted(answered - self.narrow)))
            self.assertEqual(sorted(self.narrow - answered), [],
                             "adding a row REMOVED %s (%s)"
                             % (sorted(self.narrow - answered), label))

    # -- R4 ---------------------------------------------------------------------------

    def test_r4_the_emptied_source_still_answers_nothing(self):
        """R4 — EP-30-K2R's R2, RE-DRIVEN. A predicate that answers the same on an emptied
        source is reading something else: its import-time state, the engine's own tuple, or a
        literal somewhere. The records survive the emptying — only the NAMES go — so this
        also proves the answer comes from the names and not from the record count."""
        emptied = _PERMANENT_NAME.sub("", self.span)
        self.assertNotEqual(emptied, self.span, "no name was removed, so this tests nothing")
        path = self.copy_with_span(emptied)
        self.assertEqual(schedule_rows(emptied) and len(schedule_rows(emptied)),
                         len(schedule_rows(self.span)),
                         "emptying the NAMES also destroyed the RECORDS, so an empty answer "
                         "below would prove nothing about where names are read from")
        self.assertEqual(kinds_with_scheduled_users(path), set(),
                         "the branch still names kinds after every backticked name was "
                         "removed from its source")

    # -- R5, and it is this builder's own probe landed as a row -------------------------

    def test_r5_a_malformed_opener_must_not_swallow_the_prose_after_it(self):
        """R5 — NOT IN THE PLAN'S §4. ADDED BY THIS UNIT'S BUILDER AND DISCLOSED AS AN
        ADDITION, because the probe that found it is a verification probe and the charter
        says those land as regression rows.

        WHAT IT PINS. `schedule_rows` bounds its terminator search at the next opener-shaped
        line. Without that bound a line that merely LOOKS like a record opener — an
        identifier and a pipe — with no terminator after it swallows every line between
        itself and the next genuine record's status field, and every mention in that stretch
        resolves. Driven during this build: one such line planted above the EP-23 bullet put
        `fingerprint` back into the answer with the row-shaped predicate otherwise intact.

        WHY IT IS A ROW AND NOT A COMMENT. With the bound removed and nothing else changed,
        ALL SIXTY ROWS OF THIS MODULE PASSED — A2, A3, R1, R2, R3 and R4 included. The bound
        is the thing that makes this unit's repair hold, and until this row existed nothing
        in the estate would have noticed its deletion. A guard no row watches is this
        estate's signature defect and it had grown back inside the fix for it.

        THE PLANT IS A NEAR-MISS, not a known-present string: it is shaped exactly like a
        record opener and differs only in never terminating."""
        malformed = "  NOTE | this line opens like a record and never terminates\n"
        self.assertIsNotNone(_ROW_OPENS.search(malformed),
                             "the plant is not opener-shaped, so it is not the near-miss "
                             "this row exists to drive")
        self.assertIsNone(_ROW_CLOSES.search(malformed),
                          "the plant terminates, so it is a well-formed record and this row "
                          "would be driving R3 again rather than the runaway")

        planted = self.span.replace(self.THE_MENTION, malformed + self.THE_MENTION, 1)
        self.assertNotEqual(planted, self.span, "the malformed opener did not land")
        answered = kinds_with_scheduled_users(self.copy_with_span(planted))

        self.assertNotIn("fingerprint", answered,
                         "a malformed opener planted ABOVE the mention put `fingerprint` "
                         "back into the answer — the terminator search has stopped being "
                         "bounded and this unit's repair is open at a second door")
        self.assertEqual(answered, self.narrow,
                         "the malformed opener changed the answer by %s — prose between it "
                         "and the next record's status field is being read as schedule"
                         % sorted(answered ^ self.narrow))


if __name__ == "__main__":
    unittest.main()
