# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E BUILD 1B-2 — THE TREE KEEPS NO COPY; ONE PLACE ON THE HOST, BY THE SEED. Each test states a fact of the one place and its finder (tools/probe/stick_copy.py: place_of, find, check by seed, carried_entries):
the tree holds none of the three folders; a made copy lives in one folder named by its seed-digest, outside the repository; the finder refuses by name where none is made; a copy whose record's seed differs from its
folder's name is refused by check; a table kept beside the copy is no file of the carry; no live reader of the tree reads a copy of the tree. Plants (each must be seen to refuse): a reader pointed back at the tree's copy;
the finder over a seed with no made copy; a copy whose record's seed-digest is not its folder's name. No made copy is needed to run this module; no lab; no stick."""
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)
from tools.probe import stick_copy as sc          # noqa: E402

THREE = ("experiment/shell/copy", "experiment/shell/texts", "experiment/shell/programs")
# the readers of a copy, by path (the plan's list; the stick's own layout names stay in the maker and the layout tests and read no copy of the tree)
READERS = ("experiment/shell/shell.py", "experiment/shell/shell_texts.py", "experiment/shell/shell_programs.py", "experiment/shell/make/make_texts.py", "experiment/shell/make/make_mr_programs.py",
           "experiment/shell/tests/shell_helpers.py", "experiment/shell/tests/test_shell.py", "experiment/shell/tests/test_shell_texts.py", "experiment/shell/tests/test_shell_mr_programs.py",
           "tests/test_awigos_sh1_k27_each_source_file_of_the_stick_names_its_licence.py", "tests/test_awigos_sh1_s3a_the_sticks_tree_of_the_shell_and_its_stamp.py",
           "tests/test_awigos_sw6e_pr1_the_stick_makes_the_programs_rows_over_its_own_copy.py", "tests/test_awigos_sw6e_rl1d_the_stamper_reads_the_copys_duty_rows.py",
           "tests/test_awigos_sw6e_rl1_the_owners_setting_probes.py", "tests/test_awigos_sw6e_sk1_the_stick_carries_the_law_of_its_own_commit.py",
           "tests/test_awigos_sw6e_vn1_a_view_names_a_thing_by_a_reading.py", "tests/test_awigos_sw6e_gr1_the_writer_grows_its_record.py", "tests/test_awigos_sw6e_st1_the_sticks_start_makes_the_attestation.py",
           "tests/test_release_lab_reads_of_a_given_image.py", "tools/probe/stick_start.py")
# a line of code that names the tree's own copy, texts or programs folder as the place to read: the old default of the shell, a join under the repository, a join under the shell's folder
TREE_COPY_READ = re.compile(r"DEFAULT_COPY|os\.path\.join\((?:REPO|ROOT), *\"experiment\", *\"shell\", *\"(?:copy|texts|programs)\"|os\.path\.join\((?:SHELL_DIR|SHELL), *\"(?:copy|texts|programs)\"\)"
                            r"|os\.path\.join\((?:REPO|ROOT), *\"experiment/shell/(?:copy|texts|programs)")          # (the copy beside the shell on the stick, os.path.join(HERE, "copy"), is the laid tree's own and is no read of the tree's)


def read(rel):
    with open(os.path.join(REPO, rel), encoding="utf-8") as fh:
        return fh.read()


def reads_the_trees_copy(text):
    """-> the code lines of a source text that name the tree's own copy, texts or programs folder as a place to read (a comment line is no read)."""
    return [ln for ln in text.split("\n") if TREE_COPY_READ.search(ln) and not ln.lstrip().startswith("#")]


def git(*args):
    return subprocess.run(["git", "-C", REPO] + list(args), capture_output=True, text=True).stdout


class TestTheTreeHoldsNone(unittest.TestCase):
    def test_none_of_the_three_folders_is_tracked(self):
        self.assertEqual(git("ls-files", "--", *THREE).strip(), "")

    def test_no_live_reader_reads_a_copy_of_the_tree(self):
        for rel in READERS:
            self.assertEqual(reads_the_trees_copy(read(rel)), [], rel)

    def test_plant_a_reader_pointed_back_at_the_trees_copy_is_caught(self):
        for planted in ('COPY = os.path.join(REPO, "experiment", "shell", "copy")', 'DEFAULT_COPY = os.path.join(HERE, "copy")', 'ap.add_argument("--copy", default=os.path.join(SHELL, "copy"))',
                        'x = os.path.join(REPO, "experiment/shell/texts")'):
            self.assertTrue(reads_the_trees_copy("a = 1\n" + planted + "\nb = 2\n"), planted)
        self.assertEqual(reads_the_trees_copy("# DEFAULT_COPY is gone\nCOPY = stick_copy.copy_path()\n"), [])          # the control: a comment and the finder's road are no read

    def test_the_two_makers_take_their_copy_from_their_arguments_alone(self):
        for rel in ("experiment/shell/make/make_texts.py", "experiment/shell/make/make_mr_programs.py"):
            text = read(rel)
            self.assertIn('"--copy", required=True', text, rel)
            self.assertIn('"--out", required=True', text, rel)


class TestTheOnePlace(unittest.TestCase):
    def test_the_place_lies_outside_the_repository_and_a_copy_is_named_by_its_seed(self):
        self.assertNotEqual(os.path.commonpath([REPO, os.path.abspath(sc.PLACE)]), REPO)
        seed = "ab" * 32
        self.assertEqual(sc.place_of(seed), os.path.join(sc.PLACE, seed))
        with self.assertRaises(sc.CopyRefused):
            sc.place_of("not-a-seed")

    def test_the_seed_of_a_commit_is_the_one_the_make_records_and_two_calls_agree(self):
        self.assertEqual(sc.seed_digest("HEAD"), sc.seed_digest("HEAD"))
        self.assertRegex(sc.seed_digest("HEAD"), "^[0-9a-f]{64}$")

    def test_make_refuses_an_out_folder_inside_the_repository(self):
        with self.assertRaises(sc.CopyRefused):
            sc.make("HEAD", os.path.join(REPO, "experiment", "runs", "tmp", "b1b2-never"))
        self.assertFalse(os.path.exists(os.path.join(REPO, "experiment", "runs", "tmp", "b1b2-never")))

    def test_a_table_kept_beside_the_copy_is_no_file_of_the_carry(self):
        d = tempfile.mkdtemp(prefix="b1b2-carry-")
        try:
            os.makedirs(os.path.join(d, "experiment", "shell", "copy"))
            with open(os.path.join(d, "experiment", "shell", "copy", "a"), "w") as fh:
                fh.write("x")
            with open(os.path.join(d, "experiment", "shell", "WRITE-ACTS.tsv"), "w") as fh:
                fh.write("table")
            self.assertEqual([p for p, _ in sc.carried_entries(d)], ["experiment/shell/copy/a"])
            with open(os.path.join(d, "experiment", "shell", "other.tsv"), "w") as fh:
                fh.write("table")
            self.assertEqual(len(sc.carried_entries(d)), 2)          # the control: any other file beside the copy is counted
        finally:
            shutil.rmtree(d, ignore_errors=True)


class TestTheFinder(unittest.TestCase):
    """(second sitting) the key of a copy is THE FILES ITS CHAIN OPENED, each with its sha256, recorded by the make: the finder accepts a copy when those files are byte-equal in the commit."""
    FLAGS = "planning/method/AWIG-CHAIN-FLAGS.txt"          # a file of the commit; any file of the commit serves as the one the chain opened

    def setUp(self):
        self.old, self.tmp = sc.PLACE, tempfile.mkdtemp(prefix="b1b2-place-")
        sc.PLACE = self.tmp
        self.commit = sc.commit_of("HEAD")

    def tearDown(self):
        sc.PLACE = self.old
        shutil.rmtree(self.tmp, ignore_errors=True)

    def sha_in_commit(self, path):
        import hashlib
        return hashlib.sha256(subprocess.run(["git", "-C", REPO, "show", "%s:%s" % (self.commit, path)], capture_output=True).stdout).hexdigest()

    def folder_with(self, opened, name=None):
        """a one-place folder whose version-2 record names the opened files {path: sha256} and the key the commit holds (the making inputs, the names of the top, the maker): the finder reads it as keyed."""
        name = name or ("c" * 64)
        f = os.path.join(self.tmp, name)
        os.makedirs(os.path.join(f, "carry", sc.COPY_REL))
        with open(os.path.join(f, sc.FILES_NAME), "w") as fh:
            fh.write("")
        lines = ["STICK-COPY-RECORD 2", "commit %s" % ("1" * 40), "source git-archive of the commit; the working tree is never read", "seed-digest %s" % name]
        lines += ["opened-file %s %s" % (h, p) for p, h in opened.items()]
        lines += ["key-file %s %s" % (self.sha_in_commit(p), p) for p in KEY_FILES]
        lines += ["key-folder %s %s" % (ROOT_DIGEST, ".")]
        lines += ["key-maker %s" % maker_digest()]
        with open(os.path.join(f, sc.RECORD_NAME), "w") as fh:
            fh.write("\n".join(lines) + "\n")
        return f

    def test_plant_the_finder_over_no_made_copy_refuses_by_name_with_the_make_command(self):
        with self.assertRaises(sc.CopyRefused) as cm:
            sc.find("HEAD")
        msg = str(cm.exception)
        self.assertIn("no made copy of commit", msg)
        self.assertIn("make --commit", msg)
        env = dict(os.environ)
        os.environ.pop("AWIG_SHELL_COPY", None)          # the finder's road alone: where AWIG_SHELL_COPY is set it wins by design
        try:
            with self.assertRaises(sc.CopyRefused):
                sc.copy_path("HEAD")
            os.environ["AWIG_SHELL_COPY"] = "/named/by/the/env"          # the control: the named folder wins and the finder is not asked
            self.assertEqual(sc.copy_path("HEAD"), "/named/by/the/env")
        finally:
            os.environ.clear()
            os.environ.update(env)

    def test_plant_a_changed_opened_file_refuses_by_name_and_the_unchanged_one_is_found(self):
        good = self.folder_with({self.FLAGS: self.sha_in_commit(self.FLAGS)})
        self.assertEqual(sc.find("HEAD"), good)          # the control: every opened file byte-equal, the copy is found
        shutil.rmtree(good)
        self.folder_with({self.FLAGS: "0" * 64})
        with self.assertRaises(sc.CopyRefused) as cm:
            sc.find("HEAD")
        self.assertIn(self.FLAGS, str(cm.exception))          # named: the first file that differs
        self.assertIn("not keyed to this commit", str(cm.exception))

    def test_a_file_the_chain_did_not_open_does_not_re_key(self):
        # the record names one opened file only; the commit holds thousands of others (loop.py among them) that no record names: none of them is compared
        f = self.folder_with({self.FLAGS: self.sha_in_commit(self.FLAGS)})
        self.assertIsNone(sc.key_refusal(self.commit, f))
        self.assertNotIn("tools/constitution/loop.py", [p for p, _ in sc.opened_of(open(os.path.join(f, sc.RECORD_NAME)).read())])

    def test_a_record_made_before_the_key_names_no_opened_file_and_is_refused(self):
        f = self.folder_with({})
        self.assertIn("no file that the chain opened", sc.key_refusal(self.commit, f))

    def test_plant_a_copy_whose_records_seed_digest_is_not_its_folders_name_is_refused_by_check(self):
        wrong = self.folder_with({self.FLAGS: self.sha_in_commit(self.FLAGS)}, name="d" * 64)
        renamed = os.path.join(self.tmp, "a-folder-not-named-by-the-seed")
        os.rename(wrong, renamed)
        with self.assertRaises(sc.CopyRefused) as cm:
            sc.check("HEAD", renamed, by_seed=True)
        self.assertIn("named by its seed", str(cm.exception))
        named = os.path.join(self.tmp, "d" * 64)          # the control: the same record in a folder named by its seed passes the name and is refused LATER, for the carry it does not hold
        os.rename(renamed, named)
        with self.assertRaises(sc.CopyRefused) as cm:
            sc.check("HEAD", named, by_seed=True)
        self.assertNotIn("named by its seed", str(cm.exception))
        self.assertIn("holds no", str(cm.exception))

    def test_a_record_of_an_earlier_commit_is_refused_without_the_option_and_passes_the_commit_check_with_it(self):
        f = self.folder_with({self.FLAGS: self.sha_in_commit(self.FLAGS)}, name="e" * 64)
        with self.assertRaises(sc.CopyRefused) as cm:
            sc.check("HEAD", f, seed="e" * 64)
        self.assertIn("another commit", str(cm.exception))
        with self.assertRaises(sc.CopyRefused) as cm:
            sc.check("HEAD", f, by_seed=True)
        self.assertNotIn("another commit", str(cm.exception))


# (SW6E 0A) the key of a version-2 copy as the commit holds it: the making inputs, the names of the top, the maker. The finder's own digests must equal these.
KEY_FILES = (sc.FLAGS_PATH, sc.SIDE_PATH, "src/awigos/founding/founding-pack.json", "planning/method/AWIG-HELD-WORLD-COPY-govos-w4-rec-2026-09-10.jsonl", "planning/evidence/C9-P5c0-THE-COPIER-WALK-SPIKE/Q1-hash-acts.txt")
FLAGS_TEXT = "\n".join([
    "MAKING-STEPS 1 2a 3 4 6",
    "        cp src/awigos/founding/founding-pack.json                          D/pack-copy.json       sha256 " + "0" * 64,
    "        cp planning/method/AWIG-HELD-WORLD-COPY-govos-w4-rec-2026-09-10.jsonl  D/held-copy.jsonl  sha256 " + "0" * 64,
    "        cp planning/evidence/C9-P5c0-THE-COPIER-WALK-SPIKE/Q1-hash-acts.txt  D/stream-copy.txt  sha256 " + "0" * 64,
    "  1b  python3 -I tools/refound/new_founding.py --pack D/pack-copy.json --held-world D/held-copy.jsonl --obs-stream D/stream-copy.txt --out <RUNDIR> FLAGS_DRIVER",
    "      FLAGS_DRIVER = --round --by-reference",
    "  python3 -I tools/constitution/born_in_candidate.py DEFDIR --out OUT --plants",
    "  python3 -I tools/refound/genesis_order.py DIR --out OUT --rowcheck --plants",
    "  python3 -I tools/refound/oath_row.py DIR --out OUT --blobs BLOBS",
    "  python3 -I tools/constitution/declared_in_record.py --in <step 4's OUT> --out OUTDIR --write-only",
    "planning/evidence/AWIG-NF1B1-*/run-flag-on/blobs",
]) + "\n"
ROOT_NAMES = sorted(set(s.split("/", 1)[0] for s in sc.CHAIN_SEED if not s.startswith(":(exclude)")))


def names_digest(names):
    return hashlib.sha256("".join("%s\n" % n for n in names).encode("utf-8")).hexdigest()


ROOT_DIGEST = names_digest(ROOT_NAMES)


def maker_digest():
    with open(sc.__file__, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


class TestTheKeyHoldsItsInputs(unittest.TestCase):
    """(SW6E 0A) THE KEY OF A VERSION-2 COPY HOLDS EVERY INPUT OF ITS MAKING. Each plant edits one input in a temp repository (a commit of its own; its working tree is not touched) and sees the finder refuse it BY NAME. A paper no step reads, and a file of a listed folder that no step opens, leave the copy found; a make over the first runs no step. The temp repository holds only seed paths, so the names it holds are the seed's."""
    PAPER = "planning/method/PAPER-NO-STEP-READS.md"
    OPENED = "tools/refound/opened_by_step.py"
    LISTED = "experiment/shell/mr_specs"
    FILES = {
        sc.FLAGS_PATH: FLAGS_TEXT.encode("utf-8"),
        "planning/evidence/AWIG-NF1B1-plant/run-flag-on/blobs/payload.txt": b"payload\n",
        sc.SIDE_PATH: b"kind\tname\taxis\tvalue\tnote\n",
        KEY_FILES[2]: b"{}\n",
        KEY_FILES[3]: b"{}\n",
        KEY_FILES[4]: b"0\n",
        PAPER: b"a paper no step reads\n",
        OPENED: b"print(1)\n",
        LISTED + "/spec-one.tsv": b"id\tname\n",
    }

    def setUp(self):
        self.old_root, self.old_place = sc.ROOT, sc.PLACE
        self.repo = tempfile.mkdtemp(prefix="b1b2-key-repo-")
        self.place = tempfile.mkdtemp(prefix="b1b2-key-place-")
        sc.ROOT, sc.PLACE = self.repo, self.place
        self.g("init", "-q")
        for path, body in self.FILES.items():
            full = os.path.join(self.repo, path)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "wb") as fh:
                fh.write(body)
        self.stand_ins()
        self.g("add", "-A")
        self.g("-c", "user.name=plant", "-c", "user.email=plant@localhost", "commit", "-q", "-m", "base")
        self.c0 = self.g("rev-parse", "HEAD").strip()

    def stand_ins(self):
        """a file under every positive spec of CHAIN_SEED that the temp repository lacks, so that git archive of the seed runs over it as it runs over the real commit (the specs would match nothing otherwise)."""
        for spec in sc.CHAIN_SEED:
            if spec.startswith(":(exclude)"):
                continue
            path = spec.replace("*", "plant")
            rel = path if path.endswith(".py") else path.rstrip("/") + "/plant-stand-in.txt"
            full = os.path.join(self.repo, rel)
            if not os.path.exists(full):
                os.makedirs(os.path.dirname(full), exist_ok=True)
                with open(full, "wb") as fh:
                    fh.write(b"stand-in\n")

    def tearDown(self):
        sc.ROOT, sc.PLACE = self.old_root, self.old_place
        shutil.rmtree(self.repo, ignore_errors=True)
        shutil.rmtree(self.place, ignore_errors=True)

    def g(self, *args, env=None, data=None):
        r = subprocess.run(["git", "-C", self.repo] + list(args), capture_output=True, env=env, input=data)
        if r.returncode != 0:
            raise AssertionError("git %s: %s" % (args[0], r.stderr.decode("utf-8", "replace")[:200]))
        return r.stdout.decode("utf-8", "replace")

    def commit_with(self, changes, parent=None):
        """a commit of the temp repository: the parent's files with the changed ones {path: bytes}, made in an index of its own (the working tree is not touched)."""
        parent = parent or self.c0
        env = dict(os.environ, GIT_INDEX_FILE=os.path.join(self.repo, ".git", "plant-index"), GIT_AUTHOR_NAME="plant", GIT_AUTHOR_EMAIL="plant@localhost", GIT_COMMITTER_NAME="plant", GIT_COMMITTER_EMAIL="plant@localhost")
        self.g("read-tree", parent, env=env)
        for path, body in changes.items():
            blob = self.g("hash-object", "-w", "--stdin", env=env, data=body).strip()
            self.g("update-index", "--add", "--cacheinfo", "100644,%s,%s" % (blob, path), env=env)
        tree = self.g("write-tree", env=env).strip()
        return self.g("commit-tree", tree, "-p", parent, "-m", "plant", env=env).strip()

    def sha_of(self, commit, path):
        return hashlib.sha256(subprocess.run(["git", "-C", self.repo, "show", "%s:%s" % (commit, path)], capture_output=True).stdout).hexdigest()

    def names_of(self, commit, folder):
        args = ["ls-tree", "--name-only", "-z", commit] + ([] if folder == "." else ["--", folder + "/"])
        return sorted(set(p.rsplit("/", 1)[-1] for p in self.g(*args).split("\0") if p))

    def record(self, version="2", keyed=True, name=None, maker=None):
        """the one-place folder of the copy made at the base commit: its record names the opened file and, for version 2, the key as the base commit holds it (a plant changes one line by the arguments)."""
        name = name or ("c" * 64)
        f = os.path.join(self.place, name)
        os.makedirs(os.path.join(f, "carry", sc.COPY_REL))
        open(os.path.join(f, sc.FILES_NAME), "w").close()
        lines = ["STICK-COPY-RECORD %s" % version, "commit %s" % self.c0, "source git-archive of the commit; the working tree is never read", "seed-digest %s" % name]
        lines += ["opened-file %s %s" % (self.sha_of(self.c0, self.OPENED), self.OPENED)]
        if version == "2" and keyed:
            lines += ["key-file %s %s" % (self.sha_of(self.c0, p), p) for p in KEY_FILES]
            lines += ["key-folder %s %s" % (names_digest(self.names_of(self.c0, F)), F) for F in (".", self.LISTED)]
            lines += ["key-maker %s" % (maker or maker_digest())]
        with open(os.path.join(f, sc.RECORD_NAME), "w") as fh:
            fh.write("\n".join(lines) + "\n")
        return f

    def refused_naming(self, commit, *names):
        with self.assertRaises(sc.CopyRefused) as cm:
            sc.find(commit)
        msg = str(cm.exception)
        self.assertIn("not keyed to this commit", msg)
        for n in names:
            self.assertIn(n, msg)

    def test_control_every_input_as_the_commit_holds_it_finds_the_copy(self):
        f = self.record()
        self.assertEqual(sc.find(self.c0), f)

    def test_a_paper_no_step_reads_edited_leaves_the_copy_found_and_a_make_runs_no_step(self):
        f = self.record()
        c1 = self.commit_with({self.PAPER: b"a paper no step reads, edited\n"})
        self.assertEqual(sc.find(c1), f)
        ran = []

        def no_step(*args, **kwargs):
            ran.append(args)
            raise AssertionError("a step ran")
        real, sc.run_step = sc.run_step, no_step
        try:
            text = sc.make(c1)
        finally:
            sc.run_step = real
        self.assertEqual(ran, [])
        self.assertEqual(text, sc.read_text(os.path.join(f, sc.RECORD_NAME)))

    def test_an_unopened_file_of_a_listed_folder_edited_leaves_the_copy_found(self):
        f = self.record()
        self.assertEqual(sc.find(self.commit_with({self.LISTED + "/spec-one.tsv": b"id\tname\tedited\n"})), f)

    def test_plant_the_flags_file_edited_is_refused_by_name(self):
        self.record()
        self.refused_naming(self.commit_with({sc.FLAGS_PATH: b"flags of the chain, edited\n"}), sc.FLAGS_PATH)

    def test_plant_the_side_file_edited_is_refused_by_name(self):
        self.record()
        self.refused_naming(self.commit_with({sc.SIDE_PATH: b"kind\tname\taxis\tvalue\tnote\nrule\tR-NEW\tx\ty\t\n"}), sc.SIDE_PATH)

    def test_plant_each_copy_source_edited_is_refused_by_name(self):
        self.record()
        for src in KEY_FILES[2:]:
            with self.subTest(src=src):
                self.refused_naming(self.commit_with({src: b"edited\n"}), src)

    def test_plant_a_file_added_to_a_listed_folder_is_refused_by_name_and_so_is_its_edit(self):
        self.record()
        added = self.LISTED + "/spec-two.tsv"
        c_added = self.commit_with({added: b"id\tname\n"})
        self.refused_naming(c_added, self.LISTED)
        self.refused_naming(self.commit_with({added: b"id\tname\tedited\n"}, parent=c_added), self.LISTED)

    def test_plant_a_version_1_record_is_refused_by_name(self):
        f = self.record(version="1", name="d" * 64)
        with self.assertRaises(sc.CopyRefused) as cm:
            sc.find(self.c0)
        self.assertIn("d" * 64, str(cm.exception))
        self.assertIn("version 1", str(cm.exception))
        self.assertTrue(os.path.isdir(f))

    def test_plant_a_record_naming_another_maker_is_refused_by_name(self):
        self.record(maker="0" * 64)
        with self.assertRaises(sc.CopyRefused) as cm:
            sc.find(self.c0)
        self.assertIn("stick_copy.py", str(cm.exception))

    def test_plant_a_version_2_record_with_no_key_is_refused(self):
        self.record(keyed=False)
        with self.assertRaises(sc.CopyRefused) as cm:
            sc.find(self.c0)
        self.assertIn("no key", str(cm.exception))



if __name__ == "__main__":
    unittest.main()
