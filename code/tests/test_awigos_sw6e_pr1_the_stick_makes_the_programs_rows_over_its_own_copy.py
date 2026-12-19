# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · machine register. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""AWIG-SW6E-PART-PR-1 - THE STICK MAKES THE PROGRAMS' ROWS OVER ITS OWN COPY (planning/exec/AWIG-SW6E-PART-PR-1-THE-STICK-MAKES-THE-PROGRAMS-ROWS-OVER-ITS-OWN-COPY.md).
The binding read for tests/suite_classes.py is the stick maker: tools/probe/stick_copy.py (and the list of files, tools/probe/make-stick.sh).
Plants (each must be seen to refuse): programs' rows made over another copy; a carry without experiment/shell/programs/; a seed without a root that the programs' step's trace names.
The live case runs when PR1_MADE names the out folder of one `stick_copy.py make` (its record, its carry and, made under STICK_COPY_TRACE=1, its trace of the programs' step)."""
import os
import shutil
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

MAKE_STICK = os.path.join(REPO, "tools", "probe", "make-stick.sh")
MADE = os.environ.get("PR1_MADE")
SEED_DIGEST = "feed"


def commit():
    return sc.commit_of("HEAD")


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


def fake_folder(top, n=3, t=2, p=2, programs_first=None, over=None, with_programs=True):
    """a made folder in miniature: n copy lines, t texts lines, p programs lines, ids as line_form gives them; the record as make writes it (the digests of the list and of the seed are the file's own)."""
    carry = os.path.join(top, "carry")
    spans = ((sc.COPY_REL, 0, n), (sc.TEXTS_REL, n, t), (sc.PROGRAMS_REL, n + t, p))
    for rel, start, count in spans:
        if rel == sc.PROGRAMS_REL and not with_programs:
            continue
        first = start + 1 if (rel != sc.PROGRAMS_REL or programs_first is None) else programs_first
        write(os.path.join(carry, rel, "candidate-founding.lines"), "".join("row %d\n" % i for i in range(count)))
        write(os.path.join(carry, rel, "candidate-names.tsv"), "".join("%s\tname-%d\n" % (line_form.id_text(first + i), i) for i in range(count)))
    entries = sc.files_list(carry)
    write(os.path.join(top, sc.FILES_NAME), sc.list_text(entries))
    rec = ["STICK-COPY-RECORD 1", "commit %s" % commit(), "source git-archive of the commit; the working tree is never read", "seed-digest %s" % SEED_DIGEST,
           "copy-lines %d" % n, "step6-exit 0", "step6-made-over step4-lines %d added 1" % (n - 1), "texts-lines %d" % t, "texts-made-over copy-lines %d" % n,
           "programs-lines %d" % p, "programs-first-id %s" % (line_form.id_text(n + t + 1) if programs_first is None else line_form.id_text(programs_first)),
           "programs-made-over %s" % (over or "copy-lines %d texts-lines %d" % (n, t)),
           "files %d" % len(entries), "copy-digest %s" % sc.list_digest(entries)]
    write(os.path.join(top, sc.RECORD_NAME), "\n".join(rec) + "\n")
    return top


class TheCheckRefusesThePrograms(unittest.TestCase):
    def setUp(self):
        self.top = tempfile.mkdtemp(prefix="pr1-")
        self.addCleanup(shutil.rmtree, self.top, True)

    def check(self):
        return sc.check("HEAD", self.top, seed=SEED_DIGEST)

    def test_control_rows_made_over_this_copy_are_carried(self):
        fake_folder(self.top)
        rec = self.check()
        self.assertEqual(rec["programs-first-id"], line_form.id_text(len(rec["copy-lines"]) and int(rec["copy-lines"]) + int(rec["texts-lines"]) + 1))

    def test_plant_rows_made_over_another_copy_are_refused(self):
        fake_folder(self.top, programs_first=7 + 1 + 3)                 # their first id names a line far from the line after this copy and its texts
        with self.assertRaises(sc.CopyRefused) as cm:
            self.check()
        self.assertIn("programs' first thing", str(cm.exception))

    def test_plant_a_record_that_names_another_copy_is_refused(self):
        fake_folder(self.top, over="copy-lines 99 texts-lines 2")
        with self.assertRaises(sc.CopyRefused) as cm:
            self.check()
        self.assertIn("programs' rows were made over", str(cm.exception))

    def test_plant_a_carry_without_the_programs_is_refused(self):
        fake_folder(self.top, with_programs=False)
        with self.assertRaises(sc.CopyRefused) as cm:
            self.check()
        self.assertIn(sc.PROGRAMS_REL, str(cm.exception))

    def test_plant_a_programs_names_table_removed_after_the_record_is_refused(self):
        fake_folder(self.top)
        os.remove(os.path.join(self.top, "carry", sc.PROGRAMS_REL, "candidate-names.tsv"))
        with self.assertRaises(sc.CopyRefused):
            self.check()


def roots_missing(opened, seed):
    """-> the tree-relative paths in opened (paths under <work>/tree/ or already relative) that no root of the seed holds (a root is a path or a pattern over one name)."""
    import fnmatch
    miss = []
    for p in opened:
        rel = p.split("/tree/", 1)[1] if "/tree/" in p else p
        if rel.endswith((".pyc", ".pyo")) or "__pycache__" in rel:
            continue
        if not any(rel == r or rel.startswith(r.rstrip("/") + "/") or fnmatch.fnmatch(rel, r) for r in seed):
            miss.append(rel)
    return sorted(set(miss))


TRACED = ["experiment/shell/make/make_mr_programs.py", "experiment/shell/mr_engine.py", "experiment/base/store.py", "experiment/base/atoms.py",
          "experiment/asrows/calc/MEANINGS.tsv", "experiment/shell/mr_specs/calc/MEANINGS.tsv", "tools/constitution/loop.py", "tools/refound/line_form.py"]


class TheTextsMakerAcceptsNoRefusalAtItsLines(unittest.TestCase):
    """PART PR-1 [M1]: beyond the copy's own refusals, no check refuses any row at the texts' lines."""

    def setUp(self):
        sys.path.insert(0, os.path.join(REPO, "experiment", "shell", "make"))
        self.addCleanup(sys.path.remove, os.path.join(REPO, "experiment", "shell", "make"))
        import make_texts
        self.mt = make_texts

    def test_control_only_the_copys_own_refusals_pass(self):
        reds = [(None, "c1", "x", "y"), (4, "c5region", "x", "y")]
        self.assertEqual(self.mt.check_reds(reds, 10, 3), (2, 0))

    def test_plant_a_text_row_refused_by_any_check_reds_the_maker(self):
        for check in ("c5region", "c1", "c7"):
            with self.assertRaises(self.mt.MakingRefused, msg=check):
                self.mt.check_reds([(12, check, "x", "y")], 10, 3)


class TheSeedHoldsWhatTheTraceNames(unittest.TestCase):
    def test_the_seed_holds_every_file_of_the_known_trace(self):
        self.assertEqual(roots_missing(TRACED, sc.CHAIN_SEED), [])

    def test_plant_a_seed_without_a_root_the_trace_names_reds(self):
        for root in ("experiment/base", "experiment/shell/mr_engine.py", "experiment/asrows", "experiment/shell/mr_specs"):
            seed = tuple(r for r in sc.CHAIN_SEED if r != root)
            self.assertNotEqual(roots_missing(TRACED, seed), [], "the seed without %s was not refused" % root)

    @unittest.skipUnless(MADE, "PR1_MADE names the out folder of one `stick_copy.py make` made under STICK_COPY_TRACE=1")
    def test_live_the_trace_of_the_programs_step_is_inside_the_seed(self):
        opens = os.path.join(MADE, "work", "trace", "programs.opens")
        with open(opens, encoding="utf-8") as fh:
            names = [ln.strip() for ln in fh if "/tree/" in ln]
        self.assertTrue(names, "the trace names no file of the tree")
        self.assertEqual(roots_missing(names, sc.CHAIN_SEED), [])


class TheStickListCarriesThePrograms(unittest.TestCase):
    def setUp(self):
        with open(MAKE_STICK, encoding="utf-8") as fh:
            self.ms = fh.read()

    def test_the_tree_list_carries_the_programs_folder_once(self):
        start = self.ms.index('SHELL_TREE_LIST="')
        end = self.ms.index('"\n', start)
        self.assertEqual(self.ms[start:end].split().count("experiment/shell/programs/"), 1)

    def test_the_seeds_programs_are_removed_in_the_guest_and_the_digest_covers_them(self):
        self.assertIn("'$GD/clean/$SHELL_PROGRAMS_PATH'", self.ms)
        self.assertIn("find $SHELL_COPY_PATH $SHELL_TEXTS_PATH $SHELL_PROGRAMS_PATH -type f", self.ms)
        self.assertLess(self.ms.index("rm -rf -- '$GD/clean/$SHELL_COPY_PATH'"), self.ms.index('tar -C "$CARRY/carry" --exclude=WRITE-ACTS.tsv -cf -'))

    def test_the_makers_programs_step_types_no_chain_flag_and_runs_after_the_texts(self):
        with open(os.path.join(REPO, "tools", "probe", "stick_copy.py"), encoding="utf-8") as fh:
            src = fh.read()
        self.assertLess(src.index('run_step("texts"'), src.index('run_step("programs"'))
        self.assertNotIn("--no-decider", src)                           # the maker's own decider check is kept


@unittest.skipUnless(MADE, "PR1_MADE names the out folder of one `stick_copy.py make`")
class TheMadeFolder(unittest.TestCase):
    def test_check_exit_zero_and_the_record_names_what_the_rows_were_made_over(self):
        rec = sc.check("HEAD" if os.environ.get("PR1_COMMIT") is None else os.environ["PR1_COMMIT"], MADE)
        n, t = int(rec["copy-lines"]), int(rec["texts-lines"])
        self.assertEqual(rec["programs-made-over"], "copy-lines %d texts-lines %d" % (n, t))
        self.assertEqual(rec["programs-first-id"], line_form.id_text(n + t + 1))


if __name__ == "__main__":
    unittest.main()
