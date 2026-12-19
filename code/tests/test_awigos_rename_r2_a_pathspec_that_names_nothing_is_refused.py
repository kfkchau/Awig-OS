# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary
# (a test helper that refuses a git question about a pathspec that names no tracked file at the revision it is asked at, so an
# empty answer cannot come from a path the move of the source folders made absent; the nine sites that ask are shown to carry it).
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-RENAME-R2 — A PATHSPEC THAT NAMES NOTHING IS REFUSED, AND EACH EMPTY ANSWER IS ADJUDICATED BY A PLANT. HOST ONLY: scratch git
repositories built by this module, no lock, no guest, nothing booted. Plan:
planning/exec/AWIG-RENAME-R2-A-PATHSPEC-THAT-NAMES-NOTHING-IS-REFUSED-AND-EACH-EMPTY-ANSWER-IS-ADJUDICATED-BY-A-PLANT.md.

WHAT IS CHECKED. `tests/era_base.py` gains one function, `require_tracked(rev, *pathspecs, both_layouts=False)`, in a block marked
AWIG-RENAME-R2. It asks only whether each pathspec names a tracked file at `rev`; an unchanged file's empty git answer is untouched.

  A  the scratch repository (F1 flat, F2 flat with a change, P1 packaged, P2 packaged with a change; a depth-1 clone; an empty
     repository; a plain folder): the outcomes of the function, case by case
  B  PLANTS on the function: each mutated copy of era_base.py is run against the same cases and must red its case
  C  THE REAL SITES, run as code against the real repository in a world where the path the code names is absent (the packaged
     spelling in an unmoved tree, the mirror of a flat spelling in a moved one): the six working-tree diffs are refused by name, the
     three closed ranges read the old commits through both spellings; and the same site code with its precondition removed passes
     on nothing (the world before this unit)
  D  the nine modules carry the call where the plan says (by AST), the pathspecs of the call equal the pathspecs of the diff, the
     masked module is untouched, and era_base.py outside the R2 block is byte-equal to its R1 text
"""
import ast
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_REAL = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import era_pin  # noqa: E402 -- tests/era_pin.py
import era_base  # noqa: E402 -- tests/era_base.py

ERA_BASE_FILE = os.path.join(HERE, "era_base.py")
R2_TAG = "AWIG-RENAME-R2"
#: sha256 of tests/era_base.py as AWIG-RENAME-R1 closed it (taken before this unit's edit): the file with the R2 block excised must equal it
R1_TEXT_SHA256 = "f555eb51fedc9065f47399b36096970b37929c508372fda6b50da9144659c632"   # AWIG-RENAME-BULK (D2, FILE): was 4ad24f8a… before the pass; the pass applied to that old text equals the file now (planning/evidence/AWIG-RENAME-BULK-…/r1text_check.py)
# AWIG-RENAME-BULK (ruled, board :7888): the masked-module case (sha256 pin of tests/test_c7_maint_lost_row_follow_on.py) is dropped: the pass and the cure patches changed that file by design.

#: the six working-tree diffs: (module, class, method, the pathspecs of its precondition call)
HEAD_SITES = (
    ("test_c7_p3b_6c_iii_a1_grant_first", "TestA4NothingElseMoves", "test_the_fence_held_no_kernel_founding_bodyfs_disk_change",
     ("src/awigos/kernel", "src/awigos/founding", "src/awigos/body/bodyfs.c", "src/awigos/body/disk.h")),
    ("test_c7_p6_genesis_pair", "TestA6LedgerFoundingAttestationPerformer", "test_the_pack_file_is_byte_unchanged_in_the_working_tree",
     ("src/awigos/founding/founding-pack.json",)),
    ("test_c7_side_by_side", "TestSideBySideEvidence", "test_A5_the_switch_is_not_taken_and_no_core_moved",
     ("src/awigos/kernel", "src/awigos/body", "src/awigos/founding")),
    ("test_p11_handshake", "TestNoFounding", "test_the_founding_pack_is_byte_unchanged", ("src/awigos/founding/founding-pack.json",)),
    ("test_p9_rule_citation", "TestCitationThroughTheLocalCopyNoNewField",
     "test_A4_A5_the_founding_pack_is_byte_unchanged_no_new_field_no_founding", ("src/awigos/founding/founding-pack.json",)),
    ("test_vt4_overlap_checks", "TestNoFounding", "test_the_founding_pack_is_byte_unchanged", ("src/awigos/founding/founding-pack.json",)),
)
#: the three closed-range readers: (module, class, function, first pathspecs)
RANGE_SITES = (
    ("test_c9_p9a_the_slice_and_the_trace", "A6NothingElseMoves", "_range_files", ("src/awigos/body", "src/awigos/founding")),
    ("test_c9_p9b_the_priority_table_and_the_needs", "A5NothingElseMoves", "_range_files", ("src/awigos/body", "src/awigos/founding")),
    ("test_ep28j", "TAuditChangedNoLaw", "_founding_diff", ("src/awigos/founding/",)),
)

# ---- the scratch repository ------------------------------------------------------------------------------------------------
KM = ["int kmain(void) { return %d; }\n" % n for n in (1, 2, 3)]


def _git(repo, *args):
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid", GIT_COMMITTER_NAME="t",
               GIT_COMMITTER_EMAIL="t@example.invalid", GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
    out = subprocess.run(["git", "-c", "core.autocrlf=false", "-c", "commit.gpgsign=false", "-C", repo] + list(args),
                         capture_output=True, env=env)
    assert out.returncode == 0, (args, out.stderr.decode("utf-8", "replace"))
    return out.stdout.decode("utf-8").strip()


def _commit(repo, files, remove, msg):
    for rel in remove:
        os.remove(os.path.join(repo, rel))
    for rel, text in files.items():
        full = os.path.join(repo, rel)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "wb") as fh:
            fh.write(text.encode("utf-8"))
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", msg)
    return _git(repo, "rev-parse", "HEAD")


def build_scratch_repo(path):
    """F1 flat, F2 flat with kmain changed, P1 packaged (the same content as F2), P2 packaged with kmain changed again.
    Returns (f1, f2, p1, p2)."""
    _git(path, "init", "-q")
    # AWIG-RENAME-BULK: the scratch repository is DELIBERATELY flat here (src/body/...); only live-tree paths take the packaged spelling.
    flat = {"src/body/kmain.c": KM[0], "src/founding/founding-pack.json": '{"v": 1}\n', "src/kernel/k.py": "k = 1\n", "README": "r\n"}
    f1 = _commit(path, flat, [], "f1 flat layout")
    f2 = _commit(path, {"src/body/kmain.c": KM[1]}, [], "f2 flat layout, kmain changed")
    moved = {"src/awigos/body/kmain.c": KM[1], "src/awigos/founding/founding-pack.json": '{"v": 1}\n', "src/awigos/kernel/k.py": "k = 1\n"}
    p1 = _commit(path, moved, ["src/body/kmain.c", "src/founding/founding-pack.json", "src/kernel/k.py"], "p1 packaged layout")
    p2 = _commit(path, {"src/awigos/body/kmain.c": KM[2]}, [], "p2 packaged layout, kmain changed again")
    return f1, f2, p1, p2


def _outcome(fn):
    try:
        return ("ok", fn())
    except unittest.SkipTest as e:
        return ("SkipTest", str(e))
    except AssertionError as e:
        return ("AssertionError", str(e))
    except ValueError as e:
        return ("ValueError", str(e))


def _diff_names(repo, base, landed, paths):
    """What the closed-range readers do with the list the function returns."""
    out = subprocess.run(["git", "diff", "--name-only", base, landed, "--"] + list(paths), cwd=repo, capture_output=True, text=True)
    return out.returncode, out.stdout.split()


def run_cases(mod, f1, f2, p1, p2, shallow, empty, plain, repo):
    """Every case, against `mod` (the live era_base or a mutated copy). `era_pin.REPO` is rebound per case group and restored;
    returns the names of the cases that did NOT behave."""
    bad = []
    saved = era_pin.REPO

    def case(name, check):
        try:
            if not check():
                bad.append(name)
        except Exception:                                         # noqa: BLE001 -- a case that raises is a case that failed
            bad.append(name)

    def at(where, fn):
        era_pin.REPO = where
        try:
            return fn()
        finally:
            era_pin.REPO = saved

    try:
        rt = lambda *a, **k: at(repo, lambda: mod.require_tracked(*a, **k))             # noqa: E731
        raised = lambda where, *a, **k: at(where, lambda: _outcome(lambda: mod.require_tracked(*a, **k)))   # noqa: E731
        case("a_tracked_pathspec_passes_at_its_revision",
             # AWIG-RENAME-BULK: the scratch repository is DELIBERATELY flat here (src/body/...); only live-tree paths take the packaged spelling.
             lambda: rt(f1, "src/body", "src/founding/founding-pack.json") == ["src/body", "src/founding/founding-pack.json"])
        case("a_tracked_file_pathspec_passes_at_the_head_of_the_other_layout",
             lambda: rt(p2, "src/awigos/body/kmain.c") == ["src/awigos/body/kmain.c"])
        case("the_flat_spelling_at_the_packaged_commit_raises_naming_pathspec_and_revision",
             lambda: (lambda o: o[0] == "AssertionError" and "src/body" in o[1] and p1 in o[1])(raised(repo, p1, "src/body")))
        case("the_packaged_spelling_at_the_flat_commit_raises_naming_pathspec_and_revision",
             lambda: (lambda o: o[0] == "AssertionError" and "src/awigos/body" in o[1] and f1 in o[1])(raised(repo, f1, "src/awigos/body")))
        case("one_pathspec_naming_nothing_refuses_the_whole_call",
             lambda: raised(repo, f1, "src/body", "src/nope")[0] == "AssertionError")
        case("both_layouts_the_flat_spelling_at_the_packaged_commit_passes_and_returns_both",
             lambda: rt(p1, "src/body", both_layouts=True) == ["src/body", "src/awigos/body"])
        case("both_layouts_the_packaged_spelling_at_the_flat_commit_passes_and_returns_both",
             lambda: rt(f1, "src/awigos/founding", both_layouts=True) == ["src/awigos/founding", "src/founding"])
        case("both_layouts_a_trailing_slash_is_kept_on_both_spellings",
             lambda: rt(f1, "src/founding/", both_layouts=True) == ["src/founding/", "src/awigos/founding/"])
        case("both_layouts_a_spelling_in_neither_layout_raises",
             lambda: raised(repo, f1, "src/body/nope.c", both_layouts=True)[0] == "AssertionError")
        case("both_layouts_a_folder_outside_the_seven_is_taken_as_given",
             lambda: rt(f1, "README", both_layouts=True) == ["README"] and raised(repo, f1, "docs", both_layouts=True)[0] == "AssertionError")
        case("no_pathspec_is_a_value_error", lambda: raised(repo, f1)[0] == "ValueError")
        case("an_unknown_revision_in_a_repository_with_history_fails_naming_it_and_never_skips",
             lambda: (lambda o: o[0] == "AssertionError" and "cannot be read" in o[1] and ("0" * 40) in o[1])(raised(repo, "0" * 40, "src/body")))
        case("a_shallow_clone_that_cut_the_old_commit_off_fails_and_never_skips",
             lambda: raised(shallow, f1, "src/body")[0] == "AssertionError" and raised(shallow, "HEAD", "src/awigos/body")[0] == "ok")
        case("a_repository_with_no_commit_skips_with_the_no_git_reason",
             lambda: (lambda o: o[0] == "SkipTest" and "SKIP NO-GIT" in o[1])(raised(empty, "HEAD", "src/body")))
        case("a_folder_that_is_no_repository_skips_with_the_no_git_reason",
             lambda: (lambda o: o[0] == "SkipTest" and "SKIP NO-GIT" in o[1])(raised(plain, "HEAD", "src/body")))
        # the closed ranges: the reader is handed the returned list
        case("a_closed_flat_range_given_the_packaged_spelling_still_reads_the_change",
             lambda: _diff_names(repo, f1, f2, rt(f1, "src/awigos/body", both_layouts=True)) == (0, ["src/body/kmain.c"]))
        case("a_closed_packaged_range_given_the_flat_spelling_still_reads_the_change",
             lambda: _diff_names(repo, p1, p2, rt(p1, "src/body", both_layouts=True)) == (0, ["src/awigos/body/kmain.c"]))
        case("the_old_reader_over_the_wrong_spelling_reads_nothing_and_the_function_refuses_that_question",
             lambda: _diff_names(repo, f1, f2, ["src/awigos/body"]) == (0, []) and raised(repo, f1, "src/awigos/body")[0] == "AssertionError")
        case("an_unchanged_file_still_answers_empty_after_the_precondition_passes",
             lambda: (rt(p2, "src/awigos/founding/founding-pack.json") == ["src/awigos/founding/founding-pack.json"]
                      and subprocess.run(["git", "diff", "--stat", "--", "src/awigos/founding/founding-pack.json"], cwd=repo,
                                         capture_output=True, text=True).stdout.strip() == ""))
    finally:
        era_pin.REPO = saved
    return bad


def load_variant(mutate):
    """The live era_base.py with `mutate` applied to its text, executed as a fresh module (importing the live era_pin). Refuses a
    mutation that changes nothing, so a plant cannot pass by being a no-op."""
    with open(ERA_BASE_FILE, "rb") as fh:
        text = fh.read().decode("utf-8")
    changed = mutate(text)
    assert changed != text, "the plant changed nothing"
    mod = types.ModuleType("era_base_plant")
    mod.__file__ = ERA_BASE_FILE
    exec(compile(changed, ERA_BASE_FILE, "exec"), mod.__dict__)
    return mod


def _replace_once(text, old, new):
    assert text.count(old) == 1, (text.count(old), old)
    return text.replace(old, new)


class _Scratch(unittest.TestCase):
    """Builds the scratch repository, its depth-1 clone, an empty repository and a plain folder once."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="awigosr2-")
        cls.repo = os.path.join(cls.tmp, "full")
        os.makedirs(cls.repo)
        cls.f1, cls.f2, cls.p1, cls.p2 = build_scratch_repo(cls.repo)
        cls.shallow = os.path.join(cls.tmp, "shallow")
        _git(cls.tmp, "clone", "-q", "--depth", "1", "file://" + cls.repo, cls.shallow)
        cls.empty = os.path.join(cls.tmp, "empty")
        os.makedirs(cls.empty)
        _git(cls.empty, "init", "-q")
        cls.plain = os.path.join(cls.tmp, "plain")
        os.makedirs(cls.plain)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def cases(self, mod):
        return run_cases(mod, self.f1, self.f2, self.p1, self.p2, self.shallow, self.empty, self.plain, self.repo)


class A_TheOutcomesOfTheFunction(_Scratch):
    def test_the_scratch_repository_is_what_the_cases_assume(self):
        self.assertEqual(len({self.f1, self.f2, self.p1, self.p2}), 4)
        self.assertEqual(_git(self.shallow, "rev-list", "--count", "HEAD"), "1")                  # the clone holds P2 only
        self.assertEqual(_git(self.empty, "rev-parse", "--is-inside-work-tree"), "true")

    def test_the_whole_case_set_is_green_on_the_live_module(self):
        self.assertEqual(self.cases(era_base), [])

    def test_the_repository_binding_is_restored_after_the_cases(self):
        before = era_pin.REPO
        self.cases(era_base)
        self.assertEqual(era_pin.REPO, before)

    def test_a_pathspec_naming_nothing_raises_an_assertion_and_not_a_skip(self):
        era_pin.REPO = self.repo
        try:
            with self.assertRaises(AssertionError) as cm:
                # AWIG-RENAME-BULK: the scratch repository is DELIBERATELY flat here (src/body/...); only live-tree paths take the packaged spelling.
                era_base.require_tracked(self.p1, "src/body")
        finally:
            era_pin.REPO = REPO_REAL
        self.assertNotIsInstance(cm.exception, unittest.SkipTest)
        self.assertIn("src/body", str(cm.exception))
        self.assertIn(self.p1, str(cm.exception))



class B_PlantsEachRedItsCase(_Scratch):
    def test_the_unmutated_copy_is_green_so_a_red_below_is_the_plant(self):
        self.assertEqual(self.cases(load_variant(lambda t: t + "\n_PLANT_CONTROL = 1\n")), [])

    def test_plant_1_the_empty_listing_accepted_reds_every_refusal_case(self):
        bad = self.cases(load_variant(lambda t: _replace_once(t, "        if not named:\n", "        if False:\n")))
        self.assertIn("the_flat_spelling_at_the_packaged_commit_raises_naming_pathspec_and_revision", bad)
        self.assertIn("the_packaged_spelling_at_the_flat_commit_raises_naming_pathspec_and_revision", bad)
        self.assertIn("one_pathspec_naming_nothing_refuses_the_whole_call", bad)
        self.assertIn("both_layouts_a_spelling_in_neither_layout_raises", bad)
        self.assertIn("the_old_reader_over_the_wrong_spelling_reads_nothing_and_the_function_refuses_that_question", bad)
        self.assertNotIn("a_tracked_pathspec_passes_at_its_revision", bad)                       # the passing cases are untouched

    def test_plant_2_both_layouts_ignored_reds_the_range_cases(self):
        bad = self.cases(load_variant(lambda t: _replace_once(t, "        if both_layouts:\n", "        if False:\n")))
        self.assertIn("a_closed_flat_range_given_the_packaged_spelling_still_reads_the_change", bad)
        self.assertIn("a_closed_packaged_range_given_the_flat_spelling_still_reads_the_change", bad)
        self.assertIn("both_layouts_the_flat_spelling_at_the_packaged_commit_passes_and_returns_both", bad)
        self.assertIn("both_layouts_a_trailing_slash_is_kept_on_both_spellings", bad)
        self.assertNotIn("a_tracked_pathspec_passes_at_its_revision", bad)

    def test_plant_3_an_unreadable_revision_swallowed_reds_the_unknown_revision_cases(self):
        bad = self.cases(load_variant(lambda t: _replace_once(t, "            if listing.returncode != 0:\n", "            if False:\n")))
        self.assertIn("an_unknown_revision_in_a_repository_with_history_fails_naming_it_and_never_skips", bad)
        self.assertNotIn("the_flat_spelling_at_the_packaged_commit_raises_naming_pathspec_and_revision", bad)

    def test_plant_4_the_no_history_skip_removed_reds_the_no_git_cases(self):
        bad = self.cases(load_variant(lambda t: _replace_once(t, '    if not commit_present("HEAD"):\n', "    if False:\n")))
        self.assertIn("a_repository_with_no_commit_skips_with_the_no_git_reason", bad)
        self.assertIn("a_folder_that_is_no_repository_skips_with_the_no_git_reason", bad)
        self.assertNotIn("a_tracked_pathspec_passes_at_its_revision", bad)

    def test_plant_5_the_refused_cure_a_non_empty_answer_demanded_is_not_in_the_function(self):
        """The cure this unit refuses is to make the answer non-empty: that would red the right answer for an unchanged file. The
        function never reads a diff, so an unchanged file passes; a source that mentions a diff in the block would be that cure."""
        with open(ERA_BASE_FILE, encoding="utf-8") as fh:
            block = fh.read()
        block = block[block.index("# ---- %s BEGIN" % R2_TAG):block.index("# ---- %s END" % R2_TAG)]
        code = "\n".join(l for l in block.splitlines() if not l.lstrip().startswith("#"))
        code = re.sub(r'""".*?"""', "", code, flags=re.S)
        self.assertNotIn('"diff"', code)
        self.assertNotIn("'diff'", code)


# ---- C. the real sites as code ---------------------------------------------------------------------------------------------
def _module_path(name):
    return os.path.join(HERE, name + ".py")


def _class_node(tree, cls):
    return next(n for n in ast.walk(tree) if isinstance(n, ast.ClassDef) and n.name == cls)


def _func_node(cnode, name):
    return next(n for n in cnode.body if isinstance(n, ast.FunctionDef) and n.name == name)


def _is_precondition(stmt):
    return isinstance(stmt, ast.Expr) and "require_tracked" in ast.unparse(stmt)


def _head_site_source(name, cls, meth, through_returncode=False):
    """The statements of the method that matter to the precondition, as source: the folder assignments built from __file__, the
    precondition call, and the statement that runs git (the `try` of the one that wraps it); with `through_returncode` also the
    statement that reads the return code, when that is the next one. Nothing else of the method runs."""
    with open(_module_path(name), encoding="utf-8") as fh:
        text = fh.read()
    fn = _func_node(_class_node(ast.parse(text), cls), meth)
    keep, ran = [], False
    for stmt in fn.body:
        seg = ast.get_source_segment(text, stmt)
        if ran:
            if through_returncode and "returncode" in seg:
                keep.append(textwrap.dedent(" " * stmt.col_offset + seg))
            break                                                  # the git statement ends what the precondition guards
        if _is_precondition(stmt) or "subprocess.run" in seg or (isinstance(stmt, ast.Assign) and "__file__" in seg) \
                or (isinstance(stmt, ast.Import) and "subprocess" in seg):
            keep.append(textwrap.dedent(" " * stmt.col_offset + seg))
        if "subprocess.run" in seg:
            ran = True
    return "\n".join(keep) + "\n"


def _function_source(name, cls, func):
    with open(_module_path(name), encoding="utf-8") as fh:
        text = fh.read()
    node = _func_node(_class_node(ast.parse(text), cls), func)
    lines = text.splitlines()[node.lineno - 1:node.end_lineno]                # the def line on: decorators are not part of it
    return textwrap.dedent("\n".join(lines)) + "\n"


def _packaged(src_text):
    """The AWIG-RENAME-0 rewrite of the path literals, applied to the site's own source: src/<name> -> src/awigos/<name>."""
    return re.sub(r'"src/(body|bridge|founding|hosting|kernel|observe|subsystems)\b', r'"src/awigos/\1', src_text)


def _flat(src_text):
    """The reverse of _packaged: a site's packaged pathspec given in the FLAT form (src/awigos/<name> -> src/<name>), which names nothing at the packaged HEAD."""
    return re.sub(r'"src/awigos/(body|bridge|founding|hosting|kernel|observe|subsystems)\b', r'"src/\1', src_text)


def _names_a_flat_pathspec(src_text):
    return re.search(r'"src/(body|bridge|founding|hosting|kernel|observe|subsystems)\b', src_text) is not None


def _passes(module, src_text):
    """True when the statements run without an AssertionError; False when the precondition (or the return code) refuses."""
    try:
        _run_statements(module, src_text)
    except AssertionError:
        return False
    return True


def _drop_precondition(src_text):
    return "\n".join(l for l in src_text.splitlines() if "require_tracked" not in l) + "\n"


def _site_namespace(module):
    return {"os": os, "sys": sys, "subprocess": subprocess, "unittest": unittest, "era_base": era_base, "era_pin": era_pin,
            "ROOT": REPO_REAL, "REPO": REPO_REAL, "_REPO": REPO_REAL, "__file__": _module_path(module), "self": unittest.TestCase()}


def _run_statements(module, text):
    ns = _site_namespace(module)
    exec(compile(text, module + ".py (site statements)", "exec"), ns)
    return ns


def _constant(module, name):
    with open(_module_path(module), encoding="utf-8") as fh:
        m = re.search(r'^%s = "([0-9a-f]+)"' % re.escape(name), fh.read(), re.M)
    return m.group(1)


class C_TheRealSitesAsCode(unittest.TestCase):



    def test_the_three_closed_ranges_read_the_old_commits_through_both_spellings(self):
        for module, cls, func, specs in RANGE_SITES:
            src = _packaged(_function_source(module, cls, func))
            with self.subTest(module=module):
                self.assertIn("both_layouts=True", src)
                self.assertIn("src/awigos/", src)
                ns = _site_namespace(module)
                exec(compile(src, module + ".py (range reader)", "exec"), ns)
                if module == "test_ep28j":
                    before, after = re.search(r'A_RANGE_THE_FOUNDING_MOVED_IN = \("([0-9a-f]+)", "([0-9a-f]+)"\)',
                                              open(_module_path(module), encoding="utf-8").read()).groups()
                else:
                    before, after = _constant(module, "BASE_REV"), _constant(module, "PLANT_REV")
                for rev in (before, after):
                    if not era_base.commit_present(rev):
                        self.skipTest("SKIP NO-GIT: the closed range's commit %s is not in this checkout" % rev)
                out = ns[func](ns["self"], before, after) if func == "_founding_diff" else ns[func](before, after)
                got = out if isinstance(out, str) else out.stdout
                if module == "test_ep28j":
                    self.assertIn("src/founding/founding-pack.json", got)
                    self.assertIn("63 insertions(+), 2 deletions(-)", got)
                else:
                    self.assertEqual(out.returncode, 0)
                    self.assertIn("src/body/vmx.c", got.split())                    # the flat name the old commit holds

    def test_the_three_closed_ranges_pass_on_nothing_without_the_precondition_and_the_spellings(self):
        """PLANT (the world before this unit): the call and the second spelling removed; the rewritten literal reads nothing at the
        old commits, which is the empty answer the real check would accept."""
        for module, cls, func, specs in RANGE_SITES:
            src = _packaged(_function_source(module, cls, func))
            plant = _drop_precondition(src)
            plant = plant.replace('"--"] + paths', '"--", "src/awigos/body", "src/awigos/founding"]' if module != "test_ep28j"
                                  else '"--", "src/awigos/founding/"]')
            with self.subTest(module=module):
                self.assertNotIn("+ paths", plant)
                self.assertNotIn("require_tracked", plant)
                ns = _site_namespace(module)
                exec(compile(plant, module + ".py (range reader, plant)", "exec"), ns)
                if module == "test_ep28j":
                    before, after = re.search(r'A_RANGE_THE_FOUNDING_MOVED_IN = \("([0-9a-f]+)", "([0-9a-f]+)"\)',
                                              open(_module_path(module), encoding="utf-8").read()).groups()
                else:
                    before, after = _constant(module, "BASE_REV"), _constant(module, "PLANT_REV")
                for rev in (before, after):
                    if not era_base.commit_present(rev):
                        self.skipTest("SKIP NO-GIT: the closed range's commit %s is not in this checkout" % rev)
                out = ns[func](ns["self"], before, after) if func == "_founding_diff" else ns[func](before, after)
                got = out if isinstance(out, str) else out.stdout
                self.assertEqual(got.strip(), "")                                  # a range that holds a change reads as empty

    def test_the_real_preconditions_hold_on_this_tree(self):
        """The unmoved tree: every pathspec the nine sites name is tracked where the site asks (HEAD, or the closed range's base)."""
        if not era_base.commit_present("HEAD"):
            self.skipTest("SKIP NO-GIT: this checkout holds no history")
        for module, cls, meth, specs in HEAD_SITES:
            with self.subTest(module=module):
                self.assertEqual(era_base.require_tracked("HEAD", *specs), list(specs))
        for module, cls, func, specs in RANGE_SITES:
            if module == "test_ep28j":
                base = re.search(r'A_RANGE_THE_FOUNDING_MOVED_IN = \("([0-9a-f]+)"', open(_module_path(module), encoding="utf-8").read()).group(1)
            else:
                base = _constant(module, "BASE_REV")
            if not era_base.commit_present(base):
                continue
            with self.subTest(module=module):
                self.assertEqual(len(era_base.require_tracked(base, *specs, both_layouts=True)), 2 * len(specs))


# ---- D. the modules carry the call where the plan says -------------------------------------------------------------------
def _calls(node, dotted):
    return [n for n in ast.walk(node) if isinstance(n, ast.Call) and ast.unparse(n.func) == dotted]


def _strings(node):
    return [n.value for n in ast.walk(node) if isinstance(n, ast.Constant) and isinstance(n.value, str)]


class D_TheModulesCarryTheCall(unittest.TestCase):


    def test_the_closed_range_readers_take_both_layouts_and_hand_git_the_returned_list(self):
        for module, cls, func, specs in RANGE_SITES:
            with open(_module_path(module), encoding="utf-8") as fh:
                text = fh.read()
            fn = _func_node(_class_node(ast.parse(text), cls), func)
            calls = _calls(fn, "era_base.require_tracked")
            self.assertEqual(len(calls), 1, module)
            self.assertEqual([k.arg for k in calls[0].keywords], ["both_layouts"], module)
            self.assertEqual(ast.unparse(calls[0].keywords[0].value), "True", module)
            self.assertEqual([a.value for a in calls[0].args if isinstance(a, ast.Constant)], list(specs), module)
            runs = _calls(fn, "subprocess.run")
            self.assertEqual(len(runs), 1, module)
            self.assertIn('"--"] + paths', ast.unparse(runs[0]).replace("'", '"'), module)
            self.assertEqual([s for s in _strings(runs[0]) if s.startswith("src/")], [], module)    # no literal pathspec left beside it

    def test_era_base_outside_the_r2_block_is_byte_equal_to_its_r1_text(self):
        with open(ERA_BASE_FILE, "rb") as fh:
            text = fh.read().decode("utf-8")
        self.assertEqual(text.count("# ---- %s BEGIN" % R2_TAG), 1)
        self.assertEqual(text.count("# ---- %s END" % R2_TAG), 1)
        self.assertEqual(hashlib.sha256(era_pin.excise_marked(text, R2_TAG).encode("utf-8")).hexdigest(), R1_TEXT_SHA256)

    def test_the_r2_block_holds_exactly_the_one_function_and_its_private_helper(self):
        with open(ERA_BASE_FILE, encoding="utf-8") as fh:
            text = fh.read()
        block = text[text.index("# ---- %s BEGIN" % R2_TAG):text.index("# ---- %s END" % R2_TAG)]
        tree = ast.parse(block)
        self.assertEqual(sorted(n.name for n in tree.body if isinstance(n, ast.FunctionDef)), ["_other_spelling", "require_tracked"])
        self.assertEqual([n for n in tree.body if not isinstance(n, ast.FunctionDef)], [])
        # it reuses era_pin's mapping and carries no second copy of the seven folder names
        self.assertIn("era_pin._other_layout", block)
        self.assertNotIn("subsystems", block)
        self.assertNotIn("hosting", block)


if __name__ == "__main__":
    unittest.main()
