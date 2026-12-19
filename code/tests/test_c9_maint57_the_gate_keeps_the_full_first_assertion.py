# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a host-side test-gate tool that holds the sweep lock and
# the body-boot lock once for a list of test modules gains a flag: for each failing test it prints the whole exception text taken from the captured stderr, where the
# runner's own line keeps only the first 160 characters, with an explicit marker when the text is cut at a cap).
# HOST ONLY: scratch trees of tiny modules, scratch locks, a stub probe; no guest, no ssh, no boot. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""C9-MAINT-57 - THE GATE KEEPS THE FULL FIRST ASSERTION OF EACH RED, BEHIND A FLAG: tools/test/gate.py --full-assertions.
(planning/exec/C9-MAINT-57-THE-GATE-KEEPS-THE-FULL-FIRST-ASSERTION-OF-EACH-RED-BEHIND-A-FLAG.md, plan sha256
84d8caa521ef8cab6238ca55df3226f9ecc4e56e6fba2288b4fbbfcc7f549ee6. Board :7756 (mgr's raise), :7757 (the ruling), :7783 (countersign), :7784 (orbit-clear).) The binding
read for tests/suite_classes.py is the tool's path: tools/test/gate.py.

The tool is driven as a PROCESS on a scratch root of crafted modules with scratch lock files; the real locks are never named, the probe is a stub shell command, and the
hygiene call is off. Every expected value is written by hand (rule 16). Every plant is the LIVE tool's own source with ONE term changed (the term is asserted to occur exactly
once, so a plant cannot silently be a no-op) and is run beside copies of run.py and sweep.py in a scratch folder; each was run once on the real check before it was
believed (planning/evidence/C9-MAINT-57-*/A2-plants-first-run.txt).

  T0  static: the flag exists in the parser and the usage; neither this module nor the tool spells a real lock or the booting literal; the plant terms occur once; the pre-edit
      copy kept in the evidence folder is the tool as it stood at the base (its sha256 is pinned here).
  T1  WITHOUT THE FLAG the output and exit code are byte-equal (clock fields masked) to the pre-edit tool's on the crafted shapes of C9-MAINT-56 (a pass, a fail, a skipped
      class) and on the shapes of this unit (a 700-character multi-line message, a list pair differing in the twelfth element, an error, a 5000-character text, ten failures).
  T2  WITH THE FLAG: the 700-character message appears whole under FULL-ASSERTION; the 5000-character text is cut at 4000 with the marker naming 5000; an error with no assertion
      prints its exception line whole; a module that passes prints nothing extra; the log carries the same text; only the first 8 failures get a block; a traceback a test pasted
      into its message does not hide the assertion, and a chained exception gives the outer one; the flag works in selection mode and is no selection argument.
  T3  THE DESIGNED CHECK (mtr, board :7784): two lists differing in the twelfth element, run with and without the flag; the cut line loses the element and the flagged output shows it.
  T4  THE PLANTS, each run once on the real check: 1 the flag ignored, 2 the cap removed, 3 the cut done silently, 4 the extraction taking the first line only, and (beyond
      the plan's four, so that T1's byte-equality can be seen to fail) 5 the flag on by default.
"""
import hashlib
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile
import types
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GATE = os.path.join(REPO, "tools", "test", "gate.py")
RUN_PY = os.path.join(REPO, "tools", "test", "run.py")
SWEEP_PY = os.path.join(REPO, "tools", "test", "sweep.py")
EVIDENCE = os.path.join(REPO, "planning", "evidence")
SUITE_CLASSES = os.path.join(REPO, "tests", "suite_classes.py")

# the real lock paths and the booting literal are ASSEMBLED, never written whole: this module is read by whole-tree scans
REAL_SWEEP_LOCK = "/tmp/awigos-" + "sweep.lock"
REAL_BOOT_LOCK = "/tmp/awigos-" + "body-boot.lock"
BOOTING = "qemu-system-" + "x86_64"

BASE_SHA256 = "c7ba07ea87aa4d9a950a1a5e37f588ef61082e11f95e2413f15cab431b4850ec"        # tools/test/gate.py at the base of C9-MAINT-57 (A0 (i))

HEADER = "FULL-ASSERTION "
CAP = 4000                                                                              # written by hand from the plan: capped at 4000 characters per failure


def msg700():
    """A 700-character message of seven lines (six of 99 characters and one of 100, six newlines), so it is multi-line and past the runner's 160-character cut."""
    lines = []
    for i in range(1, 8):
        want = 100 if i == 7 else 99
        lines.append(("L%d-" % i + "abcdefghij" * 10)[:want])
    msg = "\n".join(lines)
    assert len(msg) == 700, len(msg)
    return msg


# five crafted modules of C9-MAINT-56's shapes (a pass, a fail, a pass with one skipped test) and the shapes of this unit
MARK = "TAILMARK"
LIST_A = '["e%02d" % i for i in range(1, 31)]'
BODIES = {
    "test_m_pass": "    def test_a(self):\n        self.assertTrue(True)\n",
    "test_m_fail": "    def test_a(self):\n        self.assertEqual(1, 2)\n",
    "test_m_skip": "    def test_a(self):\n        self.assertTrue(True)\n    def test_b(self):\n        self.skipTest('the crafted guest class')\n",
    "test_m_long700": "    def test_a(self):\n        self.assertTrue(False, %r)\n" % msg700(),
    "test_m_lists": ("    def test_a(self):\n        a = %s\n        b = list(a)\n        b[11] = 'twelfth-' + 'w' * 43 + '-%s'\n        self.assertEqual(a, b)\n" % (LIST_A, MARK)),
    "test_m_err": "    def test_a(self):\n        raise RuntimeError('E' * 300 + '-END')\n",
    "test_m_long5000": "    def test_a(self):\n        raise AssertionError('Z' * 4984)\n",
    "test_m_many": "".join("    def test_%02d(self):\n        self.assertEqual(%d, -%d, 'figure-%02d')\n" % (i, i, i, i) for i in range(1, 11)),
    "test_m_embedded": ("    def test_a(self):\n        self.fail('child said:\\nTraceback (most recent call last):\\n  File \"x.py\", line 1, in <module>\\n"
                        "KeyError: \\'k\\'\\nend-of-child')\n"),
    "test_m_chain": "    def test_a(self):\n        try:\n            raise KeyError('inner-key')\n        except KeyError:\n            self.fail('outer after inner')\n",
}
MODULE = ("import os, unittest\n"
          "class T(unittest.TestCase):\n%(body)s")


def mask(text):
    """The clock-dependent fields of the tool's output masked: UTC stamps, decimal seconds and the padding the seconds' width sets. Nothing else."""
    t = re.sub(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", "<UTC>", text)
    t = re.sub(r"[0-9]{2}:[0-9]{2}:[0-9]{2}Z", "<hms>", t)
    t = re.sub(r"[0-9]+\.[0-9]+", "<n>", t)
    return re.sub(r" {2,}", "  ", t)


def find_base_copy():
    for d in sorted(os.listdir(EVIDENCE)):
        if d.startswith("C9-MAINT-57-"):
            p = os.path.join(EVIDENCE, d, "A2-gate-BASE-pre-edit.py.txt")
            if os.path.isfile(p):
                return p
    return None


def block_of(out, module):
    """The lines the gate printed for one module, between `== MODULE m` and `== END m` (exclusive)."""
    lines = out.splitlines()
    a = lines.index("== MODULE " + module)
    b = next(i for i in range(a + 1, len(lines)) if lines[i].startswith("== END " + module + " "))
    return lines[a + 1:b]


def full_blocks(lines):
    """{test id: the text lines under its FULL-ASSERTION header (two-space prefix removed), the marker line included} from a module's printed lines."""
    out, cur = {}, None
    for ln in lines:
        if ln.startswith(HEADER):
            cur = ln[len(HEADER):].rstrip(":")
            out[cur] = []
        elif cur is not None and ln.startswith("  ") and not re.match(r"  tests\.\S+  ", ln):
            out[cur].append(ln[2:])
        else:
            cur = None
    return out


class Rig:
    """One scratch world: a root with crafted modules, scratch locks and meminfo, and scratch tools folders holding a gate.py with run.py and sweep.py beside it."""

    def __init__(self):
        self.tmp = tempfile.mkdtemp(prefix="awigos-m57-test-")
        self.root = os.path.join(self.tmp, "root")
        os.makedirs(os.path.join(self.root, "tests"))
        for name, body in BODIES.items():
            self.put(os.path.join(self.root, "tests", name + ".py"), MODULE % {"body": body})
        self.sl, self.bl = os.path.join(self.tmp, "sweep.lock"), os.path.join(self.tmp, "boot.lock")
        self.mem = os.path.join(self.tmp, "meminfo")
        self.put(self.mem, "MemTotal:       8000000 kB\nMemAvailable:   %d kB\n" % (8 * 1048576))
        self.n = 0
        self.env = dict(os.environ)
        self.env.pop("AWIGOS_GUEST_BLOCKED", None)
        self.env["PATH"] = os.pathsep.join(d for d in self.env.get("PATH", "").split(os.pathsep) if "awigos-nossh-" not in d)

    @staticmethod
    def put(path, text):
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return path

    def close(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def tool(self, name, src_path=None, src_text=None):
        """A scratch tools/test folder holding run.py, sweep.py and a gate.py (the live one, the file `src_path`, or the text `src_text`); returns the gate.py path."""
        d = os.path.join(self.tmp, name, "tools", "test")
        os.makedirs(d, exist_ok=True)
        shutil.copy(RUN_PY, os.path.join(d, "run.py"))
        shutil.copy(SWEEP_PY, os.path.join(d, "sweep.py"))
        g = os.path.join(d, "gate.py")
        if src_text is not None:
            self.put(g, src_text)
        else:
            shutil.copy(src_path or GATE, g)
        return g

    def log(self):
        self.n += 1
        return os.path.join(self.tmp, "gate-%d.log" % self.n)

    def run(self, gate_py, args, timeout=120):
        """The gate as a process; (exit code, stdout, stderr). Every run carries a stub probe, no hygiene call, the scratch locks and the scratch meminfo."""
        base = ["--root", self.root, "--sweep-lock", self.sl, "--boot-lock", self.bl, "--meminfo", self.mem, "--probe", "echo probe-ok", "--no-hygiene",
                "--floor-poll", "0.2"]
        p = subprocess.run([sys.executable, gate_py] + base + list(args), capture_output=True, text=True, timeout=timeout, env=self.env, stdin=subprocess.DEVNULL)
        return p.returncode, p.stdout, p.stderr


class Base(unittest.TestCase):
    def setUp(self):
        self.rig = Rig()
        self.addCleanup(self.rig.close)


# ------------------------------------------------------------------------------------------------------------------ plants
# each plant: (term in the live tool, exactly once, replacement). The plant tool is the live source with only that term changed.
PLANTS = {
    1: ("time.monotonic() - t0, a.full_assertions)\n", "time.monotonic() - t0, False)\n"),                                    # the flag ignored
    2: ("text[:FULL_CAP].split", "text.split"),                                                                              # the cap removed
    3: ("    if len(text) > FULL_CAP:\n", "    if False:\n"),                                                                 # the cut done silently
    4: ('out.append("\\n".join(body[at:]).rstrip())', "out.append(body[at].rstrip())"),                                         # the first line only
    5: ('p.add_argument("--full-assertions", action="store_true"', 'p.add_argument("--full-assertions", action="store_true", default=True'),   # the flag on by default
}


def live_source():
    with open(GATE, encoding="utf-8") as fh:
        return fh.read()


def plant_source(n):
    src = live_source()
    term, new = PLANTS[n]
    assert src.count(term) == 1, "plant %d term occurs %d times in the live tool" % (n, src.count(term))
    return src.replace(term, new)


# ------------------------------------------------------------------------------------------------------------------ the checks
# Each check drives a gate.py (the live one, or a plant) in a fresh scenario and returns a list of failure sentences; [] = it holds.

def flagged(rig, gate_py, modules, extra=()):
    return rig.run(gate_py, list(modules) + ["--full-assertions"] + list(extra))


SHAPES = (["test_m_pass", "test_m_fail", "test_m_skip"],                                  # C9-MAINT-56's three shapes
          ["test_m_long700", "test_m_lists", "test_m_err"],                               # the long messages: cut by run.py, left alone by the tool
          ["test_m_long5000", "test_m_many", "test_m_embedded", "test_m_chain"])


def check_default_unchanged(rig, gate_py):
    """Without the flag the tool's output and exit code are the pre-edit tool's, clock fields masked, on every crafted shape."""
    bad = []
    old = rig.tool("old", src_path=find_base_copy())
    for shape in SHAPES:
        a = rig.run(old, shape)
        b = rig.run(gate_py, shape)
        if a[0] != b[0]:
            bad.append("exit code differs on %s: %d, %d" % (shape, a[0], b[0]))
        if mask(a[1]) != mask(b[1]):
            bad.append("stdout differs on %s" % shape)
        if a[2] != b[2]:
            bad.append("stderr differs on %s" % shape)
    return bad


def check_700_whole(rig, gate_py):
    bad = []
    rc, out, err = flagged(rig, gate_py, ["test_m_long700"])
    blocks = full_blocks(block_of(out, "test_m_long700"))
    want = "AssertionError: False is not true : " + msg700()
    got = blocks.get("tests.test_m_long700.T.test_a")
    if got is None:
        return ["no FULL-ASSERTION block for the 700-character case (rc %d)" % rc]
    if "\n".join(got) != want:
        bad.append("the 700-character message is not whole under FULL-ASSERTION: %d characters, wanted %d" % (len("\n".join(got)), len(want)))
    if any(ln.startswith("(cut at") for ln in got):
        bad.append("a cut marker on a text of 736 characters")
    return bad


def check_5000_cut_with_marker(rig, gate_py):
    bad = []
    rc, out, err = flagged(rig, gate_py, ["test_m_long5000"])
    got = full_blocks(block_of(out, "test_m_long5000")).get("tests.test_m_long5000.T.test_a")
    if got is None:
        return ["no FULL-ASSERTION block for the 5000-character case (rc %d)" % rc]
    whole = "AssertionError: " + "Z" * 4984                                              # 16 + 4984 = 5000 characters, by hand
    markers = [ln for ln in got if ln.startswith("(cut at")]
    shown = "\n".join(ln for ln in got if not ln.startswith("(cut at"))
    if markers != ["(cut at 4000 of 5000 characters)"]:
        bad.append("the marker is not exactly `(cut at 4000 of 5000 characters)`: %r" % markers)
    if len(shown) != CAP:
        bad.append("the text printed is %d characters, the cap is %d" % (len(shown), CAP))
    if shown != whole[:CAP]:
        bad.append("the printed text is not the first 4000 characters of the text")
    return bad


def check_error_line_whole(rig, gate_py):
    bad = []
    rc, out, err = flagged(rig, gate_py, ["test_m_err"])
    lines = block_of(out, "test_m_err")
    own = next((ln for ln in lines if ln.startswith("  tests.test_m_err.T.test_a  ")), "")
    if "-END" in own or not own:
        bad.append("run.py's own line is expected to be cut before the end of the message: %r" % own[-40:])
    got = full_blocks(lines).get("tests.test_m_err.T.test_a")
    if got != ["RuntimeError: " + "E" * 300 + "-END"]:
        bad.append("the error's exception line is not whole under FULL-ASSERTION: %r" % (got,))
    return bad


def check_pass_prints_nothing_extra(rig, gate_py):
    bad = []
    rc1, out1, err1 = rig.run(gate_py, ["test_m_pass", "test_m_skip"])
    rc2, out2, err2 = flagged(rig, gate_py, ["test_m_pass", "test_m_skip"])
    if (rc1, mask(out1), err1) != (rc2, mask(out2), err2):
        bad.append("the flag changed the output of modules that pass")
    if HEADER in out2:
        bad.append("a FULL-ASSERTION block for a module that passes")
    return bad


def check_lists_designed(rig, gate_py):
    """mtr's designed check (board :7784): the cut line loses the twelfth element, the flagged output shows it."""
    bad = []
    rc, out, err = rig.run(gate_py, ["test_m_lists"])
    own = next((ln for ln in block_of(out, "test_m_lists") if ln.startswith("  tests.test_m_lists.T.test_a  ")), "")
    if not own or MARK in own:
        bad.append("without the flag the cut line is expected to lack the element's marker: %r" % own)
    if HEADER in out:
        bad.append("without the flag a FULL-ASSERTION block appeared")
    rc2, out2, err2 = flagged(rig, gate_py, ["test_m_lists"])
    got = full_blocks(block_of(out2, "test_m_lists")).get("tests.test_m_lists.T.test_a", [])
    text = "\n".join(got)
    if "First differing element 11:" not in text or ("'twelfth-" + "w" * 43 + "-" + MARK + "'") not in got:
        bad.append("the flagged output does not show the twelfth element whole: %r" % text[:300])
    if not text.startswith("AssertionError: Lists differ: "):
        bad.append("the flagged text does not start at the exception line")
    return bad


# ------------------------------------------------------------------------------------------------------------------ T0
class TestT0Static(unittest.TestCase):
    def test_the_flag_is_in_the_parser_and_the_usage_and_is_no_selection_argument(self):
        src = live_source()
        self.assertEqual(src.count('p.add_argument("--full-assertions", action="store_true"'), 1)
        self.assertIn("[--full-assertions]", src.split('"""')[1])
        sel = src.split("def selection_asked(a):")[1].split("def main(")[0]
        self.assertNotIn("full_assertions", sel)

    def test_neither_this_module_nor_the_tool_spells_a_real_lock_or_the_booting_literal(self):
        for path in (__file__, GATE):
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
            for lit in (REAL_SWEEP_LOCK, REAL_BOOT_LOCK, BOOTING):
                self.assertEqual(text.count(lit), 0, "%s spells %s whole" % (os.path.basename(path), lit))

    def test_the_plant_terms_each_occur_once_in_the_live_tool(self):
        src = live_source()
        for n, (term, new) in PLANTS.items():
            self.assertEqual(src.count(term), 1, "plant %d" % n)
            self.assertNotEqual(term, new)

    def test_the_pre_edit_copy_is_kept_in_the_evidence_folder_and_is_the_base_tool(self):
        p = find_base_copy()
        self.assertIsNotNone(p, "the pre-edit tool copy is not in planning/evidence/C9-MAINT-57-*/")
        with open(p, "rb") as fh:
            self.assertEqual(hashlib.sha256(fh.read()).hexdigest(), BASE_SHA256)

    def test_run_py_is_not_edited_the_cut_it_makes_is_still_there(self):
        with open(RUN_PY, encoding="utf-8") as fh:
            self.assertEqual(fh.read().count("last[:160]"), 1)

    def test_this_module_has_its_suite_classes_entry_with_the_tools_path_as_its_binding_read(self):
        with open(SUITE_CLASSES, encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn('"test_c9_maint57_the_gate_keeps_the_full_first_assertion": (TREE_BOUND, \'tools/test/gate.py\'),', text)

    def test_the_crafted_message_is_700_characters_and_the_5000_case_is_5000_by_hand(self):
        self.assertEqual(len(msg700()), 700)
        self.assertEqual(len("AssertionError: ") + 4984, 5000)
        self.assertEqual(len("AssertionError: False is not true : ") + 700, 736)


# ------------------------------------------------------------------------------------------------------------------ T1
class TestT1WithoutTheFlag(Base):
    def test_the_output_and_exit_code_are_byte_equal_to_the_pre_edit_tool_on_every_crafted_shape(self):
        self.assertEqual(check_default_unchanged(self.rig, GATE), [])
        for shape in SHAPES:
            self.assertNotIn(HEADER, self.rig.run(GATE, shape)[1])

    def test_the_old_refusals_are_byte_equal_too(self):
        old = self.rig.tool("old", src_path=find_base_copy())
        new = self.rig.tool("new")
        for args in ([], ["test_no_such_module"], ["test_m_pass", "tests.test_m_pass"]):
            a, b = self.rig.run(old, args), self.rig.run(new, args)
            self.assertEqual(a, b, args)
            self.assertEqual(b[0], 3)

    def test_the_log_without_the_flag_has_no_full_assertion_either(self):
        log = self.rig.log()
        rc, out, err = self.rig.run(GATE, ["test_m_long700", "--log", log])
        with open(log, encoding="utf-8") as fh:
            self.assertNotIn(HEADER, fh.read())


# ------------------------------------------------------------------------------------------------------------------ T2
class TestT2WithTheFlag(Base):
    def test_the_700_character_multi_line_message_appears_whole(self):
        self.assertEqual(check_700_whole(self.rig, GATE), [])

    def test_the_5000_character_text_is_cut_at_4000_and_the_marker_names_5000(self):
        self.assertEqual(check_5000_cut_with_marker(self.rig, GATE), [])

    def test_an_error_with_no_assertion_prints_its_exception_line_whole(self):
        self.assertEqual(check_error_line_whole(self.rig, GATE), [])

    def test_a_module_that_passes_prints_nothing_extra(self):
        self.assertEqual(check_pass_prints_nothing_extra(self.rig, GATE), [])

    def test_the_full_assertion_follows_each_tests_own_line_and_only_the_first_eight_get_one(self):
        rc, out, err = flagged(self.rig, GATE, ["test_m_many"])
        lines = block_of(out, "test_m_many")
        self.assertEqual(rc, 1)
        first = next(i for i, ln in enumerate(lines) if ln.startswith("FAIL "))
        self.assertEqual(lines[first], "FAIL 10 of 10 [test_m_many] GUEST")
        shape = []
        for ln in lines[first + 1:]:
            m = re.match(r"  (tests\.test_m_many\.T\.test_(\d\d))  ", ln)
            if m:
                shape.append(("own", m.group(2)))
            elif ln.startswith(HEADER):
                shape.append(("full", ln[len(HEADER):-1].rsplit("test_", 1)[1]))
        want = []
        for i in range(1, 9):
            want += [("own", "%02d" % i), ("full", "%02d" % i)]
        self.assertEqual(shape, want)
        self.assertEqual([ln for ln in lines if ln.startswith("  ...")], ["  ... 2 more"])
        at_more = lines.index("  ... 2 more")
        self.assertGreater(at_more, max(i for i, ln in enumerate(lines) if ln.startswith(HEADER)))
        blocks = full_blocks(lines)
        self.assertEqual(blocks["tests.test_m_many.T.test_03"], ["AssertionError: 3 != -3 : figure-03"])
        self.assertNotIn("tests.test_m_many.T.test_09", blocks)

    def test_the_log_carries_the_same_text(self):
        log = self.rig.log()
        rc, out, err = flagged(self.rig, GATE, ["test_m_long700", "test_m_long5000", "test_m_err"], extra=["--log", log])
        with open(log, encoding="utf-8") as fh:
            logged = fh.read()
        self.assertEqual(logged.count(HEADER), 3)
        self.assertEqual(out.count(HEADER), 3)
        for mod in ("test_m_long700", "test_m_long5000", "test_m_err"):
            printed = [ln for ln in block_of(out, mod)]
            mine = block_of(logged, mod)
            self.assertEqual(printed, mine, mod)

    def test_a_traceback_pasted_into_the_message_does_not_hide_the_assertion(self):
        rc, out, err = flagged(self.rig, GATE, ["test_m_embedded"])
        got = full_blocks(block_of(out, "test_m_embedded"))["tests.test_m_embedded.T.test_a"]
        self.assertEqual(got, ["AssertionError: child said:", "Traceback (most recent call last):", "  File \"x.py\", line 1, in <module>",
                               "KeyError: 'k'", "end-of-child"])

    def test_a_chained_exception_gives_the_outer_one(self):
        rc, out, err = flagged(self.rig, GATE, ["test_m_chain"])
        got = full_blocks(block_of(out, "test_m_chain"))["tests.test_m_chain.T.test_a"]
        self.assertEqual(got, ["AssertionError: outer after inner"])

    def test_the_flag_works_in_selection_mode_and_is_no_selection_argument(self):
        full = self.rig.put(os.path.join(self.rig.tmp, "full.txt"), "test_m_pass\ntest_m_long700\n")
        sel = self.rig.put(os.path.join(self.rig.tmp, "sel.txt"), "RUN test_m_pass\nRUN test_m_long700\n")
        always = self.rig.put(os.path.join(self.rig.tmp, "always.txt"), "test_m_pass\tthe crafted tip\n")
        rc, out, err = self.rig.run(GATE, ["--full-list", full, "--select", sel, "--always-list", always, "--full-assertions"])
        self.assertEqual(rc, 1, out + err)
        self.assertEqual(out.count(HEADER), 1)
        self.assertIn("GATE TABLE (selection;", out)
        # with the flag and the dry run: accepted, nothing extra, nothing run
        rc, out, err = self.rig.run(GATE, ["--full-list", full, "--select", sel, "--always-list", always, "--full-assertions", "--dry-run"])
        self.assertEqual(rc, 0, out + err)
        self.assertNotIn(HEADER, out)
        # the flag alone does not enter selection mode: it is an ordinary run, with the old table
        rc, out, err = self.rig.run(GATE, ["test_m_long700", "--full-assertions"])
        self.assertIn("GATE TABLE (seconds;", out)
        self.assertNotIn("(selection", out)
        # and it names no module, so with nothing else the tool still asks for one
        rc, out, err = self.rig.run(GATE, ["--full-assertions"])
        self.assertEqual((rc, err), (3, "gate.py: give at least one test module\n"))


class TestT2Units(unittest.TestCase):
    """The two new functions, imported by path, on stderr text written by hand."""

    @classmethod
    def setUpClass(cls):
        saved = sys.dont_write_bytecode
        sys.dont_write_bytecode = True
        try:
            spec = importlib.util.spec_from_file_location("awigos_gate_under_test", GATE)
            cls.gate = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(cls.gate)
        finally:
            sys.dont_write_bytecode = saved

    @staticmethod
    def stderr(*blocks):
        sep = "=" * 70
        dash = "-" * 70
        return "F\n" + "".join("%s\n%s\n%s\n%s\n\n" % (sep, h, dash, body) for h, body in blocks) + "%s\nRan 1 test in 0.001s\n\nFAILED (failures=1)\n" % dash

    def test_no_traceback_gives_the_last_non_blank_line_whole(self):
        s = self.stderr(("FAIL: test_a (tests.m.T.test_a)", "first thing\nthe last line, whole " + "x" * 300))
        self.assertEqual(self.gate.full_assertion_texts(s), ["the last line, whole " + "x" * 300])

    def test_the_last_block_stops_at_the_summary_and_a_dashed_line_inside_a_message_does_not_stop_it(self):
        body = "Traceback (most recent call last):\n  File \"a.py\", line 3, in t\n    boom()\nAssertionError: head\n" + "-" * 40 + "\ntail of the message\n"
        s = self.stderr(("FAIL: test_a (tests.m.T.test_a)", body))
        self.assertEqual(self.gate.full_assertion_texts(s), ["AssertionError: head\n" + "-" * 40 + "\ntail of the message"])

    def test_two_blocks_give_two_texts_in_order_and_a_block_without_a_head_is_not_counted(self):
        s = self.stderr(("FAIL: test_a (tests.m.T.test_a)", "Traceback (most recent call last):\n  File \"a.py\", line 1, in t\nAssertionError: one"),
                        ("not a head line", "AssertionError: skipped by the head test"),
                        ("ERROR: test_b (tests.m.T.test_b)", "Traceback (most recent call last):\n  File \"a.py\", line 2, in t\nValueError: two\nsecond line"))
        self.assertEqual(self.gate.full_assertion_texts(s), ["AssertionError: one", "ValueError: two\nsecond line"])

    def test_the_cap_is_exact_a_text_of_4000_has_no_marker_and_one_of_4001_has_one(self):
        self.assertEqual(self.gate.full_assertion_lines("t.id", "a" * 4000), ["FULL-ASSERTION t.id:", "  " + "a" * 4000])
        got = self.gate.full_assertion_lines("t.id", "a" * 4001)
        self.assertEqual(got, ["FULL-ASSERTION t.id:", "  " + "a" * 4000, "  (cut at 4000 of 4001 characters)"])

    def test_every_line_of_a_text_carries_the_two_space_prefix_a_blank_one_included(self):
        self.assertEqual(self.gate.full_assertion_lines("t", "a\n\nb"), ["FULL-ASSERTION t:", "  a", "  ", "  b"])

    def test_if_the_two_readers_ever_disagree_the_tool_says_so_and_prints_no_wrong_text(self):
        fake_rn = types.SimpleNamespace(parse_unittest=lambda s, root: ([("t.one", "w", "what", "FAIL"), ("t.two", "w", "what", "FAIL")], 2, 0.0),
                                        skipped_of=lambda s: 0)
        r = types.SimpleNamespace(stderr=self.stderr(("FAIL: test_a (tests.m.T.test_a)", "Traceback (most recent call last):\n  File \"a\", line 1, in t\nAssertionError: x")),
                                  returncode=1)
        token, line, red, secs = self.gate.verdict_of(fake_rn, "m", ".", r, 0.0, True)
        self.assertEqual(token, "FAIL")
        self.assertEqual(red, ["  t.one  w  what",
                               "FULL-ASSERTION t.one: UNAVAILABLE (the captured stderr gave 1 failure blocks, run.py listed 2)",
                               "  t.two  w  what",
                               "FULL-ASSERTION t.two: UNAVAILABLE (the captured stderr gave 1 failure blocks, run.py listed 2)"])
        token, line, red, secs = self.gate.verdict_of(fake_rn, "m", ".", r, 0.0)                   # the default call of the old signature
        self.assertEqual(red, ["  t.one  w  what", "  t.two  w  what"])


# ------------------------------------------------------------------------------------------------------------------ T3
class TestT3TheDesignedCheck(Base):
    def test_the_cut_line_loses_the_twelfth_element_and_the_flagged_output_shows_it(self):
        self.assertEqual(check_lists_designed(self.rig, GATE), [])

    def test_the_cut_line_is_exactly_160_characters_and_does_not_hold_the_elements_marker(self):
        rc, out, err = self.rig.run(GATE, ["test_m_lists"])
        own = next(ln for ln in block_of(out, "test_m_lists") if ln.startswith("  tests.test_m_lists.T.test_a  "))
        cut = own[own.index("AssertionError"):]
        self.assertEqual(len(cut), 160)
        self.assertNotIn(MARK, cut)


# ------------------------------------------------------------------------------------------------------------------ T4
class TestT4Plants(Base):
    """Each plant is the live tool with ONE term changed; each is run once on the real check, and the check must red."""

    def plant_tool(self, n):
        return self.rig.tool("plant%d" % n, src_text=plant_source(n))

    def test_the_live_tool_holds_every_check_the_plants_are_run_against(self):
        for check in (check_700_whole, check_5000_cut_with_marker, check_lists_designed, check_default_unchanged):
            self.assertEqual(check(self.rig, GATE), [], check.__name__)

    def test_plant_1_the_flag_ignored_reds_the_700_character_check(self):
        bad = check_700_whole(self.rig, self.plant_tool(1))
        self.assertTrue(any("no FULL-ASSERTION block" in b for b in bad), bad)

    def test_plant_2_the_cap_removed_reds_the_5000_character_check(self):
        bad = check_5000_cut_with_marker(self.rig, self.plant_tool(2))
        self.assertTrue(any("the cap is 4000" in b for b in bad), bad)

    def test_plant_3_the_cut_done_silently_reds_the_5000_character_check(self):
        bad = check_5000_cut_with_marker(self.rig, self.plant_tool(3))
        self.assertTrue(any("the marker is not exactly" in b for b in bad), bad)

    def test_plant_5_the_flag_on_by_default_reds_the_byte_equality_check(self):
        bad = check_default_unchanged(self.rig, self.plant_tool(5))
        self.assertTrue(any("stdout differs on" in b for b in bad), bad)

    def test_plant_4_the_first_line_only_reds_the_700_character_check_and_the_list_check(self):
        tool = self.plant_tool(4)
        bad = check_700_whole(self.rig, tool)
        self.assertTrue(any("is not whole under FULL-ASSERTION" in b for b in bad), bad)
        bad = check_lists_designed(self.rig, tool)
        self.assertTrue(any("does not show the twelfth element whole" in b for b in bad), bad)


if __name__ == "__main__":
    unittest.main()
