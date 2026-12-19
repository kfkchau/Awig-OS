# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (an active rule set partitioned into a carried slice, a protected constitution and a sleeping
# remainder; tier vocabularies held as category packs and a policy rule; a checker over which answer tier may
# write which trace tier). Host-side readers over the record: no body, no founding bump, no guest boot.
# NON-GOAL: no offensive capability. Validate by reading and by the unit's own tests. Full declaration:
# SCOPE-STATEMENT.md.
"""C9-P9a-THE-SLICE-AND-THE-TRACE-AS-READERS (planning/exec/C9-P9a-THE-SLICE-AND-THE-TRACE-AS-READERS.md,
RE-MINT 2, whole-file sha256 5a94a19d...; archi countersign :6347). Two readers over the record and a checker.

  A1  THE CLASS READER      `Views.rule_class` over TWO fixtures (the founded world; a working world built
                            through the real doors); a world with no lifecycle pack REFUSES by name.
  A2  THE PARTITION         `Views.descent_partition`: carried / protected / sleeping disjoint, their union the
                            active set exactly, nothing written; the founded world's carried slice is EMPTY
                            and `cited_protected` is 1148 over 113 ops (F1's measured number).
  A3  THE SET DECIDES       carried[op] united with cited_protected[op] EQUALS `region_bundle(...)["sealed"][op]`;
                            a decision through the built RegionGate cites the digest the partition computes;
                            the same decision with one carried rule altered reds U3 by name.
  A4  THE TIER ROWS         two category packs by AMEND-PACK and one policy rule (a MAPPING) by CREATE-RULE,
                            read back; the checker holds no tier name; a JSON-text value is refused by name.
  A5  THE LAWFUL REGION     `region.cell_lawful` (all 20 cells vs the rows) and `region.silence_lawful`.
  A6  NOTHING ELSE MOVES    ATTESTED_MEMBERS, src/awigos/body and the founding pack unchanged.
  A7  THE BYTE HOLDS        `era_pin.excise_marked` and the three re-pointed whole-file pins, three conditions.
  Doors  every A0 probe lands as a test: the carrier of the packs, the shapes of the policy value, the about-rule
         polarity, the runtime op's own rule.

PLANTS (L19): each plant runs the SAME check function the real assertion runs over a mutated reader or result
and shows it red. Host only; no test here boots anything."""

import ast
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "src"))
sys.path.insert(0, HERE)

import era_pin                                                    # noqa: E402
import rebase_pin                                                 # noqa: E402
import era_base                                                   # noqa: E402  AWIG-RENAME-R2: a pathspec that names nothing is refused (tests/era_base.py)

#: HEAD immediately before this unit's own edits (autosync 2026-10-05 03:06:23): founding 1.84.0, pack ddab5fe7.
BASE_REV = "6b0d85ebe7c22f138c9492cebff50821b121e819"
#: THE CLOSED RANGE this unit's "no body or founding file changed" property is about (C9-P3e-A RE-MINT 1, archi :6397): the
#: unit's last-touch commit, found from the board's close line (:6357, read 2026-10-05 06:58) and the git log. An open-ended
#: diff against the live tree is a forever-claim that every later lawful unit falsifies.
LANDED_REV = "92eb90a8f680d5f4288641bf39bad1e0c4100c48"
#: The first commit of C9-P3e-A's body edit (src/awigos/body/vmx.c, pmm.c, body.h): the plant's range runs over it and must red.
PLANT_REV = "d9bae40028466a15d8ce9a11a61b7aa432a5ab5d"
BEGIN_LINE = "# ---- C9-P9a BEGIN (planning/exec/C9-P9a-THE-SLICE-AND-THE-TRACE-AS-READERS.md)"
END_LINE = "# ---- C9-P9a END"
TAG = "C9-P9a"
VIEWS_PATH, REGION_PATH = "src/awigos/kernel/views.py", "src/awigos/kernel/region.py"

ANSWER_TIERS = ["live-open", "live-held", "sealed-set", "replayed", "cast"]
TRACE_TIERS = ["full-row", "chained-stamp", "boot-event", "named-silence"]
MINIMUM = {"live-open": "full-row", "live-held": "full-row", "sealed-set": "full-row",
           "replayed": "chained-stamp", "cast": "boot-event"}
ABOUT_WHEN = [{"action": "CREATE-RULE"}, {"action": "AMEND-PACK"}]
DEMO_OP, ABOUT_OP = "P9A-DEMO-OP", "P9A-ABOUT-OP"
REAL_OPS = ("WRITE-ACTIVITY", "RECEIPT", "TICK")           # read from the registry at A0 (A0-census.txt)



def _op_def(rule):
    return {"description": "test-world op citing one rule", "params": {"tag": "required"},
            "law_cited": rule, "object_param": "tag", "checks": [], "payload_from": ["tag"],
            "structural_params": ["tag"]}



def _record_state(store):
    rows = store.all()
    return len(rows), rows[-1]["seq"], rows[-1].get("chain")


# ---- the check functions the real assertions AND the plants both run (a plant is red through the same check) ----

def check_partition(case, part, active_ids):
    """A2's arithmetic: three disjoint class parts whose union is the active set exactly."""
    c, p, s = set(part["carried_all"]), set(part["protected"]), set(part["sleeping"])
    for name, (a, b) in (("carried/protected", (c, p)), ("carried/sleeping", (c, s)), ("protected/sleeping", (p, s))):
        case.assertFalse(a & b, "parts overlap (%s): %s" % (name, sorted(a & b)))
    case.assertEqual(len(part["carried_all"]) + len(part["protected"]) + len(part["sleeping"]),
                     len(active_ids), "parts do not sum to the active set (a rule doubled or dropped)")
    case.assertEqual(c | p | s, set(active_ids), "the union of the parts is not the active set")


def check_class_reader(case, reader, active_ids, expected):
    """A1: every active rule's class equals the expected one (founded rules founding first)."""
    for rid in sorted(active_ids):
        want = expected.get(rid, "founding")
        case.assertEqual(reader(rid), want, "%s classed %r, expected %r" % (rid, reader(rid), want))


def check_walk(case, fn, views):
    """A5: all 20 cells of `fn` against the set RECOMPUTED FROM THE ROWS (ranks from the trace pack's own order,
    the minimum from the policy row), never a literal list."""
    packs = views.category_packs()
    answers = list(packs["survival-answer-tiers"]["levels"])
    rank = {t: i for i, t in enumerate(packs["survival-trace-tiers"]["levels"])}
    minimum = views.policy_value("survival-trace-minimum")
    want = {(a, t) for a in answers for t in rank if rank[t] <= rank[minimum[a]]}
    got = {(a, t) for a in answers for t in rank if fn(a, t)}
    case.assertEqual(len(answers) * len(rank), 20)
    case.assertEqual(got, want, "the cells lawful differ from the rows: extra %s, missing %s"
                     % (sorted(got - want), sorted(want - got)))
    return got


def check_silence(case, fn):
    """A5: the named silence is lawful only with the final act present and nothing running above shed."""
    for final in (True, False):
        for running in ([], ["tick-watcher"]):
            case.assertEqual(fn(final, running), final and not running,
                             "silence_lawful(final=%s, running=%s)" % (final, running))



# ================================================================================================ A6
class A6NothingElseMoves(unittest.TestCase):

    @staticmethod
    def _range_files(base, landed):
        # AWIG-RENAME-R2: both ends are OLD commits; the pathspec must name something there, and either layout is read
        paths = era_base.require_tracked(base, "src/awigos/body", "src/awigos/founding", both_layouts=True)
        return subprocess.run(["git", "diff", "--name-only", base, landed, "--"] + paths,
                              cwd=REPO, capture_output=True, text=True)

    def test_the_closed_range_comparison_reds_over_a_range_that_holds_a_body_change(self):
        # PLANT (L19): the SAME comparison over BASE_REV..PLANT_REV (C9-P3e-A's first body edit) must name body files.
        have = subprocess.run(["git", "cat-file", "-e", PLANT_REV + "^{commit}"], cwd=REPO, capture_output=True, text=True)
        self.assertEqual(have.returncode, 0, "commit %s is absent: a shallow clone cannot hold this plant" % PLANT_REV)
        out = self._range_files(BASE_REV, PLANT_REV)
        self.assertEqual(out.returncode, 0)
        # AWIG-RENAME-BULK: PLANT_REV is an old commit; it names the file under whichever layout that commit holds.
        names = out.stdout.split()
        self.assertTrue("src/awigos/body/vmx.c" in names or "src/body/vmx.c" in names, names)



# ================================================================================================ A7
def _import_pin_modules():
    import importlib
    return (importlib.import_module("test_c9_p5b_the_write_founded"),
            importlib.import_module("test_c9_p5c_the_copier_program"),
            importlib.import_module("test_c9_p5d_the_installed_worlds_first_boot"))


def _run_pin(cls, method, patched):
    """Run ONE real pin method with `_pair` patched so the live text of the named paths is replaced; returns the
    TestResult."""
    original = cls._pair

    def pair(self, path):
        b, l = original(self, path)
        return (b, patched[path](l)) if path in patched else (b, l)
    result = unittest.TestResult()
    with mock.patch.object(cls, "_pair", pair):
        cls(method).run(result)
    return result


def _live(path):
    with open(os.path.join(REPO, path), encoding="utf-8") as f:
        return f.read()



# ================================================================================================ A7 (4)-(6)
#: era_pin.py's pre-unit text (git 15b469bb6) as the rename pass wrote it (the move-and-words pass applied to that text; checked by
#: hashpin_check-style re-run: EQUAL): the constant four earlier tests pin and which this unit's block must excise back to.
#: AWIG-RENAME-BULK re-pin; the pre-rename digest of the unrenamed text is OLD_ERA_PIN_SHA_UNRENAMED.
OLD_ERA_PIN_SHA = "2d0b732f2e5c1ca9b647d4ce1698c4d8a5f8c1f3d5a5dd16e0b7bc4b5eb7fd78"
OLD_ERA_PIN_SHA_UNRENAMED = "19ebf106bcdd82753d46b5eb34146ee31c04e909dd9458b376e0271a4236eb87"
ERA_PIN_REL = "tests/era_pin.py"


def _era_pin_pins():
    """(name, module, test class, method) for the four sha pins re-pointed by RE-MINT 3."""
    import importlib
    out = []
    for name in ("test_ep36", "test_ep39", "test_ep41b", "test_ep43"):
        mod = importlib.import_module(name)
        cls = next(o for o in vars(mod).values()
                   if isinstance(o, type) and issubclass(o, unittest.TestCase)
                   and hasattr(o, "test_a6_era_pin_is_byte_untouched"))
        out.append((name, mod, cls, "test_a6_era_pin_is_byte_untouched"))
    return out


def _run_era_pin_pin(mod, cls, method, era_pin_path):
    """Run ONE real pin method with the module's `ERA_PIN_PATH` pointed at `era_pin_path`; returns the TestResult."""
    result = unittest.TestResult()
    with mock.patch.object(mod, "ERA_PIN_PATH", era_pin_path):
        cls(method).run(result)
    return result


class A7EraPinBlockAndTheFourShaPins(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pins = _era_pin_pins()
        cls.scratch = tempfile.mkdtemp(prefix="c9-p9a-erapin-")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.scratch, ignore_errors=True)

    def _copy(self, name, mutate):
        path = os.path.join(self.scratch, name)
        with open(os.path.join(REPO, ERA_PIN_REL), "rb") as f:
            text = f.read().decode("utf-8")
        with open(path, "wb") as f:
            f.write(mutate(text).encode("utf-8"))
        return path

    # -- condition (4): ONE marked block, markers alone on their lines at module level, excising to the old bytes
    def test_era_pin_carries_one_marked_block_and_excision_restores_the_pre_unit_bytes(self):
        import hashlib
        with open(os.path.join(REPO, ERA_PIN_REL), "rb") as f:
            raw = f.read()
        text = raw.decode("utf-8")
        text = era_pin.excise_marked(text, "AWIG-RENAME-U1", expected=1)   # AWIG-RENAME-U1: the file's later block, excised first
        lines = text.splitlines()
        self.assertEqual(lines.count(BEGIN_LINE), 1)                  # alone on its line, no indent (module level)
        self.assertEqual(lines.count(END_LINE), 1)
        b, e = lines.index(BEGIN_LINE), lines.index(END_LINE)
        self.assertLess(b, e)
        outside = era_pin.excise_marked(text, TAG, expected=1)
        for label, hit in (("import re", lambda l: l == "import re"),
                           ("_MARKER_LINE", lambda l: l.startswith("_MARKER_LINE = ")),
                           ("excise_marked", lambda l: l.startswith("def excise_marked("))):
            inside_hits = [i for i in range(b, e + 1) if hit(lines[i])]
            self.assertEqual(len(inside_hits), 1, label)              # ALL three inside the one block, once each
            self.assertEqual([l for l in outside.splitlines() if hit(l)], [], label)   # and nowhere outside it
        self.assertEqual(hashlib.sha256(era_pin.excise_marked(text, TAG, expected=1).encode("utf-8")).hexdigest(),
                         OLD_ERA_PIN_SHA)
        # AWIG-RENAME-BULK: the pre-unit blob (git 15b469bb6) is the unrenamed text; it still hashes to the pre-rename digest, and the
        # excised head is byte-equal to the rebase commit's era_pin.py with the same two later blocks excised (nothing outside the
        # marked blocks changed since the rebase commit).
        self.assertEqual(hashlib.sha256(era_pin.blob_at("15b469bb6", ERA_PIN_REL, missing="assert")).hexdigest(),
                         OLD_ERA_PIN_SHA_UNRENAMED)
        at_rebase = era_pin.text_at(rebase_pin.REBASE_COMMIT, ERA_PIN_REL, missing="assert")
        at_rebase = era_pin.excise_marked(era_pin.excise_marked(at_rebase, "AWIG-RENAME-U1", expected=1), TAG, expected=1)
        self.assertEqual(era_pin.excise_marked(text, TAG, expected=1).encode("utf-8"), at_rebase.encode("utf-8"))

    def test_the_four_sha_pins_name_the_same_old_constant_and_hold(self):
        for name, mod, cls, method in self.pins:
            with open(os.path.join(HERE, name + ".py"), encoding="utf-8") as f:
                src = f.read()
            self.assertEqual(src.count(OLD_ERA_PIN_SHA), 1, name)     # the SAME constant, not a new one
            self.assertIn('excise_marked(fh.read().decode("utf-8"), "C9-P9a", expected=1)', src, name)
            result = _run_era_pin_pin(mod, cls, method, os.path.join(REPO, ERA_PIN_REL))
            self.assertEqual((result.testsRun, result.failures, result.errors), (1, [], []), name)

    # -- condition (5): one byte outside the block, in a copy of era_pin.py, reds each of the four
    def test_PLANT_one_byte_outside_the_block_reds_each_of_the_four_pins(self):
        path = self._copy("outside.py", lambda t: t.replace("import json\n", "import  json\n", 1))
        for name, mod, cls, method in self.pins:
            result = _run_era_pin_pin(mod, cls, method, path)
            self.assertEqual(len(result.failures), 1, name)
            self.assertEqual(result.errors, [], name)                 # a failed comparison, not a crash

    def test_PLANT_a_second_block_or_a_missing_block_reds_each_of_the_four_pins(self):
        def second(text):
            i, j = text.index(BEGIN_LINE), text.index(END_LINE) + len(END_LINE) + 1
            return text + text[i:j]
        for label, mutate in (("second block", second),
                              ("no block", lambda t: era_pin.excise_marked(t, TAG, expected=1)),
                              ("other tag", lambda t: t + "# ---- OTHER BEGIN\nx = 1\n# ---- OTHER END\n")):
            path = self._copy("plant.py", mutate)
            for name, mod, cls, method in self.pins:
                result = _run_era_pin_pin(mod, cls, method, path)
                self.assertEqual(len(result.failures) + len(result.errors), 1, "%s / %s" % (name, label))

    def test_a_byte_inside_the_block_is_not_what_the_pins_watch(self):
        path = self._copy("inside.py", lambda t: t.replace("RE-MINT 3: `import re`", "RE-MINT 3: `import  re`", 1))
        for name, mod, cls, method in self.pins:
            result = _run_era_pin_pin(mod, cls, method, path)
            self.assertEqual((result.failures, result.errors), ([], []), name)



if __name__ == "__main__":
    unittest.main()
