# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (two SYSTEM-only record kinds written through the gate's one activity-writing operation, a gate step that
# decides each of them against the owner's recorded table, a switch and the plan, a reader of the rows, writers that apply
# the plan, and plants that make each check red). Host-side only: nothing is booted, no guest. NON-GOAL: no offensive
# capability. Validate by reading and by the unit's own tests. Full declaration: SCOPE-STATEMENT.md.
"""C9-P9g-THE-SHED-AND-SEAL-ACTS (planning/exec/C9-P9g-THE-SHED-AND-SEAL-ACTS.md, RE-MINT 1, whole-file sha256
3aee0e5a788aac54; archi countersign :6688, mtr orbit-clear :6693). The gate executes the owner's table and records each
step, then seals.

  A1  THE KINDS, THE TABLE, THE READER   `function-shed` and `survival-seal`, each citing SURVIVAL-ACT-RECORDED through
                                         `Views.INCARNATION_ROW_RULES`; `Views.survival_acts` reads the rows back in order;
                                         the `# C9-P9g` block sits after the C9-P9f block, outside every closed range.
  A2  THE GATE DECIDES THEM              the first lawful row is DECIDED; each of (a)-(i) is REFUSED citing the rule with its
                                         own message; each check has a plant (the gate built with exactly that check removed)
                                         shown red by the same case function, and the removed branch is shown refusing the
                                         first lawful row.
  A3  THE WRITERS                        `boot.shed_function`, `seal_survival`, `descend`: the P9b fixture's eight steps in the
                                         oracle's order then the seal; the active rules byte-equal before and after.
  A4  TWO KINDS AND NO WAY TO CHANGE LAW the family is exactly two kinds, SYSTEM-only and closed; the writers call no
                                         operation but WRITE-ACTIVITY (the call-site print).
  A5  NOTHING ELSE MOVES                 ATTESTED_MEMBERS 93, src/awigos/body 34, no new src file; the closed range BASE_REV..LANDED_REV
                                         names exactly the three src files.

PLANTS (L19): a plant runs the SAME case function the real assertion runs, over the gate built with one check removed
(the real function's own source with that SURV-CHECK block cut out) or over a stand-in, and shows it red. Host only."""

import ast
import inspect
import os
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from collections.abc import Mapping
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "src"))
sys.path.insert(0, HERE)

import era_pin                                                    # noqa: E402
import test_c9_p9b_the_priority_table_and_the_needs as p9b        # noqa: E402 — fixture, oracle, the names of the packs

#: HEAD immediately before this unit's own edits (A0 (i), 2026-10-08): the base of the closed range.
BASE_REV = "4907a9015ce54bc1496bf9e34caf03823bdb0db4"
#: THE CLOSED RANGE (archi's closed-range rule :6397): the unit's landing commit — the last commit that touched a src file —
#: filled at the close from `git log -1 -- src/awigos/kernel/views.py src/awigos/kernel/gate.py src/awigos/kernel/boot.py`. Stated over
#: BASE_REV..LANDED_REV, a range that cannot grow.
LANDED_REV = "f686470699044e24935410b3449feee656bef2df"
#: The plant's base: C9-P9f's landing commit. The range PLANT_BASE..BASE_REV holds C9-P3e's src/awigos/body/vmx.c edit, so the same
#: comparison over it must name a body file.
PLANT_BASE = "74387054b3e43821d8666400c181485c59efb0b7"
RANGE_SRC_FILES = ["src/awigos/kernel/boot.py", "src/awigos/kernel/gate.py", "src/awigos/kernel/views.py"]

SHED, SEAL, RULE = "function-shed", "survival-seal", "SURVIVAL-ACT-RECORDED"
RES, REC = p9b.RES, p9b.REC
ZERO = {r: 0 for r in RES}
VEHICLE = "TEST-PEN-VEHICLE"
VIEWS_PATH, GATE_PATH, BOOT_PATH = ("src/awigos/kernel/views.py", "src/awigos/kernel/gate.py", "src/awigos/kernel/boot.py")
TAG = "C9-P9g"


def read(rel):
    with open(os.path.join(REPO, rel), encoding="utf-8") as f:
        return f.read()


# ------------------------------------------------------------------------------------------------------------ worlds
_DIRS = []


def tearDownModule():
    for d in _DIRS:
        shutil.rmtree(d, True)



def shed_data(plan, i):
    """The lawful row of step `i`, composed BY HAND from the plan (never through boot.shed_function): (about, data)."""
    s = plan["steps"][i]
    return s["function"], {"kind": SHED, "function": s["function"], "step": i, "of": len(plan["steps"]),
                           "from_form": s["from_form"], "to_form": s["to_form"], "forced_by": s["forced_by"],
                           "final_act": s["final_act"], "budget": dict(plan["budget"])}


def whole_digest(w):
    return w.views.descent_partition([], registered=w.gate.list())["whole_digest"]



def fits_budget(w):
    """A budget whose plan FITS and has at least one step: the richest totals less one in storage (so one step is needed)."""
    b = {r: p9b.RICHEST[r] for r in RES}
    b["storage"] -= 1
    plan = w.views.descent_plan(b)
    assert plan["status"] == "FITS" and len(plan["steps"]) >= 1, plan["status"]
    return b


# ------------------------------------------------------------------------------------------------------------ the cases
# Each case builds its own world, makes ONE attempt that should fail ONE check, and returns the attempt tuple. EXPECT names
# the fragment of the message that check alone writes. `defects(name)` is the check the real tests and the plants share.



# --------------------------------------------------------------------------------------------------- the plants' gate
def _cut(source, name):
    """`source` with the SURV-CHECK block `name` removed (markers included); exactly one such block must exist."""
    pat = re.compile(r"^[ \t]*# SURV-CHECK %s BEGIN\n.*?^[ \t]*# SURV-CHECK %s END\n" % (re.escape(name), re.escape(name)),
                     re.S | re.M)
    out, n = pat.subn("", source)
    assert n == 1, "the block %r occurs %d times" % (name, n)
    return out



def call_site_defects(source):
    """A4's check: over the source of boot.py, the three writers' `.execute(...)` call sites are exactly the two
    WRITE-ACTIVITY ones (shed_function, seal_survival), `descend` calls none, and no other operation is named."""
    tree = ast.parse(source)
    sites = []
    for fn in ast.walk(tree):
        if isinstance(fn, ast.FunctionDef) and fn.name in ("shed_function", "seal_survival", "descend"):
            for node in ast.walk(fn):
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "execute":
                    arg = node.args[0] if node.args else None
                    sites.append((fn.name, arg.value if isinstance(arg, ast.Constant) else ast.dump(arg) if arg else None))
    sites.sort()
    want = [("seal_survival", "WRITE-ACTIVITY"), ("shed_function", "WRITE-ACTIVITY")]
    return [] if sites == want else ["call sites %r, wanted %r" % (sites, want)], sites



# ================================================================================================ A5
class A5NothingElseMoves(unittest.TestCase):
    @staticmethod
    def _range_files(base, landed):
        return subprocess.run(["git", "diff", "--name-only", base, landed, "--", "src"],
                              cwd=REPO, capture_output=True, text=True)

    @staticmethod
    def _names(out):
        """AWIG-RENAME-BULK: the closed range lies wholly in the old (flat) layout, so git names its files `src/kernel/x.py`;
        each name is put under the packaged spelling (era_pin's own mapping) before it is compared with RANGE_SRC_FILES."""
        def packaged(path):
            other = era_pin._other_layout(path)
            return other if other is not None and not path.startswith("src/awigos/") else path
        return sorted(packaged(n) for n in out.stdout.split())


    def test_the_closed_range_names_exactly_the_three_src_files(self):
        for rev in (BASE_REV, LANDED_REV, PLANT_BASE):
            have = subprocess.run(["git", "cat-file", "-e", rev + "^{commit}"], cwd=REPO, capture_output=True, text=True)
            self.assertEqual(have.returncode, 0, "commit %s is absent: a shallow clone cannot hold this closed range" % rev)
        out = self._range_files(BASE_REV, LANDED_REV)
        self.assertEqual(out.returncode, 0)
        self.assertEqual(self._names(out), RANGE_SRC_FILES)

    def test_the_closed_range_comparison_reds_over_a_range_that_holds_a_body_change(self):
        # PLANT (L19): the SAME comparison over PLANT_BASE..BASE_REV (which holds C9-P3e's src/awigos/body/vmx.c) must name more.
        out = self._range_files(PLANT_BASE, BASE_REV)
        self.assertEqual(out.returncode, 0)
        self.assertIn("src/awigos/body/vmx.c", self._names(out))
        self.assertNotEqual(self._names(out), RANGE_SRC_FILES)

    def test_the_founding_pack_and_the_op_population_are_untouched_by_the_range(self):
        pack = "src/awigos/founding/founding-pack.json"
        self.assertEqual(era_pin.blob_at(LANDED_REV, pack, missing="assert"), era_pin.blob_at(BASE_REV, pack, missing="assert"))



if __name__ == "__main__":
    unittest.main()
