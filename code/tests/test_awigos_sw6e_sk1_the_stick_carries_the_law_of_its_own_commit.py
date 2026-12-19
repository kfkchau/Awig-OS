# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the stick's build carries the chain's copy of its own commit and the texts made over that copy).
# HOST ONLY: scratch folders and in-process runs, no guest, no boot, no stick build. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-PART-SK-1 - THE STICK CARRIES THE LAW OF ITS OWN COMMIT: tools/probe/stick_copy.py (the build's one chain step and its one check) and the build's text (tools/probe/make-stick.sh).
(plan planning/exec/AWIG-SW6E-PART-SK-1-THE-STICK-CARRIES-THE-LAW-OF-ITS-OWN-COMMIT.md; archi :12632 P-A, :12639 (i), :12643 P-C ruled: the stick carries the copy ALONE, no side file.)
Each check is a function that raises on a fault; each plant is the input or the source made faulty, driven through the SAME check, which must turn red by its name.
The binding read for tests/suite_classes.py is the chain step's module: tools/probe/stick_copy.py.
Two checks run over a copy made by the chain step (a scratch folder that no repository file holds) when the environment names it: SK1_MADE=<the out folder of `stick_copy.py make`> and, for the equality with the
chain's own steps, SK1_REFERENCE=<a folder with candidate-founding.lines, candidate-names.tsv and blobs/ made by the chain's steps 1, 2a, 3, 4>."""
import hashlib
import json
import os
import re
import shutil
import subprocess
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

STICK_COPY_PATH = os.path.join(REPO, "tools", "probe", "stick_copy.py")      # tools/probe/stick_copy.py
MAKE_STICK = os.path.join(REPO, "tools", "probe", "make-stick.sh")
MADE = os.environ.get("SK1_MADE")
REFERENCE = os.environ.get("SK1_REFERENCE")

PROBE = '''import io, json, os, sys, time
sys.dont_write_bytecode = True
tree, outp = os.path.abspath(sys.argv[1]), sys.argv[2]
rest = sys.argv[3:]
opened = set()
def hook(ev, a):
    if ev == "open" and isinstance(a[0], str):
        opened.add(os.path.abspath(a[0]))
sys.addaudithook(hook)
os.chdir(tree)
sys.path.insert(0, os.path.join(tree, "experiment", "shell"))
import shell
shell.read_stamp.__defaults__ = (os.path.join(tree, "STICK-STAMP"),)
store = os.path.join(tree, "store")
os.makedirs(store, exist_ok=True)
sys.stdin = io.StringIO("".join(l + "\\n" for l in rest) + "end\\n")
so, se = io.StringIO(), io.StringIO()
real_out, real_err = sys.stdout, sys.stderr
sys.stdout, sys.stderr = so, se
try:
    rc = shell.main(["shell.py", os.path.join(tree, "experiment", "shell", "copy"), "--store", store])
finally:
    sys.stdout, sys.stderr = real_out, real_err
mods = sorted(os.path.relpath(m.__file__, tree) for m in sys.modules.values() if getattr(m, "__file__", None) and os.path.abspath(m.__file__).startswith(tree + os.sep))
under = sorted(os.path.relpath(p, tree) for p in opened if p.startswith(tree + os.sep))
json.dump({"rc": rc, "stdout": so.getvalue().split("\\n"), "stderr": se.getvalue().split("\\n"), "opened": under, "modules": mods}, open(outp, "w"))
'''


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


# ---------------------------------------------------------------- a small carry folder that the check reads (no chain run)

def build_carry(folder, commit, seed, lines=6, texts_over=None, first_ident=None, source="git-archive of the commit; the working tree is never read"):
    carry = os.path.join(folder, "carry")
    for rel in (sc.COPY_REL, sc.TEXTS_REL, sc.PROGRAMS_REL):
        os.makedirs(os.path.join(carry, rel, "blobs"))
    cp = os.path.join(carry, sc.COPY_REL)
    with open(os.path.join(cp, "candidate-founding.lines"), "w", newline="") as fh:
        fh.write("".join("row %d\n" % i for i in range(1, lines + 1)))
    with open(os.path.join(cp, "candidate-names.tsv"), "w", newline="") as fh:
        fh.write("%s\tthing\n" % line_form.id_text(1))
    with open(os.path.join(cp, "blobs", "b1"), "w") as fh:
        fh.write("blob one")
    tp = os.path.join(carry, sc.TEXTS_REL)
    with open(os.path.join(tp, "candidate-founding.lines"), "w", newline="") as fh:
        fh.write("text row 1\ntext row 2\n")
    with open(os.path.join(tp, "candidate-names.tsv"), "w", newline="") as fh:
        fh.write("%s\tblob:t1\n" % (first_ident or line_form.id_text(lines + 1)))
    with open(os.path.join(tp, "blobs", "t1"), "w") as fh:
        fh.write("text one")
    pp = os.path.join(carry, sc.PROGRAMS_REL)                    # PART PR-1: the programs' rows, made after the copy and the texts
    with open(os.path.join(pp, "candidate-founding.lines"), "w", newline="") as fh:
        fh.write("program row 1\nprogram row 2\n")
    with open(os.path.join(pp, "candidate-names.tsv"), "w", newline="") as fh:
        fh.write("%s\tmrprog:p1\n" % line_form.id_text(lines + 2 + 1))
    entries = sc.files_list(carry)
    with open(os.path.join(folder, sc.FILES_NAME), "w", newline="") as fh:
        fh.write(sc.list_text(entries))
    rec = ["STICK-COPY-RECORD 1", "commit %s" % commit, "source %s" % source, "seed-digest %s" % seed,
           "copy-lines %d" % lines, "step6-exit 0", "step6-made-over step4-lines %d added 1" % (lines - 1), "texts-lines 2", "programs-made-over copy-lines %d texts-lines 2" % lines, "programs-first-id %s" % line_form.id_text(lines + 3), "texts-made-over copy-lines %d" % (texts_over if texts_over is not None else lines),
           "files %d" % len(entries), "copy-digest %s" % sc.list_digest(entries)]
    with open(os.path.join(folder, sc.RECORD_NAME), "w", newline="") as fh:
        fh.write("\n".join(rec) + "\n")
    return entries


_HEAD = []


def head():
    """the one commit that every check of this module's run names: the autosync moves HEAD between two checks of one run, and a seed digest is the digest of ONE commit."""
    if not _HEAD:
        _HEAD.append(sc.commit_of("HEAD"))
    return _HEAD[0]


def refused(fn, word):
    """the check must refuse, and its reason must hold the word: a refusal for another reason is a fault of the plant, not a pass."""
    try:
        fn()
    except sc.CopyRefused as e:
        assert word in str(e), "refused, but not for the reason named (%r): %s" % (word, e)
        return
    raise AssertionError("the check did not refuse (the plant for %r)" % word)


class Scratch(object):
    def __enter__(self):
        self.d = tempfile.mkdtemp(prefix="sk1-")
        return self.d

    def __exit__(self, *a):
        shutil.rmtree(self.d, ignore_errors=True)


_SEED = []


def real_seed():
    if not _SEED:
        _SEED.append(sc.seed_digest(head()))
    return _SEED[0]


class TestTheCopyCheck(unittest.TestCase):
    """A2 plants of the build's one check: each fault reds the SAME check that passes the copy of the commit."""

    def test_a_copy_of_the_commit_passes(self):
        with Scratch() as d:
            build_carry(d, head(), real_seed())
            rec = sc.check(head(), d)
            self.assertEqual(rec["commit"], head())

    def test_a_copy_whose_record_names_another_commit_is_refused(self):
        other = subprocess.run(["git", "-C", REPO, "rev-parse", head() + "~1"], capture_output=True, text=True).stdout.strip()
        self.assertNotEqual(other, head())
        with Scratch() as d:
            build_carry(d, other, real_seed())
            refused(lambda: sc.check(head(), d), "another commit")

    def test_a_copy_made_from_a_working_tree_in_place_of_git_archive_is_refused(self):
        with Scratch() as d:
            tree = os.path.join(d, "seed")
            sc.archive(head(), sc.CHAIN_SEED, tree)
            self.assertEqual(sc.list_digest(sc.files_list(tree)), real_seed())
            with open(os.path.join(tree, "tools", "refound", "line_form.py"), "a") as fh:
                fh.write("\n# a working tree is edited between commits\n")
            worked = sc.list_digest(sc.files_list(tree))
            self.assertNotEqual(worked, real_seed())
            made = os.path.join(d, "made")
            os.makedirs(made)
            build_carry(made, head(), worked)
            refused(lambda: sc.check(head(), made), "git archive")

    def test_a_record_that_does_not_say_git_archive_is_refused(self):
        with Scratch() as d:
            build_carry(d, head(), real_seed(), source="the working tree")
            refused(lambda: sc.check(head(), d), "git archive")

    def test_a_carried_byte_that_is_not_the_records_is_refused(self):
        with Scratch() as d:
            build_carry(d, head(), real_seed())
            with open(os.path.join(d, "carry", sc.COPY_REL, "candidate-founding.lines"), "a") as fh:
                fh.write("one more row\n")
            refused(lambda: sc.check(head(), d), "not the record's list")

    def test_one_file_more_and_one_file_less_are_refused(self):
        with Scratch() as d:
            build_carry(d, head(), real_seed())
            with open(os.path.join(d, "carry", sc.COPY_REL, "blobs", "extra"), "w") as fh:
                fh.write("x")
            refused(lambda: sc.check(head(), d), "not the record's list")
        with Scratch() as d:
            build_carry(d, head(), real_seed())
            os.remove(os.path.join(d, "carry", sc.COPY_REL, "blobs", "b1"))
            refused(lambda: sc.check(head(), d), "not the record's list")

    def test_a_texts_folder_made_over_another_copy_is_refused(self):
        with Scratch() as d:                                       # the record says the texts were made over a copy of another length
            build_carry(d, head(), real_seed(), texts_over=7)
            refused(lambda: sc.check(head(), d), "texts")
        with Scratch() as d:                                       # the texts' first thing names the wrong line
            build_carry(d, head(), real_seed(), first_ident=line_form.id_text(9))
            refused(lambda: sc.check(head(), d), "texts")

    def test_a_folder_with_no_record_is_refused(self):
        with Scratch() as d:
            refused(lambda: sc.check(head(), d), "no record")

    def test_a_record_with_a_changed_digest_is_refused(self):
        with Scratch() as d:
            build_carry(d, head(), real_seed())
            text = read(os.path.join(d, sc.RECORD_NAME))
            digest = re.search(r"^copy-digest (\S+)$", text, re.M).group(1)
            with open(os.path.join(d, sc.RECORD_NAME), "w", newline="") as fh:
                fh.write(text.replace(digest, "0" * len(digest)))
            refused(lambda: sc.check(head(), d), "digest")

    def test_the_command_line_check_exits_7_on_a_refusal_and_0_on_a_copy(self):
        with Scratch() as d:
            build_carry(d, head(), real_seed())
            ok = subprocess.run([sys.executable, "-I", STICK_COPY_PATH, "check", "--commit", head(), "--dir", d], capture_output=True, text=True)
            self.assertEqual(ok.returncode, 0, ok.stderr)
            self.assertIn("COPY-OK", ok.stdout)
            os.remove(os.path.join(d, "carry", sc.COPY_REL, "candidate-names.tsv"))
            bad = subprocess.run([sys.executable, "-I", STICK_COPY_PATH, "check", "--commit", head(), "--dir", d], capture_output=True, text=True)
            self.assertEqual(bad.returncode, sc.EXIT_REFUSED)
            self.assertIn("REFUSED", bad.stderr)


class TestTheChainStepIsBuiltFromTheFlagsFile(unittest.TestCase):
    """the flags are read from planning/method/AWIG-CHAIN-FLAGS.txt, never typed in the step."""

    def setUp(self):
        self.text = read(os.path.join(REPO, sc.FLAGS_PATH))
        self.fl = sc.read_flags(self.text, REPO)
        self.src = read(STICK_COPY_PATH)

    def test_the_four_steps_run_the_four_scripts_in_the_flags_files_order(self):
        order = [self.text.index("python3 -I " + s) for s in sc.SCRIPTS.values()]
        self.assertEqual(order, sorted(order))
        for name, script in sc.SCRIPTS.items():
            self.assertEqual(self.fl[name][:2], ["-I", script])

    def test_the_drivers_flags_are_the_flags_files_and_no_flag_is_typed_in_the_step(self):
        line = re.search(r"^\s*FLAGS_DRIVER = (--\S.*?)\s*$", self.text, re.M).group(1).split()
        self.assertTrue(line and all(f in self.fl["step1"] for f in line))
        flags = (set(t for name in sc.SCRIPTS for t in self.fl[name] if t.startswith("--")) | {"PC_RUNTIME"}) - {"--out"}          # --out is the tool's own argument too
        typed = sorted(f for f in flags if f in self.src)
        self.assertEqual(typed, [], "a chain flag is typed in stick_copy.py: %s" % typed)

    def test_the_three_input_copies_are_the_flags_files_and_a_missing_line_is_refused(self):
        self.assertEqual([c[1] for c in self.fl["copies"]], ["pack-copy.json", "held-copy.jsonl", "stream-copy.txt"])
        refused(lambda: sc.read_flags(re.sub(r"^(\s*cp planning/method/AWIG-HELD\S+)", r"# \1", self.text, flags=re.M), REPO), "input copies")
        refused(lambda: sc.read_flags(self.text.replace("--round", "--rounds").replace("FLAGS_DRIVER = ", "FLAGS_DRIVERS = "), REPO), "FLAGS_DRIVER")

    def test_every_seed_path_names_something_the_commit_holds(self):
        for spec in sc.CHAIN_SEED:
            out = subprocess.run(["git", "-C", REPO, "ls-tree", "-r", "--name-only", "HEAD", "--", spec], capture_output=True, text=True).stdout
            if not out.strip():
                out = subprocess.run(["git", "-C", REPO, "ls-files", "--", spec], capture_output=True, text=True).stdout
            self.assertTrue(out.strip(), "the seed names nothing the commit holds: %s" % spec)

    def test_the_step_reads_the_repository_only_through_git_archive(self):
        for ln in self.src.split("\n"):
            if re.search(r"\bROOT\b", ln) and not ln.lstrip().startswith("#"):
                self.assertTrue(re.search(r'^ROOT = |"git", "-C", ROOT|sys\.path\.(insert\(0, |remove\()ROOT\)|os\.path\.commonpath\(\[ROOT', ln), "the repository is read by another road: %s" % ln.strip())
        self.assertIn('"archive"', self.src)

    def test_the_side_counts_read_every_rule_and_class_back_and_a_missing_one_is_named(self):
        side = "kind\tname\taxis\tvalue\tnote\nrule\tR-ONE\tx\ty\t\nrule\tR-TWO\tx\ty\t\nthing\tT1\tobject\t-\t\nclass\tC1\toperation\t-\t\nmember\tC1\toperation\tM1\t\n"
        names = ["R-ONE", "R-TWO", "T1", "op:C1"]
        rules, found, classes, cfound, mr, mc = sc.side_counts(side, names)
        self.assertEqual((rules, found, classes, cfound, mr, mc), (2, 2, 2, 2, [], []))
        rules, found, classes, cfound, mr, mc = sc.side_counts(side, ["R-ONE", "T1"])
        self.assertEqual((found, cfound, mr, mc), (1, 1, ["R-TWO"], [("operation", "C1")]))


class TestTheBuildsText(unittest.TestCase):
    def setUp(self):
        self.ms = read(MAKE_STICK)

    def test_the_build_makes_checks_and_carries_the_copy_once_each_in_that_order(self):
        make = self.ms.index('stick_copy.py" make --commit')
        check = self.ms.index('stick_copy.py" check --commit')
        carry = self.ms.index("tar -C \"$CARRY/carry\" --exclude=WRITE-ACTS.tsv -cf - experiment")
        body = self.ms.index("# 2 build")
        self.assertTrue(make < check < carry < body)
        self.assertEqual(self.ms.count('stick_copy.py" make'), 1)
        self.assertEqual(self.ms.count('stick_copy.py" check'), 1)

    def test_the_kept_copy_and_its_texts_are_removed_in_the_guest_before_the_chains_copy_is_carried_and_the_list_still_names_the_two_folders(self):
        rm = self.ms.index("rm -rf -- '$GD/clean/$SHELL_COPY_PATH' '$GD/clean/$SHELL_TEXTS_PATH'")
        carry = self.ms.index('tar -C "$CARRY/carry" --exclude=WRITE-ACTS.tsv -cf - experiment')
        self.assertLess(rm, carry)
        self.assertIn('SHELL_COPY_PATH="experiment/shell/copy"', self.ms)
        self.assertIn('SHELL_TEXTS_PATH="experiment/shell/texts"', self.ms)
        listing = tree_list()
        self.assertIn("experiment/shell/copy/", listing)
        self.assertIn("experiment/shell/texts/", listing)

    def test_a_refusal_of_the_copy_ends_the_build_with_exit_7_and_no_stick(self):
        self.assertRegex(self.ms, r'check\.log" 2>&1 \\\n\s+\|\| \{ cat "\$CARRY/check\.log" >&2; echo "NO STICK WRITTEN" >&2; exit 7; \}')

    def test_the_guest_recomputes_the_carried_list_and_the_record_goes_beside_the_image(self):
        self.assertIn("sha256sum", self.ms[self.ms.index("G_LIST="):self.ms.index("G_LIST=") + 200])
        self.assertIn('[ "$G_DIGEST" = "$(sha_of "$CARRY/$COPY_FILES")" ]', self.ms)
        self.assertIn('"$OUTFILE.copy-record"', self.ms)
        self.assertIn('"$OUTFILE.copy-files"', self.ms)

    def test_the_tree_keeps_no_copy_no_texts_and_no_programs(self):          # (BUILD 1B-2) the kept copy of 21 Nov and its texts left the tree: a made copy lives in the one place
        r = subprocess.run(["git", "-C", REPO, "ls-files", "--", sc.COPY_REL, sc.TEXTS_REL, sc.PROGRAMS_REL], capture_output=True, text=True)
        self.assertEqual(r.stdout.strip(), "")


def tree_list():
    m = re.search(r'^SHELL_TREE_LIST="(.*?)"\n', read(MAKE_STICK), re.S | re.M)
    return m.group(1).replace("\\\n", " ").split()


def expand(listing, top):
    """the list as the build's tree step reads it: a folder name ends in /, a * is a pattern over one folder, any other is one file -> {relative path}"""
    import fnmatch
    paths = set()
    for ent in listing:
        if ent.endswith("/"):
            for dp, dn, fn in os.walk(os.path.join(top, ent.rstrip("/"))):
                dn[:] = sorted(d for d in dn if d != "__pycache__")
                for n in fn:
                    if not n.endswith((".pyc", ".pyo")):
                        paths.add(os.path.relpath(os.path.join(dp, n), top))
        elif "*" in ent:
            folder, pat = os.path.split(ent)
            for n in sorted(os.listdir(os.path.join(top, folder))):
                if fnmatch.fnmatchcase(n, pat) and os.path.isfile(os.path.join(top, folder, n)):
                    paths.add(os.path.join(folder, n))
        else:
            paths.add(ent)
    return paths


def scratch_tree(dest, listing, copy_dir=None, texts_dir=None, stamp=None):
    """a stick's tree made from the list: the repository's files by the list's names (no src/), the carried copy and texts in place of the kept ones, the stamp. (BUILD 1B-2) The tree keeps no copy, texts or programs:
    where no copy is named, the made copy of the tree's seed (the finder's) is laid in their place, with its programs' rows."""
    named = bool(copy_dir)
    for rel in sorted(expand(listing, REPO)):
        if rel.startswith((sc.COPY_REL + "/", sc.TEXTS_REL + "/", sc.PROGRAMS_REL + "/")):
            continue
        q = os.path.join(dest, rel)
        os.makedirs(os.path.dirname(q), exist_ok=True)
        shutil.copy2(os.path.join(REPO, rel), q)
    made = os.path.dirname(os.path.abspath(sc.copy_path()))
    shutil.copytree(copy_dir or os.path.join(made, "copy"), os.path.join(dest, sc.COPY_REL))
    shutil.copytree(texts_dir or os.path.join(made, "texts"), os.path.join(dest, sc.TEXTS_REL))
    if not named and os.path.isdir(os.path.join(made, "programs")):
        shutil.copytree(os.path.join(made, "programs"), os.path.join(dest, sc.PROGRAMS_REL))
    if stamp or (stamp is None and named):                         # the stamp stands where the chain's copy is carried (the stick); over the kept copy of 21 Nov no stamp stands (the host) and no start runs
        with open(os.path.join(dest, "STICK-STAMP"), "w") as fh:
            fh.write(head() + "\n")


def run_shell(tree, lines):
    probe = os.path.join(os.path.dirname(tree), "probe.py")
    out = os.path.join(os.path.dirname(tree), "probe.json")
    with open(probe, "w") as fh:
        fh.write(PROBE)
    r = subprocess.run([sys.executable, "-I", probe, tree, out] + list(lines), capture_output=True, text=True)
    if r.returncode != 0:
        raise AssertionError("the shell does not open over the tree made from the list: %s" % r.stderr.strip().split("\n")[-1])
    with open(out) as fh:
        return json.load(fh)


def shell_reads_named_by_the_list(listing, lines, copy_dir=None, texts_dir=None, stamp=None):
    """the shell opens over the tree that the list names (no src/), and every module it loads from the tree and every file it opens under the tree is a file of that tree; a file it needs and the list does not name stops it BY NAME."""
    with Scratch() as d:
        tree = os.path.join(d, "tree")
        scratch_tree(tree, listing, copy_dir, texts_dir, stamp)
        got = run_shell(tree, lines)
        for rel in got["modules"]:
            assert os.path.isfile(os.path.join(tree, rel)), rel
        assert not [m for m in got["modules"] if m.startswith("src/")], "a module of src/ is loaded"
        return got


class TestTheShellReadsWhatTheListNames(unittest.TestCase):
    def test_the_shell_starts_over_the_tree_the_list_names_and_one_typed_act_is_stored(self):
        """over the kept copy (no stamp: the host's way, the shell's own tests'): the tree that the list names opens the shell to its prompt and one typed act is answered."""
        got = shell_reads_named_by_the_list(tree_list(), ["CREATE-OP sk1-op sk1-op"])
        self.assertEqual(got["rc"], 0)
        screen = "\n".join(got["stdout"])
        self.assertIn("> CREATE-OP sk1-op sk1-op", screen)
        self.assertNotIn("REFUSE", screen.split("> CREATE-OP sk1-op sk1-op")[1])

    def test_a_file_the_shell_reads_that_the_list_does_not_name_reds_by_name(self):
        """the start's own module is read only where a stamp stands: its plant runs stamped (over the kept copy the start refuses, which is the shell's answer and no fault of the tree)."""
        shell_reads_named_by_the_list(tree_list(), [], stamp=True)                     # the control: the full list, stamped: the start is reached and answers
        for name, stamped in (("experiment/shell/mr_live.py", None), ("tools/constitution/write_acts.py", None), ("experiment/shell/start.py", True)):
            short = [e for e in tree_list() if e != name]
            self.assertEqual(len(short), len(tree_list()) - 1, name)
            try:
                shell_reads_named_by_the_list(short, [], stamp=stamped)
            except AssertionError as e:
                self.assertIn(os.path.splitext(os.path.basename(name))[0], str(e), "the red does not name the file: %s" % e)
            else:
                self.fail("the shell started with %s left out of the list" % name)


@unittest.skipUnless(MADE, "SK1_MADE names the out folder of one `stick_copy.py make`")
class TestOverTheMadeCopy(unittest.TestCase):
    def test_the_made_copy_passes_the_check_for_its_own_commit(self):
        commit = sc.read_record(os.path.join(MADE, sc.RECORD_NAME))["commit"]
        rec = sc.check(commit, MADE)
        self.assertEqual(rec["commit"], commit)

    @unittest.skipUnless(REFERENCE, "SK1_REFERENCE names a copy made by the chain's own steps")
    def test_the_made_copy_equals_the_copy_of_the_chains_own_steps(self):
        for name in ("candidate-founding.lines", "candidate-names.tsv"):
            self.assertEqual(sc.sha256_file(os.path.join(MADE, "carry", sc.COPY_REL, name)), sc.sha256_file(os.path.join(REFERENCE, name)), name)
        mine = sc.files_list(os.path.join(MADE, "carry", sc.COPY_REL, "blobs"))
        theirs = sc.files_list(os.path.join(REFERENCE, "blobs"))
        self.assertEqual(mine, theirs)

    def test_the_shell_opens_over_the_made_copy_with_its_texts_and_the_attestation_is_allowed(self):
        got = shell_reads_named_by_the_list(tree_list(), ["CREATE-OP sk1-op sk1-op"], os.path.join(MADE, "carry", sc.COPY_REL), os.path.join(MADE, "carry", sc.TEXTS_REL))
        self.assertEqual(got["rc"], 0)
        self.assertTrue([ln for ln in got["stdout"] if "attestation" in ln.lower()], "the start's line is not on the screen")


if __name__ == "__main__":
    unittest.main()
