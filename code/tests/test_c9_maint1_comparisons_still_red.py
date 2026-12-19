# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture / regression vocabulary
# (a booted body's serial compared line for line with a frozen older body's; each difference a later unit added
# on purpose is named, attributed and set aside, and every other difference still fails the comparison).
# NON-GOAL: no offensive capability. Pure host comparisons over serials already captured and filed; nothing is
# built or booted here. Validated by building and reading. Full declaration: SCOPE-STATEMENT.md.
"""C9-MAINT-1 A2 — THE FROZEN-BASE COMPARISONS STILL RED ON ANY OTHER DIFFERENCE
(planning/exec/C9-MAINT-1-THE-FROZEN-BASE-COMPARISONS-LEARN-THE-LATER-LINES.md A2, A3).

Each of the three guest modules that compares today's boot with a frozen older body now carries a short named
list of EXPECTED DIFFERENCES (test_o01b and test_c7_maint_lost_record_row_repair: FROZEN_BASE_EXPECTED applied by
_frozen_base_pair; test_c9_p2b_boot_on_the_screen: one per-build SERIAL-ROW entry in NAMED_LINES). Here those very
helpers run over the serials the builder's A0 captured at HEAD 3ddb3957e (the A0-serials folder of this unit's
evidence), with no guest:

  the filed pair passes, and reds without this unit's normalisation (the normalisation is necessary);
  the pair with one governed line changed reds: a verdict, an unmasked len=, a dropped CHECK, BODY-HALT;
  ONE extra unnamed line reds; a BOX: line with other text reds; the named line present on the FROZEN side
  as well reds the pairing it unbalances; a second copy on the tree side reds.
  PLANT (L19): p2b's entry widened to a wildcard ACCEPTS the changed verdict (so A2's check would red).
  o01b and lost_record remove lines from the TREE side only, and only when the frozen side has none, so no
  widening can make a CHANGED line equal (the frozen side keeps its own version); their plant is the named
  line's text widened to a wildcard, which ACCEPTS a BOX:/VMX: line with other text.
  A3: the re-cut observer differs from the original only in serial.c hunk 3's trailing context, and applies
  to this tree with fuzz on ata.c hunk 8 alone.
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
for _p in (os.path.join(ROOT, "src"), HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import test_o01b as o01b  # noqa: E402
import test_c7_maint_lost_record_row_repair as lostrec  # noqa: E402
import test_c9_p2b_boot_on_the_screen as p2b  # noqa: E402

EVID = os.path.join(ROOT, "planning", "evidence", "C9-MAINT-1-THE-FROZEN-BASE-COMPARISONS-LEARN-THE-LATER-LINES")
SERIALS = os.path.join(EVID, "A0-serials")
ORIGINAL_OBSERVER = os.path.join(ROOT, "planning", "evidence", "C7-MAINT-LOST-RECORD-ROW-REPAIR", "observer.patch")
REBASED_OBSERVER = os.path.join(ROOT, "tests", "fixtures", "c7_maint_lost_record_observer_rebased.patch")

VMX = "VMX: cpuid=0 featctl=none"
BOX = "BOX: none (no guest module)"


def _serial(name):
    with open(os.path.join(SERIALS, name), "rb") as f:
        return f.read().decode("latin-1")


# ── line edits that keep each line's own CR ─────────────────────────────────────────────────────────────────────
def _split(text):
    return text.split("\n")


def _find(lines, exact):
    for i, ln in enumerate(lines):
        if ln.rstrip("\r") == exact:
            return i
    raise AssertionError("line not in the filed serial: %r" % exact)


def _cr(ln):
    return "\r" if ln.endswith("\r") else ""


def changed(text, exact, new):
    lines = _split(text)
    i = _find(lines, exact)
    lines[i] = new + _cr(lines[i])
    return "\n".join(lines)


def dropped(text, exact):
    lines = _split(text)
    del lines[_find(lines, exact)]
    return "\n".join(lines)


def inserted_after(text, exact, new):
    lines = _split(text)
    i = _find(lines, exact)
    lines.insert(i + 1, new + _cr(lines[i]))
    return "\n".join(lines)


def inserted_before(text, exact, new):
    lines = _split(text)
    i = _find(lines, exact)
    lines.insert(i, new + _cr(lines[i]))
    return "\n".join(lines)


def len_changed(text, starts, widen=False):
    """The first line starting with one of `starts` that carries len=0x: its value moved by one in the last hex
    digit (same width), or, with widen=True, one leading zero dropped (a different width)."""
    lines = _split(text)
    for i, ln in enumerate(lines):
        if ln.startswith(starts) and "len=0x" in ln:
            if widen:
                lines[i] = ln.replace("len=0x0", "len=0x", 1)
            else:
                m = re.search(r"len=0x([0-9a-f]+)", ln)
                v = m.group(1)
                nv = v[:-1] + ("1" if v[-1] != "1" else "2")
                lines[i] = ln[:m.start(1)] + nv + ln[m.end(1):]
            return "\n".join(lines)
    return None


# ── each module's own frozen-base comparison, exactly as its call site makes it ────────────────────────────────
def o01b_equal(tree, frozen, expected=None):
    exp = o01b.FROZEN_BASE_EXPECTED if expected is None else expected
    t, f = o01b._frozen_base_pair(o01b._stable(tree), o01b._stable(frozen), exp)
    return t == f


def lostrec_equal(tree, frozen, expected=None):
    exp = lostrec.FROZEN_BASE_EXPECTED if expected is None else expected
    t, f = lostrec._frozen_base_pair(lostrec._stable(tree), lostrec._stable(frozen), exp)
    return t == f


def p2b_equal(tree, frozen, shape, named=None):
    return p2b.compare_serial(frozen, tree, ovmf_grub=(shape == "ovmf"), named=named)[0]


O01B_PAIRS = [("o01b-%s-src.serial.txt" % s, "o01b-%s-base.serial.txt" % s)
              for s in ("zero-nodisk", "one-nodisk", "one-disk")]
LOSTREC_PAIRS = [("lostrec-a2-clean-tree.com1.txt", "lostrec-a4-clean-base-frozen.com1.txt")]
P2B_SHAPES = ("ovmf", "seabios", "kernel")

# the text-widened plant for the removal-only helpers (A2's PLANT, L19)
TEXT_WILDCARD = ((r"^VMX: .*$", "PLANT", "PLANT"), (r"^BOX: .*$", "PLANT", "PLANT"))
# p2b's MAINT-1 entry widened to a wildcard over every line and every byte
P2B_WILDCARD = p2b.NAMED_LINES[:-1] + (("per-build", r"", r".+"),)

# C9-MAINT-10: the unpadded serials of three real stick/kernel boot pairs filed by C9-P3i (the ovmf pair's Ran lines print
# 9.349 s and 11.651 s, one byte apart), read by their evidence paths
F3 = os.path.join(ROOT, "planning", "evidence",
                  "C9-P3i-THE-BODY-MAPS-A-DEVICE-WINDOW-UNCACHED-WHEREVER-THE-FIRMWARE-PUT-IT", "A4-modules")


class _RemovalOnlyCases:
    """The A2 cases for a module whose frozen-base comparison removes named lines from the tree side."""
    PAIRS = ()
    LEN_STARTS = ("PACK: ", "MODULE: ")

    def equal(self, tree, frozen, expected=None):
        raise NotImplementedError

    def pairs(self):
        return [(_serial(t), _serial(f)) for t, f in self.PAIRS]

    def test_the_filed_pair_passes(self):
        for tree, frozen in self.pairs():
            self.assertTrue(self.equal(tree, frozen))

    def test_without_the_normalisation_the_filed_pair_reds(self):
        for tree, frozen in self.pairs():
            self.assertFalse(self.equal(tree, frozen, expected=()), "the normalisation is necessary")

    def test_a_changed_verdict_reds(self):
        for tree, frozen in self.pairs():
            self.assertFalse(self.equal(changed(tree, "CLOCK-ACTS: PASS", "CLOCK-ACTS: FAIL"), frozen))
            self.assertFalse(self.equal(changed(tree, "ENCLOSURE-ACTS: PASS", "ENCLOSURE-ACTS: PASX"), frozen))

    def test_a_changed_len_reds(self):
        seen = 0
        for tree, frozen in self.pairs():
            t = len_changed(tree, self.LEN_STARTS)
            if t is None:
                continue
            seen += 1
            self.assertFalse(self.equal(t, frozen))
        self.assertGreater(seen, 0, "a filed pair carries an unmasked len=")

    def test_a_dropped_check_reds(self):
        for tree, frozen in self.pairs():
            self.assertFalse(self.equal(dropped(tree, "CHECK PMM: PASS"), frozen))

    def test_a_changed_body_halt_reds(self):
        for tree, frozen in self.pairs():
            self.assertFalse(self.equal(changed(tree, "BODY-HALT", "BODY-HALX"), frozen))

    def test_one_extra_unnamed_line_reds(self):
        for tree, frozen in self.pairs():
            self.assertFalse(self.equal(inserted_after(tree, "CLOCK-ACTS: PASS", "EXTRA: unnamed"), frozen))

    def test_a_box_line_with_other_text_reds(self):
        for tree, frozen in self.pairs():
            self.assertFalse(self.equal(changed(tree, BOX, "BOX: none (guest module refused)"), frozen))

    def test_a_vmx_line_with_other_text_reds(self):
        for tree, frozen in self.pairs():
            self.assertFalse(self.equal(changed(tree, VMX, "VMX: cpuid=1 featctl=locked"), frozen))

    def test_the_named_line_on_the_frozen_side_as_well_reds(self):
        for tree, frozen in self.pairs():
            self.assertFalse(self.equal(tree, inserted_after(frozen, "CLOCK-ACTS: PASS", VMX)))
            self.assertFalse(self.equal(tree, inserted_before(frozen, "CLOCK-ACTS: PASS", BOX)))

    def test_a_second_copy_on_the_tree_side_reds(self):
        for tree, frozen in self.pairs():
            self.assertFalse(self.equal(inserted_after(tree, VMX, VMX), frozen))
            self.assertFalse(self.equal(inserted_after(tree, BOX, BOX), frozen))

    def test_plant_a_text_wildcard_accepts_a_line_with_other_text(self):
        for tree, frozen in self.pairs():
            t = changed(tree, BOX, "BOX: none (guest module refused)")
            self.assertTrue(self.equal(t, frozen, expected=TEXT_WILDCARD), "under the plant A2's check reds")
            t = changed(tree, VMX, "VMX: cpuid=1 featctl=locked")
            self.assertTrue(self.equal(t, frozen, expected=TEXT_WILDCARD), "under the plant A2's check reds")

    def test_no_widening_makes_a_changed_verdict_equal(self):
        """Removal from the tree side only, and only when the frozen side has none: a whole-line wildcard
        removes nothing (the frozen side always has a line), and a pattern catching the changed line leaves
        the frozen side's own version standing. The changed verdict reds under every one."""
        wild = ((r"^.*$", "PLANT", "PLANT"),)
        catch = ((r"^CLOCK-ACTS: FAIL$", "PLANT", "PLANT"),) + TEXT_WILDCARD
        for tree, frozen in self.pairs():
            t = changed(tree, "CLOCK-ACTS: PASS", "CLOCK-ACTS: FAIL")
            self.assertFalse(self.equal(t, frozen, expected=wild))
            self.assertFalse(self.equal(t, frozen, expected=catch))
            self.assertFalse(self.equal(tree, frozen, expected=wild), "a whole-line wildcard removes nothing")


class TestO01bFrozenBase(_RemovalOnlyCases, unittest.TestCase):
    PAIRS = O01B_PAIRS

    def equal(self, tree, frozen, expected=None):
        return o01b_equal(tree, frozen, expected)

    def test_the_normalisation_is_not_inside_stable(self):
        tree = _serial(O01B_PAIRS[0][0])
        self.assertIn(VMX, o01b._stable(tree))
        self.assertIn(BOX, o01b._stable(tree))

    def test_each_expected_difference_names_its_cause_and_evidence(self):
        self.assertEqual([e[0] for e in o01b.FROZEN_BASE_EXPECTED],
                         [r"^VMX: cpuid=0 featctl=none$", r"^BOX: none \(no guest module\)$"])
        for _pattern, cause, evidence in o01b.FROZEN_BASE_EXPECTED:
            self.assertRegex(cause, r"commit [0-9a-f]{9}$")
            self.assertTrue(os.path.isfile(os.path.join(ROOT, evidence)), evidence)

    def test_no_governed_line_is_normalised(self):
        for pattern, _c, _e in o01b.FROZEN_BASE_EXPECTED:
            body = pattern.strip("^$").replace("\\", "")
            self.assertIsNone(o01b.GOVERNED.match(body))


class TestLostRecordFrozenBase(_RemovalOnlyCases, unittest.TestCase):
    PAIRS = LOSTREC_PAIRS

    def equal(self, tree, frozen, expected=None):
        return lostrec_equal(tree, frozen, expected)

    def test_the_normalisation_is_not_inside_stable(self):
        tree = _serial(LOSTREC_PAIRS[0][0])
        self.assertIn(VMX, lostrec._stable(tree))
        self.assertIn(BOX, lostrec._stable(tree))

    def test_the_two_modules_name_the_same_expected_differences(self):
        self.assertEqual(lostrec.FROZEN_BASE_EXPECTED, o01b.FROZEN_BASE_EXPECTED)


class TestP2bFrozenBase(unittest.TestCase):
    def pairs(self, shapes=P2B_SHAPES):
        return [(s, _serial("p2b-post-%s.serial.txt" % s), _serial("p2b-pre-%s.serial.txt" % s)) for s in shapes]

    def test_the_filed_pair_passes(self):
        for shape, tree, frozen in self.pairs():
            self.assertTrue(p2b_equal(tree, frozen, shape), shape)

    def test_without_the_new_entry_the_stick_pairs_red(self):
        before = p2b.NAMED_LINES[:-1]
        for shape, tree, frozen in self.pairs(("ovmf", "seabios")):
            self.assertFalse(p2b_equal(tree, frozen, shape, named=before), shape)

    def test_the_new_entry_is_per_build_and_the_standing_entries_hold(self):
        cls, start, _field = p2b.NAMED_LINES[-1]
        self.assertEqual((cls, start), ("per-build", r"SERIAL-ROW: \{"))
        self.assertNotIn(p2b.NAMED_LINES[-1], p2b.PER_BOOT, "the per-boot (same image) check does not gain it")
        self.assertEqual(len(p2b.NAMED_LINES), 15)

    def test_a_changed_verdict_reds(self):
        for shape, tree, frozen in self.pairs():
            self.assertFalse(p2b_equal(changed(tree, "CLOCK-ACTS: PASS", "CLOCK-ACTS: FAIL"), frozen, shape))

    def test_a_len_of_another_width_reds(self):
        # every len= on these serials is a standing per-build field (the module's placement and length move by
        # design); the same-length rule still holds over it
        for shape, tree, frozen in self.pairs(("ovmf", "seabios")):
            self.assertFalse(p2b_equal(len_changed(tree, ("MODULE: ",), widen=True), frozen, shape))

    def test_a_dropped_check_reds(self):
        for shape, tree, frozen in self.pairs():
            self.assertFalse(p2b_equal(dropped(tree, "CHECK PMM: PASS"), frozen, shape))

    def test_a_changed_body_halt_reds(self):
        for shape, tree, frozen in self.pairs():
            self.assertFalse(p2b_equal(changed(tree, "BODY-HALT", "BODY-HALX"), frozen, shape))

    def test_one_extra_unnamed_line_reds(self):
        for shape, tree, frozen in self.pairs():
            self.assertFalse(p2b_equal(inserted_after(tree, "CLOCK-ACTS: PASS", "EXTRA: unnamed"), frozen, shape))

    def test_a_box_line_with_other_text_reds(self):
        for shape, tree, frozen in self.pairs():
            self.assertFalse(p2b_equal(changed(tree, BOX, "BOX: none (guest module refused)"), frozen, shape))

    def test_the_box_line_on_the_frozen_side_as_well_reds(self):
        for shape, tree, frozen in self.pairs():
            self.assertFalse(p2b_equal(tree, inserted_before(frozen, "CLOCK-ACTS: PASS", BOX), shape))

    def test_a_row_field_other_than_the_record_numbers_reds(self):
        for shape, tree, frozen in self.pairs(("ovmf", "seabios")):
            t = tree.replace('"action":"RECEIPT"', '"action":"RECEIPX"', 1)
            self.assertNotEqual(t, tree)
            self.assertFalse(p2b_equal(t, frozen, shape))

    def test_a_record_number_of_another_width_reds(self):
        for shape, tree, frozen in self.pairs(("ovmf", "seabios")):
            t = re.sub(r'"seq":(\d+)', lambda m: '"seq":%s0' % m.group(1), tree, count=1)
            self.assertFalse(p2b_equal(t, frozen, shape))

    def test_plant_a_wildcard_entry_accepts_the_changed_verdict(self):
        for shape, tree, frozen in self.pairs():
            t = changed(tree, "CLOCK-ACTS: PASS", "CLOCK-ACTS: FAIL")
            self.assertTrue(p2b_equal(t, frozen, shape, named=P2B_WILDCARD), "under the plant A2's check reds")


# ── C9-MAINT-10: THE RAN LINE'S SECONDS AND A ROW STAMP'S FRACTION MAY CHANGE WIDTH, AND NOTHING ELSE MAY ───────────
def _f3(shape, side):
    with open(os.path.join(F3, "f3-%s-%s.txt" % (shape, side)), "rb") as f:
        return f.read().decode("latin-1")


def mutate_first(text, prefix, fn):
    """The first line starting with `prefix`, its text (CR kept apart) replaced by fn(text)."""
    lines = _split(text)
    for i, ln in enumerate(lines):
        if ln.startswith(prefix):
            lines[i] = fn(ln.rstrip("\r")) + _cr(ln)
            return "\n".join(lines)
    raise AssertionError("no line starts with %r" % prefix)


def drop_fraction(text, which=0):
    """The six-digit fraction removed from the `which`-th stamp of the first SERIAL-ROW (Python prints none when the
    microsecond is 0)."""
    stamp = re.compile(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)\.\d{6}(\+00:00)")

    def fn(ln):
        ms = list(stamp.finditer(ln))
        m = ms[which]
        return ln[:m.start()] + m.group(1) + m.group(2) + ln[m.end():]
    return mutate_first(text, "SERIAL-ROW: {", fn)


def _with_named(drop_start):
    return tuple(e for e in p2b.NAMED_LINES if e[1] != drop_start)


class TestP2bRanLineAndStampWidth(unittest.TestCase):
    """A2 of planning/exec/C9-MAINT-10-THE-RAN-LINE-OF-A-BOOT-MAY-CHANGE-WIDTH.md (RE-MINT 1): pure comparisons, no guest."""

    RAN = ("Ran ",)

    def f3(self, shape):
        return shape, _f3(shape, "post"), _f3(shape, "pre")

    def eq(self, tree, frozen, shape, named=None):
        return p2b_equal(tree, frozen, shape, named=named)

    def row_pairs(self, shapes=("ovmf", "seabios")):
        return [(s, _serial("p2b-post-%s.serial.txt" % s), _serial("p2b-pre-%s.serial.txt" % s)) for s in shapes]

    # (a) the filed pairs
    def test_a_the_filed_f3_pairs_pass_including_the_ovmf_pair_one_byte_apart(self):
        shape, tree, frozen = self.f3("ovmf")
        self.assertIn("Ran 1 test in 9.349s", frozen)
        self.assertIn("Ran 1 test in 11.651s", tree)
        self.assertEqual(p2b.compare_serial(frozen, tree, True), (True, []))
        for shape in ("seabios", "kernel"):
            _s, tree, frozen = self.f3(shape)
            self.assertTrue(self.eq(tree, frozen, shape), shape)

    def test_a_the_waiver_is_gated_by_the_named_entry(self):
        shape, tree, frozen = self.f3("ovmf")
        self.assertFalse(self.eq(tree, frozen, shape, named=_with_named(p2b._RAN_START)),
                         "a named set without the Ran entry keeps the old length rule")
        for shape, tree, frozen in self.row_pairs():
            self.assertTrue(self.eq(tree, frozen, shape))
            t = drop_fraction(tree)
            self.assertFalse(self.eq(t, frozen, shape, named=_with_named(p2b._ROW_START)), shape)

    def test_a_the_waiver_keys_are_the_entries_the_table_carries(self):
        self.assertEqual(len(p2b.NAMED_LINES), 15)
        starts = [e[1] for e in p2b.NAMED_LINES]
        self.assertIn(p2b._RAN_START, starts)
        self.assertIn(p2b._ROW_START, starts)

    # (b) the Ran line, every other difference
    def ran_mutations(self):
        return {
            "test count": lambda ln: ln.replace("Ran 1 test in", "Ran 2 tests in"),
            "word": lambda ln: ln.replace("Ran 1 test in", "Ran 1 tests in"),
            "two decimals": lambda ln: re.sub(r"(\d+\.\d\d)\ds$", r"\1s", ln),
            "four decimals": lambda ln: re.sub(r"(\d+\.\d{3})s$", r"\g<1>0s", ln),
            "trailing byte": lambda ln: ln + "x",
            "no final s": lambda ln: ln[:-1],
        }

    def test_b_any_other_change_to_the_ran_line_reds(self):
        for shape in ("ovmf", "seabios"):
            _s, tree, frozen = self.f3(shape)
            self.assertTrue(self.eq(tree, frozen, shape), shape)
            for name, fn in self.ran_mutations().items():
                self.assertFalse(self.eq(mutate_first(tree, "Ran ", fn), frozen, shape), (shape, name, "post"))
                self.assertFalse(self.eq(tree, mutate_first(frozen, "Ran ", fn), shape), (shape, name, "pre"))

    def test_b_the_ran_line_missing_on_one_side_reds(self):
        for shape in ("ovmf", "seabios"):
            _s, tree, frozen = self.f3(shape)
            lines = _split(tree)
            i = [k for k, ln in enumerate(lines) if ln.startswith("Ran ")][0]
            gone = "\n".join(lines[:i] + lines[i + 1:])
            self.assertFalse(self.eq(gone, frozen, shape), shape)
            self.assertFalse(self.eq(tree, gone, shape), shape)

    def test_b_the_ran_seconds_of_the_same_width_still_pass_and_the_decimals_are_a_shape_not_a_value(self):
        _s, tree, frozen = self.f3("seabios")
        self.assertTrue(self.eq(mutate_first(tree, "Ran ", lambda ln: ln.replace("10.533s", "99.999s")), frozen, "seabios"))

    # (c) one extra byte on any other per-boot or per-build line
    def byte_mutations(self):
        return {
            "TICKS": lambda t: mutate_first(t, "TICKS: 0x", lambda ln: ln + "0"),
            "WALLCLOCK": lambda t: mutate_first(t, "WALLCLOCK: y=", lambda ln: ln + "0"),
            "len=": lambda t: len_changed(t, ("MODULE: ",), widen=True),
            "SERIAL-ROW record number": lambda t: re.sub(r'"seq":(\d+)', lambda m: '"seq":%s0' % m.group(1), t, count=1),
            "SERIAL-ROW trailing byte": lambda t: mutate_first(t, "SERIAL-ROW: {", lambda ln: ln + "0"),
        }

    def test_c_one_extra_byte_on_another_line_reds(self):
        for shape in ("ovmf", "seabios"):
            _s, tree, frozen = self.f3(shape)
            for name, fn in self.byte_mutations().items():
                if name.startswith("SERIAL-ROW") and "SERIAL-ROW" not in tree:
                    continue
                t = fn(tree)
                self.assertIsNotNone(t, (shape, name))
                self.assertNotEqual(t, tree, (shape, name))
                self.assertFalse(self.eq(t, frozen, shape), (shape, name, "post"))
                self.assertFalse(self.eq(tree, fn(frozen), shape), (shape, name, "pre"))

    # (c2) the stamp cases on the MAINT-1 pairs
    def test_c2_the_fraction_dropped_from_a_stamp_passes(self):
        for shape, tree, frozen in self.row_pairs():
            self.assertTrue(self.eq(tree, frozen, shape), shape)
            for which in (0, 1, 2):
                self.assertTrue(self.eq(drop_fraction(tree, which), frozen, shape), (shape, "post", which))
                self.assertTrue(self.eq(tree, drop_fraction(frozen, which), shape), (shape, "pre", which))
            self.assertTrue(self.eq(drop_fraction(tree), drop_fraction(frozen), shape), (shape, "both"))
            self.assertTrue(self.eq(drop_fraction(drop_fraction(tree, 0), 0), frozen, shape), (shape, "two stamps"))

    def test_c2_the_same_image_check_gets_the_waivers_too(self):
        for shape, tree, frozen in self.row_pairs():
            self.assertTrue(p2b.compare_serial(tree, drop_fraction(tree), False, named=p2b.PER_BOOT)[0], shape)
        _s, tree, _frozen = self.f3("ovmf")
        t = mutate_first(tree, "Ran ", lambda ln: ln.replace("11.651s", "9.651s"))
        self.assertTrue(p2b.compare_serial(tree, t, False, named=p2b.PER_BOOT)[0])

    def stamp_breaks(self):
        def five(ln):
            return re.sub(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{5})\d(\+00:00)", r"\1\2", ln, count=1)

        def offset(ln):
            return re.sub(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{6})?)\+00:00", r"\1+01:00", ln, count=1)

        def deleted(ln):
            return re.sub(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{6})?\+00:00", "", ln, count=1)

        def seven(ln):
            return re.sub(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{6})(\+00:00)", r"\g<1>0\2", ln, count=1)

        def extra(ln):
            return ln.replace('"origin"', '"origix"', 1)
        return {"five-digit fraction": five, "+01:00": offset, "stamp deleted": deleted, "seven-digit fraction": seven,
                "another byte of the row": extra}

    def test_c2_a_stamp_of_another_shape_reds_and_so_does_any_other_byte_of_the_row(self):
        for shape, tree, frozen in self.row_pairs():
            for name, fn in self.stamp_breaks().items():
                t = mutate_first(tree, "SERIAL-ROW: {", fn)
                self.assertNotEqual(t, tree, (shape, name))
                self.assertFalse(self.eq(t, frozen, shape), (shape, name, "post"))
                self.assertFalse(self.eq(tree, mutate_first(frozen, "SERIAL-ROW: {", fn), shape), (shape, name, "pre"))
                # and with a fraction dropped on the other side as well: the break is not hidden by the waiver
                self.assertFalse(self.eq(t, drop_fraction(frozen), shape), (shape, name, "paired with a dropped fraction"))

    def test_c2_a_dropped_fraction_does_not_hide_a_changed_value_elsewhere_on_the_row(self):
        for shape, tree, frozen in self.row_pairs():
            t = drop_fraction(tree).replace('"action":"RECEIPT"', '"action":"RECEIPX"', 1)
            self.assertFalse(self.eq(t, frozen, shape), shape)
            t = drop_fraction(tree)
            t = re.sub(r'"seq":(\d+)', lambda m: '"seq":%s0' % m.group(1), t, count=1)
            self.assertFalse(self.eq(t, frozen, shape), shape)

    # (e) PLANT (L19). The plan's wording drops the length rule; the build found it INERT (the masks keep one byte per
    # matched byte, so two masked lines are equal only at equal length, and the rule restates what the masks already
    # force). The plant that bites is the one that removes what really keeps the width: masks that collapse each match
    # to one byte, over a field widened to the whole hex/digit run, with the length rule dropped as well.
    def planted(self, collapse):
        import inspect
        ns = dict(vars(p2b))
        cs = inspect.getsource(p2b.compare_serial)
        self.assertEqual(cs.count("len(xs) == len(ys) and "), 1)
        exec(compile(cs.replace("len(xs) == len(ys) and ", ""), "planted_compare_serial", "exec"), ns)
        if collapse:
            ms = inspect.getsource(p2b._masked)
            self.assertEqual(ms.count('"\\x00" * len(m.group())'), 1)
            exec(compile(ms.replace('"\\x00" * len(m.group())', '"\\x00"'), "planted_masked", "exec"), ns)
        return ns["compare_serial"]

    WIDTH_CASES = ("TICKS", "WALLCLOCK", "len=", "SERIAL-ROW record number")

    def test_e_plant_dropping_the_length_rule_alone_accepts_no_width_case(self):
        planted = self.planted(collapse=False)
        for shape in ("ovmf", "seabios"):
            _s, tree, frozen = self.f3(shape)
            for name in self.WIDTH_CASES:
                t = self.byte_mutations()[name](tree)
                self.assertFalse(planted(frozen, t, shape == "ovmf")[0], (shape, name))
            for name, fn in self.ran_mutations().items():
                self.assertFalse(planted(frozen, mutate_first(tree, "Ran ", fn), shape == "ovmf")[0], (shape, name))

    def test_e_plant_a_width_blind_comparison_accepts_every_width_case(self):
        planted = self.planted(collapse=True)
        blind = tuple((c, st, r"[0-9a-f]+") for c, st, _f in p2b.NAMED_LINES)
        for shape in ("ovmf", "seabios"):
            _s, tree, frozen = self.f3(shape)
            self.assertTrue(planted(frozen, tree, shape == "ovmf", named=blind)[0], shape)
            for name in self.WIDTH_CASES:
                t = self.byte_mutations()[name](tree)
                self.assertTrue(planted(frozen, t, shape == "ovmf", named=blind)[0],
                                "under the plant the %s case is accepted, so the check in test_c reds" % name)
                self.assertFalse(self.eq(t, frozen, shape), "and the real comparison reds it")


# ── A3: the measurement instrument, re-cut ─────────────────────────────────────────────────────────────────────
class TestA3ObserverRecut(unittest.TestCase):
    def test_the_module_points_at_the_recut(self):
        self.assertEqual(os.path.realpath(lostrec.OBSERVER_PATCH), os.path.realpath(REBASED_OBSERVER))

    def test_the_recut_differs_only_in_serial_hunk_3_trailing_context(self):
        with open(ORIGINAL_OBSERVER, encoding="utf-8") as f:
            a = f.read().split("\n")
        # the original lives in the planning record (kept as written, flat src/body spelling); the re-cut sits in the
        # package layout, so the file-header lines are read through the one path spelling before the two are compared
        a = [ln.replace(" src/body/", " src/awigos/body/", 1) if ln[:4] in ("--- ", "+++ ") else ln for ln in a]
        with open(REBASED_OBSERVER, encoding="utf-8") as f:
            b = f.read().split("\n")
        self.assertEqual(len(a), len(b))
        diff = [i for i, (x, y) in enumerate(zip(a, b)) if x != y]
        self.assertEqual(diff, [323, 324, 325], "only lines 324-326 differ")
        hunks = [i for i, ln in enumerate(b) if ln.startswith("@@ ")]
        serial = b.index("--- src/awigos/body/serial.c")
        serial_hunks = [i for i in hunks if i > serial]
        self.assertEqual(len(serial_hunks), 3)
        h3 = serial_hunks[2]
        changes = [i for i in range(h3 + 1, len(b)) if b[i][:1] in ("+", "-")]
        self.assertTrue(changes and max(changes) < min(diff), "the differing lines follow the hunk's last change")
        for i in diff:
            self.assertTrue(a[i].startswith(" ") and b[i].startswith(" "), "context lines on both sides")
        self.assertEqual([ln for ln in a if ln[:1] in ("+", "-")], [ln for ln in b if ln[:1] in ("+", "-")],
                         "every added and removed line is the same: what it measures is the same")

    def test_the_recut_applies_to_this_tree_with_fuzz_on_ata_hunk_8_alone(self):
        if shutil.which("patch") is None:
            self.skipTest("SKIP NO-PATCH: the host has no patch(1)")
        d = tempfile.mkdtemp()
        try:
            shutil.copytree(os.path.join(ROOT, "src", "awigos", "body"), os.path.join(d, "src", "awigos", "body"),
                            ignore=shutil.ignore_patterns("__pycache__"))
            r = subprocess.run(["patch", "-p0", "--dry-run", "-d", d, "-i", REBASED_OBSERVER],
                               capture_output=True, text=True, timeout=60)
        finally:
            shutil.rmtree(d, ignore_errors=True)
        out = r.stdout + r.stderr
        self.assertEqual(r.returncode, 0, out)
        current, fuzz = None, []
        for ln in out.splitlines():
            m = re.match(r"checking file (\S+)", ln)
            if m:
                current = m.group(1)
            m = re.match(r"Hunk #(\d+) succeeded at \d+ with fuzz \d+", ln)
            if m:
                fuzz.append((current, int(m.group(1))))
        # the list is EXACT: each hunk that applies with fuzz is named with its cause, and any third fuzzed hunk reds this test (owner's word, 23 Nov, board 11174 to 11177)
        #   ata.c hunk 8: SW6-T2's lines stand around it ('fuzz 2, offset 1 line' by the patch dry run)
        #   serial.c hunk 3: AWIG-SH1 S3B's hold block stands between the hunk's leading context lines ('fuzz 1, offset 40 lines' by the builder's own patch dry run); the lines the hunk adds are unmoved
        self.assertEqual(fuzz, [("src/awigos/body/ata.c", 8), ("src/awigos/body/serial.c", 3)], out)


if __name__ == "__main__":
    unittest.main()
