# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-helper · machine register. Vocabulary is
# OS-architecture: a host-side helper that reads a file as it stood at the commit a unit began from, through the era reader
# that finds the file under either folder layout, and that tells a checkout with no history apart from a path that is absent.
# NON-GOAL: no offensive capability. Validate by reading. Full declaration: SCOPE-STATEMENT.md.
"""tests/era_base.py — THE BASE-COMMIT READ, ONE HOME (AWIG-RENAME-R1; planning/exec/AWIG-RENAME-R1-THE-BASE-COMMIT-READS-GO-THROUGH-
THE-ERA-READER-AND-A-MISSING-PATH-FAILS-NOT-SKIPS.md; board :7838, :7840, :7843).

This is not a test file (the suite discovers `test_*.py`); it is a library in the shape `tests/era_pin.py` established.

WHY. Thirteen test modules compare a source file with the same file at the commit their unit began from. Each read it by its own
`git -C ROOT show BASE:rel` and turned a non-zero return into `None`, and a `_GIT_OK` guard read by `skipUnless` turned `None` into
a skip. The skip is designed for a checkout that has no history (a release copy, a shallow clone). It cannot tell that from a path
a rewrite made absent at a commit that IS present: once the source folders are packaged, the old spelling of the path is absent at
the old commit, the guard goes False and forty-three tests skip with a NO-GIT reason that the sweep counts green.

THE THREE OUTCOMES, ONE FUNCTION EACH WAY:

    the commit is absent                       commit_present() is False; base_text() raises unittest.SkipTest("SKIP NO-GIT: ...")
                                               (the one honest skip: no history to read)
    the commit is present, the path resolves   base_text() returns the file's text. The path is read through
                                               era_pin.text_at, so the flat spelling (src/awigos/body/x.c) and the packaged spelling
                                               (src/awigos/body/x.c) both resolve whichever layout that commit holds
    the commit is present, the path resolves   base_text() raises AssertionError carrying git's own text. The test FAILS by name;
    under NEITHER layout                       it never skips and never returns None

`era_pin.REPO` is read at each call, so a caller (or a test) that rebinds it reads another repository.
"""
import subprocess
import unittest

import era_pin


def commit_present(rev):
    """True when `rev` names a commit this checkout holds (`git cat-file -e <rev>^{commit}` succeeds in era_pin's REPO). False
    for a checkout with no history, a shallow clone that cut the commit off, and a machine with no git binary: the cases the
    NO-GIT skip exists for. It says nothing about any path."""
    try:
        out = subprocess.run(["git", "cat-file", "-e", "%s^{commit}" % rev], cwd=era_pin.REPO, capture_output=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return False
    return out.returncode == 0


def base_text(rev, path):
    """The text of `path` at `rev`, found under either layout. SkipTest("SKIP NO-GIT: ...") only when the commit itself is
    absent; AssertionError (git's own text inside it) when the commit is present and the path is absent under both layouts."""
    if not commit_present(rev):
        raise unittest.SkipTest("SKIP NO-GIT: the base commit %s is not in this checkout" % rev)
    try:
        return era_pin.text_at(rev, path, missing="assert")
    except AssertionError as e:
        raise AssertionError("the base commit %s is present but %s is absent at it under both layouts: %s" % (rev, path, e))
# ---- AWIG-RENAME-R2 BEGIN (planning/exec/AWIG-RENAME-R2-A-PATHSPEC-THAT-NAMES-NOTHING-IS-REFUSED-AND-EACH-EMPTY-ANSWER-IS-ADJUDICATED-BY-A-PLANT.md; board :7838, :7847, :7849)
# Everything this unit adds lives inside this one block, so excising it (era_pin.excise_marked, tag AWIG-RENAME-R2) restores this
# file byte-equal to its R1 text.
#
# WHY. Nine test sites ask git whether files under a pathspec changed and accept an EMPTY answer. An empty answer is the RIGHT answer
# for a file that did not change, so the cure is not "assert non-empty" (that reds the right answer). Vacuity is a property of the
# QUESTION, not of the answer: a pathspec that names no tracked file at the revision it is applied to gives an empty answer whatever
# the files did. So the precondition asked here is only that the pathspec NAMES SOMETHING at the revision, and an unchanged file
# still answers empty and passes. Once the source folders are packaged, a pathspec in the old spelling names nothing at the new head
# and a pathspec in the new spelling names nothing at an old commit; the closed ranges whose two ends are old commits therefore take
# BOTH spellings, derived through era_pin's own mapping and not through a second copy of it.


def _other_spelling(pathspec):
    """The same pathspec under the OTHER layout by era_pin's own mapping (`_other_layout`), or None. era_pin maps a path with
    something below the folder (src/awigos/body/x.c); a pathspec is often the folder itself (src/awigos/body, src/awigos/founding/), so a sentinel
    component is appended for the mapping and removed again, and a trailing slash is kept. A pathspec the mapping does not
    know (src, tests/x.py, src/awigos/other) gives None."""
    core = pathspec.rstrip("/")
    if not core:
        return None
    other = era_pin._other_layout(core + "/x")
    if other is None:
        return None
    return other[:-2] + pathspec[len(core):]


def require_tracked(rev, *pathspecs, both_layouts=False):
    """Refuse a pathspec that names nothing at `rev`; return the pathspec list the caller should hand to git.

    For each pathspec, at least one tracked file must sit under it at `rev` (`git ls-tree -r --name-only <rev> -- <pathspec>` in
    era_pin's REPO, read at call time). With `both_layouts=True` a pathspec is accepted when it OR its other-layout spelling names a
    file, and the returned list holds both spellings of every pathspec (a closed range between two old commits must read whichever
    layout those commits hold). With the default the list is the pathspecs as given.

    Three outcomes, never a silent pass on nothing:
      the checkout holds no history at all     unittest.SkipTest("SKIP NO-GIT: ...") (the one honest skip: nothing to ask)
      history exists, `rev` is not readable    AssertionError naming the revision, with git's own text
      history exists, a pathspec names nothing AssertionError naming the pathspec and the revision

    It never looks at what a diff would print, so an unchanged file's empty answer is untouched; it asks only whether the
    question was about something."""
    if not pathspecs:
        raise ValueError("require_tracked needs at least one pathspec")
    if not commit_present("HEAD"):
        raise unittest.SkipTest("SKIP NO-GIT: this checkout holds no history to ask about %s" % (", ".join(pathspecs),))
    wanted = []
    for spec in pathspecs:
        spellings = [spec]
        if both_layouts:
            other = _other_spelling(spec)
            if other is not None and other != spec:
                spellings.append(other)
        named = False
        for form in spellings:
            listing = subprocess.run(["git", "ls-tree", "-r", "--name-only", rev, "--", form],
                                     cwd=era_pin.REPO, capture_output=True, timeout=60)
            if listing.returncode != 0:
                raise AssertionError("the revision %s cannot be read in this checkout (asked about pathspec %s): %s"
                                     % (rev, form, listing.stderr.decode("utf-8", "replace").strip()))
            if listing.stdout.strip():
                named = True
        if not named:
            raise AssertionError("the pathspec %s names no tracked file at %s%s: an empty git answer over it would say nothing"
                                 % (" or ".join(spellings), rev, " (both layouts tried)" if both_layouts else ""))
        wanted.extend(f for f in spellings if f not in wanted)
    return wanted
# ---- AWIG-RENAME-R2 END
