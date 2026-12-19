#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-planning · OS-architecture
# vocabulary (a read-only reader that resolves each board line number, file line and hash a plan
# names against the record, the tree and git). NON-GOAL: no offensive capability.
# Full declaration: SCOPE-STATEMENT.md.
"""plancites — re-take, by command, every cite a plan makes (C9-MAINT-9).

WHY THIS EXISTS. A plan states a board number, a file line and a hash, each typed from memory;
autosync moves hashes and the next board filing takes the next number, so anything typed goes
stale (mtr :6451 cause (7)). This tool READS the plan and prints, one line per cite, what the
cite points to NOW and a status. It writes nothing anywhere: no board line, no file, no cache.
It is NOT in the filing path (tools/board/file-event.sh is untouched).

    python3 tools/plan/plancites.py [--board PATH] [--root DIR] [--advise] PLAN.md

    --board  the board of record (default: planning/build/BOARD-EVENTS.log of this repository);
             a board cite `:N` is the Nth line of that file.
    --root   the directory FILE paths and git are resolved against (default: this repository).
    --advise after the SUMMARY, print the other reading of a cite that has two (C9-MAINT-11, below).
             It changes no count, no status and no exit code; without it the output is as before.

THE CITE GRAMMAR (decided in the plan, section 1, so the tool never infers):
  FILE CITE   a path token `[A-Za-z0-9_./-]+\\.(py|c|S|h|sh|md|json|txt|ld|log|tsv|diff)`
              directly followed by an optional single space and `:N` or `:N-M`. A bare `:N` or
              `:N-M` whose only text since the previous FILE CITE or continuation is a separator
              (`,` `;` ` and ` `, and ` ` to ` ` through `) is a CONTINUATION of that same path. (N and
              M: 1 to 6 digits.) A continuation is printed with the path it inherits: `file.py :5`.
  BOARD CITE  every other `:N`, `:N-M` or `:N-:M` (N: 3 to 5 digits, not preceded by a letter,
              digit or underscore). So line 1 is written `:001`. M of `:N-M` is 1 to 5 digits.
  HASH CITE   a lowercase hex token of 8 to 64 characters with at least one digit, not glued to
              a word, a path segment or a file extension.
  It does not read prose: a count, a duration or a claim of what a line says is not a cite.
  A cite split over two plan lines is not joined. A path with no directory is resolved against
  --root as written (so `kmain.c:911` is looked up at `<root>/kmain.c`).

THE STATUS OF A CITE (line numbers are 1-based; a file's line count is its number of lines as
`sed -n` sees them):
  BOARD  RESOLVES (1 <= N <= count; prints verb, seat and item of that line) |
         MISSING  (N = 0, N above the count; a range: M below N or above the count)
  FILE   RESOLVES (path exists, 1 <= N <= count, M likewise; prints that line's first 100
                   characters) |
         MISSING  (no such file, N = 0, M below N) | BEYOND-EOF (N or M above the count) |
         UNRESOLVED (an EARLIER addendum's cite in a pre-flight file that the mend cannot judge at
                   its date; see THE MEND below)
  HASH   GIT-OBJECT <type> (git cat-file resolves it in --root) |
         FILE-SHA256 <path> (a prefix of the sha256 of the plan itself or of an existing file
         the plan names) |
         FILE-SHA256 <path>@<rev9> (a prefix of the sha256 of an EARLIER version of an existing
         file the plan names: one of the last 40 commits that touched it; <rev9> is the first
         nine characters of that commit) |
         UNRESOLVED (counted, not a failure). Its reason is either `no git object, no named file
         has this sha256 prefix` or `a named file over 300 MB was not hashed: <paths>`: a named
         file larger than 300,000,000 bytes is never hashed, so that reason says the file was
         not read, not that the file is why this hash failed.

    exit 0   no BOARD or FILE cite is MISSING, BEYOND-EOF or UNRESOLVED (and none could not be read)
    exit 1   at least one BOARD or FILE cite is MISSING, BEYOND-EOF or UNRESOLVED
    exit 2   the plan path does not exist or cannot be read, or a board cite is made and the
             board cannot be read

THE ADVISORY (--advise, opt-in, C9-MAINT-11). A bare `:N` that resolved as a BOARD cite may be a
line of a file the same plan line named earlier; the grammar never infers, so the tool says so:

    ADVISE <line> BOARD <token> ALSO-READS <path> :<n> -> <that line's first 100 characters>
        one per BOARD cite whose plan line holds an earlier path token that is an existing file
        with at least <n> lines (the nearest such path is named).
    ADVISE <line> FILE <path> BARE-NAME resolved at the repository root as written
        one per FILE cite whose path has no directory and exists at <root>/<path>.

The author reads each ADVISE line against what the sentence means; the tool decides nothing.

THE MEND (the filing gate's, mtr's order, board :13675). A pre-flight file (a plan under
planning/exec/preflight/) holds ADDENDA: a heading `## ADDENDUM ...` (one to six '#') opens a section
that runs to the next heading of any text. For a plan under that folder:
  an EARLIER addendum's FILE cite is judged against the cited file AS IT STOOD AT THE COMMIT THAT ADDED
      ITS LINE (git blame of that line names the commit; that commit's copy of the file is read by
      git cat-file), and never against today's file. Its status is then RESOLVES, BEYOND-EOF or MISSING,
      printed with `at <the commit's first nine characters>`;
  the NEWEST addendum (the last heading) and any text outside an addendum are judged against today's
      file, as before;
  an EARLIER addendum's FILE cite that cannot be judged at its date is UNRESOLVED, printed with its
      reason as `mend: ...`: its line is not committed yet, git cannot blame the plan, the plan lies
      outside --root, or the commit holds no such file (or it is not a file, or is over 300 MB). The
      mend never falls back to today's file for such a cite, so it never passes a cite that was wrong
      on its own day.
A plan outside that folder, and every other cite, is checked exactly as before the mend.

WHAT IT CERTIFIES AND WHAT IT DOES NOT. That each cite resolves to what is printed; NOT that a
cite SUPPORTS the sentence it sits in, NOT typed counts or durations.
"""
import argparse
import atexit
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DEFAULT_BOARD = REPO / "planning" / "build" / "BOARD-EVENTS.log"

WHAT_MAX = 100
STATUSES = ("RESOLVES", "MISSING", "BEYOND-EOF", "GIT-OBJECT", "FILE-SHA256", "UNRESOLVED")

_EXT = r"(?:py|c|S|h|sh|md|json|txt|ld|log|tsv|diff)"
_PATH = r"[A-Za-z0-9_./-]+\." + _EXT

#: A FILE CITE: path, optional single space, `:N` or `:N-M`.
_FILE = (r"(?P<fpath>" + _PATH + r")(?P<fsp> ?):(?P<fn>\d{1,6})(?:-(?P<fm>\d{1,6}))?(?!\d)")
#: A BOARD CITE: `:N`, `:N-M` or `:N-:M`, N of 3 to 5 digits.
_BOARD = (r"(?<![A-Za-z0-9_]):(?P<bn>\d{3,5})(?!\d)"
          r"(?:-(?:(?::(?P<bm1>\d{3,5})(?!\d))|(?P<bm2>\d{1,5})(?!\d)))?")
#: A HASH CITE token (the at-least-one-digit rule is applied in code).
_HASH = (r"(?<![0-9A-Za-z_/])(?P<h>[0-9a-f]{8,64})(?![0-9A-Za-z_/])(?!\.[0-9A-Za-z_])")

RE_CITE = re.compile("|".join(("(?:" + _FILE + ")", "(?:" + _BOARD + ")", "(?:" + _HASH + ")")))
#: A CONTINUATION: a separator, then a bare `:N` or `:N-M`.
RE_CONT = re.compile(r"(?:\s*,\s+and\s+|\s*[,;]\s*|\s+and\s+|\s+to\s+|\s+through\s+)"
                     r"(?P<c>:(?P<cn>\d{1,6})(?:-(?P<cm>\d{1,6}))?)(?!\d)")
RE_PATH_TOKEN = re.compile(r"(?<![A-Za-z0-9_./-])(" + _PATH + r")(?![A-Za-z0-9_])")
#: C9-MAINT-32: the extensions a plan may NAME for a hash to resolve against (the old list plus the
#: kinds of file plans name beyond text and code). It builds ONLY the named-path list `run()` hands to
#: `resolve_hash`; no FILE cite and no advisory line reads a file through it.
_EXT_NAMED = r"(?:py|c|S|h|sh|md|json|txt|ld|log|tsv|diff|img|efi|xz|sha256|png|jpg|mov|pdf|qcow2|iso)"
RE_NAMED_TOKEN = re.compile(r"(?<![A-Za-z0-9_./-])([A-Za-z0-9_./-]+\." + _EXT_NAMED + r")(?![A-Za-z0-9_])")


def _read_bytes(path):
    """Every read of a plan, a board or a file goes through here (one door, read-only)."""
    with open(path, "rb") as fh:
        return fh.read()


def split_lines(data):
    """Lines as `sed -n` numbers them: split on LF only; a final line without LF still counts."""
    parts = data.split(b"\n")
    if parts and parts[-1] == b"":
        parts.pop()
    return parts


def _text(b):
    return b.decode("utf-8", "replace").rstrip("\r")


def _cut(s):
    return s[:WHAT_MAX]


def scan_line(line):
    """The cites of ONE plan line, in order: (kind, token, groups-dict). kind is 'FILE',
    'BOARD' or 'HASH'. A continuation is a 'FILE' with groups['cont'] True."""
    out = []
    pos = 0
    while pos <= len(line):
        m = RE_CITE.search(line, pos)
        if not m:
            break
        if m.group("fpath") is not None:
            path = m.group("fpath")
            out.append(("FILE", m.group(0), {
                "path": path, "n": int(m.group("fn")),
                "m": int(m.group("fm")) if m.group("fm") is not None else None,
                "cont": False}))
            pos = m.end()
            while True:
                c = RE_CONT.match(line, pos)
                if not c:
                    break
                out.append(("FILE", path + " " + c.group("c"), {
                    "path": path, "n": int(c.group("cn")),
                    "m": int(c.group("cm")) if c.group("cm") is not None else None,
                    "cont": True}))
                pos = c.end()
        elif m.group("bn") is not None:
            end = m.group("bm1") or m.group("bm2")
            out.append(("BOARD", m.group(0), {
                "n": int(m.group("bn")), "m": int(end) if end is not None else None,
                "pos": m.start()}))
            pos = m.end()
        else:
            tok = m.group("h")
            if any(ch.isdigit() for ch in tok):
                out.append(("HASH", tok, {"h": tok}))
            pos = m.end()
    return out


def board_what(raw):
    """verb, seat and item of one board line (`EVT | date | item | VERB | seat | text`)."""
    s = _text(raw)
    f = [x.strip() for x in s.split(" | ")]
    if len(f) >= 5 and f[0] == "EVT":
        return "%s %s %s" % (f[3], f[4], f[2])
    return s


def resolve_board(n, m, blines):
    count = len(blines)
    if n == 0:
        return "MISSING", "line 0 (lines start at 1)"
    if m is not None and m < n:
        return "MISSING", "end below start"
    n_ok = 1 <= n <= count
    m_ok = m is None or m <= count
    if not (n_ok and m_ok):
        return "MISSING", "board has %d lines" % count
    what = board_what(blines[n - 1])
    if m is not None:
        what += " .. " + board_what(blines[m - 1])
    return "RESOLVES", what


def _file_lines(path, root, cache):
    """The lines of a file named by a plan (None when it is not a readable file), cached."""
    p = Path(path)
    if not p.is_absolute():
        p = Path(root) / p
    if path not in cache:
        try:
            cache[path] = split_lines(_read_bytes(p)) if p.is_file() else None
        except OSError:
            cache[path] = None
    return cache[path]


def judge_lines(lines, n, m):
    """resolve_file's judgement of one cite over the lines of its file: (status, what)."""
    if n == 0:
        return "MISSING", "line 0 (lines start at 1)"
    if m is not None and m < n:
        return "MISSING", "end below start"
    count = len(lines)
    within = n <= count and (m is None or m <= count)
    if not within:
        return "BEYOND-EOF", "file has %d lines" % count
    return "RESOLVES", _cut(_text(lines[n - 1]))


def resolve_file(path, n, m, root, cache):
    lines = _file_lines(path, root, cache)
    if lines is None:
        return "MISSING", "no such file"
    return judge_lines(lines, n, m)


#: THE MEND (board :13675; the rule in the module docstring). A pre-flight file's EARLIER addenda are
#: judged at the date their lines were written. Read-only: git is asked for blame, blobs and sizes only.
PREFLIGHT_DIR = "planning/exec/preflight/"
RE_ADDENDUM_HEADING = re.compile(r"^#{1,6} ADDENDUM\b")
RE_ANY_HEADING = re.compile(r"^#{1,6} ")
RE_BLAME_LINE = re.compile(r"^([0-9a-f]{40}) \d+ (\d+)")
UNCOMMITTED = "0" * 40


def addendum_sections(plines):
    """(section, newest): section[k] is the ordinal (1, 2, ...) of the addendum whose section holds the
    physical line k + 1, or None when no addendum heading precedes it (any other heading ends an
    addendum's section); newest is the ordinal of the last addendum heading (0 when there is none)."""
    section, cur, count = [], None, 0
    for raw in plines:
        line = _text(raw)
        if RE_ADDENDUM_HEADING.match(line):
            count += 1
            cur = count
        elif RE_ANY_HEADING.match(line):
            cur = None
        section.append(cur)
    return section, count


def mend_path(plan_path, root):
    """the plan's path relative to root when it lies under PREFLIGHT_DIR, else None (the mend does not apply)."""
    try:
        rel = os.path.relpath(os.path.realpath(str(plan_path)), os.path.realpath(root))
    except ValueError:
        return None
    rel = rel.replace(os.sep, "/")
    if rel.startswith("../") or not rel.startswith(PREFLIGHT_DIR):
        return None
    return rel


def repo_path(path, root):
    """a cited path as a path relative to root (resolve_file resolves it against root as written), or
    None when it lies outside root."""
    root_real = os.path.realpath(root)
    rel = os.path.relpath(os.path.normpath(os.path.join(root_real, path)), root_real)
    if rel == os.curdir or rel == os.pardir or rel.startswith(os.pardir + os.sep):
        return None
    return rel.replace(os.sep, "/")


def blame_commits(rel, root):
    """{physical line: commit} of the plan as its working copy stands, from one git blame (a line not
    committed yet maps to UNCOMMITTED); (None, reason) when git cannot blame the plan."""
    try:
        r = subprocess.run(["git", "-C", str(root), "blame", "--porcelain", "--", rel],
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=120, env=_git_env())
    except (OSError, subprocess.SubprocessError):
        return None, "git blame did not run"
    if r.returncode != 0:
        return None, "git blame failed (rc %d)" % r.returncode
    out = {}
    for ln in r.stdout.decode("utf-8", "replace").split("\n"):
        m = RE_BLAME_LINE.match(ln)
        if m:
            out[int(m.group(2))] = m.group(1)
    return out, None


def at_commit_lines(rev, rel, root):
    """the lines of file rel as commit rev holds it, or (None, reason) when that commit holds no such file
    (or it is not a file, is over HASH_MAX_BYTES, or git cannot read it)."""
    spec = "%s:./%s" % (rev, rel)
    try:
        t = subprocess.run(["git", "-C", str(root), "cat-file", "-t", spec],
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=60, env=_git_env())
        if t.returncode != 0 or t.stdout.strip() != b"blob":
            return None, "no file %s at %s" % (rel, rev[:9])
        s = subprocess.run(["git", "-C", str(root), "cat-file", "-s", spec],
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=60, env=_git_env())
        if s.returncode != 0 or int(s.stdout.strip()) > HASH_MAX_BYTES:
            return None, "%s is over 300 MB or unreadable at %s" % (rel, rev[:9])
        b = subprocess.run(["git", "-C", str(root), "cat-file", "blob", spec],
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=120, env=_git_env())
    except (OSError, subprocess.SubprocessError, ValueError):
        return None, "git could not read %s at %s" % (rel, rev[:9])
    if b.returncode != 0:
        return None, "git could not read %s at %s" % (rel, rev[:9])
    return split_lines(b.stdout), None


class _Mend(object):
    """the mend of one pre-flight plan: its blame is read once, when first needed, and each cited file is
    read at each commit once."""

    def __init__(self, rel, root):
        self.rel, self.root = rel, root
        self.loaded, self.blame, self.why = False, None, None
        self.cache = {}

    def commit_of(self, ln):
        if not self.loaded:
            self.loaded = True
            self.blame, self.why = blame_commits(self.rel, self.root)
        if self.blame is None:
            return None, self.why
        commit = self.blame.get(ln)
        if commit is None:
            return None, "line %d is not in the blame" % ln
        if commit == UNCOMMITTED:
            return None, "line %d is not committed yet" % ln
        return commit, None

    def resolve(self, ln, path, n, m):
        """(status, what) of a FILE cite on plan line ln, judged at the commit that added that line"""
        commit, why = self.commit_of(ln)
        if commit is None:
            return "UNRESOLVED", "mend: " + why
        rel = repo_path(path, self.root)
        if rel is None:
            return "UNRESOLVED", "mend: %s is outside --root" % path
        key = (commit, rel)
        if key not in self.cache:
            self.cache[key] = at_commit_lines(commit, rel, self.root)
        lines, why = self.cache[key]
        if lines is None:
            return "UNRESOLVED", "mend: " + why
        st, what = judge_lines(lines, n, m)
        return st, "at %s: %s" % (commit[:9], what)


#: C9-MAINT-32: a named file over this many bytes (300 MB, MB = 10**6) is not hashed; hashes are
#: taken in chunks; the history walk looks at the last HISTORY_MAX commits that touched a named file.
HASH_MAX_BYTES = 300 * 1000 * 1000
HASH_CHUNK = 1 << 20
HISTORY_MAX = 40


def _sha256_of(path):
    """sha256 of a file, read in chunks (C9-MAINT-32), never the whole file at once."""
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            chunk = fh.read(HASH_CHUNK)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


# THE HISTORY MAP (mtr, 11 Dec 2026, the seats' agreed item (a) of 'go all', board :13438/:13439):
# 124 'git log -n 40 -- <path>' searches took 432 of the 441 seconds of one plan-text filing. The
# answers are kept between runs in one file OUTSIDE the repository: for each path, the commit it
# was read at and its last HISTORY_MAX commits; for each (commit, path), the sha256 of that blob.
# A later run asks git only for the commits since the kept one ('git log <kept>..HEAD -- <path>'),
# after 'git merge-base --is-ancestor' proves the kept commit is in HEAD's history; otherwise it
# searches in full as before. A blob of a commit never changes, so its sha256 is kept as read.
# Used ONLY when --root is this repository (a test's temp tree searches as before), and never
# when PLANCITES_HISTORY_CACHE=off. The answers are the same; only the time differs.
_HMAP_ENV = "PLANCITES_HISTORY_CACHE"
_HMAP = {"loaded": False, "dirty": False, "head": None, "paths": {}, "blobs": {}}


def _hmap_file():
    v = os.environ.get(_HMAP_ENV, "")
    return Path(v) if v and v != "off" else Path.home() / ".cache" / "govos" / "plancites-history.json"


def _hmap_on(root):
    if os.environ.get(_HMAP_ENV) == "off":
        return False
    try:
        return Path(root).resolve() == REPO.resolve()
    except OSError:
        return False


def _hmap_load(root):
    if _HMAP["loaded"]:
        return
    _HMAP["loaded"] = True
    try:
        d = json.loads(_hmap_file().read_text())
        _HMAP["paths"] = dict(d.get("paths", {}))
        _HMAP["blobs"] = dict(d.get("blobs", {}))
    except (OSError, ValueError):
        pass
    try:
        r = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True,
                           text=True, timeout=30, env=_git_env())
        _HMAP["head"] = r.stdout.strip() if r.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        _HMAP["head"] = None
    atexit.register(_hmap_save)


def _hmap_save():
    if not _HMAP["dirty"]:
        return
    f = _hmap_file()
    try:
        f.parent.mkdir(parents=True, exist_ok=True)
        tmp = f.with_name(f.name + ".%d.tmp" % os.getpid())
        tmp.write_text(json.dumps({"paths": _HMAP["paths"], "blobs": _HMAP["blobs"]}))
        os.replace(tmp, f)
    except OSError:
        pass


def _git_lines(root, args):
    try:
        r = subprocess.run(["git", "-C", str(root)] + args, capture_output=True, text=True,
                           timeout=30, env=_git_env())
    except (OSError, subprocess.SubprocessError):
        return None
    if r.returncode != 0:
        return None
    return [x for x in r.stdout.split() if x]


def _history_revs(rel, root):
    """The last HISTORY_MAX commits that touched `rel` in --root's repository, newest first ([] when
    git cannot say)."""
    if HISTORY_MAX <= 0:
        return []
    if _hmap_on(root):
        _hmap_load(root)
        head = _HMAP["head"]
        kept = _HMAP["paths"].get(rel)
        if head and kept and kept.get("max") == HISTORY_MAX:
            if kept.get("at") == head:
                return list(kept["revs"])
            ok = subprocess.run(["git", "-C", str(root), "merge-base", "--is-ancestor", kept["at"], head],
                                capture_output=True, timeout=30, env=_git_env()).returncode == 0
            new = _git_lines(root, ["log", "--format=%H", "%s..%s" % (kept["at"], head), "--", rel]) if ok else None
            if new is not None:
                revs = (new + list(kept["revs"]))[:HISTORY_MAX]
                _HMAP["paths"][rel] = {"at": head, "max": HISTORY_MAX, "revs": revs}
                _HMAP["dirty"] = True
                return revs
        revs = _git_lines(root, ["log", "--format=%H", "-n", str(HISTORY_MAX)] + ([head] if head else []) + ["--", rel])
        if revs is None:
            return []
        revs = revs[:HISTORY_MAX]
        if head:
            _HMAP["paths"][rel] = {"at": head, "max": HISTORY_MAX, "revs": revs}
            _HMAP["dirty"] = True
        return revs
    try:
        r = subprocess.run(["git", "-C", str(root), "log", "--format=%H", "-n", str(HISTORY_MAX),
                            "--", rel], capture_output=True, text=True, timeout=30, env=_git_env())
    except (OSError, subprocess.SubprocessError):
        return []
    if r.returncode != 0:
        return []
    return [x for x in r.stdout.split() if x][:HISTORY_MAX]


def _blob_sha256(rev, rel, root):
    """sha256 of `rel` as committed at `rev` (streamed in chunks; None when the blob is missing,
    unreadable or over HASH_MAX_BYTES). Kept in the history map when --root is this repository."""
    if _hmap_on(root):
        _hmap_load(root)
        k = "%s:%s" % (rev, rel)
        if k in _HMAP["blobs"]:
            return _HMAP["blobs"][k]
        v = _blob_sha256_read(rev, rel, root)
        if v is not None:          # a blob not read (deleted at rev, too big, a failed read) is never kept
            _HMAP["blobs"][k] = v
            _HMAP["dirty"] = True
        return v
    return _blob_sha256_read(rev, rel, root)


def _blob_sha256_read(rev, rel, root):
    try:
        proc = subprocess.Popen(["git", "-C", str(root), "cat-file", "blob", "%s:./%s" % (rev, rel)],
                                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=_git_env())
    except OSError:
        return None
    h = hashlib.sha256()
    total = 0
    try:
        while True:
            chunk = proc.stdout.read(HASH_CHUNK)
            if not chunk:
                break
            total += len(chunk)
            if total > HASH_MAX_BYTES:
                proc.kill()
                return None
            h.update(chunk)
    finally:
        proc.stdout.close()
        proc.wait()
    return h.hexdigest() if proc.returncode == 0 else None


def _history_match(p, h, root, sha_cache):
    """`<path>@<rev9>` when `h` is the sha256 prefix of the named file p at one of its last
    HISTORY_MAX commits, else None. Reads git only; each blob is hashed once per run."""
    rel = p
    if Path(p).is_absolute():
        try:
            rel = str(Path(p).resolve().relative_to(Path(root).resolve()))
        except ValueError:
            return None
    key = ("@", p)
    if key not in sha_cache:
        sha_cache[key] = [_history_revs(rel, root), {}]
    revs, done = sha_cache[key]
    for rev in revs:
        if rev not in done:
            done[rev] = _blob_sha256(rev, rel, root)
        if done[rev] is not None and done[rev].startswith(h):
            return "%s@%s" % (p, rev[:9])
    return None


def resolve_hash(h, plan_sha, named_paths, root, sha_cache):
    """GIT-OBJECT <type> | FILE-SHA256 <path> | UNRESOLVED."""
    try:
        r = subprocess.run(["git", "-C", str(root), "cat-file", "-t", h],
                           capture_output=True, text=True, timeout=30,
                           env=_git_env())
        if r.returncode == 0 and r.stdout.strip():
            return "GIT-OBJECT", r.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        pass
    if plan_sha.startswith(h):
        return "FILE-SHA256", "(the plan itself)"
    present = []
    skipped = []
    for p in named_paths:
        fp = Path(p)
        if not fp.is_absolute():
            fp = Path(root) / fp
        if not fp.is_file():
            continue
        present.append(p)
        if p not in sha_cache:
            sha_cache[p] = None if fp.stat().st_size > HASH_MAX_BYTES else _sha256_of(fp)
        if sha_cache[p] is None:
            skipped.append(p)
            continue
        if sha_cache[p].startswith(h):
            return "FILE-SHA256", p
    for p in present:
        if p in skipped:
            continue
        hit = _history_match(p, h, root, sha_cache)
        if hit is not None:
            return "FILE-SHA256", hit
    if skipped:
        return "UNRESOLVED", "a named file over 300 MB was not hashed: %s" % ", ".join(skipped)
    return "UNRESOLVED", "no git object, no named file has this sha256 prefix"


def _git_env():
    import os
    env = dict(os.environ)
    env["GIT_OPTIONAL_LOCKS"] = "0"
    return env


def advise_lines(plines, cites, root, cache):
    """The ADVISE lines (C9-MAINT-11), in cite order; they decide nothing and are printed only
    under --advise."""
    out = []
    for ln, kind, tok, g in cites:
        if kind == "BOARD":
            line = _text(plines[ln - 1])
            earlier = [pm.group(1) for pm in RE_PATH_TOKEN.finditer(line) if pm.start() < g["pos"]]
            for path in reversed(earlier):
                flines = _file_lines(path, root, cache)
                if flines is not None and 1 <= g["n"] <= len(flines):
                    out.append("ADVISE %d BOARD %s ALSO-READS %s :%d -> %s" % (
                        ln, tok, path, g["n"], _cut(_text(flines[g["n"] - 1]))))
                    break
        elif kind == "FILE":
            path = g["path"]
            if "/" not in path and (Path(root) / path).is_file():
                out.append("ADVISE %d FILE %s BARE-NAME resolved at the repository root as written"
                           % (ln, path))
    return out


def run(plan_path, board_path, root, out, advise=False):
    plan_path = Path(plan_path)
    if not plan_path.is_file():
        print("plancites: no such plan: %s" % plan_path, file=sys.stderr)
        return 2
    try:
        data1 = _read_bytes(plan_path)
        data2 = _read_bytes(plan_path)
    except OSError as e:
        print("plancites: cannot read plan: %s" % e, file=sys.stderr)
        return 2
    sha1 = hashlib.sha256(data1).hexdigest()
    sha2 = hashlib.sha256(data2).hexdigest()
    plines = split_lines(data1)
    if sha1 == sha2:
        print("PLAN %s sha256 %s lines %d" % (plan_path, sha1, len(plines)), file=out)
    else:
        print("PLAN %s UNSTABLE sha256 %s %s lines %d" % (plan_path, sha1, sha2, len(plines)),
              file=out)

    cites = []
    for i, raw in enumerate(plines, 1):
        for kind, tok, g in scan_line(_text(raw)):
            cites.append((i, kind, tok, g))

    blines = None
    if any(k == "BOARD" for _, k, _, _ in cites):
        try:
            blines = split_lines(_read_bytes(board_path))
        except OSError as e:
            print("plancites: cannot read board: %s" % e, file=sys.stderr)
            return 2

    named = []
    for raw in plines:
        for pm in RE_NAMED_TOKEN.finditer(_text(raw)):
            if pm.group(1) not in named:
                named.append(pm.group(1))

    counts = dict.fromkeys(STATUSES, 0)
    fail = False
    fcache = {}
    scache = {}
    section, newest = addendum_sections(plines)          # THE MEND: the addendum of each line, and the newest
    mend_rel = mend_path(plan_path, root) if newest else None
    mend = _Mend(mend_rel, root) if mend_rel is not None else None
    for ln, kind, tok, g in cites:
        if kind == "BOARD":
            st, what = resolve_board(g["n"], g["m"], blines)
        elif kind == "FILE":
            ordinal = section[ln - 1]
            if mend is not None and ordinal is not None and ordinal < newest:
                st, what = mend.resolve(ln, g["path"], g["n"], g["m"])
            else:
                st, what = resolve_file(g["path"], g["n"], g["m"], root, fcache)
        else:
            st, what = resolve_hash(g["h"], sha1, named, root, scache)
        if st in ("GIT-OBJECT", "FILE-SHA256"):
            status_text = "%s %s" % (st, what)
        else:
            status_text = "%s %s" % (st, _cut(what))
        counts[st] += 1
        if kind in ("BOARD", "FILE") and st in ("MISSING", "BEYOND-EOF", "UNRESOLVED"):
            fail = True
        print("%d %s %s -> %s" % (ln, kind, tok, status_text), file=out)
    print("SUMMARY %d cites: %s" % (len(cites), " ".join(
        "%s %d" % (s, counts[s]) for s in STATUSES)), file=out)
    if advise:
        for a_line in advise_lines(plines, cites, root, fcache):
            print(a_line, file=out)
    return 1 if fail else 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="plancites", description=__doc__.split("\n")[0])
    ap.add_argument("--board", default=str(DEFAULT_BOARD))
    ap.add_argument("--root", default=str(REPO))
    ap.add_argument("--advise", action="store_true")
    ap.add_argument("plan")
    a = ap.parse_args(argv)
    return run(a.plan, a.board, a.root, sys.stdout, advise=a.advise)


if __name__ == "__main__":
    sys.exit(main())
