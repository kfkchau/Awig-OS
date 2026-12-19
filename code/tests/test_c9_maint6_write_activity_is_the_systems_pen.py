# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (an operation that records the system's own activity, the invoker seat against the actor named in a
# payload, a refusal that cites a founded rule, a regression pin re-pointed to the property it keeps).
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""C9-MAINT-6 — WRITE-ACTIVITY IS THE SYSTEM'S OWN PEN (planning/exec/C9-MAINT-6-WRITE-ACTIVITY-IS-THE-SYSTEMS-OWN-PEN.md,
RE-MINT 1, sha 9f6bf29a2e759ef9; archi's ruling :6380 and, for the refusal's place, :6390).

  A1  THE DOOR: a non-SYSTEM invoker of WRITE-ACTIVITY is refused by name (ROOT-NEG-5, the invoker and the op named, the
      actor said to ride the payload), recorded as any refusal; a SYSTEM invoker gets the row it always got; a fresh
      founded world's rows are IDENTICAL, row for row, to the same world built at the base commit. PLANTS: the check
      removed admits; the check inverted or widened to any non-empty actor reds the SYSTEM identity.
  A2  THE SITES KEEP THEIR PROPERTIES: (a) convenient acts rewritten as SYSTEM (static scan: no literal non-SYSTEM
      invoker of the op remains anywhere); (b) the invoker/actor split moved to another registered op, each with a plant
      run against the REAL site; (c) eight refusal shapes still refused by their own rule when invoked as SYSTEM, and
      swallowed by the door (R13, as ruled) when not; (d) the chokepoint probes run through a TEST-DEFINED VEHICLE and
      are still refused by `_incarnation_row_step` for every row kind it keys on, with the check-removed plant.
  A3  THE DECLARED CITES AND THE REGISTRATION: the map entry, the AST walk of the live handler, the registration and the
      sealed set / recorded declaration hash equal to before the unit.
  A4  THE HOLDS ARE RE-POINTED TO THEIR PROPERTY: the one marked block and the one map line are the whole of the change;
      each re-pointed hold is shown green and shown red against a one-byte plant.
  A6  THE CLOSED RANGE (C9-MAINT-7, archi's closed-range rule :6397): the identity, excision and map-line claims read
      BASE_REV..LANDED_REV, never the live tree, so a later lawful edit of any attested file cannot falsify them; both
      ends must exist (a shallow clone is refused by name) and each re-pointed comparison is shown red by a plant over a
      synthetic later range.
  A5  an old-shape row (a non-SYSTEM-invoked WRITE-ACTIVITY row, as the committed side-by-side evidence holds) reopens
      clean: the fold does not re-decide.
"""
import ast
import contextlib
import difflib
import hashlib
import importlib
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, HERE)

import era_pin  # noqa: E402

#: The last commit BEFORE this unit's edit (HEAD at the builder's start, 2026-10-05): the base the identity and the
#: byte holds read through git.
BASE_REV = "b8f8ff75757627392406a35b7a1cf2c63c6ff7fb"
#: THE CLOSED RANGE (C9-MAINT-7, archi's closed-range rule :6397): the unit's landing commit, the first and only src
#: commit after BASE_REV (found at A0 from `git log -- src/awigos/kernel/boot.py src/awigos/kernel/opdefs.py`; its range to BASE_REV
#: names exactly src/awigos/kernel/boot.py and src/awigos/kernel/opdefs.py), the unit closed at board :6410. The three byte and identity
#: claims below are stated over BASE_REV..LANDED_REV, a range that cannot grow; stated against the live tree they were
#: forever-claims that any later lawful edit of an attested file falsified.
LANDED_REV = "a52d10509a5818959f21e9c8220d2345b602b867"
RANGE_SRC_FILES = ["src/awigos/kernel/boot.py", "src/awigos/kernel/opdefs.py"]
DOOR_RULE = "ROOT-NEG-5"
BEGIN_MARK = "        # ---- C9-MAINT-6 BEGIN (planning/exec/C9-MAINT-6-WRITE-ACTIVITY-IS-THE-SYSTEMS-OWN-PEN.md)"
END_MARK = "        # ---- C9-MAINT-6 END"
MAP_OLD = '    "WRITE-ACTIVITY": frozenset(),\n'
MAP_NEW = '    "WRITE-ACTIVITY": frozenset({"ROOT-NEG-5"}),\n'
#: A0 (v), taken before the unit: WRITE-ACTIVITY's sealed rule set digest and its recorded declaration hash.
SEALED_SET_SIZE = 10
SEALED_SET_DIGEST = "81d87e340795f061"
DECLARATION_HASH = "sha256:1b3121a19f4d194b7b50253cd504ed5ed9d057f2c166d05d051b53b867804755"
TIME_FIELDS = ("record_time", "submission_time", "occurrence_time")


def _fresh(prefix="c9m6-"):
    d = tempfile.mkdtemp(prefix=prefix)
    return d, os.path.join(d, "record.jsonl")



def _base_text(path):
    _assert_rev_exists(BASE_REV)
    return era_pin.text_at(BASE_REV, path, missing="assert")


def _live_text(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return f.read()


def _assert_rev_exists(rev):
    """Refuse BY NAME when a commit of the closed range is absent (a shallow clone), never pass by absence."""
    have = subprocess.run(["git", "cat-file", "-e", rev + "^{commit}"], cwd=ROOT, capture_output=True, text=True)
    if have.returncode != 0:
        raise AssertionError("commit %s is absent: a shallow clone cannot hold this closed range" % rev)


def _landed_text(path):
    _assert_rev_exists(LANDED_REV)
    return era_pin.text_at(LANDED_REV, path, missing="assert")


def _extract_src(rev, dest):
    """`git archive REV -- src` extracted into `dest` (the shape the identity claim builds a world from)."""
    _assert_rev_exists(rev)
    tar = subprocess.run(["git", "archive", rev, "--", "src"], cwd=ROOT, capture_output=True, timeout=60)
    if tar.returncode != 0:
        raise AssertionError("git archive %s failed: %s" % (rev, tar.stderr))
    with tarfile.open(fileobj=io.BytesIO(tar.stdout)) as t:
        t.extractall(dest)


_WORLD_DIGEST_CODE = (
    "import sys, os, json, hashlib, tempfile\n"
    "sys.path.insert(0, os.path.join(sys.argv[1], 'src'))\n"
    "from collections import abc\n"
    "pkg = 'awigos.' if os.path.isdir(os.path.join(sys.argv[1], 'src', 'awigos')) else ''  # the tree may be a pre-rename era\n"
    "import importlib\n"
    "build_full_kernel = importlib.import_module(pkg + 'kernel.compose').build_full_kernel\n"
    "def thaw(v):\n"
    "    if isinstance(v, abc.Mapping): return {k: thaw(x) for k, x in v.items()}\n"
    "    if isinstance(v, (list, tuple)): return [thaw(x) for x in v]\n"
    "    return v\n"
    "d = tempfile.mkdtemp()\n"
    "store, gate, views, b, s = build_full_kernel(os.path.join(d, 'r.jsonl'), os.path.join(d, 'blobs'))\n"
    "mask = %r\n"
    "rows = [{k: thaw(v) for k, v in dict(e).items() if k not in mask} for e in store.all()]\n"
    "att = [r for r in rows if r['action'] == 'attestation']\n"
    "rest = [r for r in rows if r['action'] != 'attestation']\n"
    "print(json.dumps({'n': len(rows), 'attestation_rows': len(att),\n"
    "                  'rest': hashlib.sha256(json.dumps(rest, sort_keys=True).encode()).hexdigest(),\n"
    "                  'members': att[0]['payload']['members']}))\n" % (TIME_FIELDS,))


def _era_file(tree, rel):
    """`rel` (spelled src/awigos/<folder>/<rest>) inside an extracted `tree`, under whichever layout that tree's commit used:
    the closed range BASE_REV..LANDED_REV predates the package folder, so its archive holds src/<folder>/<rest>."""
    p = os.path.join(tree, *rel.split("/"))
    if not os.path.exists(p) and rel.startswith("src/awigos/"):
        p = os.path.join(tree, "src", *rel.split("/")[2:])
    return p


def _world_digest(tree):
    """A fresh founded world built from `tree`/src, its rows digested (times masked) and its attestation members."""
    r = subprocess.run([sys.executable, "-c", _WORLD_DIGEST_CODE, tree], capture_output=True, text=True, timeout=180)
    if r.returncode != 0:
        raise AssertionError(r.stderr)
    return json.loads(r.stdout)


def _world_delta(base, later):
    """The comparison claim (1) states, as data: counts, the `rest` digest, the member SET and the moved members."""
    return {"counts_equal": (base["n"], base["attestation_rows"]) == (later["n"], later["attestation_rows"]),
            "rest_equal": base["rest"] == later["rest"],
            "member_set_equal": set(base["members"]) == set(later["members"]),
            "moved": sorted(k for k in base["members"] if k in later["members"] and base["members"][k] != later["members"][k])}


def _excised_boot(boot_text):
    return era_pin.excise_marked(boot_text, "C9-MAINT-6")


def _unmapped_opdefs(opdefs_text):
    return opdefs_text.replace(MAP_NEW, MAP_OLD)


# ---------------------------------------------------------------------------------------------------
# the door's own assertions (shared by the real tests and the plants, so a plant runs THE assertion)
# ---------------------------------------------------------------------------------------------------



# ---------------------------------------------------------------------------------------------------
# A2
# ---------------------------------------------------------------------------------------------------

# A published release snapshot (tools/probe/release-pack-<round>/) is evidence of what was released, not code the estate edits or calls:
# its copies of src and tests are set aside by relative path (C9-MAINT-28). A copy of an offender anywhere else under tools/ is still found.
_RELEASE_PACK_PREFIX = "tools/probe/release-pack-"


def _scan_literal_non_system_invokers():
    """Every literal call `<x>.execute("WRITE-ACTIVITY", <non-SYSTEM literal>, ...)` and every literal triple
    ("WRITE-ACTIVITY", <non-SYSTEM literal>, <params>) under src, tests and tools (no archive folder), this module
    excluded: where the unit's own refusal probes live."""
    hits = []
    me = os.path.abspath(__file__)
    for top in ("src", "tests", "tools"):
        for dp, dn, fn in os.walk(os.path.join(ROOT, top)):
            dn[:] = [d for d in dn if d not in ("archive", "__pycache__") and not os.path.relpath(os.path.join(dp, d), ROOT).replace(os.sep, "/").startswith(_RELEASE_PACK_PREFIX)]
            for f in fn:
                p = os.path.join(dp, f)
                if not f.endswith(".py") or os.path.abspath(p) == me:
                    continue
                try:
                    with open(p, encoding="utf-8") as fh:
                        tree = ast.parse(fh.read())
                except (SyntaxError, UnicodeDecodeError):
                    continue
                for node in ast.walk(tree):
                    seq = None
                    if isinstance(node, ast.Call):
                        seq = node.args
                    elif isinstance(node, ast.Tuple):
                        seq = node.elts
                    # a call or a (op, invoker, params) triple: a tuple of three op NAMES is not an act
                    if seq is None or len(seq) < 2 or (isinstance(node, ast.Tuple) and (
                            len(seq) < 3 or (isinstance(seq[2], ast.Constant) and isinstance(seq[2].value, str)))):
                        continue
                    a, b = seq[0], seq[1]
                    if (isinstance(a, ast.Constant) and a.value == "WRITE-ACTIVITY"
                            and isinstance(b, ast.Constant) and isinstance(b.value, str) and b.value != "SYSTEM"):
                        hits.append("%s:%d (%s)" % (os.path.relpath(p, ROOT), node.lineno, b.value))
    return sorted(hits)


#: The eight refusal shapes the sites assert, each with the rule that must refuse it (A0 measured; the swallow
#: probe's own table), plus the three mentor-probe shapes that coincide with three of them.
BRICK = {"rule_id": "law:brick", "polarity": "-", "when": [{"action": "CREATE-RULE"}], "then": [{"refuse": "law:brick"}]}
DEMOTE = {"kind": "op_definition", "name": "MEM-GRANT", "definition": {
    "description": "amended", "params": {"region": "required", "bytes": "required"}, "law_cited": "MEM-LAW-BUDGET",
    "object_param": "region", "payload_from": ["region", "bytes"], "checks": [],
    "structural_params": ["region", "bytes"]}}
SHAPES = (
    ("brick passthrough", {"data": dict(BRICK)}, "BOOT-INT"),
    ("constitutional mint", {"data": {"rule_id": "law:evil", "tier": "constitutional"}}, "BOOT-INT"),
    ("category pack floor", {"data": {"kind": "category_pack", "name": "dual-audit-actions", "levels": ["MOUNT"]}},
     "CONST-RECORDING-TOTAL"),
    ("non-dict list", {"data": ["x"]}, "AR-2"),
    ("non-dict scalar", {"data": "scalar"}, "AR-2"),
    ("non-dict int", {"data": 7}, "AR-2"),
    ("demotion shape", {"data": dict(DEMOTE)}, "BOOT-INT"),
    ("list with obligation ref", {"data": ["not", "a", "dict"], "obligation_ref": "ob"}, "AR-2"),
)



KINDS = ("incarnation-load", "incarnation-end", "incarnation-declaration", "op-declaration")
KIND_RULE = {"incarnation-load": "INCARNATION-LOAD", "incarnation-end": "INCARNATION-END",
             "incarnation-declaration": "INCARNATION-LOAD", "op-declaration": "OP-DECLARATION-RECORDED"}


class A2TheSitesKeepTheirProperties(unittest.TestCase):

    # (a) -----------------------------------------------------------------------------------------
    def test_a_no_literal_non_system_invoker_of_the_op_remains_in_src_tests_or_tools(self):
        self.assertEqual(_scan_literal_non_system_invokers(), [])

    def test_a_the_side_by_side_stretch_yields_the_activity_row_as_system(self):
        src = _live_text("tests/test_c7_side_by_side.py")
        self.assertIn('yield ("WRITE-ACTIVITY", "SYSTEM", {"about": actor,', src)
        self.assertNotIn('yield ("WRITE-ACTIVITY", "owner"', src)

    # (b) -----------------------------------------------------------------------------------------
    @staticmethod
    def _run_site(modname, clsname, method, patch=None):
        mod = importlib.import_module(modname)
        res = unittest.TestResult()
        suite = unittest.TestSuite([getattr(mod, clsname)(method)])
        with (patch() if patch else contextlib.nullcontext()):
            with contextlib.redirect_stdout(io.StringIO()):
                suite.run(res)
        return res

    def _site_green_and_planted_red(self, modname, clsname, method, patch):
        ok = self._run_site(modname, clsname, method)
        self.assertTrue(ok.wasSuccessful() and ok.testsRun == 1, (ok.errors, ok.failures))
        bad = self._run_site(modname, clsname, method, patch)
        self.assertFalse(bad.wasSuccessful(), "the plant did not red %s.%s" % (clsname, method))
        return bad



    @staticmethod
    def _row_for(kind):
        if kind == "op-declaration":
            return {"about": "READ", "data": {"kind": kind, "op": "READ", "declaration_hash": "sha256:deadbeef",
                                              "declaration": {}}}
        return {"about": "ed", "data": {"kind": kind, "handle": "inc:forged"}}



# ---------------------------------------------------------------------------------------------------
# A3
# ---------------------------------------------------------------------------------------------------



# ---------------------------------------------------------------------------------------------------
# A4
# ---------------------------------------------------------------------------------------------------

class A4TheHoldsAreRepointedToTheirProperty(unittest.TestCase):

    def test_excising_the_block_restores_the_base_boot_py_byte_for_byte(self):
        # C9-MAINT-7: LANDED_REV's boot.py (the closed range's end), not the live file a later unit may edit.
        self.assertEqual(_excised_boot(_landed_text("src/awigos/kernel/boot.py")), _base_text("src/awigos/kernel/boot.py"))

    def test_the_map_line_is_the_whole_of_the_opdefs_change(self):
        landed, base = _landed_text("src/awigos/kernel/opdefs.py"), _base_text("src/awigos/kernel/opdefs.py")
        self.assertEqual(landed.count(MAP_NEW), 1)
        self.assertEqual(_unmapped_opdefs(landed), base)
        changed = [d for d in difflib.unified_diff(base.splitlines(), landed.splitlines(), lineterm="", n=0)
                   if d[:1] in "+-" and d[:3] not in ("+++", "---")]
        self.assertEqual(changed, ['-' + MAP_OLD.rstrip("\n"), '+' + MAP_NEW.rstrip("\n")])

    def test_plant_one_byte_elsewhere_survives_the_excision_and_the_substitution(self):
        landed_boot = _landed_text("src/awigos/kernel/boot.py")
        self.assertNotEqual(_excised_boot(landed_boot + "#\n"), _base_text("src/awigos/kernel/boot.py"))
        landed_opd = _landed_text("src/awigos/kernel/opdefs.py")
        self.assertNotEqual(_unmapped_opdefs(landed_opd + "#"), _base_text("src/awigos/kernel/opdefs.py"))


    # the re-pointed holds, each run for real, green then planted red --------------------------------
    @staticmethod
    def _hold(modname, clsname, method, plant_path, plant):
        mod = importlib.import_module(modname)
        cls = getattr(mod, clsname)
        real_pair = cls._pair

        def planted_pair(self, path):
            b, l = real_pair(self, path)
            return (b, plant(l)) if path == plant_path else (b, l)

        def run(patch):
            res = unittest.TestResult()
            with (mock.patch.object(cls, "_pair", planted_pair) if patch else contextlib.nullcontext()):
                unittest.TestSuite([cls(method)]).run(res)
            return res
        return run(False), run(True)

    def _assert_hold(self, modname, clsname, method, plant_path, plant):
        ok, bad = self._hold(modname, clsname, method, plant_path, plant)
        self.assertTrue(ok.wasSuccessful() and ok.testsRun == 1, (ok.errors, ok.failures))
        self.assertFalse(bad.wasSuccessful(), "%s: the one-byte plant in %s did not red" % (modname, plant_path))



    @staticmethod
    def _holder(modname):
        mod = importlib.import_module(modname)
        for name, obj in vars(mod).items():
            if isinstance(obj, type) and issubclass(obj, unittest.TestCase) and "test_whole_files_byte_unchanged" in vars(obj):
                return name
        raise LookupError(modname)



# ---------------------------------------------------------------------------------------------------
# A6 (C9-MAINT-7): the closed range, its existence, and a plant per re-pointed claim over a SYNTHETIC LATER RANGE
# ---------------------------------------------------------------------------------------------------

class A6TheClosedRange(unittest.TestCase):
    def _landed_tree(self):
        d = tempfile.mkdtemp(prefix="c9m7-landed-")
        self.addCleanup(shutil.rmtree, d, True)
        _extract_src(LANDED_REV, d)
        return d

    @staticmethod
    def _append(tree, rel, line):
        with open(_era_file(tree, rel), "a", encoding="utf-8") as f:
            f.write(line)

    def test_both_ends_of_the_closed_range_exist_and_the_range_names_exactly_the_two_files(self):
        for rev in (BASE_REV, LANDED_REV):
            self.assertRegex(rev, r"^[0-9a-f]{40}$")
            _assert_rev_exists(rev)                        # absent -> a NAMED refusal, never a pass by absence
        out = subprocess.run(["git", "diff", "--name-only", BASE_REV, LANDED_REV, "--", "src"],
                             cwd=ROOT, capture_output=True, text=True)
        # the range sits before the package folder: git names its files src/<folder>/<rest>, read here in the one spelling
        named = [("src/awigos/" + n[4:]) if not n.startswith("src/awigos/") else n for n in out.stdout.split()]
        self.assertEqual((out.returncode, named), (0, RANGE_SRC_FILES))

    def test_plant_an_absent_end_is_refused_by_name_as_a_shallow_clone_would_show_it(self):
        ghost = "0" * 40
        with self.assertRaises(AssertionError) as cm:
            _assert_rev_exists(ghost)
        self.assertIn(ghost, str(cm.exception))
        self.assertIn("shallow clone", str(cm.exception))
        # and each reader of the range reaches that refusal, none passes by absence
        with mock.patch.dict(globals(), {"LANDED_REV": ghost}):
            with self.assertRaises(AssertionError) as cm:
                _landed_text("src/awigos/kernel/boot.py")
            self.assertIn(ghost, str(cm.exception))
            with self.assertRaises(AssertionError) as cm:
                _extract_src(LANDED_REV, tempfile.gettempdir())
            self.assertIn(ghost, str(cm.exception))

    def test_plant_a_later_edit_of_an_attested_file_is_named_by_the_identity_comparison(self):
        base_tree = tempfile.mkdtemp(prefix="c9m7-base-")
        self.addCleanup(shutil.rmtree, base_tree, True)
        _extract_src(BASE_REV, base_tree)
        base = _world_digest(base_tree)
        control = self._landed_tree()
        self.assertEqual(_world_delta(base, _world_digest(control))["moved"], ["kernel/boot.py", "kernel/opdefs.py"])
        for rel, member, line in (("src/awigos/body/vmx.c", "body/vmx.c", "/* a later unit's comment */\n"),
                                  ("src/awigos/kernel/views.py", "kernel/views.py", "# a later unit's comment\n")):
            later = self._landed_tree()
            self._append(later, rel, line)
            d = _world_delta(base, _world_digest(later))
            self.assertIn(member, d["moved"], rel)
            self.assertNotEqual(d["moved"], ["kernel/boot.py", "kernel/opdefs.py"], rel)

    def test_plant_one_byte_outside_the_block_in_the_landed_boot_py_reds_the_excision_claim(self):
        tree = self._landed_tree()
        path = _era_file(tree, "src/awigos/kernel/boot.py")
        with open(path, encoding="utf-8") as f:
            control = f.read()
        self.assertEqual(_excised_boot(control), _base_text("src/awigos/kernel/boot.py"))          # the control: no plant, green
        self._append(tree, "src/awigos/kernel/boot.py", "#\n")
        with open(path, encoding="utf-8") as f:
            planted = f.read()
        self.assertNotEqual(_excised_boot(planted), _base_text("src/awigos/kernel/boot.py"))

    def test_plant_one_byte_elsewhere_in_the_landed_opdefs_py_reds_the_map_line_claim(self):
        tree = self._landed_tree()
        path = _era_file(tree, "src/awigos/kernel/opdefs.py")
        base = _base_text("src/awigos/kernel/opdefs.py")
        want = ['-' + MAP_OLD.rstrip("\n"), '+' + MAP_NEW.rstrip("\n")]

        def changed(text):
            return [d for d in difflib.unified_diff(base.splitlines(), text.splitlines(), lineterm="", n=0)
                    if d[:1] in "+-" and d[:3] not in ("+++", "---")]
        with open(path, encoding="utf-8") as f:
            control = f.read()
        self.assertEqual((_unmapped_opdefs(control), changed(control)), (base, want))        # the control: no plant, green
        self._append(tree, "src/awigos/kernel/opdefs.py", "#")
        with open(path, encoding="utf-8") as f:
            planted = f.read()
        self.assertNotEqual(_unmapped_opdefs(planted), base)
        self.assertNotEqual(changed(planted), want)


# ---------------------------------------------------------------------------------------------------
# A5
# ---------------------------------------------------------------------------------------------------



if __name__ == "__main__":
    unittest.main()
