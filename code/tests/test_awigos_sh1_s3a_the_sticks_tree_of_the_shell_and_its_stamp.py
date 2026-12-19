# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture and boot-media vocabulary (one build command makes the stick image from a clean commit; its option --shell
# carries the shell's declared files, its kept copy and its texts in the stick's tree in place of src and tests, plus one stamp that holds the source commit and nothing else, so the tree's digest
# covers it; two builds of one commit with the pinned segment are one image; without the option the image is today's). Builds in the pinned lab guest; no boot, no block device, no real stick.
# NON-GOAL: no offensive capability. Validate by building and reading. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SH1 S3A acceptance: THE STICK's TREE OF THE SHELL AND ITS STAMP BY THE ONE COMMAND
(planning/exec/AWIG-SH1-S3A-THE-STICKS-TREE-OF-THE-SHELL-AND-ITS-STAMP-BY-THE-ONE-COMMAND-V1.md; mtr :10935, archi :10936).

HOST HALF (runs everywhere, no guest):
  TestTheOptionAndItsShape      the one option, the list and the stamp's path named once, no clock word and no hash in the stamp's code, the old lines of the command all stand but the three the
                                option wraps, the old step 3 stands whole on the road without the option, no new line ends in a guard tag, the option's own refusals of arguments.
  TestTheTreeOnTheHost          the command's own tree code (cut out of tools/probe/make-stick.sh, run by the host's python over the commit's own files) writes a module whose entries are the list over the
                                commit and the stamp, each entry the commit's own blob, no entry under src/, tests/, experiment/shell/tests/ or experiment/shell/make/, the run name of length 0; two builds are
                                equal; the check can fail (a mutant list that adds a test file, a mutant stamp that carries the clock, a changed byte, a changed message).
  TestSuiteEntry                tests/suite_classes.py names this module once, tree-bound.
GUEST HALF (guest-gated, the guest's one lock held for each class's run; each build runs inside the lab guest; NOTHING BOOTS):
  TestKeptToday                 the old and the new command give one image with no option and with --box alone; a mutant that takes the --shell road with no option reds it (plant 5).
  TestTwoBuildsAndReadBack      run 0 cuts, run 1 pins: one image; the read-back of run 1's image kept in the guest work folder (the P5I form: one loop, a read-only mount); plants 1, 2, 4 and 6.
  TestTheClockPlant             a mutant stamp that carries the clock: its two builds of one commit differ (plant 3).
"""
import functools
import hashlib
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib

K27_WORDS = " · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md"      # AWIG-SH1-K27: the words at the end of a provenance line; a base compare takes them out of the NOW side, nothing else
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
for _p in (os.path.join(ROOT, "src"), HERE):
    if _p not in sys.path:
        sys.path.append(_p)
import test_c9_p2i_owners_first_boot as p2i          # noqa: E402  the helpers of the command's own acceptance: the plant commit, the guard-less copy, the guest lock, the refusal check
from awigos.body import mkdisk                      # noqa: E402  the public writer of the tree module: its tags and its path limit

MAKE_STICK = os.path.join(ROOT, "tools", "probe", "make-stick.sh")
BASE_FOR_COMMAND = "fdeb71c4b3e08d890fe8b337f7427f014197a97a"       # the commit this part started from: its tools/probe/make-stick.sh is "the old" of every old-and-new compare
GSCRATCH = "<HOME>/s3a-scratch"
STAMP = "STICK-STAMP"
SEED_ROOTS = ("experiment/shell", "tools/constitution", "tools/refound", "experiment/base", "experiment/kit", "experiment/calc", "experiment/tower", "experiment/bookings", "experiment/clock", "experiment/notes",
              "experiment/counter", "experiment/tasks", "experiment/snake", "experiment/stones", "experiment/layers")
TEN_FOLDERS = ("base", "kit", "calc", "tower", "bookings", "clock", "notes", "counter", "tasks", "stones", "layers")      # AWIG-SH1-K29: the folders of the ten (Snake apart) and their base and kit: each carries its .py and .tsv files
SNAKE_FILES = ("experiment/snake/game.py", "experiment/snake/readings.py", "experiment/snake/typed.py", "experiment/snake/MEANINGS.tsv")      # Snake: never play.py (its screen), a run, a plan or a test
NOT_CARRIED = ("src/", "tests/", "experiment/shell/tests/", "experiment/shell/make/")
# the design's list, typed here once as the test's own input (the command names it once; the check reads the commit, never the command's list)
TOOLS_FILES = ("tools/constitution/__init__.py", "tools/constitution/write_acts.py", "tools/constitution/copy_reader.py", "tools/constitution/scenarios.py", "tools/constitution/loop.py", "tools/constitution/words.py",
               "tools/constitution/region_query.py", "tools/constitution/region_store.py", "tools/constitution/vocab_world.py", "tools/constitution/row_check.py", "tools/constitution/reader.py",
               "tools/constitution/declared_in_record.py", "tools/constitution/one_writer.py", "tools/constitution/grant_rows.py", "tools/refound/line_form.py", "tools/refound/time_codec.py")          # RE-CUT ON PURPOSE by SW6E-CO: the one writer imports grant_rows (a created operation's grants), so the shell's tree carries it
# AWIG-SW6E PART STICK-LIST: the stick's tree holds the repository files that the live reading (tools/constitution/live_reading.py) loads, and the test READS them from the files, never typing a count: the closure of the
# files that the start modules name (an import, an import_module of a tools name, or a loader that takes a file of its own folder by its name), walked over the source text.
LIVE_READING_START = ("tools/constitution/live_reading.py",)


@functools.lru_cache(maxsize=None)
def live_reading_closure(root=None):
    """-> the sorted repository paths (tools/...py) that the live reading loads: the start module and every file its source names by import, by import_module("tools...") or by a loader (spec_from_file_location / _load) of a file in
    its own folder, walked until no new file appears. The standard library is the interpreter's own and is not returned."""
    import ast
    root = root or ROOT
    seen, todo = set(), list(LIVE_READING_START)

    def resolve(mod, here):
        rel = mod.replace(".", "/")
        for c in (rel + ".py", rel + "/__init__.py"):
            if c.startswith("tools/") and os.path.isfile(os.path.join(root, c)):
                return c
        return None

    while todo:
        f = todo.pop()
        if f in seen:
            continue
        seen.add(f)
        src = _read(os.path.join(root, f))
        here = os.path.dirname(f)
        pkg = here.replace("/", ".")
        mods = []
        for n in ast.walk(ast.parse(src)):
            if isinstance(n, ast.Import):
                mods += [a.name for a in n.names]
            elif isinstance(n, ast.ImportFrom):
                base = (pkg if n.level else "") + ("." if n.level and n.module else "") + (n.module or "") if n.level else (n.module or "")
                mods += [base] + [base + "." + a.name for a in n.names]
            elif isinstance(n, ast.Call) and getattr(n.func, "attr", getattr(n.func, "id", "")) == "import_module" and n.args and isinstance(n.args[0], ast.Constant) and isinstance(n.args[0].value, str):
                mods.append(n.args[0].value)
        for ln in src.split("\n"):
            if "spec_from_file_location(" in ln or "_load(" in ln:
                for nm in re.findall(r'"([A-Za-z0-9_]+\.py)"', ln):
                    if os.path.isfile(os.path.join(root, here, nm)):
                        mods.append(pkg + "." + nm[:-3])
        for m in mods:
            r = resolve(m, here)
            if r and r not in seen:
                todo.append(r)
    return sorted(seen)


GUARD_TAG = "# " + "GUARD:"          # written in two pieces: this file is no line of the command and holds no tag of its own


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def _git(*args, data=None, env=None):
    return subprocess.run(["git", "-C", ROOT] + list(args), input=data, capture_output=True, check=True, env=env).stdout


def _head():
    return _git("rev-parse", "HEAD").decode().strip()


def _base_text():
    r = subprocess.run(["git", "-C", ROOT, "show", "%s:tools/probe/make-stick.sh" % BASE_FOR_COMMAND], capture_output=True)
    return r.stdout.decode() if r.returncode == 0 else None


def cut_out(ms):
    """-> (the list string, the tree code) cut out of the command's text: the one list and the one python run, exactly as the command sends them to the guest."""
    lst = re.search(r'^SHELL_TREE_LIST="(.*?)"\n', ms, re.S | re.M)
    code = re.search(r"SHELL_TREE_PY='(.*?)'\n\s+\"\$\{SSH", ms, re.S)
    assert lst and code, "the command holds no list or no tree code"
    return lst.group(1).replace("\\\n", ""), code.group(1) + "\n"


def store_pair():
    """-> (the store file's path in the tree, the store folder): the command's two constants, read from its text (AWIG-SW6-T3: the tree gains this ONE file, built by the tree code and never a tracked file); this module types neither."""
    ms = _read(MAKE_STICK)
    return re.search(r'^SHELL_STORE_PATH="([^"]+)"', ms, re.M).group(1), re.search(r'^SHELL_STORE_FOLDER="([^"]+)"', ms, re.M).group(1)


def blob_id(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def tracked_at(commit):
    """-> {path: git blob id} of every file of the commit."""
    out = {}
    for ln in _git("ls-tree", "-r", "-z", commit).decode().split("\0"):
        if ln:
            meta, path = ln.split("\t", 1)
            out[path] = meta.split()[2]
    return out


def shell_list_files():
    """the single files of experiment/shell that the command's list names (read from the list's own text, never a typed count or path: the start, and the two modules of the Master Record side that the stick's
    start loads, joined it at AWIG-SW6E PART ST-1). A name that ends in / or holds * is not a single file; a name under a part the shell does not carry is not returned (the check below reds on it)."""
    m = re.search(r'^SHELL_TREE_LIST="(.*?)"\n', _read(MAKE_STICK), re.S | re.M)
    assert m, "SHELL_TREE_LIST not found in make-stick.sh"
    return sorted(n for n in m.group(1).replace("\\\n", " ").split()
                  if n.startswith("experiment/shell/") and n.endswith(".py") and "*" not in n and not n.startswith(NOT_CARRIED))


def expected_paths(tracked):
    """THE LIST OVER THE COMMIT, by the design's own words, and the shell's own single files read from the list's experiment/shell lines."""
    out = set()
    shell_own = set(shell_list_files())
    for p in tracked:
        if p in ("experiment/shell/shell.py", "experiment/shell/writer.py") or p in shell_own or p in TOOLS_FILES or p in live_reading_closure():
            out.add(p)
        elif re.fullmatch(r"experiment/shell/shell_[^/]*\.py", p):
            out.add(p)
        elif p.startswith(("experiment/shell/copy/", "experiment/shell/texts/")):
            out.add(p)
        elif re.fullmatch(r"experiment/(%s)/[^/]*\.(py|tsv)" % "|".join(TEN_FOLDERS), p) or p in SNAKE_FILES:
            out.add(p)
    return out


def parse_module(blob):
    """-> (entries {path: bytes}, the entry paths in file order, the run name's length): the tree module read by the GOVPROB1 and GOVTREE1 forms of src/awigos/body/mkdisk.py."""
    assert blob[:8] == mkdisk.PROBETREE_MAGIC, "not a probe tree module"
    _ver, alen, rlen = struct.unpack("<III", blob[8:20])
    arc = blob[512:512 + alen]
    assert arc[:8] == mkdisk.TREE_MAGIC, "not a tree archive"
    _v, count, _total = struct.unpack("<III", arc[8:20])
    entries, order = {}, []
    for i in range(count):
        o = 512 + i * mkdisk.TREE_ENTRY_SIZE
        path = arc[o:o + mkdisk.TREE_PATH_MAX].rstrip(b"\0").decode("ascii")
        off, ln, crc = struct.unpack("<III", arc[o + mkdisk.TREE_PATH_MAX:o + mkdisk.TREE_ENTRY_SIZE])
        data = arc[off:off + ln]
        assert zlib.crc32(data) & 0xFFFFFFFF == crc, "crc of %s" % path
        entries[path] = data
        order.append(path)
    return entries, order, rlen


def carried_blobs(commit):
    """(BUILD 1B-2) -> {path in the stick's tree: blob id} of the made copy of the commit's seed: the tree keeps no copy, texts or programs, the maker carries them in from the one place."""
    if ROOT not in sys.path:
        sys.path.insert(0, ROOT)
    from tools.probe import stick_copy
    carry = os.path.join(stick_copy.find(commit), "carry")
    out = {}
    for rel, h in stick_copy.carried_entries(carry):
        with open(os.path.join(carry, rel), "rb") as fh:
            out[rel] = blob_id(fh.read())
    return out


def check_shell_tree(blob, commit, tracked):
    """THE READ-BACK's one check (it runs over a module the host built and over a module read out of the guest's image): the entries are the list over the commit and the stamp and nothing else,
    each the commit's own blob; the stamp is the commit and one line end; no path of a part the shell does not carry; the run name is of length 0; the longest path is within the limit; sorted."""
    entries, order, rlen = parse_module(blob)
    spath, sfolder = store_pair()
    carried = carried_blobs(commit)
    want = expected_paths(tracked) | {STAMP, spath} | set(carried)
    missing, extra = sorted(want - set(entries)), sorted(set(entries) - want)
    assert not missing, "entries missing: %s" % missing[:5]
    assert not extra, "entries beyond the list: %s" % extra[:5]
    assert order == sorted(order), "the entries are not sorted by path"
    for p, data in entries.items():
        if p not in (STAMP, spath):
            assert blob_id(data) == (carried[p] if p in carried else tracked[p]), "entry %s is not the commit's own file" % p
    assert entries[spath] == (sfolder + "\n").encode("ascii"), "the store-folder file is not the command's folder and one line end"
    bad = [p for p in entries if p.startswith(NOT_CARRIED) or "__pycache__" in p]
    assert not bad, "the tree carries a path under src, tests, experiment/shell/tests or experiment/shell/make: %s" % bad[:5]
    assert entries[STAMP] == (commit + "\n").encode("ascii"), "the stamp is not the commit and one line end"
    assert rlen == 0, "the run name is not of length 0"
    assert max(len(p) for p in entries) <= mkdisk.TREE_PATH_MAX, "a path above the limit"
    return entries


class _Host:
    """the command's own tree code over a seed of the commit's three shell roots, run by the host's python (the same text the guest receives)."""
    cache = {}

    @classmethod
    def seed(cls, commit):
        if commit not in cls.cache:
            d = tempfile.mkdtemp(prefix="s3a-seed-")
            tar = subprocess.run(["git", "-C", ROOT, "archive", "--format=tar", commit] + list(SEED_ROOTS), capture_output=True, check=True).stdout
            subprocess.run(["tar", "-xf", "-", "-C", d], input=tar, check=True)
            if ROOT not in sys.path:
                sys.path.insert(0, ROOT)
            from tools.probe import stick_copy          # (BUILD 1B-2) the tree keeps no copy, texts or programs: the seed gains the three folders of the made copy of the commit's seed, as the stick's maker carries them in
            shutil.copytree(os.path.join(stick_copy.find(commit), "carry", "experiment"), os.path.join(d, "experiment"), dirs_exist_ok=True, ignore=shutil.ignore_patterns("WRITE-ACTS.tsv"))
            cls.cache[commit] = d
        return cls.cache[commit]

    @classmethod
    def build(cls, commit, code, listing, stamp=STAMP, store=True):
        d = cls.seed(commit)
        out = os.path.join(d, "probetree.img")
        if os.path.exists(out):
            os.unlink(out)
        r = subprocess.run([sys.executable, "-B", "-", commit, out, stamp, listing] + (list(store_pair()) if store else []), input=code.encode(), cwd=d, capture_output=True,
                           env=dict(os.environ, PYTHONPATH=os.path.join(ROOT, "src")))
        blob = None
        if os.path.exists(out):
            with open(out, "rb") as f:
                blob = f.read()
        return r.returncode, (r.stdout + r.stderr).decode(errors="replace"), blob

    @classmethod
    def clean(cls):
        for d in cls.cache.values():
            shutil.rmtree(d, ignore_errors=True)
        cls.cache = {}


# ============================================================================================
# HOST HALF
# ============================================================================================

# AWIG-SW6E PART 6 sitting 1 (archi's [A3]): the lines of the command at the start commit of SH1-S3A (BASE_FOR_COMMAND) that no longer stand, in the command's own order: the three that the option wraps (the usage line, the USAGE text, the archive line), and the lines
# of the branch that cut a segment with mkseg.py (its header, the keeping of the cut and its sidecar, step 4's cut, step 8) that PART 6 removed: the stick's making takes the segment only as a kept input file. Nothing else of the old command may leave.
OLD_LINES_THAT_LEFT = [
    '# THE SEGMENT IS A PINNED INPUT (archi :6116). The segment (probeseg.img) is a CUT RECORD: tools/probe/mkseg.py',
    "# cuts it from a fresh world each call and its rows carry the time they were cut, so two cuts differ. B1's",
    '# byte-identical rebuild certifies the BUILT artifacts and the ASSEMBLY; the segment is named by its sha.',
    '#   no --segment     the tool cuts one (mkseg.py, unchanged) and KEEPS it as <out-file>.probeseg.img with a',
    '#                    tool-written sidecar <out-file>.probeseg.img.sidecar, four lines:',
    "#                    A cut's own sha is NOT claimed equal across runs: the cut is a record.",
    '#   --segment <file> the tool NEVER cuts. It REFUSES (exit 6, the reason named) unless sha256(<file>) equals',
    "#                    byte-identical stick. The sidecar is the tool's own provenance check, not a reading of",
    '#   4 segment  cut:    cd clean && PYTHONPATH=src python3 tools/probe/mkseg.py <probeseg.img>',
    '#                      <out>/core.img <out>/sealed.img <probetree.img>                   (P1k _mkseg)',
    '#              pinned: the built three compared with the sidecar; the file carried in, its sha re-checked',
    '#   8 keep     cut mode only: scp probeseg.img to <out-file>.probeseg.img, re-hash, write the sidecar.',
    '# Usage:  tools/probe/make-stick.sh <out-file> [commit] [--segment <probeseg.img>] [--box]',
    'USAGE="usage: make-stick.sh <out-file> [commit] [--segment <probeseg.img>] [--box]"',
    'KEEPSEG="$OUTFILE.probeseg.img"',
    'KEEPCAR="$KEEPSEG.sidecar"',
    '    # cut mode keeps the cut beside the stick; a pinned input already there is never overwritten.',
    '    for f in "$KEEPSEG" "$KEEPCAR"; do',
    '        [ ! -e "$f" ] || { echo "REFUSED: $f exists; a kept segment is never overwritten (pin it with --segment)" >&2; exit 2; }',
    'git -C "$ROOT" archive --format=tar "$COMMIT" src tests tools/probe | gzip -n \\',
    '    "${SSH[@]}" "cd \'$GD/clean\' && TMPDIR=\'$GD/tmp\' PYTHONPATH=src python3 tools/probe/mkseg.py \'$GD/probeseg.img\' \\',
    '        \'$GD/out/core.img\' \'$GD/out/sealed.img\' \'$GD/probetree.img\' > \'$GD/seg.log\' 2>&1" \\',
    '        || { "${SSH[@]}" "tail -20 \'$GD/seg.log\'" >&2; echo "FAILED: segment" >&2; exit 4; }',
    "# 8 keep (cut mode): the cut beside the stick, and the tool's own sidecar naming what it was cut against",
    'if [ -z "$SEGFILE" ]; then',
    '    "${SCP[@]}" "<GUEST>:$GD/probeseg.img" "$KEEPSEG"',
    '    SEG_SHA="$(sha_of "$KEEPSEG")"',
    '    [ "$SEG_SHA" = "$G_SEG" ] || { echo "FAILED: carried segment sha $SEG_SHA != guest sha $G_SEG" >&2; exit 5; }',
    '    printf \'core %s\\nsealed %s\\nprobetree %s\\nsegment %s\\n\' "$B_CORE" "$B_SEALED" "$B_TREE" "$SEG_SHA" > "$KEEPCAR.tmp"',
    '    mv "$KEEPCAR.tmp" "$KEEPCAR"',
    '    echo "SEGMENT: $SEG_SHA cut now (a cut is a record: its sha is not claimed equal across cuts)"',
    '    echo "SEGMENT-KEPT: $KEEPSEG"',
    '    echo "SIDECAR: $KEEPCAR"',
    '    sed \'s/^/SIDECAR-LINE: /\' "$KEEPCAR"',
]


class TestTheOptionAndItsShape(unittest.TestCase):
    def setUp(self):
        self.ms = _read(MAKE_STICK)
        self.lst, self.code = cut_out(self.ms)

    def test_the_command_parses_as_shell_script(self):
        r = subprocess.run(["bash", "-n", MAKE_STICK], capture_output=True)
        self.assertEqual(r.returncode, 0, r.stderr.decode())

    def test_the_one_option_is_in_the_parse_the_usage_and_the_header_and_its_variable_is_not_bashs_own_name(self):
        self.assertIn("--shell) SHELLTREE=1; shift ;;", self.ms)
        self.assertEqual(self.ms.count("SHELLTREE=\"\""), 1, "the variable starts empty, once")
        self.assertIsNone(re.search(r"(?<![A-Za-z_])SHELL=", self.ms), "the variable is never named SHELL")
        usage = [ln for ln in self.ms.split("\n") if ln.startswith("USAGE=") or ln.startswith("# Usage:")]
        self.assertEqual(len(usage), 2)
        for ln in usage:
            self.assertIn("[--shell]", ln)
        self.assertIn("[ -n \"$SHELLTREE\" ]", self.ms)

    def test_the_list_and_the_stamps_path_are_named_once_and_the_list_is_the_designs(self):
        self.assertEqual(self.ms.count("SHELL_TREE_LIST="), 1)
        self.assertEqual(self.ms.count("STICK_STAMP="), 1)
        self.assertIn('STICK_STAMP="%s"' % STAMP, self.ms)
        names = self.lst.split()
        self.assertEqual(sorted(n for n in names if n.startswith("tools/")), sorted(set(TOOLS_FILES) | set(live_reading_closure())))          # the design's list and the files the live reading loads (read from the files)
        self.assertIn("experiment/shell/copy/", names)
        self.assertIn("experiment/shell/texts/", names)
        self.assertIn("experiment/shell/shell_*.py", names)
        for n in names:
            self.assertFalse(n.startswith(NOT_CARRIED), n)
            self.assertNotIn("COMMAND.txt", n)
            self.assertNotIn("__pycache__", n)
        seed = re.search(r'^SHELL_SEED_ROOTS="(.*?)"$', self.ms, re.M).group(1).split()
        self.assertEqual(tuple(seed), SEED_ROOTS)

    def test_the_seed_gains_the_roots_under_the_option_only(self):
        self.assertIn('EXTRA_ROOTS=""\n[ -z "$SHELLTREE" ] || EXTRA_ROOTS="$SHELL_SEED_ROOTS"\n', self.ms)
        self.assertEqual(self.ms.count("$EXTRA_ROOTS"), 1)
        self.assertIn('archive --format=tar "$COMMIT" src tests tools/probe $EXTRA_ROOTS | gzip -n', self.ms)

    def test_the_stamp_holds_the_commit_and_one_line_end_and_no_clock_word_and_no_hash(self):
        self.assertIn('files.append((stamp, (commit + "\\n").encode("ascii")))', self.code)
        self.assertIsNone(re.search(r"\b(time|date|datetime|mtime|ctime|strftime|epoch|utcnow|now|random|uuid)\b", self.code), "no clock word and no chance word in the tree code")
        self.assertIsNone(re.search(r"hashlib|sha1|sha256|md5|crc", self.code), "the stamp holds no hash of a file")
        self.assertIn("mkdisk.build_probe_tree_module(files, None)", self.code, "the public writer, no run name")

    def test_the_tree_code_refuses_by_name_a_part_the_shell_does_not_carry(self):
        self.assertIn('NOT_CARRIED = ("src/", "tests/", "experiment/shell/tests/", "experiment/shell/make/")', self.code)

    def test_no_new_line_ends_in_a_guard_tag_and_the_two_old_ones_stand_once_each(self):
        ending = [ln for ln in self.ms.split("\n") if ln.rstrip().endswith(GUARD_TAG + "segment-sha") or ln.rstrip().endswith(GUARD_TAG + "provenance")]
        self.assertEqual(len(ending), 2)
        self.assertEqual(self.ms.count(GUARD_TAG), 2, "the tag appears nowhere else in the file")
        self.assertEqual(self.ms.count(GUARD_TAG + "segment-sha"), 1)
        self.assertEqual(self.ms.count(GUARD_TAG + "provenance"), 1)
        self.assertIn('HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"', self.ms)
        self.assertIn('ROOT="$(cd "$HERE/../.." && pwd)"', self.ms)

    def test_p5i_pins_of_the_command_still_stand(self):
        self.assertIn("--box) BOX=1; shift ;;", self.ms)
        self.assertLess(self.ms.index("build-worker.sh"), self.ms.index("mkprobe.sh' '$GD/out'"), "the worker is built before the stick")
        self.assertIn('[ -n "$BOX" ]', self.ms)

    def test_the_old_lines_of_the_command_all_stand_except_the_three_the_option_wraps(self):
        base = _base_text()
        if base is None:
            self.skipTest("SKIP NO-GIT: the start commit is not in this checkout")
        new = self.ms.replace(K27_WORDS, "").split("\n")
        changed = [ln for ln in base.split("\n") if ln.strip() and ln not in new]
        self.assertEqual(changed, OLD_LINES_THAT_LEFT)          # the three the option wraps (SH1-S3A) and, RE-CUT named old to new by AWIG-SW6E PART 6 sitting 1 (archi's [A3]), the lines of the branch that cut a segment and of its header

    def test_the_old_step_three_stands_whole_on_the_road_without_the_option(self):
        base = _base_text()
        if base is None:
            self.skipTest("SKIP NO-GIT: the start commit is not in this checkout")
        old = base[base.index("# 3 tree\n") + len("# 3 tree\n"):base.index("# the three built artifacts")]
        self.assertIn("\nelse\n" + old + "fi\n", self.ms, "the P1k line, byte for byte, under else")
        self.assertLess(self.ms.index('if [ -n "$SHELLTREE" ]; then'), self.ms.index("\nelse\n" + old))

    def test_an_unknown_or_short_use_is_refused_before_any_guest_call(self):
        env = dict(os.environ, MAKE_STICK_GUEST_DIR="<HOME>/s3a-never")
        r = subprocess.run(["bash", MAKE_STICK, "--shell"], capture_output=True, env=env)
        self.assertEqual(r.returncode, 2)
        self.assertIn("[--shell]", r.stderr.decode())
        r = subprocess.run(["bash", MAKE_STICK, "/nonexistent/out.img", "--shelf"], capture_output=True, env=env)
        self.assertEqual(r.returncode, 2)
        self.assertIn("unknown option --shelf", r.stderr.decode())


class TestTheTreeOnTheHost(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ms = _read(MAKE_STICK)
        cls.lst, cls.code = cut_out(cls.ms)
        cls.commit = _head()
        cls.tracked = tracked_at(cls.commit)
        cls.rc, cls.out, cls.blob = _Host.build(cls.commit, cls.code, cls.lst)

    @classmethod
    def tearDownClass(cls):
        _Host.clean()

    def test_the_tree_code_runs_and_prints_its_one_line(self):
        self.assertEqual(self.rc, 0, self.out[-800:])
        self.assertRegex(self.out, r"SHELL-TREE: entries=\d+ file-bytes=\d+ module-bytes=\d+ longest-path=\d+ stamp=STICK-STAMP")

    def test_the_entries_are_the_list_over_the_commit_and_the_stamp_and_each_is_the_commits_own_file(self):
        entries = check_shell_tree(self.blob, self.commit, self.tracked)
        self.assertEqual(entries[STAMP], (self.commit + "\n").encode())
        self.assertEqual(self.blob[:8], mkdisk.PROBETREE_MAGIC)

    def test_no_part_of_the_shell_that_the_tree_leaves_out_is_in_it(self):
        entries, order, rlen = parse_module(self.blob)
        for p in order:
            self.assertFalse(p.startswith(NOT_CARRIED), p)
        self.assertFalse([p for p in order if p.endswith("COMMAND.txt")])
        for p in ("tools/constitution/stamp.py",):
            self.assertNotIn(p, entries, "carried only where the audit of the shell's opens finds it read: it finds none")
        for p in live_reading_closure():
            self.assertIn(p, entries, "the stick holds each file that the live reading loads")
        self.assertFalse([p for p in order if p.startswith("tools/constitution/pinned/")], "pinned/ is carried only if the audit opens it: it opens none")
        self.assertEqual(rlen, 0)

    def test_the_tree_gains_the_one_store_folder_file_the_commands_two_constants_make_and_the_check_reds_without_it(self):
        spath, sfolder = store_pair()
        entries, _order, _rlen = parse_module(self.blob)
        self.assertEqual(entries[spath], (sfolder + "\n").encode("ascii"))
        self.assertNotIn(spath, self.tracked, "no store-folder file stands in the repository")
        rc, o, blob = _Host.build(self.commit, self.code, self.lst, store=False)
        self.assertEqual(rc, 0, o[-600:])
        with self.assertRaisesRegex(AssertionError, "entries missing"):
            check_shell_tree(blob, self.commit, self.tracked)
        mut = self.code.replace('(store[1] + "\\n")', '("/rec/other" + "\\n")')
        self.assertNotEqual(mut, self.code)
        rc, o, blob = _Host.build(self.commit, mut, self.lst)
        self.assertEqual(rc, 0, o[-600:])
        with self.assertRaisesRegex(AssertionError, "store-folder file"):
            check_shell_tree(blob, self.commit, self.tracked)
        rc, o, blob = _Host.build(self.commit, self.code, self.lst + " " + spath)
        self.assertNotEqual(rc, 0, "the one file is no path of the list: the tree code refuses the same path twice")
        self.assertIsNone(blob)

    def test_the_longest_path_is_within_the_path_limit(self):
        _e, order, _r = parse_module(self.blob)
        self.assertLessEqual(max(len(p) for p in order), mkdisk.TREE_PATH_MAX)

    def test_two_builds_of_one_commit_are_one_module(self):
        rc, _o, blob2 = _Host.build(self.commit, self.code, self.lst)
        self.assertEqual(rc, 0)
        self.assertEqual(blob2, self.blob)

    def test_the_check_can_fail_a_mutant_list_that_adds_a_test_file_is_caught(self):
        mut = self.code.replace('NOT_CARRIED = ("src/", "tests/", "experiment/shell/tests/", "experiment/shell/make/")', 'NOT_CARRIED = ("zz-nothing/",)')
        self.assertNotEqual(mut, self.code)
        rc, o, blob = _Host.build(self.commit, mut, self.lst + " experiment/shell/tests/test_shell.py")
        self.assertEqual(rc, 0, o[-600:])
        with self.assertRaisesRegex(AssertionError, "experiment/shell/tests"):
            check_shell_tree(blob, self.commit, self.tracked)
        with self.assertRaises(AssertionError):
            check_shell_tree(blob, self.commit, self.tracked)

    def test_the_command_itself_refuses_that_list(self):
        rc, o, blob = _Host.build(self.commit, self.code, self.lst + " experiment/shell/tests/test_shell.py")
        self.assertNotEqual(rc, 0)
        self.assertIn("must not carry", o)
        self.assertIsNone(blob)

    def test_the_stamp_path_may_not_be_a_path_of_the_list_and_an_empty_pattern_and_a_bad_commit_are_refused(self):
        rc, o, blob = _Host.build(self.commit, self.code, self.lst, stamp="experiment/shell/shell.py")
        self.assertNotEqual(rc, 0)
        self.assertIsNone(blob)
        rc, o, blob = _Host.build(self.commit, self.code, self.lst + " experiment/shell/zz_*.py")
        self.assertNotEqual(rc, 0)
        self.assertIn("names nothing", o)
        rc, o, blob = _Host.build(self.commit, self.code.replace("sys.argv[1:5]", "('abc',) + tuple(sys.argv[2:5])"), self.lst)
        self.assertNotEqual(rc, 0)
        self.assertIn("40 hex", o)

    def test_a_stamp_that_carries_the_clock_makes_two_builds_of_one_commit_differ(self):
        mut = self.code.replace('(commit + "\\n")', '(commit + " " + repr(__import__("time").time()) + "\\n")')
        self.assertNotEqual(mut, self.code)
        rc1, _o1, b1 = _Host.build(self.commit, mut, self.lst)
        subprocess.run(["sleep", "0.05"], check=True)
        rc2, _o2, b2 = _Host.build(self.commit, mut, self.lst)
        self.assertEqual((rc1, rc2), (0, 0))
        self.assertNotEqual(b1, b2)
        with self.assertRaises(AssertionError):
            check_shell_tree(b1, self.commit, self.tracked)

    def test_a_changed_byte_and_a_changed_message_each_move_the_module(self):
        tmp = tempfile.mkdtemp(prefix="s3a-plant-")
        try:
            c1 = p2i._synthetic_commit(self.commit, "experiment/shell/shell_which.py", b"CORPUS", b"CORPUs", os.path.join(tmp, "idx"))
            env = dict(os.environ, GIT_AUTHOR_NAME="s3a-plant", GIT_AUTHOR_EMAIL="plant@scratch", GIT_COMMITTER_NAME="s3a-plant", GIT_COMMITTER_EMAIL="plant@scratch",
                       GIT_AUTHOR_DATE="2025-01-01T00:00:00Z", GIT_COMMITTER_DATE="2025-01-01T00:00:00Z")
            tree = _git("rev-parse", self.commit + "^{tree}").decode().strip()
            c2 = _git("commit-tree", tree, "-p", self.commit, "-m", "s3a plant: the message alone moves", env=env).decode().strip()
            self.assertNotEqual(c1, self.commit)
            self.assertNotEqual(c2, self.commit)
            for c in (c1, c2):
                rc, o, blob = _Host.build(c, self.code, self.lst)
                self.assertEqual(rc, 0, o[-600:])
                self.assertNotEqual(blob, self.blob)
                self.assertEqual(parse_module(blob)[0][STAMP], (c + "\n").encode())
            _e1 = parse_module(_Host.build(c1, self.code, self.lst)[2])[0]
            self.assertNotEqual(_e1["experiment/shell/shell_which.py"], parse_module(self.blob)[0]["experiment/shell/shell_which.py"])
            _e2 = parse_module(_Host.build(c2, self.code, self.lst)[2])[0]
            self.assertEqual({k: v for k, v in _e2.items() if k != STAMP}, {k: v for k, v in parse_module(self.blob)[0].items() if k != STAMP}, "the message alone moves the stamp alone")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class TestSuiteEntry(unittest.TestCase):
    def test_suite_classes_names_this_module_once_tree_bound(self):
        import suite_classes
        name = os.path.splitext(os.path.basename(__file__))[0]
        self.assertEqual(suite_classes.SUITE_CLASSES[name], (suite_classes.TREE_BOUND, "make-stick.sh"))
        self.assertEqual(_read(os.path.join(HERE, "suite_classes.py")).count('"%s"' % name), 1)


# ============================================================================================
# GUEST HALF — every run of the command builds inside the lab guest; nothing boots
# ============================================================================================

def _make(tool, out, commit, gdir, *args, keep=False):
    env = dict(os.environ, MAKE_STICK_GUEST_DIR="%s/%s" % (GSCRATCH, gdir))
    if keep:
        env["MAKE_STICK_KEEP"] = "1"
    r = subprocess.run(["bash", tool, out, commit] + list(args), capture_output=True, timeout=1800, env=env)
    return {"rc": r.returncode, "out": r.stdout.decode(errors="replace"), "err": r.stderr.decode(errors="replace"), "path": out,
            "sha": p2i._sha_file(out) if os.path.exists(out) else None, "gdir": "%s/%s" % (GSCRATCH, gdir)}


def _pinned_old(tmp):
    """the OLD command: the start commit's make-stick.sh, its ROOT line pinned to this repository (the form of the p2i mutant copy)."""
    base = _base_text()
    assert base is not None, "the start commit is not in this checkout"
    lines = base.split("\n")
    at = [i for i, ln in enumerate(lines) if ln.startswith('ROOT="$(cd "$HERE/../.." && pwd)"')]
    assert len(at) == 1
    lines[at[0]] = 'ROOT="%s"' % ROOT
    out = os.path.join(tmp, "old-make-stick.sh")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return out


def _mutated(tmp, name, edit):
    """the NEW command with one named edit, its ROOT line pinned to this repository."""
    text = edit(_read(MAKE_STICK))
    assert text != _read(MAKE_STICK), "the mutant changed nothing"
    lines = text.split("\n")
    at = [i for i, ln in enumerate(lines) if ln.startswith('ROOT="$(cd "$HERE/../.." && pwd)"')]
    assert len(at) == 1
    lines[at[0]] = 'ROOT="%s"' % ROOT
    out = os.path.join(tmp, name)
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return out


def same_image(a, b):
    assert a["rc"] == 0 and b["rc"] == 0, "a run did not make a stick: %s / %s" % (a["rc"], b["rc"])
    assert a["sha"] and a["sha"] == b["sha"], "the two images differ"


def _g(cmd, timeout=300, data=None):
    r = p2i._ssh(cmd, timeout=timeout, data=data)
    return r.returncode, r.stdout.decode(errors="replace"), r.stderr.decode(errors="replace")


def readback(gdir):
    """READ ONLY, in the guest (the P5I form): the kept image of a run, one loop, a read-only mount; -> the ESP's file list, its GRUB file, sha256sum -c of cargo/MANIFEST, probetree.img's bytes."""
    mnt = "%s/mnt-rb" % gdir
    rc, o, e = _g("mkdir -p %s && L=$(sudo -n losetup --find --show -P %s/probe.img) && sleep 1 && sudo -n mount -o ro ${L}p2 %s && echo LOOP=$L" % (mnt, gdir, mnt))
    assert rc == 0, o + e
    loop = re.search(r"LOOP=(\S+)", o).group(1)
    try:
        _rc, files, _e = _g("cd %s && sudo -n find . -type f | sort" % mnt)
        _rc, cfg, _e = _g("sudo -n cat %s/boot/grub/grub.cfg" % mnt)
        mrc, mo, me = _g("cd %s && sudo -n sha256sum -c cargo/MANIFEST" % mnt)
        r = p2i._ssh("sudo -n cat %s/probetree.img" % mnt, timeout=300)
        assert r.returncode == 0
        tree = r.stdout
    finally:
        _g("sudo -n umount %s; sudo -n losetup -d %s; true" % (mnt, loop))
    return {"files": files, "grub": cfg, "manifest_rc": mrc, "manifest": mo + me, "tree": tree}


def _log(name, runs):
    path = os.environ.get("S3A_LOG")
    if path:
        with open(path, "a") as f:
            for k, r in runs.items():
                f.write("=== %s/%s rc=%s sha=%s\n%s%s" % (name, k, r["rc"], r["sha"], r["out"], r["err"][-1500:]))


class _GuestCase(unittest.TestCase):
    NAMES = ()

    @classmethod
    def setUpClass(cls):
        want = os.environ.get("S3A_CLASSES")           # a window names the guest classes it runs (kept, builds, clock); a run with no name runs all three
        if want and cls.__name__ not in [{"kept": "TestKeptToday", "builds": "TestTwoBuildsAndReadBack", "clock": "TestTheClockPlant"}.get(w, w) for w in want.split(",")]:
            raise unittest.SkipTest("SKIP: this window runs %s" % want)
        p2i._require_guest()
        cls.lock = p2i._GuestLock()
        cls.tmp = tempfile.mkdtemp(prefix="s3a-")
        cls.commit = _head()
        try:
            cls._run()
        except BaseException:
            cls._cleanup()
            raise

    @classmethod
    def _cleanup(cls):
        for n in cls.NAMES:
            p2i._ssh("sudo -n rm -rf -- %s/%s" % (GSCRATCH, n), timeout=120)
        _rc, o, _e = _g("losetup -l | grep -c %s; true" % GSCRATCH)
        shutil.rmtree(cls.tmp, ignore_errors=True)
        cls.lock.close()
        cls.loops_left = o.strip()

    @classmethod
    def tearDownClass(cls):
        cls._cleanup()
        assert cls.loops_left == "0", "a loop is still attached to a file under %s" % GSCRATCH

    @classmethod
    def host_dir(cls, name):
        d = os.path.join(cls.tmp, name)
        os.makedirs(d)
        return d


class TestKeptToday(_GuestCase):
    """(i) the stick without the option is today's: the old command (cut) and the new (pinned to the old's segment) give one image, with no option and with --box alone."""
    NAMES = ("k-o0", "k-n1", "k-ob0", "k-nb1", "k-m5")

    @classmethod
    def _run(cls):
        t, c = cls.tmp, cls.commit
        old = _pinned_old(t)
        cls.o0 = _make(old, os.path.join(cls.host_dir("o0"), "stick.img"), c, "k-o0")
        cls.n1 = _make(MAKE_STICK, os.path.join(cls.host_dir("n1"), "stick.img"), c, "k-n1", "--segment", cls.o0["path"] + ".probeseg.img")
        cls.ob0 = _make(old, os.path.join(cls.host_dir("ob0"), "stick.img"), c, "k-ob0", "--box")
        cls.nb1 = _make(MAKE_STICK, os.path.join(cls.host_dir("nb1"), "stick.img"), c, "k-nb1", "--box", "--segment", cls.ob0["path"] + ".probeseg.img")
        m5 = _mutated(t, "mutant-shell-road-always.sh", lambda s: s.replace('BOX=""\nSHELLTREE=""\n', 'BOX=""\nSHELLTREE=1\n', 1))
        cls.m5 = _make(m5, os.path.join(cls.host_dir("m5"), "stick.img"), c, "k-m5", "--segment", cls.o0["path"] + ".probeseg.img")
        _log("kept", {"o0": cls.o0, "n1": cls.n1, "ob0": cls.ob0, "nb1": cls.nb1, "m5": cls.m5})

    def test_no_option_the_old_and_the_new_command_give_one_image(self):
        same_image(self.o0, self.n1)

    def test_with_box_alone_the_old_and_the_new_command_give_one_image(self):
        same_image(self.ob0, self.nb1)

    def test_plant_5_a_mutant_that_takes_the_shell_road_with_no_option_reds_the_equality(self):
        self.assertEqual(self.m5["rc"], 6, self.m5["err"][-600:])
        with self.assertRaises(AssertionError):
            same_image(self.o0, self.m5)


class TestTwoBuildsAndReadBack(_GuestCase):
    NAMES = ("t-r0", "t-r1", "t-p1", "t-p2", "t-p6", "t-m4")

    @classmethod
    def _run(cls):
        t, c = cls.tmp, cls.commit
        cls.r0 = _make(MAKE_STICK, os.path.join(cls.host_dir("r0"), "stick.img"), c, "t-r0", "--shell", "--box")
        cls.seg = cls.r0["path"] + ".probeseg.img"
        cls.r1 = _make(MAKE_STICK, os.path.join(cls.host_dir("r1"), "stick.img"), c, "t-r1", "--shell", "--box", "--segment", cls.seg, keep=True)
        cls.back = readback(cls.r1["gdir"])
        cls.tracked = tracked_at(c)
        # plant 1: one byte of shell_which.py; plant 2: run 0's tree with another message (the stamp alone moves)
        c1 = p2i._synthetic_commit(c, "experiment/shell/shell_which.py", b"CORPUS", b"CORPUs", os.path.join(t, "idx1"))
        env = dict(os.environ, GIT_AUTHOR_NAME="s3a-plant", GIT_AUTHOR_EMAIL="plant@scratch", GIT_COMMITTER_NAME="s3a-plant", GIT_COMMITTER_EMAIL="plant@scratch",
                   GIT_AUTHOR_DATE="2025-01-01T00:00:00Z", GIT_COMMITTER_DATE="2025-01-01T00:00:00Z")
        c2 = _git("commit-tree", _git("rev-parse", c + "^{tree}").decode().strip(), "-p", c, "-m", "s3a plant: the message alone moves", env=env).decode().strip()
        cls.p1 = _make(MAKE_STICK, os.path.join(cls.host_dir("p1"), "stick.img"), c1, "t-p1", "--shell", "--box", "--segment", cls.seg)
        cls.p2 = _make(MAKE_STICK, os.path.join(cls.host_dir("p2"), "stick.img"), c2, "t-p2", "--shell", "--box", "--segment", cls.seg)
        # plant 6: the provenance guard taken out of a mutant copy: plant 1's stick is written
        m6 = p2i._mutant(MAKE_STICK, "provenance", t, root_pin=ROOT)
        cls.p6 = _make(m6, os.path.join(cls.host_dir("p6"), "stick.img"), c1, "t-p6", "--shell", "--box", "--segment", cls.seg)
        # plant 4: a mutant list that adds a test file (the command's own refusal taken out too, so a stick is made): the read-back must red
        m4 = _mutated(t, "mutant-list-adds-a-test.sh", lambda s: s.replace('NOT_CARRIED = ("src/", "tests/", "experiment/shell/tests/", "experiment/shell/make/")', 'NOT_CARRIED = ("zz-nothing/",)', 1)
                      .replace("tools/refound/time_codec.py\"", "tools/refound/time_codec.py experiment/shell/tests/test_shell.py\"", 1))
        cls.m4 = _make(m4, os.path.join(cls.host_dir("m4"), "stick.img"), c, "t-m4", "--shell", "--box", keep=True)
        cls.m4back = readback(cls.m4["gdir"]) if cls.m4["rc"] == 0 else None
        _log("builds", {"r0": cls.r0, "r1": cls.r1, "p1": cls.p1, "p2": cls.p2, "p6": cls.p6, "m4": cls.m4})
        log = os.environ.get("S3A_LOG")
        if log:
            with open(log, "a") as f:
                f.write("=== read-back of r1: files and grub\n%s\n%s\n=== manifest rc=%s\n%s\n" % (cls.back["files"][:2000], cls.back["grub"], cls.back["manifest_rc"], cls.back["manifest"][-400:]))

    def test_run0_cuts_and_keeps_and_run1_pins_one_image(self):
        self.assertEqual(self.r0["rc"], 0, self.r0["err"][-800:])
        self.assertIn("cut now", self.r0["out"])
        self.assertIn("pinned", self.r1["out"])
        same_image(self.r0, self.r1)
        for r in (self.r0, self.r1):
            self.assertRegex(r["out"], r"SHELL-TREE: entries=\d+ .* stamp=STICK-STAMP")
        self.assertNotEqual(os.path.dirname(self.r0["path"]), os.path.dirname(self.r1["path"]))
        self.assertNotEqual(self.r0["gdir"], self.r1["gdir"])

    def test_the_read_back_tree_is_the_list_over_the_commit_and_the_stamp_each_entry_the_commits_own(self):
        entries = check_shell_tree(self.back["tree"], self.commit, self.tracked)
        self.assertEqual(entries[STAMP], (self.commit + "\n").encode())

    def test_the_grub_file_holds_the_trees_and_the_segments_module_lines_and_the_workers(self):
        cfg = self.back["grub"]
        lines = cfg.split("\n")
        self.assertEqual(lines.count("module ($root)/probetree.img"), 1)
        self.assertEqual(lines.count("module ($root)/probeseg.img"), 1)
        self.assertLess(lines.index("module ($root)/probetree.img"), lines.index("module ($root)/probeseg.img"))
        worker = [ln for ln in lines if "box-worker.img" in ln]
        self.assertEqual(len(worker), 1, cfg)
        self.assertRegex(worker[0], r"^module .*/box/box-worker\.img box/box-worker\.img standing sha256=[0-9a-f]{64}$")

    def test_the_manifest_checks_and_the_sidecars_probetree_line_equals_the_trees_own_hash(self):
        self.assertEqual(self.back["manifest_rc"], 0, self.back["manifest"][-400:])
        self.assertIn("probetree.img: OK", self.back["manifest"])
        self.assertIn("box/box-worker.img: OK", self.back["manifest"])
        side = {ln.split()[0]: ln.split()[1] for ln in _read(self.seg + ".sidecar").split("\n") if ln}
        self.assertEqual(side["probetree"], hashlib.sha256(self.back["tree"]).hexdigest())
        comp = {ln.split()[-1]: ln.split()[1] for ln in self.r1["out"].splitlines() if ln.startswith("COMPONENT:")}
        self.assertEqual(comp["probetree.img"], side["probetree"])

    def test_the_stick_holds_no_file_of_the_linux_cut_beside_the_worker(self):
        self.assertEqual([ln for ln in self.back["files"].split("\n") if ln.startswith("./cargo/linux/")], [])

    def test_plant_1_one_byte_of_a_shell_file_is_refused_naming_the_tree(self):
        p2i.check_pinned_refusal(self.p1, "probetree sha mismatch")

    def test_plant_2_the_message_alone_moves_the_stamp_and_is_refused_the_same(self):
        p2i.check_pinned_refusal(self.p2, "probetree sha mismatch")

    def test_plant_6_the_provenance_guard_taken_out_lets_plant_1_through_and_the_refusal_check_reds(self):
        self.assertEqual(self.p6["rc"], 0, self.p6["err"][-800:])
        self.assertIsNotNone(self.p6["sha"])
        with self.assertRaises(AssertionError):
            p2i.check_pinned_refusal(self.p6, "probetree sha mismatch")

    def test_plant_4_a_mutant_list_that_adds_a_test_file_reds_the_read_back(self):
        self.assertEqual(self.m4["rc"], 0, self.m4["err"][-800:])
        with self.assertRaisesRegex(AssertionError, "experiment/shell/tests"):
            check_shell_tree(self.m4back["tree"], self.commit, self.tracked)


class TestTheClockPlant(_GuestCase):
    NAMES = ("c-m0", "c-m1")

    @classmethod
    def _run(cls):
        mc = _mutated(cls.tmp, "mutant-stamp-with-clock.sh", lambda s: s.replace('(commit + "\\n")', '(commit + " " + repr(__import__("time").time()) + "\\n")', 1))
        cls.m0 = _make(mc, os.path.join(cls.host_dir("m0"), "stick.img"), cls.commit, "c-m0", "--shell")
        cls.m1 = _make(mc, os.path.join(cls.host_dir("m1"), "stick.img"), cls.commit, "c-m1", "--shell", "--segment", cls.m0["path"] + ".probeseg.img")
        _log("clock", {"m0": cls.m0, "m1": cls.m1})

    def test_plant_3_two_builds_of_one_commit_with_a_clock_in_the_stamp_differ_and_red_the_equality(self):
        self.assertEqual(self.m0["rc"], 0, self.m0["err"][-600:])
        self.assertEqual(self.m1["rc"], 6, "the pinned segment names the first build's tree: the second build's tree is not it")
        with self.assertRaises(AssertionError):
            same_image(self.m0, self.m1)


if __name__ == "__main__":
    unittest.main()
