"""THE ERA PIN — the estate's one home for reading a repository path AS IT STOOD AT A
NAMED COMMIT [EP-28Z, 2026-08-12].

This is not a test file (the suite's discovery pattern is `test_*.py`); it is a library
the suite's files import, in the shape `tests/ep24b_differential.py` already established,
so there is ONE implementation of the era-pin act rather than the eighteen that had
accreted across ten files.

WHY IT EXISTS. Charter §A57 commands a founding pass to era-pin its predecessor's version
and diff rows. The clause states the DUTY and states no METHOD, so every pass that met it
re-derived the method from the instances — and the estate's own measurement at
HOW-NOT-WHAT (board :410, 2026-08-09) found the mechanism living in five test files with
no single home. THE WALK FOUND EIGHTEEN SITES ACROSS TEN FILES. The five were testimony
about one seat's taking, never the bound; this file is the bound's answer.

WHAT THE MECHANISM IS, stated so a later reader can falsify a claim of membership:

    obtaining the content of a REPOSITORY PATH as it stood AT A NAMED COMMIT, by
    spawning git with a <rev>:<path> blob reference.

    What the caller does with the bytes afterwards — json.loads, .decode(), exec into a
    module, write to a temp file — is the CALLER's business and is NOT the mechanism.
    That separation is why one home can serve ten files whose post-processing shares
    nothing.

WHAT IS NOT THE MECHANISM, each of these driven as a near-miss control in
`tests/test_ep28z.py` rather than merely asserted (§A64):

    * `git show REV` with no path        — a commit read, not a blob read
    * `git rev-parse` / `log` / `status` / `ls-files` / `diff` / `merge-base`
                                         — repository facts, not an era's bytes
    * `open(path)` against the live tree — the very thing an era pin exists to avoid

THE THREE MISSING-BLOB POLICIES ARE PARAMETERS AND NOT A DEFAULT, because the ten copy
sites did not agree and a silent choice would have changed nine of them:

    missing="raise"   CalledProcessError. The loud default. What `check=True` and
                      `check_output` already did at six sites.
    missing="skip"    unittest.SkipTest, carrying git's own stderr. What five sites did,
                      so a pin that stops resolving reports as a skip rather than a red.
    missing="assert"  AssertionError, carrying git's own stderr. What two sites did, so
                      an unresolvable pin lands as a FAIL rather than an ERROR.

A CAP, stated because it is the one thing this file cannot do for its callers: it makes
the READ uniform and it makes no claim at all about whether a caller's PIN is the right
commit. Choosing a pin by version number rather than by content is the estate's most
expensive known trap (board :410), it is a property of the constant and not of the read,
and nothing here can see it.
"""
import json
import os
import subprocess
import unittest

#: The repository root, derived from this file's own location. Every copy site computed
#: this for itself, ten times, in four spellings, all resolving to the same directory.
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

#: The founding pack's repo-relative path, named once so ten call sites stop spelling it.
PACK_PATH = "src/awigos/founding/founding-pack.json"

_POLICIES = ("raise", "skip", "assert")


def blob_at(rev, path, missing="raise"):
    """The bytes git stores for `path` at `rev`. BYTES, never text: a caller that hashes
    an era's blob must hash exactly what git holds, and a decode that normalises line
    endings would silently move that digest."""
    if missing not in _POLICIES:
        raise ValueError("missing must be one of %r, got %r" % (_POLICIES, missing))
    out = subprocess.run(["git", "show", "%s:%s" % (rev, path)],
                         cwd=REPO, capture_output=True)
    if out.returncode != 0:
        stderr = out.stderr.decode("utf-8", "replace")
        detail = "%s at %s does not resolve: %s" % (path, rev, stderr)
        if missing == "skip":
            raise unittest.SkipTest(detail)
        if missing == "assert":
            raise AssertionError(detail)
        raise subprocess.CalledProcessError(out.returncode,
                                            ["git", "show", "%s:%s" % (rev, path)],
                                            output=out.stdout, stderr=out.stderr)
    return out.stdout


def text_at(rev, path, missing="raise"):
    """`blob_at` decoded as UTF-8, explicitly. This replaces subprocess's `text=True` at
    the sites that used it; both are byte-equivalent here, and the equivalence is DRIVEN
    rather than assumed — `tests/test_ep28z.py` checks every pin this suite holds for a
    carriage return, which is the only input on which the two decodings differ."""
    return blob_at(rev, path, missing=missing).decode("utf-8")


def pack_at(rev, missing="raise"):
    """The founding pack as it stood at `rev`, parsed. The §A57 act itself: an era's own
    law, read out of git, never off the live tree."""
    return json.loads(text_at(rev, PACK_PATH, missing=missing))
# ---- C9-P9a BEGIN (planning/exec/C9-P9a-THE-SLICE-AND-THE-TRACE-AS-READERS.md)
# RE-MINT 3: `import re`, `_MARKER_LINE` and `excise_marked` live ONLY inside this one block (the blank lines
# that set it off are inside it too), so excising it restores this file byte-equal to its pre-unit text.
import re


_MARKER_LINE = re.compile(r"^[ \t]*# ---- (\S+) (BEGIN|END)(?:[ \t].*)?$")


def excise_marked(text, tag, expected=1):
    """C9-P9a A7 (archi :6304) — `text` with the block(s) marked by `tag` removed, for a byte-equal pin that must
    hold against a base revision EXCEPT the one block a later unit added. A marker is a line alone, indented to
    its context: `# ---- <tag> BEGIN ...` and `# ---- <tag> END`. REFUSES (AssertionError) unless the begin
    marker and the end marker of THIS tag each occur exactly `expected` times, in order and unnested (each begin
    before its own end, each end before the next begin). The removed lines are the markers and everything
    between them, nothing else, so a byte changed outside the block, a second block of the same tag and a block
    of any other tag all survive the excision and red the comparison the caller makes: the excision is never a
    hiding hole."""
    lines = text.splitlines(keepends=True)
    begins, ends = [], []
    for i, line in enumerate(lines):
        m = _MARKER_LINE.match(line.rstrip("\r\n"))
        if m and m.group(1) == tag:
            (begins if m.group(2) == "BEGIN" else ends).append(i)
    assert len(begins) == expected and len(ends) == expected, (
        "excise_marked(%r): expected %d begin and %d end marker(s), found %d and %d"
        % (tag, expected, expected, len(begins), len(ends)))
    for k, (b, e) in enumerate(zip(begins, ends)):
        assert b < e, "excise_marked(%r): block %d ends before it begins" % (tag, k)
        assert k + 1 == len(begins) or e < begins[k + 1], "excise_marked(%r): block %d is nested or overlapping" % (tag, k)
    keep, skip_to = [], -1
    for i, line in enumerate(lines):
        if i in begins:
            skip_to = ends[begins.index(i)]
        if i > skip_to:
            keep.append(line)
    return "".join(keep)
# ---- C9-P9a END
# ---- AWIG-RENAME-U1 BEGIN (planning/exec/AWIG-RENAME-U1-THE-ERA-READS-ACCEPT-BOTH-LAYOUTS.md)
# The era read finds a path under either layout of the source folders: the flat one (src/awigos/kernel/x.py) and the packaged
# one (src/awigos/kernel/x.py). `blob_at` below replaces the base function of the same name, which is kept under
# `_blob_at_base`; `text_at` and `pack_at` call `blob_at` by global name at call time and need no edit. Everything this
# unit adds lives inside this one block, so excising it restores this file byte-equal to its pre-unit text.

#: The seven folders under src/ that the packaged layout moves under one package name. A path is mapped only when it
#: is src/<one of these>/<rest> or src/awigos/<one of these>/<rest>; any other path is never mapped.
_FLAT_NAMES = ("body", "bridge", "founding", "hosting", "kernel", "observe", "subsystems")


def _other_layout(path):
    """The same file under the OTHER layout, or None. `src/<name>/<rest>` gives `src/awigos/<name>/<rest>` and back;
    None for a path not under src/ plus one of the seven names (tests/..., planning/..., src/awigos/other/...,
    src/other/..., src/kernelx/...), for a bare folder with no rest, and for anything that is not a string."""
    if not isinstance(path, str):
        return None
    parts = path.split("/")
    if len(parts) >= 4 and parts[0] == "src" and parts[1] == "awigos" and parts[2] in _FLAT_NAMES and "/".join(parts[3:]):
        return "/".join(["src"] + parts[2:])
    if len(parts) >= 3 and parts[0] == "src" and parts[1] in _FLAT_NAMES and "/".join(parts[2:]):
        return "/".join(["src", "awigos"] + parts[1:])
    return None


_blob_at_base = blob_at


def blob_at(rev, path, missing="raise"):
    """The bytes git stores for `path` at `rev`, found under either layout. The GIVEN spelling is read first and wins
    when the commit holds both; on a miss the other layout's spelling is read; a miss in both calls the base function
    once more with the CALLER's policy and the GIVEN path, so the exception type and message are the base's own. A
    path that resolves is read once, as before; a path with no other layout, and a policy the base refuses, go
    straight to the base function."""
    if missing not in _POLICIES:
        return _blob_at_base(rev, path, missing)
    other = _other_layout(path)
    if other is None:
        return _blob_at_base(rev, path, missing)
    try:
        return _blob_at_base(rev, path, "raise")
    except subprocess.CalledProcessError:
        pass
    try:
        return _blob_at_base(rev, other, "raise")
    except subprocess.CalledProcessError:
        pass
    return _blob_at_base(rev, path, missing)
# ---- AWIG-RENAME-U1 END
