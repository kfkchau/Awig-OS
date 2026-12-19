"""EP-30-C2 — NO REPLAYED STATE: the fold changes how many entries land, never what any entry says.

THIS MODULE ESTABLISHES A MEASUREMENT OVER A VIEW NO COMMAND HAD EVER DRIVEN.
Before it landed, `grep -rln 'message_ledger' --include='*.py' .` (archive excluded) returned
`src/awigos/subsystems/comms.py` ALONE — the file that DEFINES the method and nothing that drives it —
while its sibling `queue_depth`, seven lines away in the same class, was driven by two test files.
That absence is this unit's red fact (board :1663), and it is why this is ESTABLISHMENT rather
than reconciliation: nothing here reconciles a disagreement, because nothing had ever asked.

THE LAW THIS IMPLEMENTS, in the ruling's own words (:1547): fold-world and non-fold-world derive
IDENTICAL `message_ledger` output — sends derivable ENTRY BY ENTRY with payloads byte-exact,
NEVER equal counts — and a run that stores only a count REDS the row. The owner ruled the run the
identifiable entity with its sends' kept contents and EVERY FINER TIER DERIVABLE (:1475).

THE TWO THINGS THAT MAKE THIS MEASUREMENT MEAN ANYTHING, both learned at the build hand and both
guarded by rows below rather than by this docstring:

1.  NON-VACUITY — THE FOLD MUST ACTUALLY FOLD. `gate.execute` blocks to durability, so ONE caller
    can NEVER fill a batch: a sequential workload at the shipped width reports `largest_batch == 1`
    and IS width 1 wearing a 16. A comparison run that way compares a configuration against itself
    and establishes nothing. The cure is EP-28C W6's, settled and accepted: concurrent submitters
    through a `threading.Barrier`, with NON-VACUITY rows asserting the widths actually differed in
    the variable under test, ASSERTED FIRST so a vacuous run fails loudly instead of passing
    quietly.

2.  DETERMINISM — THE ORDER CLAUSE MUST BE ABOUT THE FOLD. Concurrency buys non-vacuity and costs
    determinism: if the measured sends raced each other, their ledger order would differ between
    arms by THREAD SCHEDULING and the row would red for a reason that is not the fold. So the
    measured channel has exactly ONE sender issuing blocking sends (its order is fixed by
    construction), and the batches are filled by CONCURRENT FILLER records on unrelated identities.
    The measured sends therefore share their batches with other acts — which is precisely the
    condition :1547 legislates about — while their order remains a fact and not a race.

3.  DECLARATION — THE EXCLUSION SET IS FIXED, NAMED, AND FALSIFIABLE. The comparison excludes five
    run-artifact fields, and those five are DECLARED at `RUN_ARTIFACT_FIELDS` below rather than
    derived per run. A derivation taken from the very pair it is about to make comparable has its
    content decided by the thing it exists to judge, and driven it CAME OUT DIFFERENT ACROSS RUNS —
    five fields in 11 of 30 trials, three in the other 19, dropping `record_id` and `seq`. A5 went
    red in 0 of 30 NOT BECAUSE IT WAS SAFE: the derivation went narrow precisely in the runs where
    the control pair agreed on position, and in those same runs the measured arms agreed too, so
    THE NARROW SET WAS NEVER ONCE TESTED AGAINST A DISAGREEMENT. A safety that is a correlation is
    not a coverage. Ruled `:1714`.

    AND THE DECLARATION CARRIES ITS OWN FALSIFIER, because a declaration nobody can falsify is
    worse than the derivation it replaced — it can quietly exclude something substantive and no
    reader would ever see it. `test_A5_every_declared_exclusion_earns_its_place_by_varying_between_two_drives`
    drives a control pair AT ONE WIDTH and requires EVERY declared member to actually differ, with
    the two fields the law names asserted NOT to differ FIRST so the row fails loudly rather than
    passing vacuously.

4.  WARRANT — THE DRIVER ITSELF REFUSES AN EMPTY POPULATION. The ladder is three deep: acceptance
    rows guarded by red worlds, red worlds guarded by the plant-removed control, AND THE DRIVER BOTH
    LAYERS CALL GUARDED BY NOTHING. Handed two well-formed artifacts with empty ledgers, `--compare`
    reported `LENGTH left 0, right 0 -> SAME`, `A5 IDENTICAL ENTRY BY ENTRY`, `A6 BYTES EXACT IN
    BOTH WORLDS` and rc 0 — and that command is the driven object every A5 and A6 artifact names for
    a second hand to re-run. A COMPARISON OF NOTHING WITH NOTHING IS NOT A PASSING COMPARISON, IT IS
    AN ABSENT ONE. `refuse_empty_population` now refuses every population a verdict ranges over, on
    either artifact, before one line of either verdict is rendered, and the CLI exits `REFUSED_EXIT`
    — A THIRD CODE, because 0 would say IDENTICAL and 1 would make a comparison that never happened
    indistinguishable from one that failed. Ruled `:1750`.

    NOTHING ALREADY FILED WAS WRONG. Every landed artifact named a real population of four entries.
    THE EVIDENCE WAS GOOD AND ITS WARRANT WAS ABSENT, AND THOSE ARE DIFFERENT REPAIRS.

THE FILLERS CARRY DISTINCT ACCOUNT IDS ON PURPOSE. EP-28C W4e found two concurrent creates of ONE
identity producing TWO records; nothing here goes near that seam, and a filler that collided would
be measuring that finding instead of this one.

WHAT THIS MODULE MAY NOT DO: `src/awigos/subsystems/comms.py` is OUTSIDE THIS UNIT'S FENCE, deliberately.
If the measurement reds, that is a RAISE AND A FINDING — never a licence to edit the subject.
"""

import ast
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

WIDTH_ONE = 1

#: THE MEASURED CHANNEL. One channel, one sender, so its ledger order is a fact.
CHANNEL = "ep30c2:measured"

#: THE SENT PAYLOADS — DISTINCT FROM EACH OTHER, WHICH IS A REQUIREMENT AND NOT A STYLE CHOICE.
#: Identical payloads make an entry-by-entry comparison pass under an implementation that returns
#: the SAME entry three times — a check that cannot fail, and the exact failure this unit exists to
#: exclude. Each string is its own length and its own bytes so a truncation, a repeat, or a
#: normalisation is visible in the comparison rather than absorbed by it.
MESSAGES = (
    "ALPHA-first-payload",
    "BRAVO-second-payload-which-is-longer",
    "CHARLIE-third",
)

#: FILLER SHAPE. Eight threads times four records is thirty-two submissions released together, which
#: is what makes a batch wider than one form at all. The rows assert the OUTCOME (`largest_batch`)
#: rather than trusting these numbers — a countable read from the run, never a hope about a shape.
FILLER_THREADS = 8
FILLER_EACH = 4

ENTITY = "ep30c2-p1"
PEER = "ep30c2-p2"
ROLE = "user-facing"

#: THE EXCLUSION SET. **DECLARED, NOT DERIVED** — five fields, named here, IDENTICAL EVERY RUN.
#:
#: WHAT EACH ONE IS, because a list of names is not a justification. `record_id` and `seq` are both
#: `len(events) + 1` at the append (`src/awigos/kernel/store.py`, the append path), so BOTH ARE PURE
#: FUNCTIONS OF ABSOLUTE POSITION IN THE RECORD STREAM — how many records landed before this one,
#: which the concurrent fillers decide and the fold does not. The three time fields are minted at
#: the append from the wall clock. **NONE OF THE FIVE IS A STATEMENT ABOUT WHAT THE ENTRY SAYS**,
#: which is the only thing `:1547` legislates about.
#:
#: WHY DECLARED. A set derived per run **from the very pair it is about to compare** has its content
#: decided by the thing it exists to judge. Driven, that derivation varied across runs — 5 fields in
#: 11 of 30 trials, 3 in the other 19 — and it was narrow **precisely when the control pair agreed
#: on position, which is when the measured arms agreed too.** A5's greenness rested on a correlation
#: between the control pair and the measured pair, never on coverage. Ruled `:1714`.
#:
#: WHAT THE DECLARATION MAKES IMPOSSIBLE, AND WHO ABSORBS IT. A sixth field varying between the two
#: worlds can no longer be absorbed silently into the exclusion set — it REDS A5, which is a finding
#: about the record. A field wrongly declared here is absorbed by
#: `test_A5_every_declared_exclusion_earns_its_place_by_varying_between_two_drives`, which requires
#: every member to be shown varying for a reason that is not the fold.
RUN_ARTIFACT_FIELDS = ("record_id", "seq", "record_time", "submission_time", "occurrence_time")

#: THIS MODULE'S OWN SOURCE, resolved against the file and never against cwd. The red-world direction
#: row reads it back to check a property of the rows themselves.
THIS_FILE = os.path.abspath(__file__)

#: THE TWO KEYS EVERY §4 ROW'S DOCSTRING CARRIES. §4 is DIFFERENTIAL, NEVER DIRECTIONAL: the verdict
#: MOVES when the plant is removed, and WHICH WAY is a property of the individual row. R3's plant
#: makes the calibration REFUSE, and refusing is R3 SUCCEEDING — the opposite polarity to R1 and R2,
#: which is why no clause can carry the direction and every row must state its own (`:1715`).
DIRECTION_KEYS = ("PLANT PRESENT", "PLANT REMOVED")


class Run:
    """ONE ARM: the world, what it was told to do, and WHAT IT ACTUALLY DID.

    `width_from_run` and `largest_batch` are read OFF THE COMMITTER AFTER THE FACT — never inferred
    from the command that started the arm. A run that believed it was at width 1 and was not would
    report the shipped width's result under the override's name, and `commit._calibration` refuses
    rather than falling back precisely so that cannot happen quietly. This class is where the
    refusal's guarantee is turned into a figure the close can quote.
    """

    def __init__(self, store, blobs, ledger, sent):
        gc = store.group_commit
        self.store, self.blobs, self.ledger, self.sent = store, blobs, ledger, sent
        self.width_from_run = gc.width
        self.largest_batch = gc.largest_batch
        self.batches = gc.batches
        self.members = gc.members

    def facts(self):
        return {
            "width_from_run": self.width_from_run,
            "largest_batch": self.largest_batch,
            "batches": self.batches,
            "members": self.members,
            "ledger_entries": len(self.ledger),
        }



# ---- THE COMPARISON ------------------------------------------------------------------------

#: THE EXCLUSION SET IS **DECLARED** AT `RUN_ARTIFACT_FIELDS` AND THE FUNCTION BELOW DOES NOT DECIDE
#: IT. That inversion is this cycle's whole change and it is worth stating where the old derivation
#: stood: `fields_that_vary` USED to produce the set, from the very pair the comparison was about to
#: judge; it now only REPORTS what varied, and its single caller is the row that tries to FALSIFY the
#: declaration. A function that answers a question is safe; the same function answering it ABOUT
#: ITSELF was the defect (`:1714`).


def fields_that_vary(left, right):
    """Field names differing at ANY entry between two ledgers. **A MEASUREMENT, NOT A DECISION.**

    ITS ONE CALLER IS THE FALSIFICATION ROW, AND IT MUST NEVER REGAIN THE OTHER JOB. Wired back
    into the comparison it would restore the exact structure ruled out: an exclusion set whose
    content is decided by the pair it exists to make comparable, going narrow precisely when that
    pair agrees — and therefore never once tested against a disagreement.

    Callers pass LEDGERS, not `Run` objects, so the row can hand it any two entry lists. A length
    disagreement is invisible here by construction (`zip` truncates) and the row asserts equal
    length before reading this at all — an absence that is a property of the instrument is stated
    where the instrument is, never left for a reader to discover.
    """
    varied = set()
    for ea, eb in zip(left, right):
        for key in set(ea) | set(eb):
            if ea.get(key) != eb.get(key):
                varied.add(key)
    return varied


def _is_red_world_row(name):
    """`test_R<digit>…` — a §4 red-world row, AND THE DIGIT IS LOAD-BEARING.

    THE FIRST FORM OF THIS PREDICATE WAS `startswith("test_R")` AND IT SWEPT IN THE ROW THAT
    ENFORCES §4, which is a check ABOUT red worlds and carries no plant of its own. A letter is a
    naming coincidence; §4 names FIVE red worlds R1–R5, so the population is rows carrying a
    RED-WORLD NUMBER. A row merely starting with the letter does not, and it is excluded for a
    reason rather than by being renamed around the checker — which was the other available fix and
    would have left the predicate wrong.

    THIS DOCSTRING PREDICTED R5 BEFORE R5 EXISTED, AND THE PREDICTION IS RECORDED BECAUSE IT HELD:
    it read *a fifth red world lands inside it automatically*, and when §4 gained R5 at `:1750` this
    predicate swept the new rows in with no edit at all. The count in the sentence above is the only
    thing that moved — WHICH IS THE COST A LITERAL COUNT CHARGES EVERY TIME THE THING IT COUNTS
    GROWS, and it is charged here rather than hidden.
    """
    return name.startswith("test_R") and name[6:7].isdigit()


def red_world_rows(source):
    """Every §4 red-world row in a module source, by name — the population, read from the source.

    AST AND NEVER A GREP. A pattern over prose would count this docstring's own mention of the row
    prefix, which is the self-matching class this estate has now paid for in a `grep -v` that could
    not exclude itself and in an R4 control that found its own coined token.
    """
    return [node.name for node in ast.walk(ast.parse(source))
            if isinstance(node, ast.FunctionDef) and _is_red_world_row(node.name)]


def rows_missing_a_direction_block(source):
    """Red-world rows whose docstring does not state BOTH sides of its differential."""
    missing = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.FunctionDef) and _is_red_world_row(node.name):
            doc = ast.get_docstring(node) or ""
            if not all(key in doc for key in DIRECTION_KEYS):
                missing.append(node.name)
    return missing


def rows_comparing_a_returncode_to_a_symbol(source):
    """Rows asserting a CHILD PROCESS's `returncode` against a NAME instead of against a literal.

    **A CONSTANT SHARED BY THE CHECK AND THE CHECKED IS NOT A CHECK** (`:1793`). R5's row runs the
    driver as a child process FROM THIS SAME SOURCE FILE, so an assertion naming `REFUSED_EXIT`
    compares the constant WITH ITSELF: move it and the driver and the assertion move together. Driven
    before the repair — constant set to 1, driver exits 1 MEANING DIVERGENT — the row read `OK`.

    THE LITERAL IS THEREFORE LOAD-BEARING, AND IT LOOKS EXACTLY LIKE A MAGIC NUMBER A LATER HAND
    WOULD HELPFULLY REPLACE WITH THE SYMBOL. That replacement IS the defect, and it would land
    silently because every row would still pass. This is the guard that makes it loud.

    AST AND NEVER A GREP, for this module's standing reason: a token search cannot separate a
    subject from its description. A grep for `compare_entrywise` inside `_compare` returns one hit
    and THE HIT IS A COMMENT SAYING THE FUNCTION IS NOT CALLED.
    """
    hits = []
    for node in ast.walk(ast.parse(source)):
        if not (isinstance(node, ast.FunctionDef) and node.name.startswith("test")):
            continue
        for call in ast.walk(node):
            if not (isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute)
                    and call.func.attr == "assertEqual" and len(call.args) >= 2):
                continue
            observed, expected = call.args[0], call.args[1]
            if (isinstance(observed, ast.Attribute) and observed.attr == "returncode"
                    and not isinstance(expected, ast.Constant)):
                hits.append(node.name)
    return hits


class EmptyPopulation(ValueError):
    """R5's REFUSAL. A `ValueError` **SUBCLASS** AND NOT A BARE ONE, AND THE SUBCLASSING IS THE POINT.

    `__main__` must tell a refusal from every other failure, and `json.JSONDecodeError` IS ITSELF A
    `ValueError` — so a bare `except ValueError` around the driver would catch a MALFORMED artifact
    and report it as an EMPTY POPULATION. **A refusal that can misname its own cause is the exact
    shape this row exists to remove, arriving inside the row's own repair**, which is why the
    catchable type is narrowed to one thing rather than to a base class that happens to include it.
    """


#: **THE DRIVER'S THIRD EXIT CODE, AND THE THIRD STATE IS THE WHOLE OF R5.** `0` means IDENTICAL and
#: `1` means DIVERGENT. Without a third, REFUSED has to borrow one of them, and a second hand reading
#: only the code could not tell a comparison that FAILED from one that NEVER HAPPENED — which is the
#: conflation this row exists to break, re-created in the instrument while being removed from the
#: prose. **AN ABSENT COMPARISON IS NOT A PASSING COMPARISON AND IT IS NOT A FAILING ONE EITHER.**
REFUSED_EXIT = 2


def refuse_empty_population(what, side, population):
    """R5. **A VERDICT OVER AN EMPTY POPULATION IS ABSENT, NOT PASSING — SO THE DRIVER REFUSES.**

    THE LADDER WAS THREE DEEP AND ONLY TWO RUNGS WERE GUARDED (`:1750`). The acceptance rows are
    guarded by red worlds; the red worlds are guarded by the plant-removed control added at `:1706`
    because R1 passed vacuously; **and the driver both layers call was guarded by nothing.** Handed
    two well-formed artifacts with empty ledgers it reported `LENGTH left 0, right 0 -> SAME`,
    `A5 IDENTICAL ENTRY BY ENTRY`, `A6 BYTES EXACT IN BOTH WORLDS` and **rc 0**.

    **THE RULE IS OVER POPULATIONS AND NOT OVER THE LEDGER, AND THAT GENERALISATION WAS DRIVEN
    RATHER THAN REASONED.** §4 states R5's drive as *two artifacts whose LEDGERS are empty* — one
    instance — and writing the guard from the instance in front of the author is the named defect
    `:1715` already cost this plan two cycles. So each population a verdict ranges over was driven
    EMPTY WITH EVERY OTHER POPULATION THAT CAN INDEPENDENTLY BE FULL, at the build hand, and the
    sizes travel as literals `(ledger, sent, hashes)` because **HOW MANY OTHERS STAY FULL IS A FACT
    OF THE DEPENDENCY STRUCTURE AND NEVER THREE-MINUS-ONE**:

        LEDGER EMPTY, SENT FULL      (0, 2, 0)  A5 renders IDENTICAL over nothing; A6 is real.
                                     ONE other full, never two — the COMMS-SEND hashes are DERIVED
                                     from the ledger, so emptying it empties them, BY CONSTRUCTION
        SENT EMPTY, LEDGER FULL      (3, 0, 2)  A5 is real; A6 renders BYTES EXACT over nothing
        LEDGER HOLDS NO COMMS-SEND   (2, 2, 0)  both lists full, yet the cross-world line compares
                                     [] to [] and prints SAME

    HISTORICAL, KEPT VISIBLE RATHER THAN QUIETLY FIXED (`:1820`). This paragraph read *EMPTY WITH
    THE OTHERS FULL … all three are independently reachable*, written from §4's clause of the same
    shape. **BOTH WERE WITHDRAWN AS UNSATISFIABLE FOR THE LEDGER POPULATION** — a population claim
    about populations, asserted without reading their dependency structure. THE SUBSTANCE WAS ALWAYS
    MET and every landed verdict stands; the LITERAL FORM was unsatisfiable, and this module carried
    the withdrawn wording for a cycle after the plan withdrew it, so a close obeying §9 item 8 would
    have had to quote a clause the plan had already retracted.

    **A LEDGER-ONLY GUARD LEAVES THE SECOND AND THIRD PRINTING GREEN VERDICTS OVER NOTHING.** That
    is the same defect one population over, which is precisely how this row's own subject arrived.

    `what` and `side` are carried into the message because a refusal that does not say WHICH
    population was empty on WHICH artifact sends the reader back to the files to find out — and a
    reason nobody can act on is not a named reason.
    """
    if len(population) == 0:
        raise EmptyPopulation(
            "REFUSES rather than reporting a verdict over nothing: the %s population is EMPTY on "
            "the %s artifact. A COMPARISON OF NOTHING WITH NOTHING IS NOT A PASSING COMPARISON, "
            "IT IS AN ABSENT ONE." % (what, side))



def search_py_tree(root, terms):
    """A1's SEARCH SHAPE AS A FUNCTION, so R4 can drive it over a PLANTED tree as well as the real one.

    R4 asserts that an absence is a fact about the TREE and not about the QUERY. Proving that needs
    the query pointed at something whose answer is known by construction, and the only way to build
    one is to plant the token — which must never happen inside this repository: a planted `.py` left
    behind would red R4 for every later hand, and a `.py` written into `tests/` is outside this
    unit's fence besides. So the shape is factored out and the plant lives in a temporary tree.
    """
    hits = {term: [] for term in terms}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in (".git", "archive")]
        for fn in filenames:
            if not fn.endswith(".py"):
                continue
            path = os.path.join(dirpath, fn)
            try:
                with open(path, encoding="utf-8", errors="replace") as fh:
                    body = fh.read()
            except OSError:
                continue
            for term in terms:
                if term in body:
                    hits[term].append(path)
    return hits



# ---- THE ROWS -----------------------------------------------------------------------------



class EmptyPopulationCase(unittest.TestCase):
    """R5 — THE DRIVER REFUSES AN EMPTY POPULATION, EXHIBITED RATHER THAN STATED.

    THE LADDER IS THREE DEEP AND THIS MODULE BUILT TWO RUNGS (`:1750`). Acceptance rows are guarded
    by red worlds. Red worlds are guarded by the plant-removed control added at `:1706` because R1
    passed vacuously. **AND THE DRIVER BOTH LAYERS CALL WAS GUARDED BY NOTHING** — handed two
    well-formed artifacts with empty ledgers it returned `LENGTH left 0, right 0 -> SAME`,
    `A5 IDENTICAL ENTRY BY ENTRY`, `A6 BYTES EXACT IN BOTH WORLDS`, **rc 0**, and that command is
    the driven object every A5 and A6 artifact names for a second hand to re-run.

    **NOTHING ALREADY FILED IS WRONG, AND THE SCOPE STATEMENT IS PART OF THE ROW.** Every landed
    artifact named a real population of four entries and every verdict on them stands. **THE
    EVIDENCE IS GOOD AND ITS WARRANT WAS ABSENT, AND THOSE ARE DIFFERENT REPAIRS** — this class
    repairs the warrant and touches no verdict.

    THE ARTIFACTS HERE ARE SYNTHETIC AND KNOWN BY CONSTRUCTION, for R4's reason exactly: proving a
    driver's treatment of an EMPTY population needs a population whose emptiness is a fact of the
    fixture rather than an outcome of a run, and a kernel drive can only ever produce a full one.

    **WELL-FORMED HERE MEANS WELL-FORMED FOR THIS DRIVER — carrying every field the driver reads —
    AND THE CONTROL PROVES IT BY THE DRIVER ACCEPTING THE PAIR.** The envelope fields A5's
    in-process row compares (`record_id`, `seq`, the three time fields and the rest) are NOT read by
    `_compare` and are NOT carried here. That cap is stated rather than left for a reader to
    discover, because an unstated absence in a fixture is how a strawman passes for a subject.
    """

    #: DISTINCT FROM EACH OTHER, for the reason `MESSAGES` at the top of this module is distinct.
    SENT_MESSAGES = ("ALPHA-first-payload", "BRAVO-second-payload-which-is-longer")


    def write_pair(self, doc):
        """The same artifact on both sides, written to a fresh temporary directory."""
        d = tempfile.mkdtemp(prefix="ep30c2-r5-")
        paths = []
        for side in ("left", "right"):
            path = os.path.join(d, "%s.json" % side)
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(doc, fh, indent=2)
            paths.append(path)
        return paths

    def drive_compare(self, left, right):
        """THE LITERAL COMMAND §4 NAMES, run as a child process so the EXIT CODE is a real one.

        `AWIGOS_COMMIT_WIDTH` is scrubbed from the child's environment. `_compare` reads two files
        and builds no kernel, so the variable cannot change its answer — it is removed so the row's
        result does not depend on what the suite was invoked under, which is the same discipline
        `DocMapCase` applies to cwd.
        """
        env = dict(os.environ)
        env.pop("AWIGOS_COMMIT_WIDTH", None)
        return subprocess.run([sys.executable, THIS_FILE, "--compare", left, right],
                              capture_output=True, text=True, env=env, timeout=180)



    def test_the_returncode_assertions_carry_literals_so_one_constant_cannot_move_both_sides(self):
        """THE GUARD THAT KEEPS THIS REPAIR FROM BEING TIDIED AWAY, per the charter's rule that
        every verification probe lands as a regression test.

        The literal `2` above was established as load-bearing by DRIVING a mutation: with
        `REFUSED_EXIT` set to 1 the pre-repair row read `OK` while the driver exited 1, MEANING
        DIVERGENT. **That mutation was a build-time probe and a probe that does not land is a fact
        about one afternoon.** The literal looks like a magic number, the symbol looks tidier, and
        the tidying would restore the defect WITH EVERY ROW STILL GREEN.

        THE CONTROL IS THE HALF THAT MAKES THIS MEAN ANYTHING, AND IT RUNS FIRST, IN BOTH
        DIRECTIONS. A checker that never reports anything returns `[]` over this module and passes
        while asserting nothing — the defect A1 carries a control for and the one this estate meets
        most often.
        """
        # ---- THE CONTROL, ON SEEDED SOURCE, BOTH WAYS.
        symbol = ("class Seeded:\n"
                  "    def test_seeded_compares_a_returncode_to_a_symbol(self):\n"
                  "        self.assertEqual(proc.returncode, REFUSED_EXIT)\n")
        self.assertEqual(rows_comparing_a_returncode_to_a_symbol(symbol),
                         ["test_seeded_compares_a_returncode_to_a_symbol"],
                         "the checker did not report an assertion comparing a returncode to a "
                         "NAME, so its empty answer over this module says nothing")
        self.assertEqual(
            rows_comparing_a_returncode_to_a_symbol(symbol.replace("REFUSED_EXIT", "2")), [],
            "the checker reported an assertion that DOES carry a literal, so it cannot pass at all")

        # ---- AND THE ASSERTION ITSELF, OVER THIS MODULE'S OWN SOURCE.
        with open(THIS_FILE, encoding="utf-8") as fh:
            offenders = rows_comparing_a_returncode_to_a_symbol(fh.read())
        self.assertEqual(offenders, [],
                         "these rows assert a child process's exit code against a NAME this module "
                         "ALSO hands the driver, so the check and the checked share one constant "
                         "and moving it moves both sides together: %r" % (offenders,))



class DocMapCase(unittest.TestCase):
    """A8's AMENDED assertion, as a regression row rather than a one-time reading.

    THE ROW A8 NOW ASKS FOR: *no `.md` this unit touched is missing from the map*. The row it USED
    to ask for — that `tests/test_ep30_c2.py` appears in DEFECT 1 and then does not — CANNOT OCCUR:
    `inventory.py::walk` filters to `.md` AT SOURCE, so a `.py` file never enters its population and
    the predicted transition was a check that could not fail (ruled `:1676`, found by this unit's
    first builder). What replaces it is a claim that CAN be false, and this row is where it is held.

    THE TOUCHED SET IS THIS UNIT'S OWN MANIFEST, frozen deliberately: `DOC-MAP_v3.md` is fence and
    stays byte-unmoved, and the two ledger files are the standing duty every unit writes. Deriving
    the set from the tree would make the row a fact about the tree instead of about this unit.
    """

    #: THE `.md` PATHS THIS UNIT TOUCHES — fence member first, then the standing ledger duty.
    TOUCHED = (
        "DOC-MAP_v3.md",
        "planning/build/BUILD-PROGRESS_v3.md",
        "planning/build/DISPATCH-LEDGER.md",
    )

    @classmethod
    def setUpClass(cls):
        # RESOLVED AGAINST THIS FILE, NEVER AGAINST cwd. A row whose answer depends on where the
        # runner was invoked reds for a reason that is not its subject.
        root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
        with open(os.path.join(root, "DOC-MAP_v3.md"), encoding="utf-8") as fh:
            cls.docmap = fh.read()

    def test_A8_no_md_this_unit_touched_is_missing_from_the_map(self):
        for path in self.TOUCHED:
            self.assertIn(path, self.docmap,
                          "%s is a .md this unit touched and the map does not name it" % path)

    def test_A8_the_map_lookup_can_report_an_absence(self):
        """THE CONTROL, AND IT IS THE HALF THAT MAKES THE ROW ABOVE MEAN ANYTHING.

        `DOC-MAP_v3.md` is fifty thousand bytes of paths. A substring lookup against it will say
        `present` to a great many strings, so a row built only from the positive direction is a
        check that cannot fail — this estate's most recurring defect, and the one A1/R4 already pay
        a whole red world to exclude for `grep`. The same discipline is owed here.

        TWO DIRECTIONS OF ABSENCE, because they fail differently:

        1.  A COINED PATH — assembled at runtime and never written whole in any file, so this row
            cannot find itself the way R4's first drive did. Proves the lookup discriminates at all.
        2.  A NEAR MISS of a path that IS mapped — `_v4` beside a mapped `_v3`. Proves the lookup is
            not matching loosely, which a coined token alone would never catch.
        """
        coined = "zzq_coined_" + "path_no_map_holds.md"
        self.assertNotIn(coined, self.docmap,
                         "a coined path was found in the map, so the lookup cannot report an "
                         "absence and the row above asserts nothing")
        for mapped in self.TOUCHED:
            near_miss = mapped.replace("_v3.md", "_v4.md")
            if near_miss == mapped:
                continue
            self.assertNotIn(near_miss, self.docmap,
                             "%r was found, so the lookup is matching loosely and 'present' is not "
                             "evidence that the exact path is mapped" % near_miss)



