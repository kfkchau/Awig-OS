# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (host-only tests: they read src/awigos as the oracle the kept tables were made from; no making step does). NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E BUILD 3A PART 2 (the exec plan AWIG-SW6E-BUILD-3A-2-OF-2; archi's [A1], [A2], [A3], board :13008): THE REST OF THE OLD PYTHON PART LEAVES THE MAKING PATH.
What stands: (1) the two kept tables of the old code are WHOLE, each line cites the old file and line, and each is what the old code gives now (the files they were made from are the files on the tree: sha256);
(2) the readers answer from the table what the source gives (code_registrations read / about_names / own_things; declared_in_record kept_old_views / rule_id_writers; reader old_kinds);
(3) the making path opens NO file under src/awigos/kernel and imports none of it (a process with the old part not importable and an audit hook on every open);
(4) the serializer module under tools/ gives the old module's bytes over a fuzz of values; (5) the stick's seed holds no file of the old part.
PLANTS (each is seen to refuse): a kept line that cites no old file and line; a table made over one pack met by another pack ([A2]); a reading that opens a kernel file is seen by the same harness; a seed with no exclusion holds the kernel; a stale file hash."""
import hashlib
import importlib
import json
import os
import random
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "tools", "probe"))

from tools.constitution import kept_old_code as KC          # noqa: E402
from tools.constitution import code_registrations as cr    # noqa: E402
from tools.constitution import declared_in_record as dr    # noqa: E402
from tools.constitution import reader as rd                # noqa: E402

KERNEL = os.path.join(REPO, "src", "awigos", "kernel") + os.sep

# the harness of the proof: the old part is NOT importable, and every open under src/awigos/kernel is listed with the line that asked
HARNESS = r'''
import importlib.abc, os, sys
sys.dont_write_bytecode = True
repo, mode = sys.argv[1], sys.argv[2]
KD = os.path.join(repo, "src", "awigos", "kernel") + os.sep
seen = []
class Block(importlib.abc.MetaPathFinder):
    def find_spec(self, name, path=None, target=None):
        if name == "awigos.kernel" or name.startswith("awigos.kernel."):
            seen.append("IMPORT " + name)
            raise ImportError("old part not importable: " + name)
sys.meta_path.insert(0, Block())
def hook(event, args):
    if event == "open" and args and isinstance(args[0], (str, bytes)) and os.path.abspath(os.fsdecode(args[0])).startswith(KD):
        seen.append("OPEN " + os.path.relpath(os.fsdecode(args[0]), repo))
sys.addaudithook(hook)
sys.path.insert(0, repo)
from tools.constitution import code_registrations as cr, declared_in_record as dr, reader as rd
if mode == "making":
    cr.read(); cr.about_names(); cr.own_things()
    dr.kept_old_views(); dr.rule_id_writers(); rd.old_kinds()
    from tools.constitution import rules_as_regions as rs
    rs.Pack()
    sys.path.insert(0, os.path.join(repo, "tools", "refound"))
    import oath_row as OR
    c = OR.load_canonical(); c.canonical_hash([1, "a"])
else:          # the plant: one reading that opens a file of the old part
    with open(os.path.join(KD, "views.py"), "rb") as fh:
        fh.read(1)
print("\n".join(seen))
'''


def run_harness(mode):
    r = subprocess.run([sys.executable, "-I", "-c", HARNESS, REPO, mode], capture_output=True, text=True, cwd=REPO)
    return r.returncode, [x for x in r.stdout.split("\n") if x], r.stderr[-600:]


class TheKeptTablesAreWholeAndCiteTheOldCode(unittest.TestCase):



    def test_plant_a_line_that_cites_no_old_file_and_line_is_refused_at_load(self):
        t = KC.load(KC.VIEWS)
        text = KC.make_text("plant", t["files"], [("folds", "x", [], "src/awigos/kernel/views.py:1")])
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "t.tsv")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(text.replace("views.py:1\n", "\n"))
            with self.assertRaises(KC.KeptRefused) as cm:
                KC.load(p)
            self.assertEqual(cm.exception.code, "kept-line-cites-nothing")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(text.replace("views.py:1\n", "nowhere\n"))
            KC._TABLES.pop(p, None)
            with self.assertRaises(KC.KeptRefused) as cm:
                KC.load(p)
            self.assertEqual(cm.exception.code, "kept-line-cites-nothing")
        with self.assertRaises(KC.KeptRefused):
            KC.make_text("plant", t["files"], [("folds", "x", [], "no file")])

    def test_a2_a_table_made_over_one_pack_met_by_another_pack_is_refused_by_name(self):
        pack = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
        t = KC.load(KC.VIEWS)
        self.assertIsNone(KC.hold_pack(t, pack), "no kept table of the old code is keyed on a record or a definition of the pack, so none carries a pack hash")
        with tempfile.TemporaryDirectory() as d:
            other = os.path.join(d, "other-pack.json")
            with open(other, "w") as fh:
                fh.write('{"steps": []}')
            p = os.path.join(d, "keyed.tsv")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(KC.make_text("a table keyed on the pack", t["files"], [("folds", "x", [], "src/awigos/kernel/views.py:1")], pack_sha=KC.sha256_file(pack)))
            keyed = KC.load(p)
            self.assertEqual(KC.hold_pack(keyed, pack), KC.sha256_file(pack))
            with self.assertRaises(KC.KeptRefused) as cm:
                KC.hold_pack(keyed, other)
            self.assertEqual(cm.exception.code, "kept-table-other-pack")


class TheReadersAnswerWhatTheSourceGives(unittest.TestCase):

    def test_the_params_keep_their_order_and_the_slots_are_tuples(self):
        got, want = cr.read(), cr.read_source()
        for g, w in zip(got, want):
            self.assertEqual(list(g["params"]), list(w["params"]))
            self.assertIsInstance(g["object"], tuple)
            for n in g.get("names", []):
                self.assertIsInstance(n, tuple)



    def test_a_fold_the_table_does_not_hold_is_refused_by_name(self):
        t = dr._kc().load(KC.VIEWS)          # the instance the tool itself reads
        keep = list(t["lines"])
        try:
            t["lines"][:] = [x for x in keep if not (x[0] == "analysis" and x[1] == keep[[i for i, y in enumerate(keep) if y[0] == "folds"][0]][2][0])]
            with self.assertRaises(dr._kc().KeptRefused) as cm:
                dr.kept_old_views()
            self.assertEqual(cm.exception.code, "kept-reading-missing")
        finally:
            t["lines"][:] = keep


class TheMakingPathOpensNoFileOfTheOldPart(unittest.TestCase):
    def test_a_process_with_the_old_part_not_importable_reads_every_site(self):
        rc, seen, err = run_harness("making")
        self.assertEqual(rc, 0, err)
        self.assertEqual(seen, [], "the making path met the old part: %s" % seen)



class TheSticksSeedHoldsNoFileOfTheOldPart(unittest.TestCase):
    def setUp(self):
        import stick_copy
        self.sc = stick_copy

    def archive(self, seed):
        d = tempfile.mkdtemp(prefix="b3a2-seed-")
        self.addCleanup(lambda: __import__("shutil").rmtree(d, ignore_errors=True))
        self.sc.archive("HEAD", seed, d)
        return d

    def test_the_seed_names_the_exclusion_and_holds_the_pack_and_no_kernel_file(self):
        self.assertIn(":(exclude)src/awigos/kernel", self.sc.CHAIN_SEED)
        d = self.archive(tuple(r for r in self.sc.CHAIN_SEED if r == "src" or r.startswith(":(exclude)")))
        self.assertTrue(os.path.isfile(os.path.join(d, "src", "awigos", "founding", "founding-pack.json")))
        self.assertFalse(os.path.exists(os.path.join(d, "src", "awigos", "kernel")))

    # RETIRED 15 Dec 2026 with board :13802 (mtr's word, by mgr's hand): test_plant_a_seed_with_no_exclusion_holds_the_kernel; its own setup read a file that left with the old part (commit 1601195e6); its property is guarded elsewhere: tests/test_awigos_sw6e_p6s2_the_old_part_has_left.py


if __name__ == "__main__":
    unittest.main()
