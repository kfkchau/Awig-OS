# Awig OS provenance · FRAME: working-method · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (two acceptance
# modules that run a nested boot write the serial text, a table and two counts of a run into a scratch folder named by a
# small library, and a census of tests/*.py refuses a write-mode open under planning/evidence that is not on a named debt
# register). NON-GOAL: no offensive capability. Validate by reading. Full declaration: SCOPE-STATEMENT.md.
"""C9-MAINT-65 -- THE GUEST MODULES WRITE THEIR SERIALS INTO A SCRATCH FOLDER AND NOT INTO FILED EVIDENCE.

Host only. Nothing here boots, locks, or reaches the guest. Classes:

  TestLibrary            tests/evidence_out.py: out_dir with the variable unset gives a fresh, existing, empty temp path (twice =
                         two paths); set gives <path>/<unit>; a PLANT that returns the filed folder reds the check.
  TestKeepSerial         p2a._keep_serial with EVID unrebound writes nothing under the filed folder and writes in the scratch
                         folder; with EVID rebound to a temp folder (what p3n and p3r do) it writes there; a PLANT with the
                         condition inverted reds the first.
  TestResolver           p2a.resolve_input reads the scratch copy if this run wrote one, else the filed one.
  TestTwoModules         every write site of the two modules names the scratch folder; none names EVID in write mode, except the one
                         rebound-only write in _keep_serial, which the register names.
  TestCensus             the census of tests/*.py: green on the tree today; RED on a NEW write under planning/evidence; RED when a
                         LISTED site disappears (the register is a debt register, it cannot rot); four plants and the designed check.

THE REGISTER below is a DEBT REGISTER (mtr's ruling, board :7963; archi's concurrence :7964): every write-mode open, write_text,
write_bytes, shutil copy/move or os.replace/rename in tests/*.py whose path resolves to planning/evidence is named here with its reason
and the unit that cures it. The count per (module, path expression) is exact: more is a new writer, fewer is a listed site that went.
The class A writers beyond this unit's two (c8, ep30_k1, p3n, p3r) were cured by C9-MAINT-66, which deleted their 15 rows here; the register
holds 15 rows today and none is owed to a unit (tests/test_c9_maint66_the_four_modules_write_to_scratch.py holds the cure).

HOW THE CENSUS READS A SITE. ast-walk each tests/test_*.py; for a write call take its path expression and resolve the names in it through
the assignments of the same function and then the module, to depth six; the site is under planning/evidence when any text in that chain
holds the quoted word "evidence", the string planning/evidence, or an identifier carrying EVID (EVID, EVID_DIR, MAINT3_EVIDENCE ...),
evidence_dir, EVD or EV. The chain, not the call, is the test: `f = os.path.join(EVID, n); open(f, "w")` is a hit.
"""
import ast
import collections
import importlib.util
import os
import re
import shutil
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import evidence_out  # noqa: E402  -- the library under test (a tree-only helper living beside tests/)

P2A_FILE = "test_c9_p2a_machine_shapes.py"
C7_FILE = "test_c7_maint_5b_cwd_and_import_path.py"
LIB_FILE = "evidence_out.py"
P2A_UNIT = "C9-P2a-THE-MACHINE-SHAPE-MATRIX"
C7_UNIT = "C7-MAINT-5B-CWD-AND-IMPORT-PATH"

# ============================================================================================
# THE DEBT REGISTER
# ============================================================================================
_FIXTURE = ("class C: a crafted fixture; it writes a scratch repo's own planning/evidence/TOLL.txt under tempfile.mkdtemp, never the real tree",
            "none owed (a fixture, not a writer)")
_REBOUND = ("writes where p2a.EVID points ONLY when a caller rebound EVID away from the filed folder (p3n and p3r bind it to their own serials folder); "
            "EVID still the filed folder -> the scratch folder",
            "none owed (held by TestKeepSerial and its inverted plant)")
_CURE66 = "C9-MAINT-66"


def _optin(flag):
    return ("opt-in: writes into its closed unit's filed folder ONLY when %s is set; silent on a plain run" % flag,
            "none owed (an explicit operator flag; the filed folder changes only on request)")


# (module file, normalised path expression) -> (count, reason, cure)
REGISTER = {
    ("test_c9_maint23_the_sweep_driver_and_runner.py", "os.path.join(root, TOLL)"): (1,) + _FIXTURE,
    ("test_c9_maint24_the_sweep_tsv_survives_the_autosync_cycle.py", "os.path.join(root, TOLL)"): (1,) + _FIXTURE,
    (P2A_FILE, 'os.path.join(serial_dir, "serial-%s.txt" % tag)'): (1,) + _REBOUND,

    ("test_c9_p2b_boot_on_the_screen.py", "os.path.join(EVID, name)"): (1,) + _optin("AWIGOS_P2B_EVIDENCE"),
    ("test_release_lab_reads_of_a_given_image.py", "os.path.join(EVID, name)"): (1,) + _optin("RELEASE_EVID"),
    ("test_c9_p3c1_the_body_room.py", 'os.path.join(EVID, "serial-%s.txt" % tag)'): (1,) + _optin("AWIGOS_P3C1_KEEP"),
    ("test_c9_p3c_clock_served_to_a_boxed_guest.py", 'os.path.join(EVID, "R2-serial-%s.txt" % tag)'): (1,) + _optin("AWIGOS_P3C_KEEP"),
    ("test_c9_p3e_a_linux_kernel_runs_in_the_box.py", 'os.path.join(EVID, "serial-%s.txt" % tag)'): (1,) + _optin("AWIGOS_P3E_KEEP"),
    ("test_c9_p3f_the_box_delivers_a_timer_tick.py", 'os.path.join(EVID, "S-%s.txt" % tag)'): (1,) + _optin("AWIGOS_P3F_KEEP"),
    ("test_c9_p3j0_the_8254_is_stamped_on_the_guests_clock.py", 'os.path.join(EVID, "S-%s.txt" % tag)'): (1,) + _optin("AWIGOS_P3J0_KEEP"),
    ("test_c9_p3j_the_box_serves_an_idle_wait.py", 'os.path.join(EVID, "S-%s.txt" % tag)'): (1,) + _optin("AWIGOS_P3J_KEEP"),
    ("test_c9_p3k_the_box_presents_the_controller.py", 'os.path.join(EVID, "S-%s.txt" % tag)'): (1,) + _optin("AWIGOS_P3K_KEEP"),
    ("test_c9_p3l_the_stock_kernel_binds_the_driver.py", 'os.path.join(EVID, "S-%s.txt" % tag)'): (1,) + _optin("AWIGOS_P3L_KEEP"),
    ("test_c9_p3m1_the_box_presents_the_controller_and_the_disk.py", 'os.path.join(EVID, "S-%s.txt" % tag)'): (1,) + _optin("AWIGOS_P3M1_KEEP"),
    ("test_c9_p3m3_the_box_gives_the_disk_its_own_window.py", 'os.path.join(EVID, "S-%s.txt" % tag)'): (1,) + _optin("AWIGOS_P3M3_KEEP"),
    ("test_c9_p3m3_the_box_gives_the_disk_its_own_window.py", 'os.path.join(EVID, "S-%s-qemu-trace.txt" % tag)'): (1,) + _optin("AWIGOS_P3M3_KEEP"),
}

# ============================================================================================
# THE CENSUS READER
# ============================================================================================
_WRITE_MODE = re.compile(r"[wax+]")
_SKIP_NAMES = {"os", "join", "str", "open", "format", "self", "tempfile", "sys", "re", "name", "tag"}
_UNDER_EVIDENCE = re.compile(r"""['"]evidence['"]|planning/evidence|\b[A-Z0-9_]*EVID[A-Z0-9_]*\b|\bevidence_dir\b|\bEVD\b|\bEV\b""")


def _norm(s):
    return re.sub(r"\s+", " ", s).strip()


_SITE_CACHE = {}


def write_sites(text):
    """write_sites_uncached, remembered per text (the census runs over the whole tree several times; a plant changes one text)."""
    if text not in _SITE_CACHE:
        _SITE_CACHE[text] = write_sites_uncached(text)
    return _SITE_CACHE[text]


def write_sites_uncached(text):
    """Every write call of `text`: dicts with line, kind, expr (normalised path expression), chain (the expression and what its names
    resolve to) and under_evidence (the chain names planning/evidence)."""
    tree = ast.parse(text)
    seg = lambda n: ast.get_source_segment(text, n) or ""
    parent = {}
    for n in ast.walk(tree):
        for c in ast.iter_child_nodes(n):
            parent[c] = n

    def scope_of(n):
        while n in parent:
            n = parent[n]
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                return n
        return tree

    def assigns_in(scope):
        d = {}
        for n in ast.walk(scope):
            if isinstance(n, ast.Assign):
                for tg in n.targets:
                    if isinstance(tg, ast.Name):
                        d.setdefault(tg.id, []).append(seg(n.value))
        return d

    modlevel = {}
    for n in tree.body:
        if isinstance(n, ast.Assign):
            for tg in n.targets:
                if isinstance(tg, ast.Name):
                    modlevel.setdefault(tg.id, []).append(seg(n.value))
    sites = []
    for n in ast.walk(tree):
        if not isinstance(n, ast.Call):
            continue
        f = n.func
        fname = f.attr if isinstance(f, ast.Attribute) else (f.id if isinstance(f, ast.Name) else "")
        kind = pn = None
        if fname == "open" and n.args and not isinstance(f, ast.Attribute):
            mode = None
            if len(n.args) > 1:
                mode = n.args[1].value if isinstance(n.args[1], ast.Constant) else "?"
            for k in n.keywords:
                if k.arg == "mode":
                    mode = k.value.value if isinstance(k.value, ast.Constant) else "?"
            if mode and (mode == "?" or _WRITE_MODE.search(str(mode))):
                kind, pn = "open", n.args[0]
        elif fname in ("write_text", "write_bytes") and isinstance(f, ast.Attribute):
            kind, pn = fname, f.value
        elif (isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id == "shutil"
              and fname in ("copy", "copy2", "copyfile", "copytree", "move") and len(n.args) > 1):
            kind, pn = "shutil." + fname, n.args[1]
        elif (isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id == "os"
              and fname in ("replace", "rename") and len(n.args) > 1):
            kind, pn = "os." + fname, n.args[1]
        if kind is None:
            continue
        sc = scope_of(n)
        loc = assigns_in(sc) if sc is not tree else {}

        def resolve(s, depth=0, seen=()):
            res = [s]
            if depth > 6:
                return res
            for nm in set(re.findall(r"\b[A-Za-z_][A-Za-z_0-9]*\b", s)):
                if nm in _SKIP_NAMES or nm in seen:
                    continue
                for s2 in (loc.get(nm) or modlevel.get(nm) or []):
                    res += resolve(s2, depth + 1, seen + (nm,))
            return res

        chain = [_norm(c) for c in resolve(seg(pn))]
        sites.append(dict(line=n.lineno, kind=kind, expr=_norm(seg(pn)), chain=chain,
                          under_evidence=any(_UNDER_EVIDENCE.search(c) for c in chain)))
    return sites


_TREE_CACHE = {}


def tree_sources():
    """{module file: text} for every tests/test_*.py (read once per process)."""
    if not _TREE_CACHE:
        for fn in sorted(os.listdir(HERE)):
            if fn.startswith("test_") and fn.endswith(".py"):
                with open(os.path.join(HERE, fn), encoding="utf-8") as fh:
                    _TREE_CACHE[fn] = fh.read()
    return dict(_TREE_CACHE)


def census_problems(sources, register):
    """The census. Returns the list of problems, empty when every write under planning/evidence is on the register with its exact count."""
    found = collections.Counter()
    problems = []
    for fn, text in sorted(sources.items()):
        try:
            sites = write_sites(text)
        except SyntaxError as e:
            problems.append("%s: cannot be parsed (%s)" % (fn, e))
            continue
        for s in sites:
            if s["under_evidence"]:
                found[(fn, s["expr"])] += 1
    for key, n in sorted(found.items()):
        want = register.get(key, (0,))[0]
        if n > want:
            problems.append("NEW WRITER under planning/evidence: %s writes %s (%d site(s), register allows %d)" % (key[0], key[1], n, want))
    for key, row in sorted(register.items()):
        # a listed site is checked only for the modules present in `sources`
        if key[0] in sources and found.get(key, 0) < row[0]:
            problems.append("LISTED SITE GONE: %s no longer writes %s (register says %d, found %d); delete its row" % (key[0], key[1], row[0], found.get(key, 0)))
    return problems


# ============================================================================================
# THE LIBRARY CHECK, AND LOADING A MODIFIED COPY OF A MODULE
# ============================================================================================
def check_library(mod, root=ROOT):
    """(i): the variable unset -> a fresh temp path that exists and is empty, two calls two paths, never under planning/; the variable set -> the
    joined path. Raises AssertionError on the first failure."""
    unit = "C9-MAINT-65-PROBE-UNIT"
    filed_root = os.path.join(root, "planning")
    env = {k: v for k, v in os.environ.items() if k != evidence_out.ENV}
    made = []
    try:
        with mock.patch.dict(os.environ, env, clear=True):
            a = mod.out_dir(unit)
            b = mod.out_dir(unit)
            made += [a, b]
            assert not os.path.abspath(a).startswith(filed_root + os.sep), "out_dir (unset) returned a path under planning/: %s" % a
            assert os.path.abspath(a).startswith(os.path.abspath(tempfile.gettempdir()) + os.sep), "out_dir (unset) is not under the system temp folder: %s" % a
            assert os.path.isdir(a) and os.path.isdir(b), "out_dir (unset) did not create its folder"
            assert os.listdir(a) == [] and os.listdir(b) == [], "out_dir (unset) returned a folder that is not empty"
            assert a != b, "out_dir (unset) gave the same path twice"
            assert unit in os.path.basename(a), "the fresh folder is not named for the unit"
        base = tempfile.mkdtemp(prefix="m65-base-")
        made.append(base)
        with mock.patch.dict(os.environ, {evidence_out.ENV: base}):
            c = mod.out_dir(unit)
            assert c == os.path.join(base, unit), "out_dir (set) is not <variable>/<unit>: %s" % c
            assert os.path.isdir(c), "out_dir (set) did not create its folder"
    finally:
        for p in made:
            shutil.rmtree(p, ignore_errors=True)


def load_copy(text, tmp, name):
    """Write `text` as tmp/tests/<name>.py and import it under that name, with ROOT (computed from __file__) = tmp. Returns the module."""
    tdir = os.path.join(tmp, "tests")
    os.makedirs(tdir, exist_ok=True)
    path = os.path.join(tdir, name + ".py")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    saved_path = list(sys.path)
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.path[:] = saved_path
    return mod


def _read(fn):
    with open(os.path.join(HERE, fn), encoding="utf-8") as fh:
        return fh.read()


def _swap(text, old, new):
    assert text.count(old) == 1, "plant anchor %r found %d times" % (old, text.count(old))
    return text.replace(old, new)


def _listing(d):
    return sorted(os.listdir(d)) if os.path.isdir(d) else []


def check_keep_serial_unrebound(mod):
    """_keep_serial with EVID as first bound: nothing under the filed folder, the file in the scratch folder."""
    saved = (mod._SCRATCH, mod.EVID, mod._KEEP_SERIAL)
    env = {k: v for k, v in os.environ.items() if k != evidence_out.ENV}
    scratch = None
    try:
        with mock.patch.dict(os.environ, env, clear=True):
            mod._SCRATCH, mod._KEEP_SERIAL = None, True
            before = _listing(mod._FILED_EVID)
            mod._keep_serial("m65probe", "probe text\n")
            scratch = mod._SCRATCH
            after = _listing(mod._FILED_EVID)
            assert after == before, "_keep_serial (EVID unrebound) wrote under the filed folder: %s" % sorted(set(after) - set(before))
            assert scratch is not None and os.path.dirname(os.path.abspath(scratch)) == os.path.abspath(tempfile.gettempdir()), "scratch is not a fresh temp folder: %r" % scratch
            with open(os.path.join(scratch, "serial-m65probe.txt")) as fh:
                assert fh.read() == "probe text\n", "the scratch copy is not the text kept"
    finally:
        mod._SCRATCH, mod.EVID, mod._KEEP_SERIAL = saved
        if scratch:
            shutil.rmtree(scratch, ignore_errors=True)


def check_keep_serial_rebound(mod):
    """_keep_serial with EVID rebound to a temp folder (what p3n and p3r do): the file lands there, the scratch folder is not made."""
    saved = (mod._SCRATCH, mod.EVID, mod._KEEP_SERIAL)
    d = tempfile.mkdtemp(prefix="m65-rebound-")
    scratch = None
    try:
        mod._SCRATCH, mod.EVID, mod._KEEP_SERIAL = None, d, True
        mod._keep_serial("m65probe", "rebound text\n")
        scratch = mod._SCRATCH
        assert os.path.exists(os.path.join(d, "serial-m65probe.txt")), "_keep_serial (EVID rebound) did not write into the rebound folder"
        with open(os.path.join(d, "serial-m65probe.txt")) as fh:
            assert fh.read() == "rebound text\n", "the rebound copy is not the text kept"
        assert scratch is None, "_keep_serial (EVID rebound) made the scratch folder"
    finally:
        mod._SCRATCH, mod.EVID, mod._KEEP_SERIAL = saved
        shutil.rmtree(d, ignore_errors=True)
        if scratch:
            shutil.rmtree(scratch, ignore_errors=True)


_P2A_MOD = []


def p2a():
    if not _P2A_MOD:
        import test_c9_p2a_machine_shapes as m  # noqa: E402  -- host import only; the guest is never reached at import
        _P2A_MOD.append(m)
    return _P2A_MOD[0]


_INVERT_FROM = "serial_dir = EVID if EVID != _FILED_EVID else scratch_dir()"
_INVERT_TO = "serial_dir = EVID if EVID == _FILED_EVID else scratch_dir()"


# ============================================================================================
# TESTS
# ============================================================================================
class TestLibrary(unittest.TestCase):
    def test_out_dir_unset_is_fresh_and_empty_and_set_is_joined(self):
        check_library(evidence_out)

    def test_out_dir_names_the_unit_and_says_where_on_stderr(self):
        env = {k: v for k, v in os.environ.items() if k != evidence_out.ENV}
        import io
        buf = io.StringIO()
        with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(sys, "stderr", buf):
            d = evidence_out.out_dir("C9-MAINT-65-STDERR-UNIT")
        try:
            self.assertIn(d, buf.getvalue())
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_resolve_reads_scratch_when_the_file_is_there_else_filed(self):
        s = tempfile.mkdtemp(prefix="m65-res-s-")
        f = tempfile.mkdtemp(prefix="m65-res-f-")
        try:
            self.assertEqual(evidence_out.resolve(None, f, "T.tsv"), os.path.join(f, "T.tsv"))
            self.assertEqual(evidence_out.resolve(s, f, "T.tsv"), os.path.join(f, "T.tsv"))
            with open(os.path.join(s, "T.tsv"), "w") as fh:
                fh.write("x")
            self.assertEqual(evidence_out.resolve(s, f, "T.tsv"), os.path.join(s, "T.tsv"))
            self.assertEqual(_listing(f), [])
        finally:
            shutil.rmtree(s, ignore_errors=True)
            shutil.rmtree(f, ignore_errors=True)

    def test_plant_4_out_dir_that_returns_the_filed_folder_reds_the_check(self):
        text = _read(LIB_FILE)
        text = _swap(text, '    path = tempfile.mkdtemp(prefix="awigos-evidence-%s-" % unit_name[:_MAX_PREFIX])\n',
                     '    path = os.path.join(%r, "planning", "evidence", unit_name)\n' % ROOT)
        tmp = tempfile.mkdtemp(prefix="m65-plant4-")
        try:
            mod = load_copy(text, tmp, "evidence_out_plant4")
            with self.assertRaises(AssertionError) as cm:
                check_library(mod)
            self.assertIn("planning/", str(cm.exception))
            self.assertFalse(os.path.exists(os.path.join(ROOT, "planning", "evidence", "C9-MAINT-65-PROBE-UNIT")),
                             "the plant must not have made a folder under planning/evidence")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class TestKeepSerial(unittest.TestCase):
    def test_unrebound_writes_nothing_under_the_filed_folder_and_writes_in_scratch(self):
        check_keep_serial_unrebound(p2a())

    def test_rebound_to_a_temp_folder_writes_there(self):
        check_keep_serial_rebound(p2a())

    def test_the_gate_off_switch_still_writes_nothing(self):
        m = p2a()
        saved = (m._SCRATCH, m._KEEP_SERIAL)
        try:
            m._SCRATCH, m._KEEP_SERIAL = None, False
            m._keep_serial("m65probe", "x")
            self.assertIsNone(m._SCRATCH, "with _KEEP_SERIAL False no scratch folder is made")
        finally:
            m._SCRATCH, m._KEEP_SERIAL = saved

    def test_plant_the_condition_inverted_reds_the_first(self):
        text = _swap(_read(P2A_FILE), _INVERT_FROM, _INVERT_TO)
        tmp = tempfile.mkdtemp(prefix="m65-plant5-")
        try:
            mod = load_copy(text, tmp, "p2a_plant_inverted")
            self.assertTrue(mod._FILED_EVID.startswith(tmp), "the copy's filed folder must be inside the temp tree")
            with self.assertRaises(AssertionError) as cm:
                check_keep_serial_unrebound(mod)
            self.assertIn("filed folder", str(cm.exception))
            with self.assertRaises(AssertionError):
                check_keep_serial_rebound(mod)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_the_unplanted_copy_passes_both(self):
        """The control of the plant above: the same copy mechanism with the text unchanged passes."""
        tmp = tempfile.mkdtemp(prefix="m65-plant5c-")
        try:
            mod = load_copy(_read(P2A_FILE), tmp, "p2a_plant_control")
            check_keep_serial_unrebound(mod)
            check_keep_serial_rebound(mod)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class TestResolver(unittest.TestCase):
    def test_resolve_input_is_filed_until_the_run_writes_then_scratch(self):
        m = p2a()
        saved = m._SCRATCH
        s = tempfile.mkdtemp(prefix="m65-resolver-")
        try:
            m._SCRATCH = None
            self.assertEqual(m.resolve_input("TABLE.tsv"), os.path.join(m._FILED_EVID, "TABLE.tsv"))
            m._SCRATCH = s
            self.assertEqual(m.resolve_input("TABLE.tsv"), os.path.join(m._FILED_EVID, "TABLE.tsv"), "a scratch folder without the file falls back to the filed one")
            with open(os.path.join(s, "TABLE.tsv"), "w") as fh:
                fh.write("id\n")
            self.assertEqual(m.resolve_input("TABLE.tsv"), os.path.join(s, "TABLE.tsv"))
        finally:
            m._SCRATCH = saved
            shutil.rmtree(s, ignore_errors=True)

    def test_write_cells_tsv_default_goes_to_scratch_and_is_read_back_from_it(self):
        m = p2a()
        saved = m._SCRATCH
        env = {k: v for k, v in os.environ.items() if k != evidence_out.ENV}
        scratch = None
        try:
            with mock.patch.dict(os.environ, env, clear=True):
                m._SCRATCH = None
                before = _listing(m._FILED_EVID)
                path = m.write_cells_tsv()
                scratch = m._SCRATCH
                self.assertEqual(os.path.dirname(path), scratch)
                self.assertEqual(_listing(m._FILED_EVID), before)
                self.assertEqual(len(m.read_cells_tsv()), len(m.CELLS))
                self.assertEqual(m.resolve_input("CELLS.tsv"), path)
        finally:
            m._SCRATCH = saved
            if scratch:
                shutil.rmtree(scratch, ignore_errors=True)


class TestTwoModules(unittest.TestCase):
    def _sites(self, fn):
        return write_sites(_read(fn))

    def test_both_modules_parse_and_name_the_library(self):
        for fn in (P2A_FILE, C7_FILE):
            text = _read(fn)
            ast.parse(text)
            self.assertIn("import evidence_out", text, fn)

    def test_no_write_site_of_the_two_names_evid_except_the_registered_rebound_one(self):
        for fn in (P2A_FILE, C7_FILE):
            for s in self._sites(fn):
                if s["under_evidence"]:
                    self.assertIn((fn, s["expr"]), REGISTER, "%s:%d writes %s under planning/evidence and is not registered" % (fn, s["line"], s["expr"]))
                    self.assertIn("rebound", REGISTER[(fn, s["expr"])][1], "%s:%d" % (fn, s["line"]))

    def test_every_write_site_of_the_two_names_the_scratch_folder_or_is_the_rebound_one(self):
        for fn in (P2A_FILE, C7_FILE):
            sites = self._sites(fn)
            self.assertTrue(sites, "%s has no write site: the census would be vacuous" % fn)
            for s in sites:
                joined = " ".join(s["chain"])
                self.assertTrue("scratch_dir()" in joined or (fn, s["expr"]) in REGISTER,
                                "%s:%d writes %s, which does not come from scratch_dir()" % (fn, s["line"], s["expr"]))

    def test_p2a_still_exposes_every_name_its_consumers_use(self):
        """The first edit of this unit dropped `_SSH` by a slip and test_c7_maint_body_boot_guard and two more modules caught it: the probe
        lands here. These are the names the other modules read off p2a (p2b, p3g0*, p3i, p3n, p3r, body_boot_guard) at the base commit."""
        m = p2a()
        for name in ("_SSH", "_WD", "RUNMOD", "_LEDGER_RESULT_RE", "_BOOTFACTS_RE", "_NSCOLL_RE", "EVID", "CELLS", "CELL_BY_ID", "_KEEP_SERIAL",
                     "_keep_serial", "_run_boot", "_run_boot_background", "_count_check", "write_cells_tsv", "read_cells_tsv", "_probe_img",
                     "_second_disk", "_third_disk", "_build", "_ssh", "_kill_pidfile", "_sha256", "_verdict", "_cell_qemu_tail",
                     "_wait_for_marker", "_monitor_send", "_probe_tree", "_guest_reachable", "tearDownModule"):
            self.assertTrue(hasattr(m, name), "test_c9_p2a_machine_shapes lost %s" % name)

    def test_the_two_modules_keep_EVID_as_the_filed_folder_for_reads(self):
        m = p2a()
        self.assertEqual(m._FILED_EVID, os.path.join(ROOT, "planning", "evidence", P2A_UNIT))
        self.assertEqual(m.CELLS_TSV, os.path.join(m._FILED_EVID, "CELLS.tsv"))
        self.assertEqual(m.TABLE_TSV, os.path.join(m._FILED_EVID, "TABLE.tsv"))
        self.assertIn('"%s"' % C7_UNIT, _read(C7_FILE))


class TestCensus(unittest.TestCase):
    def test_the_tree_is_green_against_the_register(self):
        self.assertEqual(census_problems(tree_sources(), REGISTER), [])

    def test_the_register_rows_carry_a_reason_and_a_cure(self):
        for key, row in REGISTER.items():
            self.assertEqual(len(row), 3, key)
            self.assertIsInstance(row[0], int)
            self.assertTrue(row[1].strip() and row[2].strip(), key)
        cured = [k for k, r in REGISTER.items() if r[2] == _CURE66]
        self.assertEqual(cured, [], "no row is owed to C9-MAINT-66 any more: its four modules (c8, ep30_k1, p3n, p3r) write to the scratch folder")

    def test_the_census_can_see_the_sites(self):
        """The reader finds the known sites on a tree it has not been told about: the control of every plant below."""
        found = collections.Counter()
        for fn, text in tree_sources().items():
            for s in write_sites(text):
                if s["under_evidence"]:
                    found[fn] += 1
        self.assertEqual(found["test_c9_p3m3_the_box_gives_the_disk_its_own_window.py"], 2)
        self.assertEqual(found["test_c9_p3k_the_box_presents_the_controller.py"], 1)
        # C9-MAINT-66 cured the four class A modules: the reader finds NO write under planning/evidence in any of them any more
        for fn in ("test_c8_every_act_carries_its_rule_set_digest.py", "test_ep30_k1.py", "test_c9_p3n_the_stick_matrix.py",
                   "test_c9_p3r_the_second_stick.py"):
            self.assertEqual(found[fn], 0, fn)

    def test_plant_1_a_write_with_EVID_added_to_a_copy_of_a_module_reds(self):
        for fn in (P2A_FILE, C7_FILE):
            srcs = tree_sources()
            srcs[fn] = srcs[fn] + '\n\ndef _plant():\n    with open(os.path.join(EVID, "x"), "w") as f:\n        f.write("x")\n'
            probs = census_problems(srcs, REGISTER)
            self.assertEqual(len(probs), 1, probs)
            self.assertIn("NEW WRITER", probs[0])
            self.assertIn(fn, probs[0])

    def test_plant_2_one_modules_write_reverted_to_EVID_reds(self):
        srcs = tree_sources()
        srcs[C7_FILE] = _swap(srcs[C7_FILE], 'os.path.join(scratch_dir(), "serial-%s.txt" % case)', 'os.path.join(EVID, "serial-%s.txt" % case)')
        probs = census_problems(srcs, REGISTER)
        self.assertEqual(len(probs), 1, probs)
        self.assertIn("NEW WRITER", probs[0])
        srcs = tree_sources()
        srcs[P2A_FILE] = _swap(srcs[P2A_FILE], 'os.path.join(scratch_dir(), "A2-count.txt")', 'os.path.join(EVID, "A2-count.txt")')
        probs = census_problems(srcs, REGISTER)
        self.assertEqual(len(probs), 1, probs)

    def test_plant_3_the_register_emptied_reds_on_the_class_C_site(self):
        probs = census_problems(tree_sources(), {})
        self.assertEqual(len(probs), sum(r[0] for r in REGISTER.values()), "every registered site is a NEW WRITER against an empty register")
        self.assertTrue(any("test_c9_maint23_the_sweep_driver_and_runner.py" in p and "TOLL" in p for p in probs), probs[:3])

    def test_plant_5_a_listed_site_that_disappears_reds(self):
        reg = dict(REGISTER)
        reg[("test_c9_p3k_the_box_presents_the_controller.py", 'os.path.join(EVID, "S-gone.txt")')] = (1, "x", "y")
        probs = census_problems(tree_sources(), reg)
        self.assertEqual(len(probs), 1, probs)
        self.assertIn("LISTED SITE GONE", probs[0])
        srcs = tree_sources()
        srcs["test_c9_p3l_the_stock_kernel_binds_the_driver.py"] = _swap(srcs["test_c9_p3l_the_stock_kernel_binds_the_driver.py"],
                                                                         'with open(os.path.join(EVID, "S-%s.txt" % tag), ', 'with open(os.path.join(tempfile.gettempdir(), "S-%s.txt" % tag), ')
        probs = census_problems(srcs, REGISTER)
        self.assertEqual(len(probs), 1, probs)
        self.assertIn("LISTED SITE GONE", probs[0])

    def test_designed_check_a_probe_open_on_EVID_reds_and_on_out_dir_passes(self):
        probe_evid = '\n\ndef _probe_helper():\n    with open(os.path.join(EVID, "probe.txt"), "w") as f:\n        f.write("p")\n'
        probe_out = probe_evid.replace("EVID", "scratch_dir()")
        srcs = tree_sources()
        srcs[P2A_FILE] = srcs[P2A_FILE] + probe_evid
        probs = census_problems(srcs, REGISTER)
        self.assertEqual(len(probs), 1, probs)
        self.assertIn("NEW WRITER", probs[0])
        srcs = tree_sources()
        srcs[P2A_FILE] = srcs[P2A_FILE] + probe_out
        self.assertEqual(census_problems(srcs, REGISTER), [])

    def test_this_module_is_itself_in_the_census_and_writes_nothing_under_evidence(self):
        me = os.path.basename(__file__)
        self.assertIn(me, tree_sources())
        for s in write_sites(tree_sources()[me]):
            self.assertFalse(s["under_evidence"], "%s:%d" % (me, s["line"]))


if __name__ == "__main__":
    unittest.main()
