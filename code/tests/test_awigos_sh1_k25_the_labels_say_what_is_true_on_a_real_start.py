# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary (two start
# lines of the body that name where the body runs; the stick's build says what is true on a real start). NON-GOAL: no
# offensive capability. The host half compiles two body units per file with the body's own flags and reads each object's
# strings. Validated by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SH1-K25-THE-TWO-NESTED-GUEST-LABELS-SAY-WHAT-IS-TRUE-ON-A-REAL-START-V4 (planning/exec/AWIG-SH1-K25-THE-TWO-NESTED-GUEST-LABELS-SAY-WHAT-IS-TRUE-ON-A-REAL-START-V4.md).

THE ONE CLAIM: on a real start the two labels that said 'nested guest' say what is true. The stick's build (SHELL_ON_STICK, and not PLANT_SH1_K25_OFF) prints
'Awig OS body: memory bring-up (no Linux beneath)' (kmain.c) and 'CLOCK: interrupt bring-up (GDT/IDT/PIC/PIT)' (clkcheck.c); every other build keeps the old
lines and compiles byte for byte as at the start commit.

  HOST HALF   the marked lines of both regions; the objects' strings per build form; the objects equal to the start commit's where the part is off; the sabotage plant
              (a scratch copy whose stick form carries the old label reds the stick case).
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
if HERE not in sys.path:
    sys.path.append(HERE)

import pin_family  # noqa: E402
import test_awigos_sh1_s3b_the_shell_as_the_bodys_one_program_on_the_stick as s3b  # noqa: E402  the body's compile flags and forms: imported, never copied

BODY = os.path.join(ROOT, "src", "awigos", "body")
MARK = "sh1_k25"
START = "40f25a6d9"      # the commit the part started from (the last autosync commit before its first edit)
OFF = "-DPLANT_SH1_K25_OFF"
STICK = "-DSHELL_ON_STICK"
UNITS = ("kmain", "clkcheck")
NEW = {"kmain": b"Awig OS body: memory bring-up (no Linux beneath)\n", "clkcheck": b"CLOCK: interrupt bring-up (GDT/IDT/PIC/PIT)\n"}
OLD = {"kmain": b"Awig OS body: memory bring-up (nested guest, no Linux beneath)\n", "clkcheck": b"CLOCK: interrupt bring-up (GDT/IDT/PIC/PIT), nested guest\n"}
GATE = "#if defined(SHELL_ON_STICK) && !defined(PLANT_SH1_K25_OFF)   /* sh1_k25 */"


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def _bytes(path):
    with open(path, "rb") as f:
        return f.read()


def _cc(tree, unit, form, extra, out):
    flags = [("-I" + tree) if f.startswith("-I") else f for f in s3b._flags()]
    r = subprocess.run(["gcc"] + flags + s3b.FORMS[form] + list(extra) + ["-c", os.path.join(tree, unit + ".c"), "-o", out], capture_output=True, timeout=300)
    return r.returncode, r.stderr.decode()[-800:]


def stick_says_what_is_true(tree, unit, tmp):
    """-> True when the stick's object of `unit` over `tree` holds the new label and not the old one (the check the plant must be able to red)."""
    out = os.path.join(tmp, "chk-%s.o" % unit)
    rc, err = _cc(tree, unit, "ledger", (STICK,), out)
    if rc != 0:
        raise AssertionError(err)
    b = _bytes(out)
    return NEW[unit] in b and OLD[unit] not in b


class TestK25TheMarks(unittest.TestCase):
    def test_each_unit_holds_the_stick_form_under_its_gate_with_the_old_line_unmarked_and_the_four_lines_marked(self):
        for unit, new, old in (("kmain.c", 'serial_puts("Awig OS body: memory bring-up (no Linux beneath)\\n");', 'serial_puts("Awig OS body: memory bring-up (nested guest, no Linux beneath)\\n");'),
                               ("clkcheck.c", 'serial_puts("CLOCK: interrupt bring-up (GDT/IDT/PIC/PIT)\\n");', 'serial_puts("CLOCK: interrupt bring-up (GDT/IDT/PIC/PIT), nested guest\\n");')):
            t = _read(os.path.join(BODY, unit))
            block = "%s\n    %s   /* sh1_k25 */\n#else   /* sh1_k25 */\n    %s\n#endif   /* sh1_k25 */\n" % (GATE, new, old)
            self.assertEqual(t.count(block), 1, unit)
            self.assertEqual(len([ln for ln in t.split("\n") if "sh1_k25" in ln]), 4, unit)

    def test_the_family_holds_the_mark_directly_after_sh1_k15_and_the_cut_beside_it_equals_the_start_commits(self):
        self.assertEqual(pin_family.FAMILY[pin_family.FAMILY.index("sh1_k15") + 1], MARK)      # the mark stands in the registry directly after sh1_k15 (a later unit appends after it: the end of the registry is no longer this part's)
        for unit in UNITS:
            rel = "src/awigos/body/%s.c" % unit
            base = pin_family._git_show(ROOT, START, rel)
            if base is None:
                raise unittest.SkipTest("SKIP NO-GIT: the start commit is not in this checkout")
            self.assertEqual(pin_family.beside(_read(os.path.join(ROOT, rel)), MARK), pin_family.beside(base, MARK), unit)


class TestK25TheObjects(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not (shutil.which("gcc") and shutil.which("git") and shutil.which("tar")):
            raise unittest.SkipTest("SKIP NO-TOOLS")
        cls.tmp = tempfile.mkdtemp(prefix="k25-obj-")
        cls.then = os.path.join(cls.tmp, "then")
        os.makedirs(cls.then)
        r = subprocess.run("git -C %s archive %s src/awigos/body | tar -x -C %s" % (ROOT, START, cls.then), shell=True, capture_output=True)
        if r.returncode != 0:
            shutil.rmtree(cls.tmp, ignore_errors=True)
            raise unittest.SkipTest("SKIP NO-GIT: the start commit is not in this checkout")
        cls.then = os.path.join(cls.then, "src", "awigos", "body")
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def obj(self, tree, unit, form, extra=()):
        type(self).n += 1
        out = os.path.join(self.tmp, "%s-%d.o" % (unit, self.n))
        rc, err = _cc(tree, unit, form, extra, out)
        self.assertEqual(rc, 0, err)
        return _bytes(out)

    def test_the_stick_objects_hold_the_two_new_labels_and_neither_old_one(self):
        for unit in UNITS:
            for form in s3b.FORMS:
                b = self.obj(BODY, unit, form, (STICK,))
                self.assertIn(NEW[unit], b, "%s %s" % (unit, form))
                self.assertNotIn(OLD[unit], b, "%s %s" % (unit, form))
                self.assertNotIn(b"nested guest", b, "%s %s" % (unit, form))

    def test_the_other_builds_and_the_planted_ones_hold_both_old_labels_and_neither_new_one(self):
        for unit in UNITS:
            for form in s3b.FORMS:
                for extra in ((), (OFF,), (STICK, OFF)):
                    b = self.obj(BODY, unit, form, extra)
                    self.assertIn(OLD[unit], b, "%s %s %s" % (unit, form, extra))
                    self.assertNotIn(NEW[unit], b, "%s %s %s" % (unit, form, extra))

    def test_without_the_stick_s_define_every_object_equals_the_start_commits(self):
        for unit in UNITS:
            for form in s3b.FORMS:
                self.assertEqual(self.obj(BODY, unit, form), self.obj(self.then, unit, form), "%s %s" % (unit, form))

    def test_with_the_stick_s_define_and_the_off_word_every_object_equals_the_start_commits_stick_object(self):
        for unit in UNITS:
            for form in s3b.FORMS:
                self.assertEqual(self.obj(BODY, unit, form, (STICK, OFF)), self.obj(self.then, unit, form, (STICK,)), "%s %s" % (unit, form))

    def test_the_stick_objects_differ_from_the_start_commits(self):
        for unit in UNITS:
            self.assertNotEqual(self.obj(BODY, unit, "ledger", (STICK,)), self.obj(self.then, unit, "ledger", (STICK,)), unit)

    def test_the_sabotage_plant_the_stick_form_put_back_to_the_old_label_reds_the_stick_case(self):
        """in a scratch copy (never the real file): the stick's line put back to the old label; the check that the stick says what is true fails; the real copy passes it."""
        scratch = os.path.join(self.tmp, "plant")
        shutil.copytree(BODY, scratch, ignore=shutil.ignore_patterns("__pycache__"))
        for unit, new, old in (("kmain", b"memory bring-up (no Linux beneath)", b"memory bring-up (nested guest, no Linux beneath)"),
                               ("clkcheck", b"interrupt bring-up (GDT/IDT/PIC/PIT)\\n", b"interrupt bring-up (GDT/IDT/PIC/PIT), nested guest\\n")):
            self.assertTrue(stick_says_what_is_true(BODY, unit, self.tmp), unit)
            p = os.path.join(scratch, unit + ".c")
            t = _bytes(p)
            self.assertEqual(t.count(new), 1, unit)
            with open(p, "wb") as f:
                f.write(t.replace(new, old))
            self.assertFalse(stick_says_what_is_true(scratch, unit, self.tmp), unit + ": the plant must red the stick case")


if __name__ == "__main__":
    unittest.main()
