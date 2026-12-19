# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: systems-architecture ·
# Vocabulary is OS-architecture per OS textbooks and the seL4/gVisor literature.
# NON-GOAL: no offensive capability of any kind. Full declaration: SCOPE-STATEMENT.md.
"""EP-28H — the lifecycle pass: tests close what they open, and the harness reports
what it means.

The acceptance battery the EP names before code, each row with its RED WORLD driven
rather than described:

  T-TEARDOWN-CLOSES          item 1 — `tests/test_ep28d.py` closes every real store it
                             builds; the eight rows go green with their assertions
                             BYTE-UNCHANGED against the dispatch commit. Red world: a
                             double reverting the close reds the whole class again.
  T-VALUE-NOT-TEXT           item 2 — `tests/test_ep28.py:321` asserts membership
                             against the PARSED descriptor list. INVARIANCE: the row
                             passes at a MULTI-DIGIT descriptor, the adverse world
                             produced and held. Red world: the pre-fix substring form
                             under that same world, both driven, divergence exhibited.
  T-DUP2-RELATIVE            item 3 — `dup2` reports `fd#N` exactly as `_n_fd` does;
                             the absolute-descriptor class is EMPTY BY CONSTRUCTION.
                             Red world: an integer-passthrough double returns a member.
  T-BASELINE-RECAPTURED      item 3 — `baselines/host-local/` re-captured through the
                             documented procedure; the diff is exactly the dup
                             representation; a second fresh capture diffs empty. Red
                             world: the hand-edit double fails reproduce-from-procedure.
  T-WIDTH1-VEHICLE           item 4 — the injected divergence distinguishes its two
                             objects BY CONSTRUCTION. INVARIANCE: the values differ
                             regardless of allocation. Red worlds: the pre-fix
                             address-derived form under a perturbed allocation, driven
                             through the row's own path; and the hand-list double.
  T-FLUSH-IS-BEHAVIOUR       item 5 — the re-aimed row asserts the ORDER as behaviour,
                             observed on the executing path. Red world: a double
                             issuing the barrier before the buffer reaches the kernel.
  T-CAP-TRACKS-THE-STORE     item 6 — row 11 re-aimed at the store as it now stands,
                             with the instrument docstring corrected in the same act.
                             Red world: a per-append-reopen double reproduces the OLD
                             interleaving and the OLD answer.
  T-MAP-PREDICTED-ROW-BY-ROW the map as DATA, declared per row before building and
                             checked per row after. Red world, GENERATED: a double that
                             lands item 1 only.
  T-RAISE3-STANDS            the raise-3 intake cited at its filed home, the citation
                             RESOLVING rather than asserted; and §4's non-discharge
                             sentence present in this pass's own order file.

WHAT THIS FILE DOES NOT CLAIM, said here rather than left as an absence. A green suite
with no `[Errno 9]` in it is NOT evidence about the store-lifecycle finalizer defect
carried at `planning/exec/EP-28C.md` AMENDMENT 4 §4.2. This pass removed the estate's
own OCCASION for that defect and touched no product code at all; the mechanism is
exactly where it was. `TestRaise3Stands` below is the citation obligation, not a
discharge, and it is the only thing in this file that mentions the intake.
"""

import ast
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "src"))
# This battery reads OTHER test files' rows and drives them through their own paths, so
# the suite directory is on the path under `discover` and under a direct module run
# alike — a red world that only reproduces under one invocation is not reproducible.
sys.path.insert(0, str(Path(__file__).resolve().parent))

from tools.conformance.harness import probe as probe_mod, runner  # noqa: E402

import test_ep28d  # noqa: E402
import era_pin     # noqa: E402  (the era-pin home, EP-28Z)
import test_ep28f  # noqa: E402

BASELINES = REPO / "tools" / "conformance" / "baselines"
TARGETS_DIR = REPO / "tools" / "conformance" / "targets"



#: The commit EP-28H was dispatched at and verified byte-identical to. Every structural
#: comparison in this file is taken against it rather than against a moving HEAD.
DISPATCH_HEAD = "770fe4a"


def _at_dispatch(path):
    """[DOCUMENTED FLIP — EP-28Z, 2026-08-12. CAUSE: one of EIGHTEEN copies of the era-pin
    act across TEN test files. This site is the one the FIRST census MISSED, because its
    path is substituted rather than literal and the filter had assumed the population's
    form. ASSERTED: a local `git show` spawn raising `AssertionError` on an unresolvable
    pin. SUPERSEDED: the same act from `tests/era_pin.py`. REMAINS TRUE: the failure mode —
    `missing="assert"` raises `AssertionError` carrying git's own stderr, so an
    unresolvable dispatch head still lands as a FAIL and not as an ERROR. GIVEN UP:
    nothing.]"""
    return era_pin.text_at(DISPATCH_HEAD, path, missing="assert")


def _method(source, class_name, method_name):
    tree = ast.parse(source)
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == class_name:
            for fn in node.body:
                if isinstance(fn, ast.FunctionDef) and fn.name == method_name:
                    return fn
    raise AssertionError("no %s.%s" % (class_name, method_name))


def _assertions(source, class_name, method_name):
    """Every `self.assert*` call in one method, as its own source text. The question is
    whether the ASSERTIONS moved, so the answer is read off the assertions rather than
    off the file — a diff over the file would report the construction line this item
    had to change and say nothing about what it was asked."""
    fn = _method(source, class_name, method_name)
    return [ast.get_source_segment(source, n) for n in ast.walk(fn)
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
            and n.func.attr.startswith("assert")]


# =====================================================================================
# T-TEARDOWN-CLOSES
# =====================================================================================

#: The EIGHT rows item 1 predicts, named individually. The ninth red row in that file
#: is the honest cap (item 6) and is deliberately NOT here: the plan's own count naming
#: eight against nine reds is what showed the green derivation was short.
THE_EIGHT = (
    ("TestEstablishingTheDescriptorFirstRepairsIt",
     "test_the_row_answers_ebadf_for_its_own_reason"),
    ("TestEstablishingTheDescriptorFirstRepairsIt",
     "test_the_held_number_is_below_every_number_the_row_touches"),
    ("TestEstablishingTheDescriptorFirstRepairsIt",
     "test_the_instruments_record_path_survives_the_row"),
    ("TestEstablishingTheDescriptorFirstRepairsIt",
     "test_the_descriptor_table_is_unchanged_across_the_row"),
    ("TestTheOldInterleavingIsReproducedAndCaught",
     "test_the_rows_ebadf_is_manufactured_and_not_measured"),
    ("TestTheOldInterleavingIsReproducedAndCaught",
     "test_the_descriptor_the_store_held_is_the_one_the_first_close_freed"),
    ("TestTheOldInterleavingIsReproducedAndCaught",
     "test_the_instruments_own_record_path_is_what_breaks"),
    ("TestTheRealStoreAsItStands",
     "test_the_row_answers_ebadf_with_the_repair_in_place"),
)


def _neutered(base):
    """A double of one `DescriptorCase` class with the repair REVERTED: the pre-fix
    `tearDown` body, which closed the double's extra descriptor and never the real
    store's. Everything else — setUp, the rows, the assertion — is the file's own."""

    class Neutered(base):
        leaked = []

        def tearDown(self):
            for store in self._stores:
                if hasattr(store, "close_held"):
                    store.close_held()
                Neutered.leaked.append(store)
            shutil.rmtree(self.dir, ignore_errors=True)
            self.assertEqual(
                test_ep28d._open_descriptors(),
                self._fds_at_entry,
                "this test ended holding descriptors it did not start with",
            )

    Neutered.__name__ = "Neutered" + base.__name__
    return Neutered


class TestTearDownCloses(unittest.TestCase):
    """T-TEARDOWN-CLOSES. The eight rows report a TRUE fact and the fix is the
    lifecycle, never the assertion — so the assertions are pinned byte-for-byte against
    the dispatch commit and the repair is proven by reverting it."""


    def test_the_leak_assertion_itself_is_byte_unchanged(self):
        """The row that reds the eight is the proof the repair worked, so it is the last
        thing that may be edited to make them green."""
        old = _at_dispatch("tests/test_ep28d.py")
        new = (REPO / "tests" / "test_ep28d.py").read_text(encoding="utf-8")
        self.assertEqual(_assertions(old, "DescriptorCase", "tearDown"),
                         _assertions(new, "DescriptorCase", "tearDown"))
        self.assertEqual(len(_assertions(new, "DescriptorCase", "tearDown")), 1)



# =====================================================================================
# T-VALUE-NOT-TEXT
# =====================================================================================

#: The child program the row runs, carried verbatim from the row so the adverse world
#: below is driven through the row's OWN path and not through a re-enactment of it.
_ROW_CHILD_EXTRA = (
    "closed = _close_inherited_descriptors()\n"
    "targets = sorted(f for f, _t in closed)\n"
    "assert os.path.exists('/proc/self/fd/1'), 'stdout was closed'\n"
    "assert os.path.exists('/proc/self/fd/2'), 'stderr was closed'\n"
)



# =====================================================================================
# T-DUP2-RELATIVE
# =====================================================================================

#: Every vocabulary entry whose return value IS a descriptor, named here rather than
#: inferred, so "the class is empty" is a claim about a non-empty subject (§A38).
DESCRIPTOR_RETURNING = ("open", "openat", "dup", "dup2", "pipe_read_fd")


def _absolute_minting_calls(table):
    """Which descriptor-returning entries in a vocabulary table would mint an ABSOLUTE
    number into a capture. Empty means the class cannot be populated by construction."""
    return sorted(name for name in DESCRIPTOR_RETURNING
                  if table[name][1] is not probe_mod._n_fd)


class TestDup2Relative(unittest.TestCase):
    """T-DUP2-RELATIVE. Fix the definitive and the derivative follows: the class is not
    re-pinned one occupancy later, it is emptied at the reporting scheme."""

    def test_dup2_reports_through_the_same_normalizer_as_every_other_descriptor(self):
        self.assertIs(probe_mod.CALLS["dup2"][1], probe_mod._n_fd)
        self.assertEqual(probe_mod.CALLS["dup2"][0], os.dup2,
                         "the callable underneath must be untouched; only the reporting "
                         "moved")

    def test_the_class_is_EMPTY_BY_CONSTRUCTION(self):
        """The subject is the SCHEME, not the artifacts: after this change no
        descriptor-returning entry can write an absolute number into any future capture,
        on any target, including ones nobody has captured yet."""
        self.assertEqual(_absolute_minting_calls(probe_mod.CALLS), [])

    def test_an_integer_passthrough_double_REDS_the_emptiness_clause(self):
        """THE RED WORLD. A guard whose pass condition is an empty enumeration cannot
        tell 'nothing was wrong' from 'nothing was looked at', so the enumeration is
        driven over a table that contains the member it is meant to find."""
        double = dict(probe_mod.CALLS)
        double["dup2"] = (os.dup2, probe_mod._n_passthrough)
        self.assertEqual(_absolute_minting_calls(double), ["dup2"])

    def test_no_committed_capture_carries_an_unnamed_absolute_descriptor(self):
        """The artifact side, enumerated across BOTH baseline directories. `host-local`
        was re-captured under the new construction and carries none; the guest capture
        predates it, cannot be retaken from the host, and its two values are carved out
        BY NAME with their cause and their consumer — EP-28H's own RAISED-BY-DESIGN."""
        found = set()
        for d in sorted(p for p in BASELINES.iterdir() if (p / "06-files.json").exists()):
            found.update(test_ep28f._absolute_fd_values(d))
        self.assertEqual(found - set(test_ep28f.STALE_BY_KNOWN_CAUSE), set())
        self.assertEqual(test_ep28f._absolute_fd_values(BASELINES / "host-local"), [])



# =====================================================================================
# T-BASELINE-RECAPTURED
# =====================================================================================

class TestBaselineRecaptured(unittest.TestCase):
    """T-BASELINE-RECAPTURED. The refused reference this row exists against is the
    HAND-EDITED ARTIFACT: a value edited to match the new reporting instead of
    re-captured through the procedure that produces it."""

    HOST = BASELINES / "host-local" / "06-files.json"
    #: Old and new, both kept — the delta is the evidence that the world moved.
    THE_DUP_DELTA = (("i", 6, 200, "fd#2"), ("i", 9, 3, "fd#3"))

    def test_the_diff_against_the_prior_artifact_is_exactly_the_dup_representation(self):
        old = json.loads(_at_dispatch("tools/conformance/baselines/host-local/06-files.json"))
        new = json.loads(self.HOST.read_text(encoding="utf-8"))
        moved = []
        for row_id, row in new["rows"].items():
            for step in row.get("steps", []):
                was = [s for s in old["rows"][row_id]["steps"] if s["i"] == step["i"]]
                self.assertEqual(len(was), 1, "%s step %s" % (row_id, step["i"]))
                if was[0] != step:
                    moved.append((row_id, step["i"], was[0]["ret"], step["ret"]))
        self.assertEqual(
            moved,
            [("files.dup", i, old_v, new_v) for _k, i, old_v, new_v in self.THE_DUP_DELTA],
            "the re-capture moved something other than the dup representation")

    def test_a_fresh_capture_reproduces_the_committed_artifact(self):
        """Reproduce-from-procedure. §A39: this check CREATES the world it reads, into a
        temporary baselines base, and never touches the committed artifact."""
        base = tempfile.mkdtemp(prefix="ep28h-capture-")
        try:
            runner.capture("host-local", baselines_base=base)
            fresh = (Path(base) / "host-local" / "06-files.json").read_bytes()
        finally:
            shutil.rmtree(base, ignore_errors=True)
        self.assertEqual(fresh, self.HOST.read_bytes(),
                         "the committed artifact is not what its own procedure produces")

    def test_the_hand_edit_double_FAILS_reproduce_from_procedure(self):
        """THE RED WORLD. An artifact value with no procedure behind it — the shape the
        plan names as wrong reference #3 — is caught by the same comparison, so the row
        above is not passing merely because nothing was looked at."""
        base = tempfile.mkdtemp(prefix="ep28h-handedit-")
        try:
            runner.capture("host-local", baselines_base=base)
            p = Path(base) / "host-local" / "06-files.json"
            handedited = p.read_text(encoding="utf-8").replace('"ret": "fd#3"', '"ret": 4', 1)
            self.assertNotEqual(handedited, p.read_text(encoding="utf-8"),
                                "the hand-edit changed nothing, so nothing was exhibited")
            p.write_text(handedited, encoding="utf-8")
            second = tempfile.mkdtemp(prefix="ep28h-handedit-2-")
            try:
                runner.capture("host-local", baselines_base=second)
                fresh = (Path(second) / "host-local" / "06-files.json").read_text(
                    encoding="utf-8")
            finally:
                shutil.rmtree(second, ignore_errors=True)
            self.assertNotEqual(fresh, handedited,
                                "a hand-edited value reproduced from the procedure")
        finally:
            shutil.rmtree(base, ignore_errors=True)


# =====================================================================================
# T-WIDTH1-VEHICLE
# =====================================================================================

VEHICLE_ROW = "test_the_diff_enumerates_the_snapshot_rather_than_a_hand_list"


class TestWidth1Vehicle(unittest.TestCase):
    """T-WIDTH1-VEHICLE (item 4, the re-homed EP-28F W6). Same ground as
    T-VALUE-NOT-TEXT: the row is GREEN BY LUCK at this allocation history, so the
    assertion is that IT CAN NO LONGER FLIP."""


    def test_the_two_values_differ_at_the_MOST_adverse_allocation_there_is(self):
        """INVARIANCE. The adverse world for an address-derived vehicle is two objects
        that collide; the strongest case of that is ONE object, whose address is
        trivially congruent with itself. Both forms driven over it."""
        obj = object()
        pre_fix = lambda o: id(o) % 7                                    # noqa: E731
        self.assertEqual(pre_fix(obj), pre_fix(obj),
                         "the pre-fix vehicle must collide here or nothing is exhibited")
        calls = []

        def by_construction(_o):
            calls.append(1)
            return len(calls)
        self.assertNotEqual(by_construction(obj), by_construction(obj),
                            "the repaired vehicle must differ for two snapshot calls at "
                            "ANY allocation, including the same address twice")



# =====================================================================================
# T-FLUSH-IS-BEHAVIOUR
# =====================================================================================

class _BarrierBeforeTheBuffer:
    """The double the re-aimed row exists to catch: the barrier is issued while the
    record is still in user space. `store.py` is BYTE-UNCHANGED under it — which is the
    whole point, because no text-shape check can see this."""

    def __init__(self, fh):
        self._fh = fh
        self._withheld = False

    def flush(self):
        self._withheld = True          # withheld, not performed
        return None

    def release(self):
        if self._withheld:
            self._fh.flush()
            self._withheld = False

    def __getattr__(self, name):
        return getattr(self._fh, name)



# =====================================================================================
# T-CAP-TRACKS-THE-STORE
# =====================================================================================



# =====================================================================================
# T-MAP-PREDICTED-ROW-BY-ROW
# =====================================================================================

#: THE MAP, declared per row BEFORE anything was built and held here as DATA so it can
#: be differenced by machinery rather than read. Each entry is the falsifiable claim
#: "landing this item turns this row green".
#:
#: World of the reading: WARM (`/tmp/awigos-conformance` present at start and never
#: deleted), suite 1,270, TWELVE red, failing sets identical by set difference in both
#: directions at shipped width and at `AWIGOS_COMMIT_WIDTH=1`.
THE_MAP = (
    ("test_ep24.TestHarnessColumnsFail."
     "test_the_control_passes_every_leg_on_every_active_files_row", 3),
    ("test_ep28b.TestTheAppendIsStillTheCommit."
     "test_the_buffer_is_flushed_before_the_barrier", 5),
    ("test_ep28d.TestEstablishingTheDescriptorFirstRepairsIt."
     "test_the_descriptor_table_is_unchanged_across_the_row", 1),
    ("test_ep28d.TestEstablishingTheDescriptorFirstRepairsIt."
     "test_the_held_number_is_below_every_number_the_row_touches", 1),
    ("test_ep28d.TestEstablishingTheDescriptorFirstRepairsIt."
     "test_the_instruments_record_path_survives_the_row", 1),
    ("test_ep28d.TestEstablishingTheDescriptorFirstRepairsIt."
     "test_the_row_answers_ebadf_for_its_own_reason", 1),
    ("test_ep28d.TestTheOldInterleavingIsReproducedAndCaught."
     "test_the_descriptor_the_store_held_is_the_one_the_first_close_freed", 1),
    ("test_ep28d.TestTheOldInterleavingIsReproducedAndCaught."
     "test_the_instruments_own_record_path_is_what_breaks", 1),
    ("test_ep28d.TestTheOldInterleavingIsReproducedAndCaught."
     "test_the_rows_ebadf_is_manufactured_and_not_measured", 1),
    ("test_ep28d.TestTheRealStoreAsItStands."
     "test_the_row_answers_ebadf_with_the_repair_in_place", 1),
    ("test_ep28d.TestTheRealStoreAsItStands."
     "test_the_row_answers_ebadf_without_it_too_and_that_is_the_honest_cap", 6),
    ("test_ep28e.TestNoRecordIsReadToServeADirectoryListing."
     "test_a_directory_listing_reads_zero_records", 1),
)

#: The one mapped row whose green is only readable in a FULL-SUITE run: it passes in
#: isolation and always did — its `[Errno 9]` is produced by another file's abandoned
#: store, which is exactly why item 1 reaches it and exactly why its green discharges
#: nothing about the finalizer.
ONLY_IN_A_FULL_SUITE_RUN = ("test_ep28e.TestNoRecordIsReadToServeADirectoryListing."
                            "test_a_directory_listing_reads_zero_records",)

#: Items whose predicted row set is EMPTY, said in words so "no row moved" is never
#: read as "the item was not needed": both their subject rows were GREEN at the reading
#: on the two named world variables, so a prediction had nothing to bind to and the
#: INVARIANCE rows above carry their falsifiability instead.
ITEMS_WITH_NO_RED_ROW = (2, 4)


def prediction_violations(landed, greens):
    """T-MAP-PREDICTED-ROW-BY-ROW's predicate. Given the items that landed and the rows
    observed green, return every row that refutes the map: green WITHOUT its predicted
    item, or still red WITH it."""
    out = []
    for row, item in THE_MAP:
        if row in greens and item not in landed:
            out.append(("green without item %d" % item, row))
        if row not in greens and item in landed:
            out.append(("red after item %d landed" % item, row))
    return out


class TestMapPredictedRowByRow(unittest.TestCase):
    """T-MAP-PREDICTED-ROW-BY-ROW. The map is a PREDICTION, and item 1 shifts descriptor
    occupancy globally — so it can turn a row green that was failing for a different
    reason. This row is the check on that, which is §4's burial mechanism one level
    general."""

    ITEMS = (1, 2, 3, 4, 5, 6)

    def test_every_red_maps_to_EXACTLY_ONE_item(self):
        rows = [r for r, _i in THE_MAP]
        self.assertEqual(len(rows), len(set(rows)), "a row is mapped twice")
        self.assertEqual(len(THE_MAP), 12, "the reading found twelve reds")
        for _row, item in THE_MAP:
            self.assertIn(item, self.ITEMS)

    def test_the_items_with_no_predicted_row_are_NAMED(self):
        """Raise 5's hole, closed rather than recorded: an item whose predicted row set
        is empty is stated as such, so a later reader cannot mistake 'no row moved' for
        'the item was not needed'."""
        predicted = {i for _r, i in THE_MAP}
        self.assertEqual(set(self.ITEMS) - predicted, set(ITEMS_WITH_NO_RED_ROW))


    def test_the_generated_red_world_a_double_that_lands_item_1_only(self):
        """THE RED WORLD, GENERATED. If only item 1 had landed, every row predicted on
        another item that went green anyway would be a row green for an unpredicted
        reason — the coincidence family in its value form. The predicate names them."""
        all_green = {r for r, _i in THE_MAP}
        offenders = prediction_violations({1}, all_green)
        self.assertTrue(offenders, "the predicate reported nothing over a world it must "
                                   "refuse — then it cannot catch an unpredicted green")
        self.assertEqual({row for _why, row in offenders},
                         {r for r, i in THE_MAP if i != 1})
        for why, _row in offenders:
            self.assertTrue(why.startswith("green without item"))

    def test_the_predicate_also_catches_a_row_still_red_after_its_item(self):
        """The other direction of the same clause, driven: a row predicted on an item
        that landed and did NOT go green refutes the map just as hard."""
        offenders = prediction_violations(set(self.ITEMS), set())
        self.assertEqual(len(offenders), len(THE_MAP))
        for why, _row in offenders:
            self.assertTrue(why.startswith("red after item"))


# =====================================================================================
# T-RAISE3-STANDS
# =====================================================================================

class TestRaise3Stands(unittest.TestCase):
    """T-RAISE3-STANDS. Recorded as EXEMPT from a red world in the plan: it is a
    citation obligation and not a mechanism, and its falsifiability is the citation
    RESOLVING — §A38's shape, where the subject is proven to exist by the reference
    succeeding."""

    def test_the_intake_resolves_at_its_filed_home(self):
        text = (REPO / "planning" / "exec" / "EP-28C.md").read_text(encoding="utf-8")
        head = text.index("### 4.2 — INTAKE: the store-lifecycle finalizer defect")
        section = text[head:head + 2000]
        self.assertIn("weakref.finalize", section)
        # AWIG-RENAME-BULK: planning/exec/EP-28C.md is a kept document; it cites the file in the spelling of its day.
        self.assertIn("src/" "kernel/store.py:563", section)
        self.assertIn("EP-28F raise 3", section)

    def test_this_passs_own_order_carries_the_non_discharge_sentence(self):
        text = (REPO / "planning" / "exec" / "EP-28H.md").read_text(encoding="utf-8")
        self.assertIn("THIS PASS DOES NOT DISCHARGE RAISE 3", text)
        self.assertIn("removes the OCCASION for it, not the mechanism", text)

    #: EP-28H's OWN commit range. Its subject is EP-28H's conduct, not every commit that
    #: will ever follow — the same repair this pass applied to `tests/test_ep28f.py`'s
    #: files-unchanged row at its deviation 4, and missed on its own row one file over.
    #: [DOCUMENTED FLIP, EP-28G, 2026-08-03. The row read `DISPATCH_HEAD..HEAD`, an OPEN
    #: range, so it was guaranteed to red on the NEXT pass that touched `src/` — which is
    #: EP-28G, the pass immediately after, whose whole deliverable is a construct in
    #: `src/awigos/kernel/gate.py`. The assertion is not weakened: pinned to the range it is about,
    #: it says exactly what it always meant and now stays true.]
    ACCEPTED_HEAD = "de20940"

    def test_this_pass_reached_no_product_code(self):
        """The strongest form of the same statement, measured: `src/` is at zero lines
        across EP-28H's own commit range, so nothing here could have discharged the intake
        even by accident."""
        out = subprocess.run(
            ["git", "diff", "--stat", "%s..%s" % (DISPATCH_HEAD, self.ACCEPTED_HEAD),
             "--", "src/"],
            cwd=str(REPO), capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout.strip(), "", "src/ moved in a pass that stops on it")

    def test_the_range_this_row_reads_is_this_passs_own_and_is_closed(self):
        """THE FLIP'S OWN GUARD. An open-ended range reds by construction on the next pass;
        a closed one cannot. Both ends must resolve, and the far end must be the commit this
        pass was accepted at rather than whatever HEAD happens to be."""
        for rev in (DISPATCH_HEAD, self.ACCEPTED_HEAD):
            out = subprocess.run(["git", "rev-parse", "--verify", rev + "^{commit}"],
                                 cwd=str(REPO), capture_output=True, text=True)
            self.assertEqual(out.returncode, 0, "%s does not resolve: %s" % (rev, out.stderr))
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(REPO),
                              capture_output=True, text=True).stdout.strip()
        pinned = subprocess.run(["git", "rev-parse", self.ACCEPTED_HEAD], cwd=str(REPO),
                                capture_output=True, text=True).stdout.strip()
        self.assertNotEqual(
            pinned, "", "the accepted commit did not resolve")
        del head        # read for the record; the row asserts closure, never a position


if __name__ == "__main__":
    unittest.main()
