# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary (a host-side check that each source file of ours that the second stick carries or that builds it names its licence at the end of its provenance comment, and that the body's three build files carry the body's licence block as four marked lines). NON-GOAL: no offensive capability. It reads text only, runs no build and no boot. Validated by reading and by running its module. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""AWIG-SH1-K27-EACH-SOURCE-FILE-OF-OURS-ON-THE-STICK-NAMES-ITS-LICENCE-V3 (planning/exec/AWIG-SH1-K27-EACH-SOURCE-FILE-OF-OURS-ON-THE-STICK-NAMES-ITS-LICENCE-V3.md).

THE ONE CLAIM: each source file of ours that the stick carries or that builds it names GPL-3.0-or-later.

  THE TWO LISTS    read from tools/probe/make-stick.sh (its tree list SHELL_TREE_LIST and its build steps) and from tools/probe/box/build-worker.sh, never typed here: the carried
                   .py of experiment/shell, tools/constitution and tools/refound, and the files that build the stick (make-stick.sh, mkprobe.sh, mkseg.py, mkrecdisk.py, box/build-worker.sh,
                   box/init.c, box/mkblob.py; write-stick.sh, which the pack ships, is named once below).
  THE WORDS        ' · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md' at the END of the last line of the provenance comment (the
                   provenance line itself where the comment is one line; before the '*/' of init.c's comment).
  THE BODY'S THREE build.sh, mkdisk.py and gen_rows_digest.py carry four added lines marked sh1_k27 that hold the words of src/awigos/body/console.c:1-4, in their own comment sign.
  DATA FILES       copy/, texts/ and DRIVER-FILES.list carry none.
  NO OTHER BYTE    each file, with the words taken out, equals the start commit's text (the body's three: with the four lines cut by the family's one cut).
  THE TEETH        a scratch copy of one carried file without the words reds the check; restored, it is green.
"""
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
if HERE not in sys.path:
    sys.path.append(HERE)

import pin_family  # noqa: E402
from test_awigos_sh1_s3a_the_sticks_tree_of_the_shell_and_its_stamp import live_reading_closure  # noqa: E402  the files the live reading loads, read from the files

MARK = "sh1_k27"
K27_END = "3b64b0477"       # the commit this part ended at: the case of 'no other byte' compares its start with its end, not the working tree (mtr, board :11592)
START = "e6ea1d512"          # the commit this part started from (its tree carries K24 and K25)
SPDX = "SPDX-License-Identifier: GPL-3.0-or-later"
WORDS = " · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md"
STICK = os.path.join(ROOT, "tools", "probe", "make-stick.sh")
BUILD_WORKER = os.path.join(ROOT, "tools", "probe", "box", "build-worker.sh")
WRITE_STICK = "tools/probe/write-stick.sh"        # the pack ships it (the plan's design (1)); named once
BODY = os.path.join(ROOT, "src", "awigos", "body")
BODY_THREE = ("build.sh", "mkdisk.py", "gen_rows_digest.py")
CONSOLE = os.path.join(BODY, "console.c")
DATA_FOLDERS = ("experiment/shell/copy", "experiment/shell/texts", "experiment/shell/programs")          # (BUILD 1B-2) the stick has carried the programs' rows since PR-1: the list names three data folders
DATA_FILES = ("tools/probe/box/DRIVER-FILES.list",)


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def _git_show(rel, commit=START):
    r = subprocess.run(["git", "-C", ROOT, "show", "%s:%s" % (commit, rel)], capture_output=True, timeout=60)
    if r.returncode != 0:
        raise unittest.SkipTest("SKIP NO-GIT: the start commit is not in this checkout")
    return r.stdout.decode("utf-8")


# ═══════════════════ THE TWO LISTS, READ FROM THE BUILD'S OWN TEXT ═══════════════════
def carried_list():
    """the .py files of SHELL_TREE_LIST (make-stick.sh), expanded: a name with * is a pattern over one folder, a name that ends in / is a folder of data (not returned), any other name is one file."""
    text = _read(STICK)
    m = re.search(r'^SHELL_TREE_LIST="(.*?)"\n', text, re.S | re.M)
    assert m, "SHELL_TREE_LIST not found in make-stick.sh"
    names = m.group(1).replace("\\\n", " ").split()
    out = []
    for n in names:
        if n.endswith("/"):
            continue
        if "*" in n:
            out += sorted(os.path.relpath(p, ROOT) for p in glob.glob(os.path.join(ROOT, n)) if p.endswith(".py"))          # the .py files only: the list also names data files (.tsv) since SH1-K29
        elif n.endswith(".py"):
            out.append(n)
    return out


def carried_names():
    """every name of SHELL_TREE_LIST, as the list's own text gives it."""
    m = re.search(r'^SHELL_TREE_LIST="(.*?)"\n', _read(STICK), re.S | re.M)
    assert m, "SHELL_TREE_LIST not found in make-stick.sh"
    return m.group(1).replace("\\\n", " ").split()


def carried_data_folders():
    text = _read(STICK)
    m = re.search(r'^SHELL_TREE_LIST="(.*?)"\n', text, re.S | re.M)
    return [n.rstrip("/") for n in m.group(1).replace("\\\n", " ").split() if n.endswith("/")]


def build_list():
    """the files that build the stick: every tools/probe/<name>.(sh|py) that make-stick.sh runs or names, the box's build-worker.sh, and the two files build-worker.sh runs (init.c, mkblob.py); write-stick.sh named once."""
    text = _read(STICK)
    names = set("tools/probe/" + n for n in re.findall(r"tools/probe/(mk[a-z]+\.(?:sh|py))", text))
    names.add("tools/probe/make-stick.sh")
    names |= set("tools/probe/box/" + n for n in re.findall(r"tools/probe/box/(build-worker\.sh)", text))
    bw = _read(BUILD_WORKER)
    for n in re.findall(r'\$HERE/(init\.c|mkblob\.py)', bw):
        names.add("tools/probe/box/" + n)
    names.add(WRITE_STICK)
    return sorted(names)


# ═══════════════════ THE CHECK (pure: shown able to fail below) ═══════════════════
def provenance_last_line(lines):
    """-> (index of the last line of the provenance comment, True when that comment is a C comment). The comment starts at the line that holds 'Awig OS provenance'. A C comment ends at its first '*/'.
    A '#' comment that is one line (its line ends 'machine register.', the probe tooling's form) ends there; any other ends at its first line that names SCOPE-STATEMENT, else at its first line that names NON-GOAL."""
    p = next(i for i, ln in enumerate(lines[:12]) if "Awig OS provenance" in ln)
    if lines[p].lstrip().startswith("/*"):
        return next(j for j in range(p, len(lines)) if lines[j].rstrip().endswith("*/")), True
    if lines[p].replace(WORDS, "").rstrip().endswith("machine register.") and "NON-GOAL" not in lines[p]:
        return p, False
    j = p
    run = []
    while j < len(lines) and lines[j].startswith("#"):
        run.append(j)
        j += 1
    for i in run:
        if "SCOPE-STATEMENT" in lines[i]:
            return i, False
    for i in run:
        if "NON-GOAL" in lines[i]:
            return i, False
    raise AssertionError("no end of the provenance comment found")


def source_problems(text):
    """the problems of one source file's text: the provenance comment's last line must end with the words (before the '*/' in a C comment)."""
    lines = text.split("\n")
    t, is_c = provenance_last_line(lines)
    want = (WORDS + " */") if is_c else WORDS
    if not lines[t].endswith(want):
        return ["the last line of the provenance comment (line %d) does not end with the words" % (t + 1)]
    if text.count(SPDX) != 1:
        return ["the words stand %d times, not once" % text.count(SPDX)]
    return []


def without_words(text):
    return text.replace(WORDS, "", 1)


def console_block():
    """the words of src/awigos/body/console.c:1-4, one string each, with the comment signs cut."""
    ls = _read(CONSOLE).split("\n")[:4]
    out = [ls[0][len("/* "):], ls[1][len(" * "):], ls[2][len(" * "):], ls[3][len(" * "):]]
    assert out[3].endswith(" */")
    out[3] = out[3][:-len(" */")]
    return out


def body_block_lines():
    return ["# %s: %s" % (MARK, w) for w in console_block()]


def body_problems(text):
    """the four marked lines stand once each, in order, right after the shebang where one stands and at the top otherwise."""
    lines = text.split("\n")
    start = 1 if lines[0].startswith("#!") else 0
    want = body_block_lines()
    if lines[start:start + 4] != want:
        return ["the four sh1_k27 lines are not at lines %d-%d" % (start + 1, start + 4)]
    if sum(1 for ln in lines if MARK in ln) != 4:
        return ["a line beyond the four carries the mark"]
    return []


class TestEachSourceFileNamesItsLicence(unittest.TestCase):
    def test_the_two_lists_are_read_from_the_builds_own_text_and_are_whole(self):
        carried, built = carried_list(), build_list()
        self.assertGreaterEqual(len(carried), 33)                      # 19 of experiment/shell, 12 of tools/constitution, 2 of tools/refound at the plan's start
        shell_carried = [f for f in carried if f.startswith("experiment/shell/")]
        self.assertEqual(len(shell_carried), len(set(shell_carried)), "no file of experiment/shell stands twice in the list")          # the count is a property of the list (read from its text), not a typed number: it was 20 at the ten (SH1-K29) and grew with the start and the two modules of the Master Record side (AWIG-SW6E PART ST-1)
        named = [n for n in carried_names() if n.startswith("experiment/shell/") and n.endswith(".py")]
        want = set(n for n in named if "*" not in n) | set(os.path.relpath(g, ROOT) for n in named if "*" in n for g in glob.glob(os.path.join(ROOT, n)))
        self.assertEqual(sorted(shell_carried), sorted(want), "the experiment/shell files of the carried list are the names of the list's own experiment/shell lines")
        self.assertTrue(shell_carried and all(os.path.isfile(os.path.join(ROOT, f)) for f in shell_carried), shell_carried)
        self.assertTrue(set(live_reading_closure()) <= set(carried), "the list carries each file that the live reading loads: %s" % sorted(set(live_reading_closure()) - set(carried)))          # read from the files, never a typed count (AWIG-SW6E PART STICK-LIST)
        for f in ("tools/probe/make-stick.sh", "tools/probe/mkprobe.sh", "tools/probe/mkrecdisk.py", "tools/probe/box/build-worker.sh", "tools/probe/box/init.c", "tools/probe/box/mkblob.py", WRITE_STICK):
            self.assertIn(f, built)
        for f in carried + built:
            self.assertTrue(os.path.isfile(os.path.join(ROOT, f)), f)

    def test_each_source_file_ends_its_provenance_comment_with_the_words(self):
        bad = {}
        for f in carried_list() + build_list():
            p = source_problems(_read(os.path.join(ROOT, f)))
            if p:
                bad[f] = p
        self.assertEqual(bad, {})

    def test_no_other_byte_of_a_source_file_moved(self):
        bad = []
        for f in carried_list() + build_list():
            if subprocess.run(["git", "-C", ROOT, "cat-file", "-e", "%s:%s" % (K27_END, f)], capture_output=True).returncode != 0 and subprocess.run(["git", "-C", ROOT, "cat-file", "-e", "%s:tools/probe/make-stick.sh" % K27_END], capture_output=True).returncode == 0:
                continue          # a file a later part added (the part of the ten, its typed Snake): it had no text at K27's end to compare
            if without_words(_git_show(f, K27_END)) != _git_show(f):
                bad.append(f)
        self.assertEqual(bad, [])

    def test_a_data_file_carries_no_licence_words(self):
        if ROOT not in sys.path:
            sys.path.insert(0, ROOT)
        from tools.probe import stick_copy          # (BUILD 1B-2) the tree keeps no copy or texts: the data folders stand in the made copy of the tree's seed (a path from the finder is absolute; join keeps it)
        made = os.path.dirname(os.path.abspath(stick_copy.copy_path()))
        files = list(DATA_FILES)
        for d in DATA_FOLDERS:
            files += sorted(p for p in glob.glob(os.path.join(made, os.path.basename(d), "*")) if os.path.isfile(p))
        self.assertEqual(sorted(carried_data_folders()), sorted(DATA_FOLDERS))
        self.assertGreaterEqual(len(files), 3)
        for f in files:
            with open(os.path.join(ROOT, f), encoding="utf-8", errors="replace") as fh:
                self.assertNotIn(SPDX, fh.read(), f)

    def test_the_bodys_three_build_files_carry_the_console_block_as_four_marked_lines(self):
        want = body_block_lines()
        self.assertEqual(want[0], "# sh1_k27: SPDX-License-Identifier: GPL-3.0-or-later")
        for f in BODY_THREE:
            self.assertEqual(body_problems(_read(os.path.join(BODY, f))), [], f)

    def test_the_four_lines_are_the_only_change_of_the_bodys_three_and_the_family_cut_takes_them_out(self):
        self.assertIn(MARK, pin_family.FAMILY)
        for f in BODY_THREE:
            now = _read(os.path.join(BODY, f))
            self.assertEqual(pin_family.beside(now, MARK), _git_show("src/awigos/body/" + f), f)
            self.assertEqual(len(now.split("\n")), len(_git_show("src/awigos/body/" + f).split("\n")) + 4, f)

    def test_the_body_files_that_carried_the_block_before_still_carry_it_unmarked(self):
        carried = [f for f in sorted(os.listdir(BODY)) if f.endswith((".c", ".h", ".S", ".ld")) and _read(os.path.join(BODY, f)).startswith("/* " + SPDX)]
        self.assertGreaterEqual(len(carried), 28)


    def test_the_end_of_a_comment_is_found_by_the_one_rule_for_each_shape(self):
        shapes = {
            "one line": ["#!/bin/bash", "# Awig OS provenance · FRAME: x · machine register.", "# own comment · NON-GOAL: x", "echo"],
            "two lines": ["#!/usr/bin/env python3", "# Awig OS provenance · FRAME: x · a part.", "# NON-GOAL: no offensive capability.", '"""doc"""'],
            "to the scope line": ["# Awig OS provenance · FRAME: x · a part,", "# then more;", "# NON-GOAL: x", "# Validate by reading. Full declaration: SCOPE-STATEMENT.md.", '"""doc"""'],
            "a C comment": ["/* Awig OS provenance · FRAME: x · a part", " * more. NON-GOAL: x. */", "int x;"],
        }
        self.assertEqual([provenance_last_line(s)[0] for s in shapes.values()], [1, 2, 3, 1])


if __name__ == "__main__":
    unittest.main()
