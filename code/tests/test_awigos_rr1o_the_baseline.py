# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (tests for the one committed file that holds the new-founding driver's output figures and the one command, tools/refound/rebaseline.py, that regenerates it within the
# classes a unit declares; the tests use crafted lines and a fake runner, plus a subprocess run of one cheap reading test against a planted copy of the file). HOST ONLY: scratch files, no guest, no boot; the real pack and the held world are not touched. NON-GOAL: no offensive
# capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-RR1O - THE DRIVER'S OUTPUT FIGURES IN ONE COMMITTED BASELINE FILE (tests/baselines/DRIVER-OUTPUT-FIGURES.tsv; tools/refound/rebaseline.py; tests/driver_runs.py).
The binding read for tests/suite_classes.py is the command's path: tools/refound/rebaseline.py.

  T0   the file: its header, one key (flags, switches, step) per configuration, a name per configuration, every sha256 a full 64 hex, every count a number; no test writes the file (static)
  T1   THE WALK: removed, added, renumbered and changed lines found on crafted lines (ids written z.<n>); an id map that is not one map makes a 'changed' line, not a 'renumbered' one
  T2   PLANT 1: a candidate line changed and no class declared for it is refused BY NAME with the line listed, and the file is not written; a run with no declaration writes nothing; a declaration of the class (and of its count) lets it through; two runs write byte-equal files
  T3   PLANT 2: a copy of the file with one figure changed turns a module that reads it red (one cheap reading test of the round's module, run in a subprocess against the copy); the control, the real file, is green
  T4   no hash of a driver run and no switch tuple is typed in a test module that reads the file (the search of the plan, over tests/); AWIG-TW1 part 4: grown into THE ONE CHECK OF THE TEST RULE: the typed figures of every tests/*.py
       are counted by tests/typed_figures.py, the count of each file stands in tests/baselines/TYPED-FIGURES-PER-FILE.tsv and may only fall, and the plants are refused
  T5   the shared run's key: a flag, a switch set, the literal step or one byte of a driver file makes a new key (PLANT 3); no run exists under a key it was not made under
  T6   AWIG-PK1 part 2: a flag that takes a value is ONE word of the flags column (--rehome-list with its list); PLANT 3 of that plan: the value parted from its switch on a copy of the file is refused, no run starts, and a module that reads the copy fails
  T7   AWIG-PK1 part 2: --add NAME runs a seed configuration the file lacks; its rows enter as NEW, declared NAME=new, and only so
  T8   AWIG-PK1 part 2: the committed file holds the re-homing pass's figures, and the driver is given the switch and its value as two arguments
"""
import ast
import collections
import hashlib
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

import driver_runs as DR
import typed_figures as TF

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
RB = DR.RB
SCRATCH = []


def scratch():
    d = tempfile.mkdtemp(prefix="awigos-rr1o-test-")
    SCRATCH.append(d)
    return d


def tearDownModule():
    for d in SCRATCH:
        shutil.rmtree(d, ignore_errors=True)


def write(path, lines):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")


def read(path):
    with open(path, "rb") as fh:
        return fh.read()


# ---- crafted candidate: ten lines with ids; the new one drops line 4, adds one at the end, renumbers the ids after the drop by one, and (when planted) changes one value
BASE = ["a z.1 x", "b z.2 y", "c z.3 z", "d z.4 w", "e z.5 v z.2", "f z.6 u", "g z.7 t z.5", "h z.8 s", "i z.9 r", "j z.A q"]


def moved_new():
    return ["a z.1 x", "b z.2 y", "c z.3 z", "e z.4 v z.2", "f z.5 u", "g z.6 t z.4", "h z.7 s", "i z.8 r", "j z.9 q", "k z.A new"]


class FakeRunner(object):
    """A runner that does not run the driver: for a configuration it returns two figures and one candidate file written from the lines given."""
    def __init__(self, lines, root):
        self.lines, self.root, self.calls = lines, root, []

    def __call__(self, c, work):
        self.calls.append(c["name"])
        p = os.path.join(self.root, "cand-" + c["name"])
        write(p, self.lines)
        return [("pack-candidate", "sha256", hashlib.sha256(read(p)).hexdigest()), ("pack-candidate", "lines", str(len(self.lines)))], {"pack-candidate": p}


def make_baseline(d, lines):
    """A one-configuration baseline file whose figures are those of `lines`; and a base run folder holding them as the base candidate."""
    c = {"name": "fake-config", "flags": "--skip-own-checks", "switches": "-", "step": "default"}
    figs = {"fake-config": [("pack-candidate", "sha256", hashlib.sha256(("\n".join(lines) + "\n").encode()).hexdigest()), ("pack-candidate", "lines", str(len(lines)))]}
    path = os.path.join(d, "BASELINE.tsv")
    RB.write_atomic(path, RB.render_baseline([c], figs))
    write(os.path.join(d, "against", "fake-config", "pack-candidate"), lines)
    return path, os.path.join(d, "against")


class T0File(unittest.TestCase):
    def test_the_file_is_well_formed(self):
        text = RB.read_text(RB.BASELINE)
        self.assertTrue(text.startswith(RB.HEADER + "\n"))
        self.assertTrue(text.endswith("\n"))
        configs, figs = RB.read_baseline(RB.BASELINE)
        self.assertEqual(len(set(c["name"] for c in configs)), len(configs))
        self.assertEqual(len(set(RB.cfg_key(c) for c in configs)), len(configs))
        self.assertEqual([c["name"] for c in configs], [c["name"] for c in RB.seed_configs()])          # the file holds the seed's configurations, in the seed's order
        for c in configs:
            for o, f, v in figs[c["name"]]:
                if f.endswith("sha256"):
                    self.assertRegex(v, r"^[0-9a-f]{64}$", (c["name"], o, f))
                elif f not in ("round_switches",):
                    self.assertRegex(v, r"^[0-9]+$", (c["name"], o, f))
        for c in configs:
            if "--round" in c["flags"].split(" "):
                self.assertIn(("driver", "round_switches_count"), [(o, f) for o, f, _v in figs[c["name"]]])

    def test_every_configuration_the_modules_read_is_in_the_file(self):
        have = set(DR.names())
        for fn in sorted(os.listdir(HERE)):
            if fn.startswith("test_") and fn.endswith(".py") and fn != os.path.basename(__file__):
                src = RB.read_text(os.path.join(HERE, fn))
                for m in re.finditer(r'DR\.(?:run|figure|figure_int|sha16|held_pin|switch_list|switches)\("([a-z0-9-]+)"', src):
                    self.assertIn(m.group(1), have, fn)
                for m in re.finditer(r'(?:inline|byref|held)="([a-z0-9-]+)"', src):
                    self.assertIn(m.group(1), have, fn)

    def test_no_test_writes_the_file(self):
        for fn in sorted(os.listdir(HERE)):
            if fn.endswith(".py") and fn != os.path.basename(__file__):
                src = RB.read_text(os.path.join(HERE, fn))
                self.assertNotIn("write_atomic", src, fn)
                self.assertNotIn("--bootstrap", src, fn)
        self.assertIn("DRIVER-OUTPUT-FIGURES.tsv", os.listdir(os.path.join(HERE, "baselines")))
        src = RB.read_text(os.path.join(REPO, "tools", "refound", "rebaseline.py"))
        self.assertEqual(src.count("write_atomic(baseline,"), 2)          # the bootstrap and the regeneration: the only two writes of the file


class T1Walk(unittest.TestCase):
    def test_removed_added_renumbered_and_changed(self):
        r = RB.classify(BASE, moved_new())
        self.assertEqual([x[0] for x in r["removed"]], [4])
        self.assertEqual([x[0] for x in r["added"]], [10])
        self.assertEqual(len(r["renumbered"]), 6)          # e, f, g, h, i, j: equal once the ids are mapped by one map
        self.assertEqual(r["changed"], [])
        self.assertEqual(r["equal"], 3)                      # a, b, c: byte-equal

    def test_a_value_that_moved_is_changed_not_renumbered(self):
        n = moved_new()
        n[6] = "g z.6 TT z.4"
        r = RB.classify(BASE, n)
        self.assertEqual(len(r["changed"]), 1)
        self.assertEqual(r["changed"][0][1], 7)
        self.assertEqual(len(r["renumbered"]), 5)

    def test_an_id_that_maps_two_ways_is_not_a_renumbering(self):
        base = ["p z.1 a", "q z.2 b", "r z.2 c", "s z.3 d"]
        new = ["p z.1 a", "q z.5 b", "r z.6 c", "s z.7 d"]
        r = RB.classify(base, new)
        self.assertEqual(r["equal"], 1)
        self.assertGreaterEqual(len(r["changed"]), 1)          # z.2 -> z.5 on one line and z.2 -> z.6 on another: no single map holds both


class T2Plant1(unittest.TestCase):
    def run_cmd(self, d, new_lines, declare, against=True, only_check=False):
        path, ag = make_baseline(d, BASE)
        before = read(path)
        out = io.StringIO()
        runner = FakeRunner(new_lines, d)
        args = ["--baseline", path] + (["--against", ag] if against else [])
        for x in declare:
            args += ["--declare", x]
        rc = RB.main(args, runner=runner, out=out)
        return rc, out.getvalue(), before, read(path), path, ag

    def test_the_control_no_change_writes_nothing_and_says_so(self):
        d = scratch()
        rc, text, before, after, _p, _a = self.run_cmd(d, BASE, [])
        self.assertEqual(rc, 0)
        self.assertIn("NO CHANGE", text)
        self.assertEqual(before, after)

    def test_plant_1_a_line_changed_with_no_class_declared_is_refused_by_name_with_the_line_listed(self):
        d = scratch()
        n = list(BASE)
        n[2] = "c z.3 CHANGED"
        rc, text, before, after, _p, _a = self.run_cmd(d, n, ["fake-config=removed"])
        self.assertEqual(rc, 2, text)
        self.assertIn("REFUSED fake-config: class changed is outside its declaration", text)
        self.assertIn("c z.3 CHANGED", text)
        self.assertIn("line 3", text)
        self.assertIn("NOTHING WRITTEN", text)
        self.assertEqual(before, after)                       # the file is not written

    def test_a_run_with_no_declaration_writes_nothing(self):
        d = scratch()
        rc, text, before, after, _p, _a = self.run_cmd(d, moved_new(), [])
        self.assertEqual(rc, 3, text)
        self.assertIn("carry no declaration", text)
        self.assertEqual(before, after)

    def test_a_declared_class_lets_the_change_through_and_a_wrong_count_does_not(self):
        d = scratch()
        rc, text, before, after, _p, _a = self.run_cmd(d, moved_new(), ["fake-config=removed:1,added:1,renumbered:6"])
        self.assertEqual(rc, 0, text)
        self.assertNotEqual(before, after)
        self.assertIn(hashlib.sha256(("\n".join(moved_new()) + "\n").encode()).hexdigest().encode(), after)
        d2 = scratch()
        rc, text, before, after, _p, _a = self.run_cmd(d2, moved_new(), ["fake-config=removed:2,added:1,renumbered"])
        self.assertEqual(rc, 2, text)
        self.assertIn("count 1, declared 2", text)
        self.assertEqual(before, after)

    def test_a_class_that_is_absent_from_the_declaration_is_named(self):
        d = scratch()
        rc, text, before, after, _p, _a = self.run_cmd(d, moved_new(), ["fake-config=removed,added"])
        self.assertEqual(rc, 2)
        self.assertIn("class renumbered is outside its declaration", text)
        self.assertEqual(before, after)

    def test_a_move_cannot_be_classified_without_the_base_run(self):
        d = scratch()
        rc, text, before, after, _p, _a = self.run_cmd(d, moved_new(), ["fake-config=removed,added,renumbered"], against=False)
        self.assertEqual(rc, 2)
        self.assertIn("--against", text)
        self.assertEqual(before, after)

    def test_an_unknown_name_and_an_unknown_class_are_refused(self):
        d = scratch()
        rc, text, *_ = self.run_cmd(d, BASE, ["no-such=changed"])
        self.assertEqual(rc, 2)
        self.assertIn("is not a configuration", text)
        rc, text, *_ = self.run_cmd(scratch(), BASE, ["fake-config=bogus"])
        self.assertEqual(rc, 2)
        self.assertIn("unknown class", text)

    def test_two_runs_write_byte_equal_files(self):
        outs = []
        for _i in range(2):
            d = scratch()
            _rc, _t, _b, after, _p, _a = self.run_cmd(d, moved_new(), ["fake-config=removed,added,renumbered"])
            outs.append(after)
        self.assertEqual(outs[0], outs[1])

    def test_bootstrap_is_refused_when_the_file_exists(self):
        d = scratch()
        path, _ag = make_baseline(d, BASE)
        out = io.StringIO()
        self.assertEqual(RB.main(["--baseline", path, "--bootstrap"], runner=FakeRunner(BASE, d), out=out), 2)
        self.assertIn("writes only a missing file", out.getvalue())


def run_reading_test(baseline):
    """One cheap reading test of the round's module in a subprocess, over the baseline file given (the way PLANT 2 and PLANT 3 read a copy)."""
    env = dict(os.environ, PYTHONPATH="src:tests", AWIGOS_RR1O_BASELINE=baseline, AWIGOS_GUEST_BLOCKED="1", PYTHONDONTWRITEBYTECODE="1")
    return subprocess.run([sys.executable, "-m", "unittest", T3Plant2.TEST], cwd=REPO, env=env, capture_output=True, text=True, timeout=600)


class T3Plant2(unittest.TestCase):
    TEST = "tests.test_awigos_rr1a_the_round_run.T0Static.test_flag_is_default_off_and_names_the_ten_switches"

    def run_test(self, baseline):
        env = dict(os.environ, PYTHONPATH="src:tests", AWIGOS_RR1O_BASELINE=baseline, AWIGOS_GUEST_BLOCKED="1", PYTHONDONTWRITEBYTECODE="1")
        return subprocess.run([sys.executable, "-m", "unittest", self.TEST], cwd=REPO, env=env, capture_output=True, text=True, timeout=600)

    def test_plant_2_a_copy_with_one_figure_changed_turns_the_reading_module_red(self):
        control = self.run_test(RB.BASELINE)
        self.assertEqual(control.returncode, 0, control.stderr[-600:])
        d = scratch()
        text = RB.read_text(RB.BASELINE)
        lines = text.split("\n")
        k = next(i for i, ln in enumerate(lines) if ln.startswith("round-byref\t") and "\tdriver\tround_switches\t" in ln)
        parts = lines[k].split("\t")
        parts[-1] = parts[-1].replace("NB1_BIRTHS", "NB1_BIRTHZ")
        lines[k] = "\t".join(parts)
        planted = os.path.join(d, "PLANTED.tsv")
        with open(planted, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(lines))
        red = self.run_test(planted)
        self.assertNotEqual(red.returncode, 0)
        self.assertIn("FAILED", red.stderr)


# THE NAMED ALLOWANCES of T4 stand in tests/typed_figures.py (LEFT_TYPED, each entry with its why), read by the count and by this check from the one place. An entry is exact (the file, the names in their order): a changed
# tuple, or any other tuple of three or more switch names, is a hit.
LEFT_TYPED = TF.LEFT_TYPED


def typed_hits(fn, src, shas, switches):
    """The typed 16 to 64 hex strings that prefix a recorded sha256 (an absolute refusal, beside the count), and the tuples of three or more recorded switch names, that module source `src` holds, less the named allowances."""
    allowed = set(e["names"] for e in LEFT_TYPED if e["file"] == fn and "names" in e)
    hits = []
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and re.fullmatch(r"[0-9a-f]{16,64}", n.value) and any(h.startswith(n.value) for h in shas):
            hits.append((fn, n.lineno, n.value[:16]))
        els = TF.switch_tuple(n, switches, allowed)
        if els is not None:
            hits.append((fn, n.lineno, ",".join(els)[:60]))
    return hits


class T4NoTypedFigures(unittest.TestCase):
    @staticmethod
    def recorded():
        rows = [l.split("\t") for l in RB.read_text(RB.BASELINE).split("\n")[1:] if l]
        shas = set(v for _n, _f, _s, _st, _o, fg, v in rows if fg.endswith("sha256"))
        switches = set()
        for _n, _f, _s, _st, _o, fg, v in rows:
            if fg == "round_switches":
                switches.update(v.split(","))
        return shas, switches

    def test_no_driver_hash_and_no_switch_tuple_is_typed_in_a_module_that_reads_the_file(self):
        shas, switches = self.recorded()
        hits = []
        for fn in sorted(os.listdir(HERE)):
            if not (fn.startswith("test_") and fn.endswith(".py")) or fn == os.path.basename(__file__):
                continue
            src = RB.read_text(os.path.join(HERE, fn))
            if "import driver_runs" not in src:
                continue
            hits.extend(typed_hits(fn, src, shas, switches))
        self.assertEqual(hits, [])

    def test_the_allowance_is_one_named_tuple_and_a_changed_or_another_tuple_is_a_hit(self):
        shas, switches = self.recorded()
        fn = LEFT_TYPED[0]["file"]
        names = LEFT_TYPED[0]["names"]
        self.assertTrue(LEFT_TYPED[0]["why"])
        self.assertTrue(all(n in switches for n in names), "the allowance names recorded switches")          # a stale entry would be no allowance at all
        self.assertEqual(typed_hits(fn, "x = with_(%r)\n" % (list(names),), shas, switches), [])          # the control: the named tuple, in its own module
        self.assertEqual(len(typed_hits("test_other_module.py", "x = with_(%r)\n" % (list(names),), shas, switches)), 1)          # the same tuple in any other module
        self.assertEqual(len(typed_hits(fn, "x = with_(%r)\n" % (list(names) + ["TH1_LANDING"],), shas, switches)), 1)          # the tuple with one more name
        self.assertEqual(len(typed_hits(fn, "x = with_(%r)\n" % (list(reversed(names)),), shas, switches)), 1)          # the names in another order



    # ---- AWIG-TW1 part 4: THE ONE CHECK of the test rule (the counter and its one command: tests/typed_figures.py; the list: tests/baselines/TYPED-FIGURES-PER-FILE.tsv)
    _TODAY = None

    @classmethod
    def today(cls):
        if cls._TODAY is None:
            cls._TODAY = TF.check()
        return cls._TODAY

    def test_no_test_file_holds_more_typed_figures_than_its_committed_count_and_a_file_absent_counts_zero(self):
        r = self.today()
        for fn, k, old, new in r["fell"]:
            sys.stderr.write("FELL %s kind %s %d -> %d (move the list down: python3 tests/typed_figures.py --write)\n" % (fn, k, old, new))
        self.assertEqual(r["bad"], [], "a test file the count cannot read")
        self.assertEqual(r["rose"], [], "a file holds more typed figures of a kind than its committed count: (file, kind, committed, today)")
        self.assertEqual([fn for fn in r["added"] if any(r["today"][fn].values())], [])

    def test_the_committed_list_is_well_formed_and_holds_the_helpers_as_rows(self):
        listed = TF.read_list(TF.list_path())
        self.assertEqual(list(listed), sorted(listed))
        for fn in ("driver_runs.py", "suite_classes.py", "typed_figures.py", os.path.basename(__file__)):
            self.assertIn(fn, listed)

    def test_the_allowance_is_no_hit_of_the_count_and_the_refusal_of_a_baseline_hash_prefix_stays_absolute(self):
        self.assertEqual(self.today()["today"][LEFT_TYPED[0]["file"]]["d"], 0)
        shas, switches = self.recorded()
        h = sorted(shas)[0]
        self.assertEqual(len(typed_hits("test_x.py", "X = %r\n" % h[:16], shas, switches)), 1)
        self.assertEqual(len(typed_hits("test_x.py", "X = %r\n" % h, shas, switches)), 1)
        self.assertEqual(typed_hits("test_x.py", "X = %r\n" % ("0" * 16), shas, switches), [])

    @staticmethod
    def plants():
        """(pins, switches, hits, none): (kind, source) of one new hit each, and the sources that are no hit. Built here so that this module holds no typed hash and no typed size of its own."""
        pins, switches = TF.context()
        h64, h32 = "ab" * 32, "cd" * 16
        hits = [
            ("a", "X = '%s'\n" % h64), ("a", "X = '%s'\n" % h32),
            ("b", "self.assertEqual(len(x), 12)\n"), ("b", "self.assertEqual(12, len(x))\n"), ("b", "self.assertNotEqual(len(x), 12)\n"),
            ("b", "assert len(x) == 12\n"), ("b", "assert 12 != len(x)\n"), ("b", "self.assertTrue(len(x) == 306 - 4)\n"),
            ("b", "self.assertEqual(len(x), 1294 + 10)\n"), ("b", "self.assertEqual(\n    len(x),\n    12)\n"),
            ("c", "self.assertEqual(len(a) - len(b), 12)\n"), ("c", "self.assertEqual(a['k'] - b['k'], 1294)\n"), ("c", "assert 1294 == a - b\n"),
            ("d", "X = %r\n" % (tuple(sorted(switches)[:3]),)),
            ("e", "X = '%s'\n" % DR.pin("PACK_SHA")), ("e", "X = '%s'\n" % DR.pin("HELD_MD5")),
        ]
        none = [
            '"""%s"""\nX = 1\n' % h64, 'def f():\n    """%s"""\n' % h64, "# %s\nX = 1\n" % h64,
            "self.assertEqual(len(x), 9)\n", "self.assertEqual(len(x), N)\n", "self.assertEqual(len(x), len(y))\n", "assert a - 1 == 12\n", "assert len(x) >= 12\n",
            "X = DR.pin('PACK_SHA')\n", "X = b'%s'\n" % h64, "X = '%s'\n" % ("AB" * 32), "X = '%s'\n" % ("a" * 31),
        ]
        return pins, switches, hits, none

    def test_each_kind_is_read_by_the_syntax_tree_and_a_pin_typed_again_is_its_own_kind_not_a_made_output(self):
        pins, switches, hits, none = self.plants()
        for kind, src in hits:
            self.assertEqual([h[0] for h in TF.hits_in_source("test_plant.py", src, pins, switches)], [kind], src)
        for src in none:
            self.assertEqual(TF.hits_in_source("test_plant.py", src, pins, switches), [], src)
        names = LEFT_TYPED[0]["names"]
        self.assertEqual(TF.hits_in_source(LEFT_TYPED[0]["file"], "X = %r\n" % (names,), pins, switches), [])          # the named allowance, in its own module
        self.assertEqual([h[0] for h in TF.hits_in_source("test_other.py", "X = %r\n" % (names,), pins, switches)], ["d"])          # the same tuple in another module

    def test_a_planted_hit_of_each_kind_in_a_copy_of_a_test_file_is_refused_by_file_and_kind(self):
        _pins, _switches, hits, _none = self.plants()
        d = scratch()
        name = "test_awigos_closeline.py"
        shutil.copy(os.path.join(HERE, name), os.path.join(d, name))
        base = RB.read_text(os.path.join(d, name))
        listed = os.path.join(d, "list.tsv")
        with open(listed, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(TF.render(TF.count_tree(d)[0]))
        self.assertEqual(TF.check(d, listed)["rose"], [])          # the control: the copy as it stands
        for kind, src in hits:
            with open(os.path.join(d, name), "w", encoding="utf-8", newline="\n") as fh:
                fh.write(base + "\n" + src)
            r = TF.check(d, listed)
            self.assertEqual([(fn, k, new - old) for fn, k, old, new in r["rose"]], [(name, kind, 1)], src)
        with open(os.path.join(d, name), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(base + "\n" + "".join(src for _k, src in hits))
        self.assertEqual(sorted(set(k for _fn, k, _o, _n in TF.check(d, listed)["rose"])), list(TF.KINDS))

    def test_a_count_of_the_list_below_the_count_of_the_file_is_refused_and_a_raised_one_is_printed_as_a_fall(self):
        d = scratch()
        name = "test_plant_b.py"
        with open(os.path.join(d, name), "w", encoding="utf-8", newline="\n") as fh:
            fh.write("self.assertEqual(len(x), 12)\nself.assertEqual(len(y), 13)\n")
        counts = TF.count_tree(d)[0]
        self.assertEqual(counts[name]["b"], 2)

        def listed_with(b, tag):
            c = dict((fn, dict(v)) for fn, v in counts.items())
            c[name]["b"] = b
            path = os.path.join(d, "list-%s.tsv" % tag)
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(TF.render(c))
            return path
        r = TF.check(d, listed_with(2, "same"))
        self.assertEqual((r["rose"], r["fell"]), ([], []))
        self.assertEqual(TF.check(d, listed_with(1, "below"))["rose"], [(name, "b", 1, 2)])          # the list one below the file: the file's count has risen over it
        r = TF.check(d, listed_with(3, "above"))
        self.assertEqual((r["rose"], r["fell"]), ([], [(name, "b", 3, 2)]))          # a list one above is a declared fall: printed, so that the one command moves the list down
        with open(os.path.join(d, "test_new_hit.py"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write("self.assertEqual(len(x), 12)\n")
        with open(os.path.join(d, "test_new_clean.py"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write("X = 1\n")
        r = TF.check(d, listed_with(2, "same"))
        self.assertEqual(r["rose"], [("test_new_hit.py", "b", 0, 1)])          # a file absent from the list counts 0
        self.assertEqual(r["added"], ["test_new_clean.py"])

    def test_the_one_command_refuses_a_rise_writes_nothing_prints_its_declared_difference_and_moves_the_list_down(self):
        d = scratch()
        name = "test_plant_b.py"
        path = os.path.join(d, name)
        listed = os.path.join(d, "list.tsv")

        def src(n):
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write("".join("self.assertEqual(len(x), %d)\n" % (12 + i) for i in range(n)))

        def cmd(*a):
            return subprocess.run([sys.executable, os.path.join(HERE, "typed_figures.py"), "--dir", d, "--list", listed] + list(a), capture_output=True, text=True, timeout=300)
        src(2)
        r = cmd("--write")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("NEW LIST", r.stdout)          # no list yet: the command makes it
        first = read(listed)
        src(3)
        r = cmd("--write")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("DIFF\tROSE\t%s\tb\t2\t3" % name, r.stdout)
        self.assertEqual(read(listed), first)          # nothing written
        self.assertEqual(cmd().returncode, 1)          # the report alone says it too
        src(1)
        r = cmd("--write")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("DIFF\tFELL\t%s\tb\t2\t1" % name, r.stdout)
        self.assertIn("DIFF-COUNTS\trose=0 fell=1 added=0 removed=0 unreadable=0", r.stdout)
        self.assertEqual(TF.read_list(listed)[name]["b"], 1)
        second = read(listed)
        r = cmd("--write")
        self.assertIn("DIFF-COUNTS\trose=0 fell=0 added=0 removed=0 unreadable=0", r.stdout)
        self.assertEqual(read(listed), second)          # two runs write byte-equal files
        os.remove(path)
        r = cmd("--write")
        self.assertIn("DIFF\tREMOVED\t%s" % name, r.stdout)          # a file that left the folder leaves the list by the command, declared
        self.assertNotIn(name, TF.read_list(listed))


class T5SharedRunKey(unittest.TestCase):
    def test_a_byte_of_a_driver_file_a_flag_or_a_switch_makes_a_new_key_never_a_stale_run(self):
        k = DR.key_of("round-byref")
        self.assertEqual(DR.key_of("round-byref"), k)
        for other in ("round-inline", "round-nine-rr1a", "round-nine-rr1a-step-off", "off-byref"):
            self.assertNotEqual(DR.key_of(other), k, other)          # a flag, a switch set or the literal step is part of the key
        d = scratch()
        for fn in os.listdir(DR.TOOLS):
            if fn.endswith(".py") or fn.endswith(".tsv"):
                shutil.copyfile(os.path.join(DR.TOOLS, fn), os.path.join(d, fn))
        self.assertEqual(DR_key_with_tools(d, "round-byref"), k)          # the control: an unchanged copy has the key of the real folder
        p = os.path.join(d, "lift.py")
        data = bytearray(read(p))
        data[len(data) // 2] ^= 0x01                                        # PLANT 3: one byte of a driver file changed on a copy
        with open(p, "wb") as fh:
            fh.write(bytes(data))
        k2 = DR_key_with_tools(d, "round-byref")
        self.assertNotEqual(k2, k)
        self.assertFalse(os.path.isdir(os.path.join(DR.CACHE, k2)))          # no run exists under the new key: the helper would make a fresh one


def DR_key_with_tools(tools, name):
    real = DR.TOOLS
    DR.TOOLS = tools
    try:
        return DR.key_of(name)
    finally:
        DR.TOOLS = real


class T6SwitchWithValue(unittest.TestCase):
    """AWIG-PK1 part 2: a flag that takes a value is ONE word of the flags column (the switch and its value kept together); a value parted from its switch is refused."""
    NEW = "byref-ledger-rehome"
    WORD = "--rehome-list tools/refound/REHOME-LIST.tsv"

    def seed(self, name):
        return next(c for c in RB.seed_configs() if c["name"] == name)

    def test_the_new_configuration_keeps_the_switch_with_its_value_in_one_word_of_the_sorted_flags(self):
        c = self.seed(self.NEW)
        self.assertEqual(c["flags"], "--by-reference --ledger-rows %s --skip-own-checks" % self.WORD)
        self.assertEqual(RB.parse_flags(c["flags"]), [("--by-reference", None), ("--ledger-rows", None), ("--rehome-list", "tools/refound/REHOME-LIST.tsv"), ("--skip-own-checks", None)])

    def test_the_old_configurations_have_the_flags_they_had(self):
        for s in RB.SEED:
            name, flags = s[0], s[1]
            if name == self.NEW:
                continue
            words = sorted(set(flags) | ({RB.SKIP} if s[4] == "driver" else set()))          # the way the tool sorted before: every word apart (no flag of these takes a value)
            self.assertEqual(self.seed(name)["flags"], " ".join(words), name)

    def test_the_value_given_apart_in_the_seed_is_kept_with_its_switch_when_adjacent_and_refused_when_not(self):
        kept = RB.cfg_row("x", ("--by-reference", "--ledger-rows", "--rehome-list", "tools/refound/REHOME-LIST.tsv"), None, None, "driver", False)
        self.assertEqual(kept["flags"], "--by-reference --ledger-rows %s --skip-own-checks" % self.WORD)
        for parted in (("--rehome-list", "--by-reference", "--ledger-rows", "tools/refound/REHOME-LIST.tsv"), ("--rehome-list",), ("tools/refound/REHOME-LIST.tsv", "--rehome-list"), ("--by-reference", "tools/refound/REHOME-LIST.tsv", "--rehome-list")):
            with self.assertRaises(RB.Refused, msg=parted):
                RB.cfg_row("x", parted, None, None, "driver", False)

    def test_a_value_after_a_switch_that_takes_none_and_a_switch_twice_are_refused(self):
        for bad in ("--by-reference tools/refound/REHOME-LIST.tsv", "--rehome-list a.tsv --rehome-list b.tsv", "stray --by-reference"):
            with self.assertRaises(RB.Refused, msg=bad):
                RB.parse_flags(bad)

    def planted_copy(self, d):
        """PLANT 3: a copy of the committed file whose new configuration has its value parted from its switch (the sorted words were once split apart: the value lands after the last switch)."""
        text = RB.read_text(RB.BASELINE)
        self.assertIn("--ledger-rows %s --skip-own-checks" % self.WORD, text)
        parted = text.replace("--ledger-rows %s --skip-own-checks" % self.WORD, "--ledger-rows --rehome-list --skip-own-checks tools/refound/REHOME-LIST.tsv")
        self.assertNotEqual(parted, text)
        p = os.path.join(d, "PLANTED-PARTED.tsv")
        with open(p, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(parted)
        return p

    def test_plant_3_the_tool_refuses_a_file_whose_value_is_parted_from_its_switch_and_starts_no_run(self):
        d = scratch()
        p = self.planted_copy(d)
        before = read(p)
        with self.assertRaises(RB.Refused):
            RB.read_baseline(p)
        runner = FakeRunner(BASE, d)
        out = io.StringIO()
        rc = RB.main(["--baseline", p], runner=runner, out=out)
        self.assertEqual(rc, 2, out.getvalue())
        self.assertIn("parted from its switch", out.getvalue())
        self.assertEqual(runner.calls, [])
        self.assertEqual(before, read(p))
        ok = RB.read_baseline(RB.BASELINE)          # the control: the committed file reads
        self.assertIn(self.NEW, [c["name"] for c in ok[0]])

    def test_plant_3_a_module_that_reads_the_planted_copy_fails(self):
        d = scratch()
        p = self.planted_copy(d)
        control = run_reading_test(RB.BASELINE)
        self.assertEqual(control.returncode, 0, control.stderr[-600:])
        red = run_reading_test(p)
        self.assertNotEqual(red.returncode, 0)
        self.assertIn("parted from its switch", red.stderr)


class T7AddAConfiguration(unittest.TestCase):
    """AWIG-PK1 part 2: --add NAME runs a configuration of the seed list that the file lacks; its rows enter as NEW, declared by name (NAME=new)."""
    NEW = T6SwitchWithValue.NEW

    def run_cmd(self, extra, only_new=True):
        d = scratch()
        path, ag = make_baseline(d, BASE)
        before = read(path)
        runner = FakeRunner(BASE, d)
        out = io.StringIO()
        args = ["--baseline", path, "--against", ag] + extra
        rc = RB.main(args, runner=runner, out=out)
        return rc, out.getvalue(), before, read(path), runner, path

    def test_a_declared_new_configuration_is_added_after_the_old_rows_and_the_old_rows_stay_byte_equal(self):
        rc, text, before, after, runner, path = self.run_cmd(["--add", self.NEW, "--only", self.NEW, "--declare", self.NEW + "=new"])
        self.assertEqual(rc, 0, text)
        self.assertEqual(runner.calls, [self.NEW])
        self.assertTrue(after.startswith(before))          # the rows of the old configuration are a prefix
        configs, figs = RB.read_baseline(path)
        self.assertEqual([c["name"] for c in configs], ["fake-config", self.NEW])
        new = configs[1]
        self.assertEqual(new["flags"], T6SwitchWithValue().seed(self.NEW)["flags"])
        self.assertIn("--rehome-list tools/refound/REHOME-LIST.tsv", new["flags"])
        self.assertEqual(len(figs[self.NEW]), 2)
        self.assertIn("WROTE", text)

    def test_the_run_of_all_configurations_with_an_add_leaves_the_old_one_unchanged(self):
        rc, text, before, after, runner, path = self.run_cmd(["--add", self.NEW, "--declare", self.NEW + "=new"])
        self.assertEqual(rc, 0, text)
        self.assertEqual(runner.calls, ["fake-config", self.NEW])
        self.assertTrue(after.startswith(before))
        self.assertIn("fake-config: 2 figures, 0 moved", text)

    def test_an_add_with_no_declaration_writes_nothing(self):
        rc, text, before, after, _r, _p = self.run_cmd(["--add", self.NEW, "--only", self.NEW])
        self.assertEqual(rc, 3, text)
        self.assertIn("carry no declaration", text)
        self.assertEqual(before, after)

    def test_an_add_declared_as_another_class_is_refused_by_name(self):
        rc, text, before, after, _r, _p = self.run_cmd(["--add", self.NEW, "--only", self.NEW, "--declare", self.NEW + "=added"])
        self.assertEqual(rc, 2, text)
        self.assertIn("a configuration added by --add is declared new and no other class", text)
        self.assertEqual(before, after)

    def test_new_is_refused_for_a_configuration_the_file_holds(self):
        rc, text, before, after, runner, _p = self.run_cmd(["--declare", "fake-config=new"])
        self.assertEqual(rc, 2, text)
        self.assertIn("the class new is for a configuration added by --add", text)
        self.assertEqual(before, after)

    def test_an_add_of_a_name_the_seed_list_lacks_is_refused_and_no_run_starts(self):
        rc, text, before, after, runner, _p = self.run_cmd(["--add", "no-such-configuration"])
        self.assertEqual(rc, 2, text)
        self.assertIn("is not a configuration of the seed list", text)
        self.assertEqual(runner.calls, [])
        self.assertEqual(before, after)

    def test_an_add_of_a_name_the_file_already_holds_is_refused_and_no_run_starts(self):
        d = scratch()
        c = {"name": self.NEW, "flags": "--skip-own-checks", "switches": "-", "step": "default"}
        path = os.path.join(d, "BASELINE.tsv")
        RB.write_atomic(path, RB.render_baseline([c], {self.NEW: [("pack-candidate", "lines", "1")]}))
        before = read(path)
        out = io.StringIO()
        runner = FakeRunner(BASE, d)
        rc = RB.main(["--baseline", path, "--add", self.NEW], runner=runner, out=out)
        self.assertEqual(rc, 2, out.getvalue())
        self.assertIn("the file holds", out.getvalue())
        self.assertEqual(runner.calls, [])
        self.assertEqual(before, read(path))

    def test_an_add_of_a_seed_configuration_whose_key_the_file_already_holds_is_refused(self):
        d = scratch()
        s = T6SwitchWithValue().seed(self.NEW)
        c = {"name": "other-name", "flags": s["flags"], "switches": s["switches"], "step": s["step"]}
        path = os.path.join(d, "BASELINE.tsv")
        RB.write_atomic(path, RB.render_baseline([c], {"other-name": [("pack-candidate", "lines", "1")]}))
        out = io.StringIO()
        runner = FakeRunner(BASE, d)
        rc = RB.main(["--baseline", path, "--add", self.NEW], runner=runner, out=out)
        self.assertEqual(rc, 2, out.getvalue())
        self.assertEqual(runner.calls, [])


class T8TheCommittedFileHoldsTheRehomePass(unittest.TestCase):
    NEW = T6SwitchWithValue.NEW

    def test_the_new_rows_are_in_the_file_with_the_rehome_outputs_and_the_old_outputs_equal_the_ledger_configuration(self):
        configs, figs = RB.read_baseline(RB.BASELINE)
        names = [c["name"] for c in configs]
        self.assertIn(self.NEW, names)          # the pass is present with its figures (its place in the file is not the property)
        have = set((o, f) for o, f, _v in figs[self.NEW])
        for out in ("rehome-candidate", "rehome-names"):
            for f in ("sha256", "lines", "bytes"):
                self.assertIn((out, f), have)
        led = dict(((o, f), v) for o, f, v in figs["byref-ledger"])
        new = dict(((o, f), v) for o, f, v in figs[self.NEW])
        for k, v in led.items():
            self.assertEqual(new[k], v, k)          # the pass writes only DIR/rehome/: every figure of the ledger configuration stands
        self.assertNotEqual(new[("rehome-candidate", "sha256")], new[("ledger-candidate", "sha256")])          # the pass moved rows

    def test_the_driver_gets_the_switch_and_its_value_as_two_arguments_with_the_value_a_path_of_the_repository(self):
        argv = RB.flag_args(T6SwitchWithValue().seed(self.NEW)["flags"])
        k = argv.index("--rehome-list")
        self.assertEqual(argv[k + 1], os.path.join(REPO, "tools", "refound", "REHOME-LIST.tsv"))
        self.assertEqual(RB.flag_args("--by-reference --skip-own-checks"), ["--by-reference", "--skip-own-checks"])          # a flag without a value stays alone
        a = RB.driver_module().parse_args(["--pack", "p", "--held-world", "h", "--obs-stream", "s", "--out", "o"] + argv)          # the driver's own argument reader takes the pair
        self.assertEqual(a.rehome_list, argv[k + 1])
        self.assertTrue(a.by_reference and a.ledger_rows)



class TF1A2TheReadersTakeBothFamilies(unittest.TestCase):
    """AWIG-TF1 part A2: the rebaseline masks and pairs an id of the families z. and t. (the written form's one definition); a stranger family is no id."""

    def test_the_mask_writes_each_family_with_its_hash_mark(self):
        self.assertEqual(RB.norm("z.5 a t.7 b"), "z.# a t.# b")
        self.assertEqual(RB.norm("q.5 a"), "q.5 a")

    def test_a_renumbered_t_id_is_paired_as_a_renumbered_z_id_is(self):
        out = RB.classify(["z.5 a", "t.7 b"], ["z.6 a", "t.8 b"])
        self.assertEqual(out["renumbered"], [(1, 1), (2, 2)])
        self.assertEqual(out["changed"], [])

    def test_a_stranger_family_is_not_masked_so_its_change_is_not_a_renumber(self):
        out = RB.classify(["q.5 a"], ["q.6 a"])
        self.assertEqual(out["renumbered"], [])


class TF1B1TheMaskTakesTheGuardOnT(unittest.TestCase):
    """AWIG-TF1 part B1: a t. id is masked only when no word mark or dot stands before it (object.GRANT is prose); the z. alternative stays unguarded as it was."""

    def test_a_t_id_after_a_space_or_at_the_start_is_masked_and_a_word_that_ends_in_t_is_not(self):
        self.assertEqual(RB.norm("a t.7 b"), "a t.# b")
        self.assertEqual(RB.norm("t.7 b (t.8) -t.9"), "t.# b (t.#) -t.#")
        self.assertEqual(RB.norm("object.GRANT"), "object.GRANT")
        self.assertEqual(RB.norm("a object.GRANT t.5 rt.209 x.t.4"), "a object.GRANT t.# rt.209 x.t.4")

    def test_the_z_alternative_is_unguarded_as_it_was(self):
        self.assertEqual(RB.norm("wz.5 x"), "wz.# x")
        self.assertEqual(RB.norm("a.z.5"), "a.z.#")

    def test_a_changed_word_that_ends_in_t_is_a_change_and_not_a_renumber(self):
        out = RB.classify(["a object.GRANT"], ["a object.PLAN"])
        self.assertEqual(out["renumbered"], [])
        self.assertEqual(len(out["changed"]), 1)

    def test_the_id_pattern_pairs_the_marks_of_a_t_id_and_not_of_prose(self):
        self.assertEqual(RB.ID.findall("a t.7 object.GRANT z.5 x"), ["7", "5"])


if __name__ == "__main__":
    unittest.main()
