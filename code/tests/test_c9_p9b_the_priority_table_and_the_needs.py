# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (an owner-ranked table of functions held as policy rows, per-form ceilings and needs in three
# resources, a pure reader that steps the lowest-ranked function leaner or sheds it until the needs fit a stated
# budget). Host-side reader over the record: nothing is written, no body, no founding bump, no guest boot.
# NON-GOAL: no offensive capability. Validate by reading and by the unit's own tests. Full declaration:
# SCOPE-STATEMENT.md.
"""C9-P9b-THE-PRIORITY-TABLE-THE-CEILINGS-AND-THE-NEEDS (planning/exec/C9-P9b-THE-PRIORITY-TABLE-THE-CEILINGS-AND-THE-NEEDS.md,
RE-MINT 2, whole-file sha256 24a604ccdfc978bc; archi countersign :6308). Four policy rows and one pure reader.

  A1  THE ROWS VALIDATE      `Views.survival_rows` returns the four rows as one validated structure and REFUSES,
                             each by its own message, a priority list that differs from the function keys, a tier
                             outside the P9a vocabularies, an unlawful cell, a resource outside the pack, a negative
                             or non-integer number, a measured resource with a null value or no mix, `recording`
                             absent, no protected function, a function with no form.
  A2  THE ORDER              `Views.descent_plan` follows the priority table from the bottom: protected never shed,
                             `recording` shed last as the final act; the expectation is stated from the table alone.
  A3  NEVER A GUESS          a need that is absent or not marked measured, in any resource, REFUSES the plan by
                             function, form and resource.
  A4  READS ONLY             the record, its chain head and the P9a partition digest are equal before and after.
  A5  NOTHING ELSE MOVES     ATTESTED_MEMBERS, src/awigos/body and the founding pack unchanged; the block holds only the
                             named readers.
  A6  THE BYTE HOLDS         `era_pin.excise_marked` for the tag C9-P9b and the two re-pointed whole-file pins of
                             views.py (p5b, p5c), three conditions.
  Doors  every A0 probe lands as a test: the rows through the real gate, the frozen read-back types, the null leaf,
         the JSON-text value, the undeclared `units` param.

PLANTS (L19): a plant runs the SAME check function the real assertion runs, over a mutated copy of the real reader's
source or over a stand-in, and shows it red. Host only; no test here boots anything."""

import ast
import inspect
import json
import os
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
import era_base                                                   # noqa: E402  AWIG-RENAME-R2: a pathspec that names nothing is refused (tests/era_base.py)

#: HEAD immediately before this unit's own edits (autosync 2026-10-05): founding 1.84.0, pack ddab5fe7.
BASE_REV = "6e9f68eadba36b2afddf2cf248c4f5844c50615c"
#: THE CLOSED RANGE this unit's "no body or founding file changed" property is about (C9-P3e-A RE-MINT 1, archi :6397): the
#: unit's last-touch commit, found from the board's close line (:6364, read 2026-10-05 08:25) and the git log. An open-ended
#: diff against the live tree is a forever-claim that every later lawful unit falsifies.
LANDED_REV = "a2acd79efeb4232ed91b8ed97bf635928d2c3bcc"
#: The first commit of C9-P3e-A's body edit (src/awigos/body/vmx.c, pmm.c, body.h): the plant's range runs over it and must red.
PLANT_REV = "d9bae40028466a15d8ce9a11a61b7aa432a5ab5d"
BEGIN_LINE = "    # ---- C9-P9b BEGIN (planning/exec/C9-P9b-THE-PRIORITY-TABLE-THE-CEILINGS-AND-THE-NEEDS.md)"
END_LINE = "    # ---- C9-P9b END"
TAG = "C9-P9b"
VIEWS_PATH, REGION_PATH = "src/awigos/kernel/views.py", "src/awigos/kernel/region.py"

ANSWER_TIERS = ["live-open", "live-held", "sealed-set", "replayed", "cast"]
TRACE_TIERS = ["full-row", "chained-stamp", "boot-event", "named-silence"]
MINIMUM = {"live-open": "full-row", "live-held": "full-row", "sealed-set": "full-row",
           "replayed": "chained-stamp", "cast": "boot-event"}
RES = ["power", "processing", "storage"]
UNITS = {"power": "milliwatt", "processing": "permille", "storage": "byte"}
REC = "recording"

#: A plainly synthetic table (never the owner's numbers): function -> (protected, ops, [(form, answer, trace)...]).
SPECS = {
    "core": (True, ["WRITE-ACTIVITY"], [("full", "live-open", "full-row"), ("steady", "sealed-set", "full-row"),
                                        ("crawl", "replayed", "chained-stamp")]),
    "serve": (False, ["TICK"], [("full", "live-held", "full-row"), ("lean", "cast", "boot-event")]),
    "notify": (False, ["RECEIPT"], [("full", "live-open", "full-row"), ("lean", "replayed", "chained-stamp")]),
    REC: (False, [], [("full", "live-open", "full-row"), ("lean", "replayed", "chained-stamp")]),
}
#: recording sits THIRD in the table, not first among the unprotected, so "recording is shed last" is the reader's
#: rule and not an accident of the owner's order.
PRIORITY = ["core", "serve", REC, "notify"]
NEED_NUMBERS = {("core", "full"): (400, 300, 4000), ("core", "steady"): (300, 200, 3000), ("core", "crawl"): (150, 100, 1500),
                ("serve", "full"): (200, 250, 2500), ("serve", "lean"): (60, 70, 900),
                ("notify", "full"): (120, 90, 1200), ("notify", "lean"): (30, 20, 300),
                (REC, "full"): (100, 80, 2000), (REC, "lean"): (40, 30, 800)}
CEILING = (500, 400, 5000)
RICHEST = {r: sum(NEED_NUMBERS[(f, SPECS[f][2][0][0])][i] for f in SPECS) for i, r in enumerate(RES)}


def fixture():
    """A fresh, mutable copy of the four rows' values, exactly as the owner act writes them."""
    functions = {f: {"protected": prot, "ops": list(ops),
                     "forms": [{"form": n, "answer_tier": a, "trace_tier": t} for n, a, t in forms]}
                 for f, (prot, ops, forms) in SPECS.items()}
    ceilings = {f: {n: dict(zip(RES, CEILING), units=dict(UNITS)) for n, _a, _t in forms}
                for f, (_p, _o, forms) in SPECS.items()}
    needs = {f: {n: dict({r: {"value": NEED_NUMBERS[(f, n)][i], "measured": True, "mix": "synthetic mix (test fixture)"}
                         for i, r in enumerate(RES)}, units=dict(UNITS))
                 for n, _a, _t in forms} for f, (_p, _o, forms) in SPECS.items()}
    return {"functions": functions, "priority": list(PRIORITY), "ceilings": ceilings, "needs": needs}


KEYS = {"functions": "survival-functions", "priority": "survival-priority",
        "ceilings": "survival-ceilings", "needs": "survival-needs"}



# ---- the independent oracle: the expected descent stated from the priority table alone ----

def usable_forms(fx):
    """Each function's forms, richest first, that fit the function's OWN ceiling in every resource."""
    out = {}
    for f, row in fx["functions"].items():
        out[f] = [fm["form"] for fm in row["forms"]
                  if all(fx["needs"][f][fm["form"]][r]["value"] <= fx["ceilings"][f][fm["form"]][r] for r in RES)]
    return out


def oracle_script(fx):
    """The whole descent a table can ever take, written from the table alone and not from the reader: the lowest-
    ranked function walks down every one of its forms and is then shed (a protected function is not, and `recording`
    is not YET); the next-lowest does the same; `recording`'s shed is the last step of all."""
    use, script = usable_forms(fx), []
    for f in reversed(fx["priority"]):
        forms = use[f]
        script += [(f, a, b) for a, b in zip(forms, forms[1:])]
        if not fx["functions"][f]["protected"] and f != REC:
            script.append((f, forms[-1], None))
    if not fx["functions"][REC]["protected"]:
        script.append((REC, use[REC][-1], None))
    return script


def oracle(fx, budget):
    use, script = usable_forms(fx), oracle_script(fx)
    state = {f: use[f][0] for f in fx["priority"]}

    def totals():
        return {r: sum(fx["needs"][f][state[f]][r]["value"] for f in fx["priority"] if state[f] is not None) for r in RES}
    start, steps = totals(), []
    for f, a, b in script:
        if all(totals()[r] <= budget[r] for r in RES):
            break
        steps.append((f, a, b))
        state[f] = b
    fits = all(totals()[r] <= budget[r] for r in RES)
    return {"steps": steps, "status": "FITS" if fits else "EXHAUSTED", "totals": totals(), "start": start}


def check_descent(case, reader, fx, budgets):
    """A2: for each budget the reader's steps, status and totals equal the oracle's; every FITS total is inside the
    budget in all three resources; no protected function is shed; `recording` is shed only as the last step and that
    step alone is marked `final_act`; each step's totals chain from the one before."""
    for budget in budgets:
        plan, want = reader(budget), oracle(fx, budget)
        label = "budget %s" % budget
        case.assertEqual([(s["function"], s["from_form"], s["to_form"]) for s in plan["steps"]], want["steps"],
                         label + ": the steps differ from the table's own order")
        case.assertEqual(plan["status"], want["status"], label)
        case.assertEqual(plan["totals"], want["totals"], label)
        if plan["status"] == "FITS":
            for r in RES:
                case.assertLessEqual(plan["totals"][r], budget[r], label + ": a terminal total does not fit " + r)
        for s in plan["steps"]:
            if s["shed"]:
                case.assertFalse(fx["functions"][s["function"]]["protected"], label + ": a protected function was shed")
        last = len(plan["steps"]) - 1
        for i, s in enumerate(plan["steps"]):
            case.assertEqual(s["final_act"], s["function"] == REC and s["shed"], label)
            if s["function"] == REC and s["shed"]:
                case.assertEqual(i, last, label + ": recording was shed before another step")
        before = want["start"]
        for s in plan["steps"]:
            case.assertEqual(s["before"], before, label)
            case.assertEqual(s["forced_by"], next(r for r in RES if before[r] > budget[r]), label)
            before = s["after"]
        case.assertEqual(before, plan["totals"], label)


def budgets_for(fx):
    use = usable_forms(fx)
    top = {r: sum(fx["needs"][f][use[f][0]][r]["value"] for f in fx["priority"]) for r in RES}
    sweep = [{r: top[r] * k // 20 for r in RES} for k in range(24, -1, -1)]
    for r in RES:                                                    # one resource tight, the other two ample
        for k in (0, 5, 10, 15):
            sweep.append({q: (top[q] * k // 20 if q == r else top[q]) for q in RES})
    return sweep


def mutated(fn, edits):
    """A copy of the real reader's SOURCE with each (old, new) edit applied exactly once, compiled: the plant is the
    real function with one rule changed, never a stand-in."""
    src = textwrap.dedent(inspect.getsource(fn))
    for old, new in edits:
        assert src.count(old) == 1, "plant edit does not hit exactly once: %r" % old
        src = src.replace(old, new)
    ns = {"Mapping": Mapping}
    exec(compile(src, "<plant of %s>" % fn.__name__, "exec"), ns)
    return ns[fn.__name__]


def live(path):
    with open(os.path.join(REPO, path), encoding="utf-8") as f:
        return f.read()


# ================================================================================================ A1
#: (label, part, mutate(fx) -> new value of that part, regex the refusal's message must match)
def _refusals():
    def priority(fn):
        def mut(fx):
            order = list(fx["priority"])
            fn(order)
            return order
        return ("priority", mut)

    def cell(part, f, form, fn):
        def mut(fx):
            fn(fx[part][f][form])
            return fx[part]
        return (part, mut)

    def func(fn):
        def mut(fx):
            fn(fx["functions"])
            return fx["functions"]
        return ("functions", mut)

    def leaf(fn):
        def mut(fx):
            fn(fx["needs"]["serve"]["full"]["power"])
            return fx["needs"]
        return ("needs", mut)

    rows = [
        ("priority omits a function", *priority(lambda p: p.remove("serve")), r"omits \['serve'\]"),
        ("priority names an extra", *priority(lambda p: p.append("ghost")), r"names \['ghost'\].*does not hold"),
        ("priority names one twice", *priority(lambda p: p.append("core")), r"more than once"),
        ("priority is not a list", "priority", lambda fx: {"core": 1}, r"ordered list"),
        ("priority as JSON text", "priority", lambda fx: json.dumps(fx["priority"]), r"text, not a structure"),
        ("functions as JSON text", "functions", lambda fx: json.dumps(fx["functions"]), r"text, not a structure"),
        ("functions row with an extra key", *func(lambda f: f["core"].update(color="red")), r"exactly protected, ops and forms"),
        ("protected is not a bool", *func(lambda f: f["core"].update(protected="yes")), r"mark `protected`"),
        ("ops not text", *func(lambda f: f["core"].update(ops=[1])), r"list its ops as non-empty text"),
        ("answer tier outside the vocabulary", *func(lambda f: f["serve"]["forms"][0].update(answer_tier="sprint")),
         r"outside the P9a vocabularies.*'sprint'"),
        ("trace tier outside the vocabulary", *func(lambda f: f["serve"]["forms"][0].update(trace_tier="murmur")),
         r"outside the P9a vocabularies.*'murmur'"),
        ("an unlawful cell", *func(lambda f: f["serve"]["forms"][1].update(answer_tier="replayed", trace_tier="boot-event")),
         r"calls unlawful"),
        ("a function with no form", *func(lambda f: f["serve"].update(forms=[])), r"function 'serve' has no form"),
        ("a form named twice", *func(lambda f: f["serve"]["forms"][1].update(form="full")), r"named twice"),
        ("recording absent", *func(lambda f: f.pop(REC)), r"reserved function 'recording' is absent"),
        ("no function protected", *func(lambda f: f["core"].update(protected=False)), r"no function .* is marked protected"),
        ("a resource outside the pack (ceilings)", *cell("ceilings", "serve", "full", lambda c: c.update(thermal=5)),
         r"names resource \['thermal'\]"),
        ("a resource outside the pack (needs)", *cell("needs", "serve", "full", lambda c: c.update(thermal={"value": 1, "measured": True, "mix": "m"})),
         r"names resource \['thermal'\]"),
        ("a resource omitted", *cell("ceilings", "serve", "full", lambda c: c.pop("storage")), r"omits resource \['storage'\]"),
        ("a negative ceiling", *cell("ceilings", "serve", "full", lambda c: c.update(power=-1)), r"power.* is -1, not a non-negative"),
        ("a fractional ceiling", *cell("ceilings", "serve", "full", lambda c: c.update(power=1.5)), r"power.* is 1.5, not a non-negative"),
        ("a text ceiling", *cell("ceilings", "serve", "full", lambda c: c.update(processing="7")), r"processing.* is '7', not a non-negative"),
        ("a bool ceiling", *cell("ceilings", "serve", "full", lambda c: c.update(storage=True)), r"storage.* is True, not a non-negative"),
        ("a negative need", *leaf(lambda l: l.update(value=-5)), r"is -5, not a non-negative"),
        ("a fractional need", *leaf(lambda l: l.update(value=2.5)), r"is 2.5, not a non-negative"),
        ("measured with a null value", *leaf(lambda l: l.update(value=None)), r"measured but its value is null"),
        ("measured with a null mix", *leaf(lambda l: l.update(mix=None)), r"measured but states no mix"),
        ("measured with a blank mix", *leaf(lambda l: l.update(mix="  ")), r"measured but states no mix"),
        ("measured with an empty mix mapping", *leaf(lambda l: l.update(mix={})), r"measured but states no mix"),
        ("measured is not a bool", *leaf(lambda l: l.update(measured="yes")), r"mark `measured`"),
        ("a need leaf with an extra key", *leaf(lambda l: l.update(note="x")), r"exactly value, measured and mix"),
        ("units missing from a cell", *cell("needs", "serve", "full", lambda c: c.pop("units")), r"must carry `units`"),
        ("units naming only some resources", *cell("ceilings", "serve", "full", lambda c: c.update(units={"power": "milliwatt"})),
         r"must carry `units`"),
        ("units differing between cells", *cell("ceilings", "serve", "full", lambda c: c["units"].update(power="watt")),
         r"differ from the units"),
        ("needs naming an unknown function", "needs", lambda fx: dict(fx["needs"], ghost={}), r"names function 'ghost'"),
        ("needs naming an unknown form", "needs", lambda fx: dict(fx["needs"], serve=dict(fx["needs"]["serve"], ghost={})),
         r"names form 'ghost'"),
    ]
    return rows



# ================================================================================================ A5
class A5NothingElseMoves(unittest.TestCase):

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



# ================================================================================================ A6
def _import_pin_modules():
    import importlib
    return (importlib.import_module("test_c9_p5b_the_write_founded"),
            importlib.import_module("test_c9_p5c_the_copier_program"))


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



if __name__ == "__main__":
    unittest.main()
