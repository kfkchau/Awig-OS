# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · machine register. Vocabulary is OS-architecture:
# a host-side test helper that cuts a unit's marked regions out of the box's C source before comparing it to a fixed base commit,
# kept in one module instead of five. NON-GOAL: no offensive capability. HOST ONLY: no guest, no boot, no lock, no sweep.
# Validate by reading. Full declaration: SCOPE-STATEMENT.md.
"""C9-MAINT-44 — THE FAMILY PIN IS ONE MODULE WITH A MARK REGISTRY, AND THE OLD COPIES CALL IT.

Plan planning/exec/C9-MAINT-44-THE-FAMILY-PIN-IS-ONE-MODULE-WITH-A-MARK-REGISTRY-AND-THE-OLD-COPIES-CALL-IT.md (sha256 d772a564…). The cut is tests/pin_family.py:
`beside(src, own, replaced=())` over the registry FAMILY. Each of the five pin modules (p3g0c, p3m3, p3m4b, p3m4c, p3m4d) calls it.

  S1  the registry: exactly the four marks, in landing order.
  S2  beside cuts the regions and drops the marked lines of `own` and of every LATER unit, and no earlier one.
  S3  THE TOOTH: a region or a line under a mark that is not in the registry is COMPARED (a foreign mark reds the pin).
  S4  the replaced lines are dropped from the side that is given them and from no other.
  S5  a later unit's region is invisible to every older pin without editing any (the registry carries it already; a further line extends it).
  S6  the five modules call the one cut: no local regex cut is left in their `beside` functions, and each gives, on the fixed bases, the bytes its old copy gave (sha256 of the old output, taken at A0).
  S7  the plants: each one run once on the real function and shown to change the outcome.
Nothing here boots anything or names a booting command. The two plants that need git objects skip with SKIP NO-GIT when the tree has none.
AWIG-RENAME-BULK: the base reads go through the era reader (either folder layout; a commit absent is the one honest skip, a path absent under both layouts fails); the GOLDEN digests stay on the five modules' OLD base blobs (historical
samples); the two pins against the tree (the real-tree pin and the plants) are in the born-clean form: beside the family marks, the file now equals the file at the rebase commit (tests/rebase_pin.py), and the plants are shown against
that file with the later units' (or the own unit's) regions and marked lines cut, because the rebase file already holds them.
"""
import ast
import hashlib
import os
import re
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
if HERE not in sys.path:
    sys.path.append(HERE)
import pin_family  # noqa: E402
import era_base  # noqa: E402  (AWIG-RENAME-BULK: the base read finds a path under either folder layout)
import rebase_pin  # noqa: E402  (AWIG-RENAME-BULK: the commit the renamed tree began from, tests/rebase_pin.py)

REPL = ("    { 0x00000176u, H_NONE, H_VMCS }, { 0x000001A0u, H_HOST, H_NONE }, { 0x0000001Bu, H_HOST, H_NONE },",
        '        static const char *const how[4] = { "not-named", "vmcs", "host", "zero" };')
# the five pin modules: label -> (file, function, own mark, (replaced lines on the now side, on the base side), base commit of the module)
MODULES = {
    "p3g0c": ("test_c9_p3g0c_the_real_machines_own_answers.py", "beside_p3m4b", "C9-P3m4b", (REPL, REPL), "b1727424c5490c9b492bb21f83ba17bcd2275a21"),
    "p3m3": ("test_c9_p3m3_the_box_gives_the_disk_its_own_window.py", "_beside_p3m4b", "C9-P3m4b", (REPL, REPL), "983d7c7319ed6736078356670cc79a7c23f27294"),
    "p3m4b": ("test_c9_p3m4b_the_box_takes_a_message_with_no_wired_line.py", "beside", "C9-P3m4b", (REPL, REPL), "a68e35129a80459d8cb450ca58c84807f80aa48a"),
    "p3m4c": ("test_c9_p3m4c_the_guest_is_served_its_apic_base_view.py", "beside_p3m4c", "C9-P3m4c", ((), REPL), "8387634a830c3a6f33b4426bd51aa14ae997d11d"),
    "p3m4d": ("test_c9_p3m4d_a_device_is_switched_over_and_put_back.py", "beside_p3m4d", "C9-P3m4d", ((), ()), "d224d70470e191cc7cb9953a873a16b63a0e6ccf"),
}
# sha256 of what each module's OLD hand-kept copy gave on the module's own base commit (the base side of the pin), taken at A0 from the old source
# at fc19566d8 (p3m4c with its two replaced lines dropped, as its test passes them): the converted module must give the same bytes.
GOLDEN = {
    ("p3g0c", "src/awigos/body/vmx.c"): "5377286d15b52dd004466b9089ccae11b6b809c4589bd2c91904bdf0e954f989",
    ("p3g0c", "src/awigos/body/idt.c"): "7146ff48d0d50f9d28702d7fc6f51c0f9816bc1f3b4a3e26c6409b33dd23b6e5",
    ("p3m3", "src/awigos/body/vmx.c"): "d14b7e97ce2b4fbc3c8f14602ba3d5d79f6f91859cd05044c109a32fa23693c4",
    ("p3m3", "src/awigos/body/idt.c"): "7146ff48d0d50f9d28702d7fc6f51c0f9816bc1f3b4a3e26c6409b33dd23b6e5",
    ("p3m4b", "src/awigos/body/vmx.c"): "b852e0ee00e8bd1838953e9826124d2cf25c8392ceff20d245b75357da51f093",
    ("p3m4b", "src/awigos/body/idt.c"): "7146ff48d0d50f9d28702d7fc6f51c0f9816bc1f3b4a3e26c6409b33dd23b6e5",
    ("p3m4c", "src/awigos/body/vmx.c"): "173b7fe1a586c3a20133206c23271c896879495db4f90cab00a8f5ea0a46e995",
    ("p3m4c", "src/awigos/body/idt.c"): "4855282a970f27a0c778a6188a535d856cdceb32870af466a26536a3488fd899",
    ("p3m4d", "src/awigos/body/vmx.c"): "8774422accb0981a5273b0dd9cd02ce17c462a79e12c4cd60108385116843fba",
    ("p3m4d", "src/awigos/body/idt.c"): "4855282a970f27a0c778a6188a535d856cdceb32870af466a26536a3488fd899",
}
# the file each module's own pin compares through THIS cut alone (p3g0c and p3m3 compare idt.c through it; their vmx.c also passes the C9-P3k presentation cut, which is theirs)
REAL_FILE = {"p3g0c": "src/awigos/body/idt.c", "p3m3": "src/awigos/body/idt.c", "p3m4b": "src/awigos/body/vmx.c", "p3m4c": "src/awigos/body/vmx.c", "p3m4d": "src/awigos/body/vmx.c"}


def _git_show(commit, rel):
    """AWIG-RENAME-BULK: rel at commit through the era reader (the flat or the packaged spelling, whichever that commit holds); SkipTest NO-GIT only when the commit is absent, a path absent under both layouts FAILS (tests/era_base.py)."""
    return era_base.base_text(commit, rel)


_GIT_OK = era_base.commit_present(MODULES["p3m4d"][4]) and era_base.commit_present(rebase_pin.REBASE_COMMIT)
# AWIG-RENAME-BULK: the lines the module's function no longer drops by itself. Since the rebase commit neither side of the module's own pin carries the two lines C9-P3m4c replaced, so p3m4b's pin (tests/test_c9_p3m4b_*.py,
# `beside`) calls the cut with no `replaced`; the GOLDEN digest of the OLD p3m4b copy on its OLD base blob was taken with those two lines dropped, so the same lines are dropped here from the function's output before the digest.
GOLDEN_UNDROPPED = {"p3m4b": REPL}
BODY = "int a;\nint b;\n"


def region(mark, inner=" int z; "):
    return "/* %s BEGIN x\n%s\n/* %s END */\n\n" % (mark, inner, mark)


def line(mark):
    return "int hook; /* %s */\n" % mark


def lift(label, names=()):
    """the pin function of a converted module, lifted from its SOURCE by ast (the modules are not imported: some pull a module another unit edits). The
    function is exec'd with `re`, `pin_family` and the module's constants named in `names` (top-level assigns)."""
    fname, func, _own, _rep, _base = MODULES[label]
    path = os.path.join(HERE, fname)
    with open(path, encoding="utf-8") as f:
        text = f.read()
    tree = ast.parse(text)
    ns = {"re": re, "pin_family": pin_family}
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id in names for t in node.targets):
            exec(compile(ast.Module([node], []), path, "exec"), ns)
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == func:
            seg = text.split("\n")[node.lineno - 1:node.end_lineno]
            ind = len(seg[0]) - len(seg[0].lstrip())
            src = "\n".join(l[ind:] for l in seg)
            exec(src, ns)
            return ns[func], src
    raise AssertionError("no function %s in %s" % (func, fname))


def lifted(label):
    return lift(label, ("_P3M4C_REPLACED",))


def cut_of(label):
    """the module's pin function as a one-argument callable that gives what the module's own test compares (the base side of p3m4c passes its replaced lines)."""
    fn, _src = lifted(label)
    if label == "p3m4c":
        return lambda s: fn(s, replaced=REPL)
    return fn


def foreign_is_compared(cut):
    """the control of S3: True when an edit under a foreign mark reds the pin (the cut keeps what a foreign mark carries)."""
    plain = cut(BODY + "int c;\n")
    for m in ("C9-P3m4a", "C9-P3m4f", "C9-P3m4z", "C9-P3k", "C9-P3m1", "C9-P3"):
        if cut(BODY + region(m) + "int c;\n") == plain or cut(BODY + line(m) + "int c;\n") == plain:
            return False
    return True


class TestRegistry(unittest.TestCase):
    def test_s1_the_registry_is_the_five_marks_in_landing_order(self):
        self.assertEqual(pin_family.FAMILY, ("C9-P3m4b", "C9-P3m4c", "C9-P3m4d", "C9-P3m4e", "C9-P3m4d1", "sh1_p5i", "sh1_p5t", "sh1_p5k", "sh1_s3b", "sw6_t2", "sh1_sw6t0", "sh1_k3", "sh1_k5", "sh1_k7", "sh1_k8", "sh1_k9", "sh1_k11", "sh1_k12", "sh1_k13", "sh1_k14", "sh1_k15", "sh1_k25", "sh1_k24", "sh1_k27"))
        # C9-P3m4d1 (A4 (a)): the registry is a closed tuple of whole marks in LANDING order, and the check can fail: a tuple widened to a class, one with a mark missing and one in the wrong order each differ
        for wrong in (("C9-P3m4b", "C9-P3m4c", "C9-P3m4d", "C9-P3m4e", "C9-P3m4[de]1"), ("C9-P3m4b", "C9-P3m4c", "C9-P3m4d", "C9-P3m4e"),
                      ("C9-P3m4b", "C9-P3m4c", "C9-P3m4d1", "C9-P3m4d", "C9-P3m4e"), ("C9-P3m4b", "C9-P3m4c", "C9-P3m4d", "C9-P3m4e", "C9-P3m4d1", "C9-P3m4f")):
            self.assertNotEqual(pin_family.FAMILY, wrong)

    def test_s1_an_unknown_own_mark_is_an_error_not_a_silent_no_cut(self):
        for bad in ("C9-P3m4z", "C9-P3k", "", "C9-P3m4"):
            with self.assertRaises(ValueError, msg=bad):
                pin_family.beside("x\n", bad)

    def test_s2_beside_cuts_own_and_later_regions_and_lines_and_no_earlier_one(self):
        fam = pin_family.FAMILY
        for i, own in enumerate(fam):
            for j, m in enumerate(fam):
                want_cut = j >= i
                r = pin_family.beside(BODY + region(m) + "int c;\n", own)
                l = pin_family.beside(BODY + line(m) + "int c;\n", own)
                plain = pin_family.beside(BODY + "int c;\n", own)
                self.assertEqual(r == plain, want_cut, "region of %s under own %s" % (m, own))
                self.assertEqual(l == plain, want_cut, "line of %s under own %s" % (m, own))

    def test_s2_a_region_takes_its_blank_line_and_must_end_with_its_own_mark(self):
        self.assertEqual(pin_family.beside("a\n" + region("C9-P3m4c") + "b\n", "C9-P3m4b"), "a\nb\n")
        crossed = "/* C9-P3m4b BEGIN x\n int z; \n/* C9-P3m4d END */\n\nint tail;\n"
        self.assertIn(" int z; ", pin_family.beside(crossed, "C9-P3m4b").split("\n"), "a b-region closed by a d-end is not a region: its body is compared")

    def test_s3_a_foreign_mark_is_compared_so_an_edit_under_it_reds(self):
        self.assertTrue(foreign_is_compared(lambda s: pin_family.beside(s, "C9-P3m4b")))
        for own in pin_family.FAMILY:
            cut = lambda s, own=own: pin_family.beside(s, own)
            self.assertTrue(foreign_is_compared(cut), own)
            # a whole mark only: C9-P3m4cx and C9-P3m4ex are not family marks
            self.assertNotEqual(cut(BODY + line("C9-P3m4cx")), cut(BODY), own)
        # the unmarked tooth: a line that differs reds whatever its text claims
        cut = lambda s: pin_family.beside(s, "C9-P3m4b")
        self.assertNotEqual(cut(BODY + "int c; /* the family mark is C9-P3m4 */\n"), cut(BODY + "int c;\n"))
        self.assertNotEqual(cut(BODY + "int d;\n"), cut(BODY + "int c;\n"))

    def test_s4_the_replaced_lines_are_dropped_from_the_side_given_them_only(self):
        base = BODY + REPL[0] + "\nint c;\n"
        now = BODY + "int c;\n"
        self.assertEqual(pin_family.beside(base, "C9-P3m4c", replaced=REPL), pin_family.beside(now, "C9-P3m4c"))
        self.assertNotEqual(pin_family.beside(base, "C9-P3m4c"), pin_family.beside(now, "C9-P3m4c"), "not passed, not dropped")
        # and only the lines named: a near line stays
        near = BODY + REPL[0] + " \nint c;\n"
        self.assertNotEqual(pin_family.beside(near, "C9-P3m4c", replaced=REPL), pin_family.beside(now, "C9-P3m4c"))

    def test_s5_a_later_units_region_is_invisible_to_every_older_pin_and_one_registry_line_adds_the_next(self):
        saved = pin_family.FAMILY
        try:
            # the registry already carries C9-P3m4e: every older pin cuts its region with no module edited
            for label, (_f, _fn, _own, _rep, _base) in MODULES.items():
                cut = cut_of(label)
                self.assertEqual(cut(BODY + region("C9-P3m4e") + "int c;\n"), cut(BODY + "int c;\n"), label + ": C9-P3m4e's region")
                self.assertEqual(cut(BODY + line("C9-P3m4e") + "int c;\n"), cut(BODY + "int c;\n"), label + ": C9-P3m4e's marked line")
                self.assertNotEqual(cut(BODY + region("C9-P3m4f") + "int c;\n"), cut(BODY + "int c;\n"), label + ": a mark not yet in the registry is compared")
            # one more registry line and the same five calls cut the next unit, no module edited
            pin_family.FAMILY = saved + ("C9-P3m4f",)
            for label in MODULES:
                cut = cut_of(label)
                self.assertEqual(cut(BODY + region("C9-P3m4f") + "int c;\n"), cut(BODY + "int c;\n"), label + ": the registry's next line")
        finally:
            pin_family.FAMILY = saved
        self.assertEqual(pin_family.FAMILY, ("C9-P3m4b", "C9-P3m4c", "C9-P3m4d", "C9-P3m4e", "C9-P3m4d1", "sh1_p5i", "sh1_p5t", "sh1_p5k", "sh1_s3b", "sw6_t2", "sh1_sw6t0", "sh1_k3", "sh1_k5", "sh1_k7", "sh1_k8", "sh1_k9", "sh1_k11", "sh1_k12", "sh1_k13", "sh1_k14", "sh1_k15", "sh1_k25", "sh1_k24", "sh1_k27"))

    def test_s5b_c9_p3m4d1_is_a_whole_mark_every_older_pin_tolerates_and_its_own_pin_cuts(self):
        """the fifth name: the older pins (b, c, d, e) cut a C9-P3m4d1 region and line with no module edited; C9-P3m4d1's own pin cuts them too; a pin before it does not cut C9-P3m4d's lines as C9-P3m4d1's (C9-P3m4d1 is not
        a prefix of C9-P3m4d, nor C9-P3m4d of C9-P3m4d1 for the mark_re's whole-mark word boundary)."""
        for own in pin_family.FAMILY[:pin_family.FAMILY.index("C9-P3m4d1") + 1]:      # the pins up to and including C9-P3m4d1's own: a pin of a LATER unit (sh1_p5i) does not cut an earlier unit's marks
            cut = lambda t, own=own: pin_family.beside(t, own)
            self.assertEqual(cut(BODY + region("C9-P3m4d1") + "int c;\n"), cut(BODY + "int c;\n"), own + ": the d1 region")
            self.assertEqual(cut(BODY + line("C9-P3m4d1") + "int c;\n"), cut(BODY + "int c;\n"), own + ": the d1 line")
        d1 = lambda t: pin_family.beside(t, "C9-P3m4d1")
        self.assertNotEqual(d1(BODY + line("C9-P3m4d") + "int c;\n"), d1(BODY + "int c;\n"), "C9-P3m4d1's own pin does not cut an earlier unit's line")
        self.assertNotEqual(d1(BODY + line("C9-P3m4e") + "int c;\n"), d1(BODY + "int c;\n"), "nor C9-P3m4e's")
        self.assertNotEqual(d1(BODY + line("C9-P3m4d12") + "int c;\n"), d1(BODY + "int c;\n"), "a whole mark only")


class TestTheFiveCallTheOneCut(unittest.TestCase):
    def test_s6_no_local_cut_is_left_in_any_of_the_five_pin_functions(self):
        for label in MODULES:
            _fn, src = lifted(label)
            self.assertIn("pin_family.beside(", src, label)
            for banned in (".sub(", "re.compile", "re.sub", "re.search", "split("):
                self.assertNotIn(banned, src, "%s: %s" % (label, banned))

    def test_s6_each_module_imports_the_one_cut_and_holds_no_family_regex_of_its_own(self):
        for label, (fname, _fn, _own, _rep, _base) in MODULES.items():
            with open(os.path.join(HERE, fname), encoding="utf-8") as f:
                text = f.read()
            self.assertEqual(len(re.findall(r"^import pin_family\b", text, flags=re.M)), 1, label)
            self.assertNotIn("_FAMILY_REGION", text, label)
            self.assertNotIn("_FAMILY_MARK", text, label)
            self.assertIsNone(re.search(r"C9-P3m4\[", text), label + ": a character-class family regex")
            self.assertNotIn("_LATER", text, label)

    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: compares against the base commits")
    def test_s6_each_module_gives_the_bytes_its_old_copy_gave_on_its_own_base(self):
        for (label, rel), want in sorted(GOLDEN.items()):
            text = _git_show(MODULES[label][4], rel)
            out = cut_of(label)(text)
            undropped = GOLDEN_UNDROPPED.get(label, ())
            if undropped and rel.endswith("vmx.c"):
                # the old base blob carries the two replaced lines and the function no longer drops them: they are in its output (so the drop below is not vacuous) and are dropped for the digest only
                for ln in undropped:
                    self.assertIn(ln, out.split("\n"), "%s %s: the function leaves %r in place" % (label, rel, ln[:40]))
            out = "\n".join(ln for ln in out.split("\n") if ln not in undropped)
            got = hashlib.sha256(out.encode()).hexdigest()
            self.assertEqual(got, want, "%s %s" % (label, rel))

    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: compares against the base commits")
    def test_s6_each_module_pin_holds_on_the_real_tree_against_its_own_base(self):
        """the property each module's own test asserts, read here through the lifted function: beside the family, the file now is the file at the rebase commit (AWIG-RENAME-BULK born-clean form: the
        modules' pins were re-pointed from the commit each unit began from to the commit the renamed tree began from, and neither side carries a replaced line there)."""
        for label in MODULES:
            rel = REAL_FILE[label]
            with open(os.path.join(ROOT, rel), encoding="utf-8", errors="replace") as f:
                now = f.read()
            fn, _src = lifted(label)
            then = _git_show(rebase_pin.REBASE_COMMIT, rel)
            self.assertEqual(fn(now), fn(then), label)


class TestThePlants(unittest.TestCase):
    """each plant is made once on the real function (a copy with one rule changed) and shown to change an outcome the real one holds."""

    @staticmethod
    def plant_cut(widen=False, later=True, marked=True):
        def beside(src, own, replaced=()):
            marks = pin_family.FAMILY[pin_family.FAMILY.index(own):] if later else (own,)
            alt = "|".join(re.escape(m) for m in marks)
            if widen:
                alt = r"C9-P3m[a-z0-9]+"
            rx = re.compile(r"/\* (" + alt + r") BEGIN.*?/\* \1 END \*/\n\n", re.S)
            mk = re.compile(r"(?:" + alt + r")\b")
            cut = rx.sub("", src)
            return "\n".join(ln for ln in cut.split("\n") if (not marked or not mk.search(ln)) and ln not in replaced)
        return beside

    def test_plant_1_the_registry_cut_widened_to_any_p3m_mark_passes_the_foreign_control_that_must_red(self):
        real = lambda s: pin_family.beside(s, "C9-P3m4b")
        widened = lambda s: self.plant_cut(widen=True)(s, "C9-P3m4b")
        self.assertTrue(foreign_is_compared(real))
        self.assertFalse(foreign_is_compared(widened), "the widened cut hides a foreign mark: the control that must red does not")

    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: compares against the base commits")
    def test_plant_2_the_later_units_rule_dropped_reds_the_older_pins_on_the_current_tree(self):
        with open(os.path.join(ROOT, "src", "awigos", "body", "vmx.c"), encoding="utf-8", errors="replace") as f:
            now = f.read()
        base = _git_show(rebase_pin.REBASE_COMMIT, "src/awigos/body/vmx.c")
        # AWIG-RENAME-BULK born-clean form: the file at the rebase commit already holds the later units' regions, so against it the own-only cut cannot red. The tree as it stood before the later units landed is that file with
        # the regions and marked lines of C9-P3m4c and every later mark cut (the same marks, FAMILY from C9-P3m4c on): the own-only plant is shown against it.
        before_later = pin_family.beside(base, "C9-P3m4c", replaced=REPL)
        real = lambda s: pin_family.beside(s, "C9-P3m4b", replaced=REPL)
        plant = lambda s: self.plant_cut(later=False)(s, "C9-P3m4b", REPL)
        self.assertEqual(real(now), real(base))
        self.assertEqual(real(now), real(before_later), "the real cut sees the tree before the later units and the tree now as one")
        self.assertNotEqual(before_later, base, "the tree before the later units differs from the rebase file: the later units' marks are there to cut")
        self.assertNotEqual(plant(now), plant(before_later), "own-only: the C9-P3m4c and C9-P3m4d regions already in the tree are compared and red the pin")

    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: compares against the base commits")
    def test_plant_3_the_marked_line_drop_removed_reds_every_module_on_the_first_marked_line(self):
        for label, (_f, _fn, own, (rep_now, rep_then), base) in MODULES.items():
            rel = REAL_FILE[label]
            with open(os.path.join(ROOT, rel), encoding="utf-8", errors="replace") as f:
                now = f.read()
            then = _git_show(rebase_pin.REBASE_COMMIT, rel)
            # AWIG-RENAME-BULK born-clean form: the file at the rebase commit carries the unit's marked lines already, so against it the plant (regions cut, marked lines kept) cannot red. The tree before the unit is that file
            # with the unit's regions and marked lines cut (the same marks); the plant is shown against it. No replaced line sits on either side at the rebase commit: the now-side tuple is used on both.
            before_unit = pin_family.beside(then, own, replaced=rep_now)
            self.assertEqual(pin_family.beside(now, own, replaced=rep_now), pin_family.beside(then, own, replaced=rep_now), label)
            plant = self.plant_cut(marked=False)
            self.assertNotEqual(plant(now, own, rep_now), plant(before_unit, own, rep_now), label + ": regions cut but marked lines kept")

    def test_plant_4_a_module_keeping_a_stale_local_cut_and_calling_the_shared_one_gives_a_differing_result(self):
        """the equivalence check over a corpus (every mark's region and line, a foreign one, a tail): the real converted function matches the registry, a stale copy does not."""
        corpus = [BODY + region(m) + "int c;\n" for m in ("C9-P3m4b", "C9-P3m4c", "C9-P3m4d", "C9-P3m4e", "C9-P3m4z")]
        corpus += [BODY + line(m) + "int c;\n" for m in ("C9-P3m4b", "C9-P3m4c", "C9-P3m4d", "C9-P3m4e", "C9-P3k")]

        def differing(fn, own, rep=()):
            return sum(1 for s in corpus if fn(s) != pin_family.beside(s, own, replaced=rep))
        fn, _src = lifted("p3m4d")
        self.assertEqual(differing(fn, "C9-P3m4d"), 0)
        stale = re.compile(r"/\* C9-P3m4d BEGIN.*?/\* C9-P3m4d END \*/\n\n", re.S)       # the old p3m4d copy: its own region only, no later mark

        def stale_fn(src):
            cut = stale.sub("", src)
            return "\n".join(ln for ln in cut.split("\n") if "C9-P3m4d" not in ln)
        self.assertGreater(differing(stale_fn, "C9-P3m4d"), 0, "the stale copy tolerates no later mark: C9-P3m4e's region and line differ")


if __name__ == "__main__":
    unittest.main()
