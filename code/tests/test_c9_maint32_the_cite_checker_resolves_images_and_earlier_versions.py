# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary
# (a read-only reader that resolves each board line number, file line and hash a plan names against the
# record, the tree and git; a regression module with plants that make it red). NON-GOAL: no offensive
# capability. Validated by running the module. Full declaration: SCOPE-STATEMENT.md.
"""C9-MAINT-32 acceptance A2 — THE CITE CHECKER RESOLVES IMAGE FILES AND A NAMED FILE'S EARLIER VERSION
(planning/exec/C9-MAINT-32-THE-CITE-CHECKER-RESOLVES-IMAGE-FILES-AND-A-NAMED-FILES-EARLIER-VERSION.md,
re-mint 1, sha256 aa275fa6b6f9ee8c599eb707388e09fc20e7400b34e43c9ff3bfe566a0110517).

tools/plan/plancites.py is driven on a SYNTHETIC world (its own plans, board, tree and a scratch git
repository, all under a temp directory, passed by --board and --root). Every expected line is written BY
HAND from the plan; none is read back from the tool's output. The tool as it was BEFORE the unit is a PLANT
of the real tool (one edit, the original never touched); each plant must turn its case red, so a check that
cannot fail is not here.

  (i)   a plan naming a scratch `.img` and its sha256 resolves; the old tool prints UNRESOLVED
  (ii)  ONE hex digit of that hash changed: UNRESOLVED (the check can fail)
  (iii) a file edited three times in a scratch repo: first and second version resolve to `path@rev9`, the
        current version to the plain path, a hash of none to UNRESOLVED
  (iv)  the 40-revision window: the 40th newest version resolves, the 41st does not; the window plants bite
  (v)   a file over 300 MB (sparse) prints UNRESOLVED with the reason; the cap plant resolves it
  (vi)  the tool reads and writes nothing: plan, board and tree byte-identical, no `.git` change
  (vii) the guard against the literal cure: `--advise` prints no raw-binary line for a named image, and the
        tool's peak memory on a plan naming a 300 MB sparse file stays within 50 MB of a plan naming none;
        the literal cure (the old `_EXT` widened) is a plant that breaks both
"""
import hashlib
import os
import resource
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
TOOL = REPO / "tools" / "plan" / "plancites.py"

OLD_NAMED = '_EXT_NAMED = r"(?:py|c|S|h|sh|md|json|txt|ld|log|tsv|diff|img|efi|xz|sha256|png|jpg|mov|pdf|qcow2|iso)"'
OLD_NAMED_AS_BEFORE = '_EXT_NAMED = r"(?:py|c|S|h|sh|md|json|txt|ld|log|tsv|diff)"'
OLD_EXT = '\n_EXT = r"(?:py|c|S|h|sh|md|json|txt|ld|log|tsv|diff)"'
LITERAL_EXT = '\n_EXT = r"(?:py|c|S|h|sh|md|json|txt|ld|log|tsv|diff|img|efi|xz|sha256|png|jpg|mov|pdf|qcow2|iso)"'

WORLD = {}
GITENV = dict(os.environ, GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null",
              GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def git(root, *args):
    r = subprocess.run(["git", "-C", str(root), "-c", "core.hooksPath=/dev/null"] + list(args),
                       capture_output=True, text=True, env=GITENV, timeout=60)
    assert r.returncode == 0, (args, r.stderr)
    return r.stdout.strip()


def sparse_sha(size):
    h = hashlib.sha256()
    left = size
    z = b"\0" * (1 << 20)
    while left:
        n = min(left, len(z))
        h.update(z[:n])
        left -= n
    return h.hexdigest()


def setUpModule():
    tmp = Path(tempfile.mkdtemp(prefix="maint32-"))
    root = tmp / "root"
    root.mkdir()
    (tmp / "plans").mkdir()
    (tmp / "cwd").mkdir()
    rows = ["EVT | 2026-10-01 | ITEM-%04d | NOTED | archi | row" % i for i in range(1, 7001)]
    (tmp / "board.log").write_text("\n".join(rows) + "\n")
    # a binary scratch image of 120 "lines" (so a bare :105 would be a line of it), each starting with NUL and 0xff
    (root / "pic.img").write_bytes(b"".join(b"\x00\xff" + os.urandom(30).replace(b"\n", b"x") + b"\n" for _ in range(120)))
    # a scratch repository: hist.txt edited three times; many.txt edited 42 times
    git(root, "init", "-q")
    revs = {}
    for i, body in enumerate(("hist-one\n", "hist-two\n", "hist-three\n"), 1):
        (root / "hist.txt").write_text(body)
        git(root, "add", "hist.txt")
        git(root, "commit", "-q", "-m", "hist %d" % i)
        revs[i] = git(root, "rev-parse", "HEAD")
    manyrev = {}
    for i in range(1, 43):
        (root / "many.txt").write_text("many-version-%02d\n" % i)
        git(root, "add", "many.txt")
        git(root, "commit", "-q", "-m", "many %d" % i)
        manyrev[i] = git(root, "rev-parse", "HEAD")
    WORLD.update(tmp=tmp, root=root, board=tmp / "board.log", cwd=tmp / "cwd", plans=tmp / "plans",
                 counter=0, revs=revs, manyrev=manyrev, plants={})


def tearDownModule():
    shutil.rmtree(str(WORLD["tmp"]), ignore_errors=True)


def make_plan(text):
    WORLD["counter"] += 1
    p = WORLD["plans"] / ("plan%d.md" % WORLD["counter"])
    p.write_bytes(text.encode("utf-8"))
    return p


def run_tool(text, tool=TOOL, root=None, advise=False):
    """Run the tool as a script on a synthetic plan; returns (rc, stdout lines after the PLAN line, stderr)."""
    p = make_plan(text)
    cmd = [sys.executable, "-B", str(tool), "--board", str(WORLD["board"]), "--root", str(root or WORLD["root"])]
    if advise:
        cmd.append("--advise")
    cmd.append(str(p))
    r = subprocess.run(cmd, cwd=str(WORLD["cwd"]), env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"),
                       capture_output=True, timeout=120)
    out = r.stdout.decode("utf-8", "surrogateescape").split("\n")
    if out and out[-1] == "":
        out.pop()
    assert out and out[0].startswith("PLAN %s sha256 %s" % (p, sha(text.encode("utf-8")))), out[:1]
    return r.returncode, out[1:], r.stderr.decode("utf-8", "replace")


def plant(old, new, name, count=1):
    """A COPY of the tool with exactly ONE edit; the original is never touched."""
    src = TOOL.read_text()
    assert src.count(old) == count, "plant target must occur %d time(s): %r" % (count, old)
    d = WORLD["tmp"] / "plants" / name
    d.mkdir(parents=True)
    out = d / "plancites.py"
    out.write_text(src.replace(old, new))
    return out


def before_tool():
    """The tool as it resolved a hash BEFORE the unit: the old extension list and no history walk."""
    if "before" not in WORLD["plants"]:
        src = TOOL.read_text()
        for old, new in ((OLD_NAMED, OLD_NAMED_AS_BEFORE), ("HISTORY_MAX = 40", "HISTORY_MAX = 0")):
            assert src.count(old) == 1, old
            src = src.replace(old, new)
        d = WORLD["tmp"] / "plants" / "before"
        d.mkdir(parents=True)
        (d / "plancites.py").write_text(src)
        WORLD["plants"]["before"] = d / "plancites.py"
    return WORLD["plants"]["before"]


def hash_line(out):
    return [x for x in out if " HASH " in x]


UNRES = "no git object, no named file has this sha256 prefix"


class TestA2Images(unittest.TestCase):
    def test_i_an_image_hash_resolves_and_the_old_tool_does_not(self):
        h = sha((WORLD["root"] / "pic.img").read_bytes())
        plan = "The stick pic.img has sha256 %s here.\n" % h
        rc, out, _ = run_tool(plan)
        self.assertEqual(rc, 0)
        self.assertEqual(out[0], "1 HASH %s -> FILE-SHA256 pic.img" % h)
        self.assertEqual(out[1], "SUMMARY 1 cites: RESOLVES 0 MISSING 0 BEYOND-EOF 0 GIT-OBJECT 0 FILE-SHA256 1 UNRESOLVED 0")
        rc, out, _ = run_tool(plan, tool=before_tool())
        self.assertEqual(out[0], "1 HASH %s -> UNRESOLVED %s" % (h, UNRES))

    def test_ii_one_hex_digit_changed_is_unresolved(self):
        h = sha((WORLD["root"] / "pic.img").read_bytes())
        bad = h[:20] + ("0" if h[20] != "0" else "1") + h[21:]
        rc, out, _ = run_tool("The stick pic.img has sha256 %s here.\n" % bad)
        self.assertEqual(out[0], "1 HASH %s -> UNRESOLVED %s" % (bad, UNRES))
        # the same plan with the short prefix of the true hash resolves, the bad prefix does not
        rc, out, _ = run_tool("pic.img %s and %s\n" % (h[:12], bad[:24]))
        self.assertEqual(out[0], "1 HASH %s -> FILE-SHA256 pic.img" % h[:12])
        self.assertEqual(out[1], "1 HASH %s -> UNRESOLVED %s" % (bad[:24], UNRES))

    def test_named_extension_list_is_the_only_new_door(self):
        h = sha((WORLD["root"] / "pic.img").read_bytes())
        # without the longer list in the named-path scan the same plan is the old tool's UNRESOLVED
        t = plant(OLD_NAMED, OLD_NAMED_AS_BEFORE, "namedold")
        rc, out, _ = run_tool("pic.img %s\n" % h, tool=t)
        self.assertEqual(out[0], "1 HASH %s -> UNRESOLVED %s" % (h, UNRES))


class TestA2History(unittest.TestCase):
    def _text(self, n):
        return "hist-%s\n" % n

    def test_iii_first_second_and_current_version(self):
        r = WORLD["revs"]
        h1, h2, h3 = (sha(self._text(n).encode()) for n in ("one", "two", "three"))
        other = sha(b"never a version of hist.txt\n")
        plan = "hist.txt: %s, %s, %s and %s\n" % (h1[:10], h2[:10], h3[:10], other[:10])
        rc, out, _ = run_tool(plan)
        self.assertEqual(rc, 0)
        self.assertEqual(out[:4], [
            "1 HASH %s -> FILE-SHA256 hist.txt@%s" % (h1[:10], r[1][:9]),
            "1 HASH %s -> FILE-SHA256 hist.txt@%s" % (h2[:10], r[2][:9]),
            "1 HASH %s -> FILE-SHA256 hist.txt" % h3[:10],
            "1 HASH %s -> UNRESOLVED %s" % (other[:10], UNRES)])
        self.assertEqual(out[4], "SUMMARY 4 cites: RESOLVES 0 MISSING 0 BEYOND-EOF 0 GIT-OBJECT 0 FILE-SHA256 3 UNRESOLVED 1")
        # the old tool resolves only the current version
        rc, out, _ = run_tool(plan, tool=before_tool())
        self.assertEqual(out[0], "1 HASH %s -> UNRESOLVED %s" % (h1[:10], UNRES))
        self.assertEqual(out[1], "1 HASH %s -> UNRESOLVED %s" % (h2[:10], UNRES))
        self.assertEqual(out[2], "1 HASH %s -> FILE-SHA256 hist.txt" % h3[:10])

    def test_a_current_match_wins_over_history(self):
        # the newest revision of many.txt is also the working-tree file: it prints the plain path
        h = sha(b"many-version-42\n")
        rc, out, _ = run_tool("many.txt %s\n" % h[:12])
        self.assertEqual(out[0], "1 HASH %s -> FILE-SHA256 many.txt" % h[:12])

    def test_iv_the_forty_revision_window(self):
        m = WORLD["manyrev"]
        v = lambda i: sha(("many-version-%02d\n" % i).encode())[:12]
        # newest is 42, so the 40th newest is 3 and the 41st is 2
        rc, out, _ = run_tool("many.txt %s and %s\n" % (v(3), v(2)))
        self.assertEqual(out[0], "1 HASH %s -> FILE-SHA256 many.txt@%s" % (v(3), m[3][:9]))
        self.assertEqual(out[1], "1 HASH %s -> UNRESOLVED %s" % (v(2), UNRES))
        # the window plants bite: 39 loses the 40th newest, 41 finds the 41st
        t39 = plant("HISTORY_MAX = 40", "HISTORY_MAX = 39", "win39")
        rc, out, _ = run_tool("many.txt %s\n" % v(3), tool=t39)
        self.assertEqual(out[0], "1 HASH %s -> UNRESOLVED %s" % (v(3), UNRES))
        t41 = plant("HISTORY_MAX = 40", "HISTORY_MAX = 41", "win41")
        rc, out, _ = run_tool("many.txt %s\n" % v(2), tool=t41)
        self.assertEqual(out[0], "1 HASH %s -> FILE-SHA256 many.txt@%s" % (v(2), m[2][:9]))

    def test_an_untracked_file_and_a_non_repo_root_stay_unresolved(self):
        h = sha(b"untracked-body\n")
        (WORLD["root"] / "loose.txt").write_bytes(b"untracked-body-changed\n")
        rc, out, _ = run_tool("loose.txt %s\n" % h[:12])
        self.assertEqual(out[0], "1 HASH %s -> UNRESOLVED %s" % (h[:12], UNRES))
        plain = WORLD["tmp"] / "plainroot"
        plain.mkdir()
        (plain / "a.txt").write_bytes(b"x\n")
        rc, out, _ = run_tool("a.txt %s\n" % sha(b"y\n")[:12], root=plain)
        self.assertEqual(out[0], "1 HASH %s -> UNRESOLVED %s" % (sha(b"y\n")[:12], UNRES))


class TestA2Cap(unittest.TestCase):
    SIZE = 300 * 1000 * 1000 + 1

    def test_v_a_file_over_300_mb_prints_unresolved_with_the_reason(self):
        big = WORLD["root"] / "big.img"
        with open(str(big), "wb") as fh:
            fh.truncate(self.SIZE)
        try:
            h = sparse_sha(self.SIZE)
            plan = "The disk big.img has sha256 %s here.\n" % h
            rc, out, _ = run_tool(plan)
            self.assertEqual(rc, 0)
            self.assertEqual(out[0], "1 HASH %s -> UNRESOLVED a named file over 300 MB was not hashed: big.img" % h)
            self.assertEqual(out[1], "SUMMARY 1 cites: RESOLVES 0 MISSING 0 BEYOND-EOF 0 GIT-OBJECT 0 FILE-SHA256 0 UNRESOLVED 1")
            # the cap plant bites: raised, the same file resolves
            t = plant("HASH_MAX_BYTES = 300 * 1000 * 1000", "HASH_MAX_BYTES = 10 ** 12", "nocap")
            rc, out, _ = run_tool(plan, tool=t)
            self.assertEqual(out[0], "1 HASH %s -> FILE-SHA256 big.img" % h)
        finally:
            big.unlink()

    def test_a_file_at_the_cap_is_still_hashed(self):
        at = WORLD["root"] / "edge.img"
        with open(str(at), "wb") as fh:
            fh.truncate(300 * 1000 * 1000)
        try:
            h = sparse_sha(300 * 1000 * 1000)
            rc, out, _ = run_tool("edge.img %s\n" % h)
            self.assertEqual(out[0], "1 HASH %s -> FILE-SHA256 edge.img" % h)
        finally:
            at.unlink()


def _tree_fingerprint(root):
    out = {}
    for dp, dn, fn in os.walk(str(root)):
        for f in fn:
            p = os.path.join(dp, f)
            with open(p, "rb") as fh:
                out[os.path.relpath(p, str(root))] = sha(fh.read())
    return out


class TestA2ReadsAndWritesNothing(unittest.TestCase):
    def test_vi_plan_board_and_tree_are_byte_identical(self):
        h1 = sha(b"hist-one\n")[:10]
        pic = sha((WORLD["root"] / "pic.img").read_bytes())[:10]
        text = "hist.txt %s and pic.img %s and many.txt %s, :105\n" % (h1, pic, sha(b"many-version-05\n")[:10])
        p = make_plan(text)
        before = _tree_fingerprint(WORLD["root"])
        pb = p.read_bytes()
        bb = WORLD["board"].read_bytes()
        r = subprocess.run([sys.executable, "-B", str(TOOL), "--board", str(WORLD["board"]), "--root",
                            str(WORLD["root"]), "--advise", str(p)], cwd=str(WORLD["cwd"]),
                           capture_output=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(_tree_fingerprint(WORLD["root"]), before)     # includes every file under .git
        self.assertEqual(p.read_bytes(), pb)
        self.assertEqual(WORLD["board"].read_bytes(), bb)
        self.assertEqual(sorted(os.listdir(str(WORLD["cwd"]))), [])


def _maxrss_kb(plan_path, tool, root):
    """Peak resident memory of one tool run, taken in a fresh wrapper process."""
    code = ("import resource,subprocess,sys;"
            "subprocess.run([sys.executable,'-B',sys.argv[1],'--board',sys.argv[2],'--root',sys.argv[3],'--advise',sys.argv[4]],"
            "stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);"
            "print(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)")
    r = subprocess.run([sys.executable, "-B", "-c", code, str(tool), str(WORLD["board"]), str(root), str(plan_path)],
                       capture_output=True, text=True, timeout=180)
    return int(r.stdout.strip())


def _printable(line):
    return all(c in "\t" or 32 <= ord(c) < 127 or ord(c) > 159 and ord(c) < 0xdc80 for c in line)


class TestA2TheGuardAgainstTheLiteralCure(unittest.TestCase):
    def test_vii_no_raw_binary_line_for_a_named_image(self):
        # a line that names the image, then a bare board cite the advisory would try to read as an image line
        rc, out, _ = run_tool("pic.img is cited at :105 on the board\n", advise=True)
        self.assertEqual(rc, 0)
        self.assertTrue(all(_printable(x) for x in out), out)
        self.assertEqual([x for x in out if x.startswith("ADVISE")], [])
        self.assertEqual(out[0].split(" -> ")[0], "1 BOARD :105")
        # the literal cure is a plant that breaks the guard: the advisory reads the image as a file
        lit = plant(OLD_EXT, LITERAL_EXT, "literal")
        rc, out, _ = run_tool("pic.img is cited at :105 on the board\n", tool=lit, advise=True)
        adv = [x for x in out if x.startswith("ADVISE")]
        self.assertEqual(len(adv), 1)
        self.assertIn("ALSO-READS pic.img :105", adv[0])
        self.assertFalse(_printable(adv[0]), "the plant must print raw binary or the guard cannot fail")

    def test_vii_a_named_300_mb_file_costs_the_tool_no_memory(self):
        big = WORLD["root"] / "disk.qcow2"
        with open(str(big), "wb") as fh:
            fh.truncate(310 * 1000 * 1000)
        try:
            none = make_plan("The disk is cited at :7286 on the board.\n")
            named = make_plan("The disk disk.qcow2 is cited at :7286 on the board.\n")
            base = _maxrss_kb(none, TOOL, WORLD["root"])
            got = _maxrss_kb(named, TOOL, WORLD["root"])
            self.assertLess(got - base, 50 * 1024, (base, got))
            lit = plant(OLD_EXT, LITERAL_EXT, "literal2")
            bad = _maxrss_kb(named, lit, WORLD["root"])
            self.assertGreater(bad - base, 50 * 1024, (base, bad))     # the plant must bust the bound
        finally:
            big.unlink()

    def test_the_cite_grammar_and_the_old_list_are_unchanged(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("plancites_m32", str(TOOL))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        self.assertEqual(mod._EXT, "(?:py|c|S|h|sh|md|json|txt|ld|log|tsv|diff)")
        # a path with a new extension followed by a colon-number is NOT a FILE cite, as before
        kinds = [k for k, _, _ in mod.scan_line("see pic.img:12 and disk.qcow2 :5")]
        self.assertNotIn("FILE", kinds)


if __name__ == "__main__":
    unittest.main()
