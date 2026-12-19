# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · machine register. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""AWIG-SW6E-PART-SV-1 - THE STICK's COPY CARRIES THE VIEWS' DECLARATIONS (planning/exec/AWIG-SW6E-PART-SV-1-THE-STICKS-COPY-CARRIES-THE-VIEWS-DECLARATIONS.md).
The binding read for tests/suite_classes.py is the stick maker: tools/probe/stick_copy.py.
Plants (each must be seen to refuse): a copy whose record names no step 6; texts made over step 4's output and not step 6's; a record whose step 6 was made over lines that do not add up to the copy;
(marked line [A1]) a view whose place link stands before its viewer link is declared; a view with no link to an actor is left out with the old reason.
The live case runs when SV1_MADE names the out folder of one `stick_copy.py make`."""
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(REPO, "tools", "probe"))
sys.path.insert(0, REPO)
import stick_copy as sc
from tools.refound import line_form
from tools.constitution import declared_in_record as dr

MADE = os.environ.get("SV1_MADE")
SEED_DIGEST = "feed"


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


def fake_folder(top, s4=3, added=2, t=2, p=2, step6=True, step6_over=None, texts_over_s4=False):
    """a made folder in miniature: step 4's output of s4 lines, step 6 adding `added`, the copy of s4+added lines, t texts lines, p programs lines (ids as line_form gives them)."""
    n = s4 + added
    tstart = s4 if texts_over_s4 else n
    carry = os.path.join(top, "carry")
    for rel, start, count in ((sc.COPY_REL, 0, n), (sc.TEXTS_REL, tstart, t), (sc.PROGRAMS_REL, n + t, p)):
        write(os.path.join(carry, rel, "candidate-founding.lines"), "".join("row %d\n" % i for i in range(count)))
        write(os.path.join(carry, rel, "candidate-names.tsv"), "".join("%s\tname-%d\n" % (line_form.id_text(start + 1 + i), i) for i in range(count)))
    entries = sc.files_list(carry)
    write(os.path.join(top, sc.FILES_NAME), sc.list_text(entries))
    rec = ["STICK-COPY-RECORD 1", "commit %s" % sc.commit_of("HEAD"), "source git-archive of the commit; the working tree is never read", "seed-digest %s" % SEED_DIGEST]
    if step6:
        rec += ["step6-exit 0", "step6-made-over %s" % (step6_over or "step4-lines %d added %d" % (s4, added))]
    rec += ["copy-lines %d" % n, "texts-lines %d" % t, "texts-made-over copy-lines %d" % (s4 if texts_over_s4 else n),
            "programs-lines %d" % p, "programs-first-id %s" % line_form.id_text(n + t + 1), "programs-made-over copy-lines %d texts-lines %d" % (n, t),
            "files %d" % len(entries), "copy-digest %s" % sc.list_digest(entries)]
    write(os.path.join(top, sc.RECORD_NAME), "\n".join(rec) + "\n")
    return top


class TheCheckRefusesACopyWithoutStep6(unittest.TestCase):
    def setUp(self):
        self.top = tempfile.mkdtemp(prefix="sv1-")
        self.addCleanup(shutil.rmtree, self.top, True)

    def check(self):
        return sc.check("HEAD", self.top, seed=SEED_DIGEST)

    def test_control_a_copy_made_over_step_6_is_carried(self):
        fake_folder(self.top)
        rec = self.check()
        self.assertEqual(rec["step6-exit"], "0")

    def test_plant_a_record_that_names_no_step_6_is_refused(self):
        fake_folder(self.top, step6=False)
        with self.assertRaises(sc.CopyRefused) as cm:
            self.check()
        self.assertIn("no step 6", str(cm.exception))

    def test_plant_texts_made_over_step_4s_output_are_refused(self):
        fake_folder(self.top, texts_over_s4=True)
        with self.assertRaises(sc.CopyRefused):
            self.check()

    def test_plant_a_step_6_made_over_lines_that_do_not_add_up_is_refused(self):
        fake_folder(self.top, step6_over="step4-lines 3 added 9")
        with self.assertRaises(sc.CopyRefused) as cm:
            self.check()
        self.assertIn("not step 6's output", str(cm.exception))

    def test_plant_a_step_6_that_added_nothing_is_refused(self):
        fake_folder(self.top, s4=5, added=0)
        with self.assertRaises(sc.CopyRefused):
            self.check()


class TheMakerRunsStep6AfterStep4(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(REPO, "tools", "probe", "stick_copy.py"), encoding="utf-8") as fh:
            self.src = fh.read()
        with open(os.path.join(REPO, sc.FLAGS_PATH), encoding="utf-8") as fh:
            self.flags = fh.read()

    def test_the_step_6_line_is_read_from_the_flags_file_never_typed(self):
        import re
        pat = r"^\s*python3 -I tools/constitution/declared_in_record\.py\b(.*?)(?:\s{2,}\(.*)?$"
        found = re.findall(pat, self.flags, re.M)
        self.assertEqual(len(found), 1)
        toks = found[0].replace("<step 4's OUT>", "STEP4OUT").split()
        self.assertEqual(toks, ["--in", "STEP4OUT", "--out", "OUTDIR", "--write-only"])
        self.assertNotIn("--write-only", self.src)                      # no step 6 flag is typed in the maker
        self.assertIn('"step6": "tools/constitution/declared_in_record.py"', self.src)

    def test_the_order_is_step_4_then_step_6_then_the_texts_then_the_programs(self):
        i4, i6 = self.src.index('run_step("step4"'), self.src.index('run_step("step6"')
        it, ip = self.src.index('run_step("texts"'), self.src.index('run_step("programs"')
        self.assertTrue(i4 < i6 < it < ip)

    def test_the_texts_the_programs_and_the_carry_read_step_6s_output(self):
        self.assertIn('"--copy", out6, "--out", texts_out', self.src)
        self.assertIn('"--copy", out6, "--texts", texts_out', self.src)
        self.assertIn("((COPY_REL, out6), (TEXTS_REL, texts_out)", self.src)
        self.assertNotIn('"--copy", out4', self.src)

    def test_plant_a_make_that_lays_the_texts_over_step_4s_output_is_seen(self):
        self.assertEqual(self.src.replace('"--copy", out6, "--out", texts_out', '"--copy", out4, "--out", texts_out').count('"--copy", out4'), 1)


class TheViewerIsTheFirstLinkThatResolvesInTheActorFamily(unittest.TestCase):
    """marked line [A1] of archi :12937: a nesting link into a space or a kind class is passed over."""

    class Rec:
        class store:
            regions = {}

        @staticmethod
        def ak(axis):
            return axis

    def plan(self, links, family=("owner#a",)):
        views = {"v": {"line": 10, "links": links}}
        plans = {"fold1": {"kind": "k", "status": "HELD", "boxes": ["b"], "parts": []}}
        return dr.view_plan(views, {"fold1": 5}, {}, plans, self.Rec, {}, set(family))["v"]

    def test_control_the_viewer_link_first_is_the_viewer(self):
        p = self.plan([("owner#a", "NS"), ("place#s", "NS"), ("fold1", "NS")])
        self.assertEqual((p["status"], p["viewer"], p["viewer_link"]), ("HELD", "owner#a", "owner#a"))

    def test_plant_a_place_link_before_the_viewer_link_is_declared(self):
        p = self.plan([("place#s", "NS"), ("kindclass#k", "NS"), ("owner#a", "NS"), ("fold1", "NS")])
        self.assertEqual((p["status"], p["viewer"], p["viewer_link"]), ("HELD", "owner#a", "owner#a"))

    def test_plant_a_view_with_no_link_to_an_actor_is_left_out_with_the_old_reason(self):
        p = self.plan([("place#s", "NS"), ("kindclass#k", "NS"), ("fold1", "NS")])
        self.assertEqual(p["status"], "KEY")
        self.assertEqual(p["viewer_link"], "place#s")
        self.assertIn("place#s of the nesting link does not resolve in the actor family", p["reason"])


@unittest.skipUnless(MADE, "SV1_MADE names the out folder of one `stick_copy.py make`")
class TheMadeFolder(unittest.TestCase):
    def test_check_exit_zero_and_the_record_names_step_6(self):
        rec = sc.check(os.environ.get("SV1_COMMIT", "HEAD"), MADE)
        n = int(rec["copy-lines"])
        m = rec["step6-made-over"].split()
        self.assertEqual(rec["step6-exit"], "0")
        self.assertEqual(int(m[1]) + int(m[3]), n)
        self.assertGreater(int(m[3]), 0)


if __name__ == "__main__":
    unittest.main()
