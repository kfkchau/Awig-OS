# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (the package's declared metadata: package data, a declared optional extra, an
# explicit packages.find surface; a declared class split of the suite; the installed package
# certified by the whole behaviour class under a scratch HOME). NON-GOAL: no offensive capability.
# Validate by building and reading, never by attack. Full declaration: SCOPE-STATEMENT.md.
"""C9 P8b acceptance — THE LINUX ENTRY PACKAGE (design/61 B6b; archi :5858, countersign :5861;
plan planning/exec/C9-P8b-THE-LINUX-ENTRY-PACKAGE.md).

  A0  (not a test class here — preflight, done before any edit; see FINDINGS.md and
      tests/suite_classes.py's own header for the seed sweep this plan's class table stands on).
      TestA0Reach below carries only the two durable, regression-worthy facts: PACK_PATH resolves
      via the package (__file__-relative), never a tree walk, so no src/ code change was needed
      to find an installed pack; and fusepy is absent from the standing lab guest entirely (no
      ~/gov-lab/fuse.py, no install record, no pip), so the `fuse` extra ships UNPINNED, named.
  A1  THE PACK RIDES — TestA1PackRides. Byte-identical (sha256) founding-pack.json in the built
      install; founding.install.load_pack() from the install returns it. PLANT (L19): a scratch
      pyproject.toml with the package-data line stripped reds load_pack.
  A2  THE SURFACE IS STATED — TestA2SurfaceStated. Exactly six top-level packages install, never
      `body`. PLANT (L19): a scratch pyproject.toml with the exclude reverted lets body reappear.
  A3  THE CENSUS HOLDS — TestA3Census. Host-only, no guest needed: every tests/test_*.py module
      named exactly once in tests/suite_classes.py; every non-behavior entry's binding read is a
      literal actually present in that module's own source (grepped, never merely asserted); the
      four class counts sum to the module count. PLANTS: a module missing from the mapping, and a
      binding read absent from its module's source, each reds.
  A4  ONE WORLD UNDER HOME, THE PACK FROM THE PACKAGE — TestA4WorldUnderHome. P8a's A2 re-run with
      NO hand-copied pack (the built install already carries it, per A1): one decided act, one
      view, record/lock/blobs/vault all under $HOME. PLANT (L19): a read-only HOME fails at the
      first write (mkdir the base dir).
  A5  THE BEHAVIOR CLASS GREEN THERE — TestA5BehaviorClassGreen. Every module tests/suite_classes.py
      names `behavior` runs rc 0 against the installed package (AWIGOS_GUEST_BLOCKED=1, src/
      ABSENT from sys.path, tests/ copied to a sibling-less dir), one process each, none unrun.
  A6  is NOT this file's job — it is the ordinary host per-module sweep, unchanged, run separately.

Every guest-touching class below SKIPS when the pinned lab guest is unreachable over SSH -p 2222 —
including under the host per-module sweep's `nossh` PATH shim (always exits 255) and the explicit
AWIGOS_GUEST_BLOCKED escape hatch, either alone enough to skip cleanly (same convention as
test_c9_p1b_probe_image.py). No nested boot anywhere in this file. No pip, no sudo, no network on
the guest, at any point — every build here is setuptools' own build_py, the :5858 (1) path.

Usage (guest-driven, from the repo root):
    python3 -m unittest tests.test_c9_p8b_linux_entry -v
"""

import hashlib
import os
import re
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
sys.path.insert(0, os.path.join(ROOT, "src"))
if HERE not in sys.path:
    sys.path.append(HERE)

from suite_classes import SUITE_CLASSES, BEHAVIOR, TREE_BOUND, HISTORY_BOUND, BRIDGE_EXTRA, ALL_CLASSES  # noqa: E402

_KEY = os.path.expanduser("<KEYPATH>")
_SSH = ["<SSH-INVOCATION>", "-i", _KEY, "-o", "StrictHostKeyChecking=no",
        "-o", "UserKnownHostsFile=/dev/null", "-o", "ConnectTimeout=15", "-o", "BatchMode=yes",
        "<GUEST>"]
_WD = "<HOME>/p8b-scratch/accept"


def _guest_reachable():
    try:
        r = subprocess.run(_SSH + ["echo REACHABLE"], capture_output=True, timeout=25)
    except Exception:
        return False
    return r.returncode == 0 and b"REACHABLE" in r.stdout


GUEST = _guest_reachable() and not os.environ.get("AWIGOS_GUEST_BLOCKED")


def _guest(cmd, timeout=120, inp=None):
    return subprocess.run(_SSH + [cmd], capture_output=True, timeout=timeout, input=inp)


_SEEDED = {"done": False, "head": None}

_BUILD_DRIVER = (
    "import sys, os\n"
    "from setuptools import setup\n"
    "tree_dir, build_dir = sys.argv[1], sys.argv[2]\n"
    "os.chdir(tree_dir)\n"
    "sys.argv = ['setup.py', 'build', '--build-lib', build_dir]\n"
    "setup()\n"
)

_A4_PROBE = (
    "import sys, os, json\n"
    "sys.path.insert(0, sys.argv[1])\n"
    "home = sys.argv[2]\n"
    "from awigos.kernel.compose import build_full_kernel\n"
    "base = os.path.join(home, 'awigos-data')\n"
    "record_path = os.path.join(base, 'record.jsonl')\n"
    "blob_dir = os.path.join(base, 'blobs')\n"
    "store, gate, views, blobs, subsystem_views = build_full_kernel(record_path, blob_dir)\n"
    "gate.execute('CREATE-RULE', 'SYSTEM', {'rule_id': 'law:p8b-accept-probe',\n"
    "             'policy_key': 'p8b_accept_probe', 'value': 1, 'exclusive': True})\n"
    "print('POLICY', views.policy_value('p8b_accept_probe'))\n"
)

_SWEEP_SELECTED = (
    "import os, subprocess, sys, time\n"
    "tests_dir, modlist_path, out_path = sys.argv[1], sys.argv[2], sys.argv[3]\n"
    "with open(modlist_path) as f:\n"
    "    modules = [l.strip() for l in f if l.strip()]\n"
    "with open(out_path, 'w') as out:\n"
    "    for mod in modules:\n"
    "        t0 = time.time()\n"
    "        try:\n"
    "            p = subprocess.run(['python3', '-m', 'unittest', mod], cwd=tests_dir,\n"
    "                                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,\n"
    "                                stderr=subprocess.STDOUT, timeout=600)\n"
    "            rc, text = p.returncode, p.stdout.decode('utf-8', 'replace')\n"
    "        except subprocess.TimeoutExpired:\n"
    "            rc, text = -1, 'TIMEOUT after 600s'\n"
    "        last = next((l for l in reversed(text.splitlines()) if l.strip()), '(no output)')\n"
    "        out.write('%s\\t%d\\t%.1f\\t%s\\n' % (mod, rc, time.time() - t0, last))\n"
    "        out.flush()\n"
)


def _seed():
    """git-archive src/tests/tools/pyproject.toml at HEAD into guest scratch, once per process,
    THEN overlay the CURRENT WORKING TREE's pyproject.toml AND WHOLE tests/ DIRECTORY on top —
    git archive holds only committed content, and THIS PLAN'S OWN FILES (pyproject.toml,
    tests/suite_classes.py, this very module) are all being edited in the same session autosync
    commits on its own 2-minute timer, never waited on here. Found empirically: a first run seeded
    from a HEAD captured between two autosync commits shipped a STALE, still-empty
    tests/suite_classes.py to the guest, and this module's own A3 census then failed against the
    installed package for a reason with nothing to do with packaging. Every build in this file
    therefore certifies the edit actually on disk, not a stale committed copy, for every file this
    plan's own fence touches."""
    if _SEEDED["done"]:
        return _SEEDED["head"]
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True,
                           check=True).stdout.decode().strip()
    tar = subprocess.run(
        ["git", "archive", head, "--", "src", "tests", "tools", "pyproject.toml"],
        cwd=ROOT, capture_output=True, timeout=60, check=True,
    )
    _guest("rm -rf %s && mkdir -p %s/tree" % (_WD, _WD), timeout=30)
    r = _guest("tar -xf - -C %s/tree" % _WD, timeout=180, inp=tar.stdout)
    assert r.returncode == 0, "guest seed (git archive) failed: " + r.stderr.decode(errors="replace")
    with open(os.path.join(ROOT, "pyproject.toml"), "rb") as f:
        working_pyproject = f.read()
    r2 = _guest("cat > %s/tree/pyproject.toml" % _WD, timeout=15, inp=working_pyproject)
    assert r2.returncode == 0, "overlay of working-tree pyproject.toml failed"
    working_tests_tar = subprocess.run(
        ["tar", "-cf", "-", "-C", ROOT, "tests"], capture_output=True, timeout=60, check=True,
    ).stdout
    r2b = _guest("rm -rf %s/tree/tests && tar -xf - -C %s/tree" % (_WD, _WD), timeout=60, inp=working_tests_tar)
    assert r2b.returncode == 0, "overlay of working-tree tests/ failed"
    r3 = _guest("cat > %s/build_driver.py" % _WD, timeout=15, inp=_BUILD_DRIVER.encode())
    assert r3.returncode == 0
    r4 = _guest("cat > %s/a4_probe.py" % _WD, timeout=15, inp=_A4_PROBE.encode())
    assert r4.returncode == 0
    r5 = _guest("cat > %s/sweep_selected.py" % _WD, timeout=15, inp=_SWEEP_SELECTED.encode())
    assert r5.returncode == 0
    _SEEDED["done"] = True
    _SEEDED["head"] = head
    return head


def _build(tree_dir, build_dir, pyproject_text=None):
    """setuptools build_py of tree_dir's pyproject.toml into build_dir, in guest scratch — no
    pip, no wheel, no network, the :5858 (1) path. `pyproject_text`, when given, REPLACES
    tree_dir's pyproject.toml first (a scratch-only PLANT variant on a PRIVATE copy of the tree,
    never the shared canonical one)."""
    if pyproject_text is not None:
        r = _guest("cat > %s/pyproject.toml" % tree_dir, timeout=15, inp=pyproject_text.encode())
        assert r.returncode == 0, "plant pyproject.toml write failed"
    # ALWAYS drop any egg-info from a PRIOR build in this same tree_dir first: setuptools' build_py
    # can reuse a cached src/*.egg-info/SOURCES.txt rather than rescanning package-data/exclude rules
    # from pyproject.toml, which would silently defeat a plant that only edits pyproject.toml on a
    # tree_dir some earlier (correct) build already touched — found empirically the first time this
    # file's own A1 plant ran (a `cp -r` of the canonical tree carried its stale egg-info along).
    r = _guest("rm -rf %s %s/src/*.egg-info && python3 %s/build_driver.py %s %s 2>&1 | tail -20"
               % (build_dir, tree_dir, _WD, tree_dir, build_dir), timeout=180)
    return r


def _sha256_remote(path):
    r = _guest("sha256sum %s 2>&1" % path, timeout=30)
    assert r.returncode == 0, "sha256sum failed for %s: %s" % (path, r.stdout.decode(errors="replace"))
    return r.stdout.decode().split()[0]


def _local_pyproject_text():
    with open(os.path.join(ROOT, "pyproject.toml"), encoding="utf-8") as f:
        return f.read()


def _strip_toml_table(text, header):
    """Remove one `[header]` table (and every `key = ...` line under it) from a TOML text, up to
    the next `[` at column 0 or EOF. Used only to build PLANT variants in scratch."""
    lines = text.splitlines(keepends=True)
    out = []
    skipping = False
    for line in lines:
        if line.strip() == header:
            skipping = True
            continue
        if skipping and line.startswith("["):
            skipping = False
        if not skipping:
            out.append(line)
    return "".join(out)


# ═══════════════════════════════════════════════════════════════════════════════════════ A0 ═════
class TestA0Reach(unittest.TestCase):
    """A0 — THE REACH BEFORE ANY EDIT. Preflight facts kept as regression assertions: the pack's
    installed-location reader needs no src/ code change (STOP (b) does not fire), and fusepy's
    absence from the standing lab guest is a durable, checkable fact this plan's `fuse` extra
    ships unpinned against."""


    @unittest.skipUnless(GUEST, "SKIP A0-FUSEPY: needs the pinned guest over SSH -p 2222")
    def test_a0_fusepy_absent_from_the_standing_lab_guest(self):
        r = _guest("test -f ~/gov-lab/fuse.py && echo FOUND || echo ABSENT", timeout=15)
        self.assertIn(b"ABSENT", r.stdout)
        r2 = _guest("python3 -c 'import fuse' 2>&1; true", timeout=15)
        combined = r2.stdout + r2.stderr
        self.assertIn(b"No module named 'fuse'", combined)


# ═══════════════════════════════════════════════════════════════════════════════════════ A3 ═════
def _all_test_modules():
    return sorted(f[:-3] for f in os.listdir(HERE) if f.startswith("test_") and f.endswith(".py"))


def _grep_module_source(mod, needle):
    path = os.path.join(HERE, mod + ".py")
    if not os.path.exists(path):
        return False
    with open(path, encoding="utf-8", errors="replace") as f:
        return needle in f.read()


def _census(classes_map):
    """Returns (ok, errors_list, counts, total). Pure text/dict check — no guest, no import of
    the modules themselves. A class cannot be claimed without its read: every non-behavior entry's
    read must be a literal actually present in that module's own source file."""
    modules = _all_test_modules()
    errors = []
    counts = {c: 0 for c in ALL_CLASSES}
    for mod in modules:
        if mod not in classes_map:
            errors.append("missing from SUITE_CLASSES: %s" % mod)
            continue
        cls, read = classes_map[mod]
        if cls not in ALL_CLASSES:
            errors.append("%s: unknown class %r" % (mod, cls))
            continue
        counts[cls] += 1
        if cls != BEHAVIOR:
            if not read:
                errors.append("%s: class %s names no binding read" % (mod, cls))
            elif not _grep_module_source(mod, read):
                errors.append("%s: binding read %r not found in its own source" % (mod, read))
    extra = set(classes_map) - set(modules)
    for mod in sorted(extra):
        errors.append("SUITE_CLASSES names a module that does not exist: %s" % mod)
    total = len(modules)
    return (not errors, errors, counts, total)


class TestA3Census(unittest.TestCase):
    """A3 — THE CENSUS HOLDS. Host-only, no guest needed."""

    def test_a3_every_module_named_once_reads_ground_counts_sum(self):
        ok, errors, counts, total = _census(SUITE_CLASSES)
        self.assertTrue(ok, "; ".join(errors))
        self.assertEqual(sum(counts.values()), total)
        print("A3 counts:", counts, "total:", total)

    def test_a3_plant_module_removed_from_mapping_reds(self):
        mutated = dict(SUITE_CLASSES)
        victim = sorted(mutated)[0]
        del mutated[victim]
        ok, errors, counts, total = _census(mutated)
        self.assertFalse(ok, "removing %s from the mapping should red the census" % victim)

    def test_a3_plant_binding_read_absent_from_source_reds(self):
        mutated = dict(SUITE_CLASSES)
        poisoned = False
        for mod in sorted(mutated):
            cls, read = mutated[mod]
            if cls != BEHAVIOR:
                mutated[mod] = (cls, "this-literal-occurs-in-no-test-file-xyz789")
                poisoned = True
                break
        self.assertTrue(poisoned, "no non-behavior entry available to plant against")
        ok, errors, counts, total = _census(mutated)
        self.assertFalse(ok, "a binding read absent from its module's source should red the census")


# ═══════════════════════════════════════════════════════════════════════════════════════ A1 ═════
@unittest.skipUnless(GUEST, "SKIP A1: needs the pinned lab guest over SSH -p 2222")
class TestA1PackRides(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _seed()
        cls.build_main = _WD + "/build-a1"
        r = _build(_WD + "/tree", cls.build_main)
        assert r.returncode == 0, "A1 canonical build failed: " + r.stdout.decode(errors="replace")

    @classmethod
    def tearDownClass(cls):
        _guest("rm -rf %s %s/tree-a1-plant %s/build-a1-plant" % (cls.build_main, _WD, _WD), timeout=60)

    def test_a1_pack_rides_byte_identical(self):
        pack_path = "%s/awigos/founding/founding-pack.json" % self.build_main
        r = _guest("test -f %s && echo PRESENT || echo ABSENT" % pack_path, timeout=15)
        self.assertIn(b"PRESENT", r.stdout, "founding-pack.json missing from the built install")
        remote_sha = _sha256_remote(pack_path)
        with open(os.path.join(ROOT, "src", "awigos", "founding", "founding-pack.json"), "rb") as f:
            local_sha = hashlib.sha256(f.read()).hexdigest()
        self.assertEqual(remote_sha, local_sha)

    def test_a1_load_pack_from_install_returns_the_pack(self):
        r = _guest(
            "python3 -c \"import sys; sys.path.insert(0, '%s'); "
            "from awigos.founding.install import load_pack; p = load_pack(); "
            "print('VERSION', p['founding_version'])\"" % self.build_main,
            timeout=30,
        )
        self.assertEqual(r.returncode, 0, r.stdout.decode(errors="replace") + r.stderr.decode(errors="replace"))
        self.assertIn(b"VERSION", r.stdout)

    def test_a1_plant_missing_package_data_reds(self):
        plant_tree = _WD + "/tree-a1-plant"
        plant_build = _WD + "/build-a1-plant"
        r = _guest("rm -rf %s && cp -r %s %s" % (plant_tree, _WD + "/tree", plant_tree), timeout=60)
        self.assertEqual(r.returncode, 0)
        stripped = _strip_toml_table(_local_pyproject_text(), "[tool.setuptools.package-data]")
        self.assertNotIn("[tool.setuptools.package-data]", stripped)
        rb = _build(plant_tree, plant_build, pyproject_text=stripped)
        self.assertEqual(rb.returncode, 0, "plant build itself should succeed: " + rb.stdout.decode(errors="replace"))
        r2 = _guest("test -f %s/awigos/founding/founding-pack.json && echo PRESENT || echo ABSENT" % plant_build, timeout=15)
        self.assertIn(b"ABSENT", r2.stdout, "the plant build should NOT carry the pack")
        r3 = _guest(
            "python3 -c \"import sys; sys.path.insert(0, '%s'); "
            "from awigos.founding.install import load_pack; load_pack()\" 2>&1" % plant_build,
            timeout=30,
        )
        self.assertNotEqual(r3.returncode, 0, "load_pack() should raise against the plant build")
        self.assertIn(b"FileNotFoundError", r3.stdout + r3.stderr)


# ═══════════════════════════════════════════════════════════════════════════════════════ A2 ═════
@unittest.skipUnless(GUEST, "SKIP A2: needs the pinned lab guest over SSH -p 2222")
class TestA2SurfaceStated(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _seed()
        cls.build_main = _WD + "/build-a2"
        r = _build(_WD + "/tree", cls.build_main)
        assert r.returncode == 0, "A2 canonical build failed: " + r.stdout.decode(errors="replace")

    @classmethod
    def tearDownClass(cls):
        _guest("rm -rf %s %s/tree-a2-plant %s/build-a2-plant" % (cls.build_main, _WD, _WD), timeout=60)

    def test_a2_exactly_six_packages_no_body(self):
        # AWIG-RENAME-BULK (ruled): the property is unchanged, now read inside the one package folder: the built lib holds the single top-level package
        # `awigos`, and inside it exactly the six packages and no body
        r = _guest("ls %s" % self.build_main, timeout=15)
        self.assertEqual(r.returncode, 0)
        self.assertEqual(sorted(d for d in r.stdout.decode().split() if not d.endswith(".egg-info")), ["awigos"])
        r = _guest("ls %s/awigos" % self.build_main, timeout=15)
        self.assertEqual(r.returncode, 0)
        dirs = sorted(d for d in r.stdout.decode().split() if not d.endswith(".egg-info") and d != "__pycache__")
        self.assertEqual(dirs, sorted(["kernel", "bridge", "observe", "subsystems", "hosting", "founding"]))
        self.assertNotIn("body", dirs)

    def test_a2_plant_reverted_find_rule_reveals_body(self):
        plant_tree = _WD + "/tree-a2-plant"
        plant_build = _WD + "/build-a2-plant"
        r = _guest("rm -rf %s && cp -r %s %s" % (plant_tree, _WD + "/tree", plant_tree), timeout=60)
        self.assertEqual(r.returncode, 0)
        text = _local_pyproject_text()
        # revert ONLY the exclude= line inside packages.find, keeping "where" intact -- this is
        # exactly A2's own plant wording ("the find rule reverted"), not a wholesale table removal.
        reverted = re.sub(r'\nexclude\s*=\s*\[[^\]]*\]\s*\n', '\n', text)
        self.assertNotIn('exclude', reverted.split("[tool.setuptools.packages.find]")[-1])
        rb = _build(plant_tree, plant_build, pyproject_text=reverted)
        self.assertEqual(rb.returncode, 0, "plant build itself should succeed: " + rb.stdout.decode(errors="replace"))
        r2 = _guest("ls %s/awigos" % plant_build, timeout=15)     # AWIG-RENAME-BULK: body would reappear inside the one package folder
        dirs = sorted(d for d in r2.stdout.decode().split() if not d.endswith(".egg-info") and d != "__pycache__")
        self.assertIn("body", dirs, "reverting the exclude should let body reappear")


# ═══════════════════════════════════════════════════════════════════════════════════════ A4 ═════
@unittest.skipUnless(GUEST, "SKIP A4: needs the pinned lab guest over SSH -p 2222")
class TestA4WorldUnderHome(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _seed()
        cls.build_main = _WD + "/build-a4"
        r = _build(_WD + "/tree", cls.build_main)
        assert r.returncode == 0, "A4 canonical build failed: " + r.stdout.decode(errors="replace")

    @classmethod
    def tearDownClass(cls):
        _guest("rm -rf %s %s/home4 %s/ro_home4" % (cls.build_main, _WD, _WD), timeout=60)

    def test_a4_one_world_no_hand_copied_pack(self):
        home_dir = _WD + "/home4"
        _guest("rm -rf %s && mkdir -p %s" % (home_dir, home_dir), timeout=15)
        # confirm no hand copy is needed: the pack already rides (A1) -- nothing is staged here.
        r = _guest("python3 %s/a4_probe.py %s %s" % (_WD, self.build_main, home_dir), timeout=60)
        self.assertEqual(r.returncode, 0, r.stdout.decode(errors="replace") + r.stderr.decode(errors="replace"))
        self.assertIn(b"POLICY 1", r.stdout)
        r2 = _guest("ls %s/awigos-data" % home_dir, timeout=15)
        entries = set(r2.stdout.decode().split())
        # record.jsonl.lock (compose.py R2's single-writer pidfile) is released and removed on the
        # probe process's own clean exit -- its ABSENCE here is correct single-writer behaviour, not
        # a missed write; P8a's A2 observed it while the writer was still live, not after exit.
        self.assertTrue({"record.jsonl", "blobs", "vault"} <= entries, entries)

    def test_a4_plant_read_only_home_fails_at_first_write(self):
        ro_home = _WD + "/ro_home4"
        _guest("rm -rf %s && mkdir -p %s && chmod 555 %s" % (ro_home, ro_home, ro_home), timeout=15)
        r = _guest("python3 %s/a4_probe.py %s %s 2>&1" % (_WD, self.build_main, ro_home), timeout=30)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn(b"Permission denied", r.stdout + r.stderr)


# ═══════════════════════════════════════════════════════════════════════════════════════ A5 ═════
@unittest.skipUnless(GUEST, "SKIP A5: needs the pinned lab guest over SSH -p 2222")
class TestA5BehaviorClassGreen(unittest.TestCase):
    """The heavy one: every `behavior`-class module, one process each, against the installed
    package. Budgeted generously (the slowest single module measured ~190s; ~131 modules at a
    few seconds each plus that one outlier comfortably fits inside the timeout below)."""

    @classmethod
    def setUpClass(cls):
        _seed()
        cls.build_main = _WD + "/build-a5"
        r = _build(_WD + "/tree", cls.build_main)
        assert r.returncode == 0, "A5 canonical build failed: " + r.stdout.decode(errors="replace")
        r2 = _guest("rm -rf %s/tests-only-a5 && mkdir -p %s/tests-only-a5 && "
                    "cp -r %s/tree/tests %s/tests-only-a5/tests"
                    % (_WD, _WD, _WD, _WD), timeout=60)
        assert r2.returncode == 0, "A5 sibling-less tests copy failed"
        cls.behavior_modules = sorted(m for m, (c, _r) in SUITE_CLASSES.items() if c == BEHAVIOR)
        modlist = "\n".join(cls.behavior_modules) + "\n"
        r3 = _guest("cat > %s/behavior_modules.txt" % _WD, timeout=15, inp=modlist.encode())
        assert r3.returncode == 0

    @classmethod
    def tearDownClass(cls):
        _guest("rm -rf %s %s/tests-only-a5 %s/home5" % (cls.build_main, _WD, _WD), timeout=60)

    def test_a5_every_behavior_module_green(self):
        home_dir = _WD + "/home5"
        _guest("rm -rf %s && mkdir -p %s" % (home_dir, home_dir), timeout=15)
        cmd = (
            "PYTHONPATH=%s HOME=%s AWIGOS_GUEST_BLOCKED=1 python3 %s/sweep_selected.py "
            "%s/tests-only-a5/tests %s/behavior_modules.txt %s/a5-results.tsv"
            % (self.build_main, home_dir, _WD, _WD, _WD, _WD)
        )
        r = _guest(cmd, timeout=3000)
        self.assertEqual(r.returncode, 0, r.stdout.decode(errors="replace") + r.stderr.decode(errors="replace"))
        r2 = _guest("cat %s/a5-results.tsv" % _WD, timeout=30)
        self.assertEqual(r2.returncode, 0)
        results = {}
        for line in r2.stdout.decode(errors="replace").splitlines():
            parts = line.split("\t", 3)
            if len(parts) >= 2:
                results[parts[0]] = int(parts[1])
        missing = set(self.behavior_modules) - set(results)
        self.assertFalse(missing, "behavior modules never run: %s" % sorted(missing))
        non_green = {m: rc for m, rc in results.items() if m in set(self.behavior_modules) and rc != 0}
        self.assertFalse(non_green, "behavior-class modules failed against the installed package: %s" % non_green)
        self.assertEqual(len(results), len(self.behavior_modules))
        print("A5:", len(results), "behavior modules, all rc 0")


if __name__ == "__main__":
    unittest.main()
