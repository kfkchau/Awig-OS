# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture and boot-media
# vocabulary (one build command makes the stick image from a clean commit with its record segment a pinned
# input named by sha; one write command refuses every target but one whole removable disk the person names and
# types back, records the other devices' first MiB before and after, and reads the write back). Builds in the
# pinned lab guest; every write lands on a loop-attached scratch file IN THE GUEST, never on a real device and
# never on this host. NON-GOAL: no offensive capability. Validate by building and reading. Full declaration:
# SCOPE-STATEMENT.md.
"""C9-P2i acceptance, the BUILD half (planning/exec/C9-P2i-THE-OWNERS-FIRST-BOOT.md RE-MINT 1, sha a67c413a;
archi :6116 option C, countersigned :6123). The visit (A4-A6) is the owner's own act and is not here.

  TestA1OneCommandPinnedSegment   tools/probe/make-stick.sh: run 0 cuts and keeps the segment with its
        four-line sidecar; runs 1 and 2 (two host dirs, two guest dirs, one commit, --segment = run 0's file)
        give equal sha256 (source 1); P1k's own helpers (`_build`, `_probe_tree`, the stage copy and
        mkprobe.sh, tests/test_c9_p1k_probe_on_the_stick.py) handed the SAME segment give the same sha
        (source 2). PLANTS (L19): (i) one byte of a build input no sidecar sha covers (mkprobe.sh's stated
        epoch) reds the equality; (ii) one byte of the pinned segment: refused exit 6 naming the segment sha,
        no stick; (iii) one byte of a body source (kmain.c): refused exit 6 naming the core sha. (ii) and (iii)
        each re-run with their guard line deleted: the bad input goes through and the refusal check reds.
        Plants (i) and (iii) reach the tool through its own [commit] argument: an UNREFERENCED commit object
        built with a scratch index (no ref, no working-tree file moves).
  TestA2WriterRefusesEveryWrongTarget   tools/probe/write-stick.sh, in the guest, under C9-P1b's loop
        conditions (loops on files under the unit's guest scratch, `losetup -l` recorded before and after,
        detached at the end), with the tool's test hook (loop devices / plain files only): refuses a
        non-removable disk, a mounted device, the disk holding /, a target smaller than the image, a partition,
        a path that is not a block device, and a wrong typed-back name; writes a correct target, reads it back
        equal, and the other fixtures' first MiB is equal before and after. PLANTS (L19): each refusal's guard
        line deleted -> that target is written -> the refusal check reds.

Both classes are GUEST-gated (skip under the host sweep's nossh shim or AWIGOS_GUEST_BLOCKED) and hold the
guest's one lock (tests/body_boot_guard.py GUEST_LOCK) for their whole run. Neither boots a body.

Usage (guest-driven, from the repo root):
    PYTHONPATH=src:tests python3 -m unittest tests.test_c9_p2i_owners_first_boot -v
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
for _p in (os.path.join(ROOT, "src"), HERE):
    if _p not in sys.path:
        sys.path.append(_p)
import body_boot_guard as bbg                       # noqa: E402  GUEST_LOCK only; nothing here boots
import test_c9_p1k_probe_on_the_stick as p1k        # noqa: E402  source 2's helpers

MAKE_STICK = os.path.join(ROOT, "tools", "probe", "make-stick.sh")
WRITE_STICK = os.path.join(ROOT, "tools", "probe", "write-stick.sh")
GSCRATCH = "<HOME>/p2i-scratch"
_SSH = p1k._SSH


def _require_guest():
    if os.environ.get("AWIGOS_GUEST_BLOCKED") or not p1k._guest_reachable():
        raise unittest.SkipTest("SKIP: needs the pinned guest (6.8.0-134) over SSH -p 2222")


def _ssh(cmd, timeout=300, data=None):
    return subprocess.run(_SSH + [cmd], input=data, capture_output=True, timeout=timeout)


def _sha_file(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


class _GuestLock:
    """Holds GUEST_LOCK in the guest for as long as this object's ssh lives (a shell that took the lock and
    waits on its stdin). Released on close, or when this process dies and the ssh's stdin closes."""

    def __init__(self):
        self.p = subprocess.Popen(_SSH + ["exec 9>>%s; flock -w %d 9 || exit 97; echo LOCKED; cat >/dev/null"
                                          % (bbg.GUEST_LOCK, bbg.LOCK_WAIT_S)],
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        line = self.p.stdout.readline().decode().strip()
        if line != "LOCKED":
            self.close()
            raise AssertionError("could not take the guest lock %s" % bbg.GUEST_LOCK)

    def close(self):
        try:
            self.p.stdin.close()
            self.p.wait(timeout=30)
            self.p.stdout.close()
        except Exception:
            self.p.kill()


# ============================================================================================
# A1 -- ONE COMMAND, TWO DIRECTORIES, ONE PINNED SEGMENT, TWO SOURCES
# ============================================================================================

def _git(*args, env=None, data=None):
    r = subprocess.run(["git", "-C", ROOT] + list(args), input=data, capture_output=True, env=env, check=True)
    return r.stdout


def _synthetic_commit(base, path, old, new, idx):
    """An UNREFERENCED commit: `base`'s tree with ONE byte of `path` changed (old -> new, exactly once, same
    length). Built with a scratch index; no ref, no branch, no working-tree file, no default-index entry moves."""
    assert len(old) == len(new) and sum(a != b for a, b in zip(old, new)) == 1, "a plant is one byte"
    body = _git("show", "%s:%s" % (base, path))
    assert body.count(old) == 1, "plant site must match exactly once: %r in %s" % (old, path)
    mode = _git("ls-tree", base, path).decode().split()[0]
    env = dict(os.environ, GIT_INDEX_FILE=idx, GIT_AUTHOR_NAME="c9-p2i-plant", GIT_AUTHOR_EMAIL="plant@scratch",
               GIT_COMMITTER_NAME="c9-p2i-plant", GIT_COMMITTER_EMAIL="plant@scratch",
               GIT_AUTHOR_DATE="2025-01-01T00:00:00Z", GIT_COMMITTER_DATE="2025-01-01T00:00:00Z")
    _git("read-tree", base, env=env)
    blob = _git("hash-object", "-w", "--stdin", data=body.replace(old, new), env=env).decode().strip()
    _git("update-index", "--cacheinfo", "%s,%s,%s" % (mode, blob, path), env=env)
    tree = _git("write-tree", env=env).decode().strip()
    return _git("commit-tree", tree, "-p", base, "-m", "c9-p2i plant (unreferenced, scratch)",
                env=env).decode().strip()


def _mutant(src, guard, tmp, root_pin=None):
    """A scratch copy of a tool with its ONE `# GUARD:<guard>` line deleted (asserted present exactly once).
    `root_pin`: make-stick.sh's ROOT line pinned to this repo, so the copy exports the same commits."""
    with open(src, encoding="utf-8") as f:
        lines = f.read().split("\n")
    hit = [ln for ln in lines if ln.rstrip().endswith("# GUARD:%s" % guard)]
    assert len(hit) == 1, "guard %s must be one line, found %d" % (guard, len(hit))
    lines = [ln for ln in lines if ln not in hit]
    if root_pin:
        rl = [i for i, ln in enumerate(lines) if ln.startswith('ROOT="$(cd "$HERE/../.." && pwd)"')]
        assert len(rl) == 1
        lines[rl[0]] = 'ROOT="%s"' % root_pin
    out = os.path.join(tmp, "mutant-%s.sh" % guard)
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return out


def _make_stick(tool, out, commit, gdir, segment=None):
    cmd = ["bash", tool, out, commit] + (["--segment", segment] if segment else [])
    r = subprocess.run(cmd, capture_output=True, timeout=1200,
                       env=dict(os.environ, MAKE_STICK_GUEST_DIR="%s/%s" % (GSCRATCH, gdir)))
    return {"rc": r.returncode, "out": r.stdout.decode(errors="replace"), "err": r.stderr.decode(errors="replace"),
            "path": out, "sha": _sha_file(out) if os.path.exists(out) else None}


def check_pinned_refusal(res, needle):
    """A1's refusal check: exit 6, the named reason, and NO stick written."""
    assert res["rc"] == 6, "expected exit 6, got %d: %s" % (res["rc"], res["err"][-600:])
    assert needle in res["err"], "refusal does not name %r: %s" % (needle, res["err"][-600:])
    assert res["sha"] is None, "a refused run wrote a stick"


class TestA1OneCommandPinnedSegment(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _require_guest()
        cls.lock = _GuestLock()
        cls.tmp = tempfile.mkdtemp(prefix="c9-p2i-a1-")
        saved = (p1k._WD, p1k._SEEDED, p1k._BUILT, p1k._PROBETREE)
        try:
            cls._run()
        except BaseException:
            cls._cleanup()
            raise
        finally:
            p1k._WD, p1k._SEEDED, p1k._BUILT, p1k._PROBETREE = saved

    @classmethod
    def _run(cls):
        t = cls.tmp
        for d in ("r0", "r1", "r2", "src2", "p1", "p2", "p2m", "p3", "p3m"):
            os.makedirs(os.path.join(t, d))
        cls.commit = _git("rev-parse", "HEAD").decode().strip()
        c = cls.commit
        # run 0: cut and keep; runs 1 and 2: two host dirs, two guest dirs, the pinned segment
        cls.r0 = _make_stick(MAKE_STICK, os.path.join(t, "r0", "stick.img"), c, "a1-r0")
        cls.seg = os.path.join(t, "r0", "stick.img.probeseg.img")
        cls.r1 = _make_stick(MAKE_STICK, os.path.join(t, "r1", "stick.img"), c, "a1-r1", cls.seg)
        cls.r2 = _make_stick(MAKE_STICK, os.path.join(t, "r2", "stick.img"), c, "a1-r2", cls.seg)
        # source 2: P1k's own helpers, seeded from the SAME commit (the named seed difference, A0 item 1),
        # handed the SAME segment file
        p1k._WD = "%s/a1-p1k" % GSCRATCH
        p1k._SEEDED, p1k._BUILT, p1k._PROBETREE = {"done": False}, {}, {}
        tar = subprocess.run("git -C '%s' archive --format=tar %s src tests tools/probe | gzip -n" % (ROOT, c),
                             shell=True, capture_output=True, check=True).stdout
        r = _ssh("rm -rf %s && mkdir -p %s/clean && tar -xzf - -C %s/clean && chmod +x %s/clean/tools/probe/mkprobe.sh"
                 % (p1k._WD, p1k._WD, p1k._WD, p1k._WD), data=tar)
        assert r.returncode == 0, r.stderr.decode(errors="replace")
        p1k._SEEDED["done"] = True
        out = p1k._build()
        tree = p1k._probe_tree()
        with open(cls.seg, "rb") as f:
            r = _ssh("cat > %s/probeseg-pinned.img" % p1k._WD, data=f.read())
        assert r.returncode == 0
        p1k._ssh("cp %s %s/probetree.img && cp %s/probeseg-pinned.img %s/probeseg.img"
                 % (tree, out, p1k._WD, out), timeout=60, check=True)
        r = p1k._ssh("bash %s/clean/tools/probe/mkprobe.sh %s %s/mkprobe-work %s/probe.img"
                     % (p1k._WD, out, p1k._WD, p1k._WD), timeout=300)
        assert r.returncode == 0, r.stdout.decode(errors="replace")[-1500:]
        cls.src2_sha = p1k._sha256("%s/probe.img" % p1k._WD)
        # plant (i): one byte of mkprobe.sh's stated epoch (no sidecar sha covers tools/probe/)
        c1 = _synthetic_commit(c, "tools/probe/mkprobe.sh", b'EPOCH="${4:-1735689600}"',
                               b'EPOCH="${4:-1735689601}"', os.path.join(t, "idx-i"))
        cls.p1 = _make_stick(MAKE_STICK, os.path.join(t, "p1", "stick.img"), c1, "a1-p1", cls.seg)
        # plant (ii): the pinned segment, one byte changed; its sidecar copied unchanged
        bad = os.path.join(t, "p2", "seg-bad.img")
        with open(cls.seg, "rb") as f:
            b = bytearray(f.read())
        b[len(b) // 2] ^= 0xFF
        with open(bad, "wb") as f:
            f.write(bytes(b))
        shutil.copy(cls.seg + ".sidecar", bad + ".sidecar")
        cls.p2 = _make_stick(MAKE_STICK, os.path.join(t, "p2", "stick.img"), c, "a1-p2", bad)
        m2 = _mutant(MAKE_STICK, "segment-sha", t, root_pin=ROOT)
        cls.p2m = _make_stick(m2, os.path.join(t, "p2m", "stick.img"), c, "a1-p2m", bad)
        # plant (iii): one byte of a body source -> a changed core; the old segment
        c3 = _synthetic_commit(c, "src/awigos/body/kmain.c", b"(nested guest, no Linux beneath)", b"(nested guest, no Linux beneatH)",
                               os.path.join(t, "idx-iii"))
        cls.p3 = _make_stick(MAKE_STICK, os.path.join(t, "p3", "stick.img"), c3, "a1-p3", cls.seg)
        m3 = _mutant(MAKE_STICK, "provenance", t, root_pin=ROOT)
        cls.p3m = _make_stick(m3, os.path.join(t, "p3m", "stick.img"), c3, "a1-p3m", cls.seg)
        log = os.environ.get("C9_P2I_A1_LOG")
        if log:
            with open(log, "w") as f:
                for k in ("r0", "r1", "r2", "p1", "p2", "p2m", "p3", "p3m"):
                    r = getattr(cls, k)
                    f.write("=== %s rc=%d sha=%s\n%s%s" % (k, r["rc"], r["sha"], r["out"], r["err"]))
                f.write("=== src2 (P1k helpers, same commit, same segment) sha=%s\n" % cls.src2_sha)

    @classmethod
    def _cleanup(cls):
        _ssh("sudo -n rm -rf -- %s/a1-p1k" % GSCRATCH, timeout=120)
        shutil.rmtree(cls.tmp, ignore_errors=True)
        cls.lock.close()

    @classmethod
    def tearDownClass(cls):
        cls._cleanup()

    def test_run0_cuts_and_keeps_the_segment_with_its_sidecar(self):
        self.assertEqual(self.r0["rc"], 0, self.r0["err"][-800:])
        with open(self.seg + ".sidecar") as f:
            lines = f.read().split("\n")
        self.assertEqual(lines[-1], "")
        lines = lines[:-1]
        self.assertEqual([ln.split()[0] for ln in lines], ["core", "sealed", "probetree", "segment"])
        self.assertEqual(lines[3].split()[1], _sha_file(self.seg))
        comp = {ln.split()[-1]: ln.split()[1] for ln in self.r0["out"].splitlines() if ln.startswith("COMPONENT:")}
        self.assertEqual(lines[0].split()[1], comp["out/core.img"])
        self.assertEqual(lines[1].split()[1], comp["out/sealed.img"])
        self.assertEqual(lines[2].split()[1], comp["probetree.img"])
        self.assertIn("SEGMENT: %s cut now" % _sha_file(self.seg), self.r0["out"])
        self.assertIn("not claimed equal across cuts", self.r0["out"])
        for ln in lines:
            self.assertIn("SIDECAR-LINE: " + ln, self.r0["out"])

    def test_two_directories_one_pinned_segment_one_stick(self):
        for r in (self.r1, self.r2):
            self.assertEqual(r["rc"], 0, r["err"][-800:])
            self.assertIn("pinned", r["out"])
            self.assertNotIn("cut now", r["out"])
        self.assertNotEqual(os.path.dirname(self.r1["path"]), os.path.dirname(self.r2["path"]))
        self.assertEqual(self.r1["sha"], self.r2["sha"], "source 1: two runs, one commit, one segment differ")
        self.assertEqual(self.r1["sha"], self.r0["sha"])

    def test_p1k_helpers_assemble_the_same_stick(self):
        self.assertEqual(self.src2_sha, self.r1["sha"], "source 2: P1k's helpers + the same segment differ")

    def test_plant_i_a_build_input_byte_reds_the_equality(self):
        self.assertEqual(self.p1["rc"], 0, self.p1["err"][-800:])
        self.assertNotEqual(self.p1["sha"], self.r1["sha"])
        with self.assertRaises(AssertionError):
            self.assertEqual(self.p1["sha"], self.r1["sha"])

    def test_plant_ii_a_changed_segment_is_refused(self):
        check_pinned_refusal(self.p2, "segment sha mismatch")

    def test_plant_ii_guard_removed_lets_it_through_and_reds(self):
        self.assertEqual(self.p2m["rc"], 0, self.p2m["err"][-800:])
        self.assertIsNotNone(self.p2m["sha"])
        self.assertNotEqual(self.p2m["sha"], self.r1["sha"])
        with self.assertRaises(AssertionError):
            check_pinned_refusal(self.p2m, "segment sha mismatch")

    def test_plant_iii_a_changed_core_refuses_the_old_segment(self):
        check_pinned_refusal(self.p3, "core sha mismatch")

    def test_plant_iii_guard_removed_lets_it_through_and_reds(self):
        self.assertEqual(self.p3m["rc"], 0, self.p3m["err"][-800:])
        self.assertIsNotNone(self.p3m["sha"])
        with self.assertRaises(AssertionError):
            check_pinned_refusal(self.p3m, "core sha mismatch")


# ============================================================================================
# A2 -- THE WRITER REFUSES EVERY WRONG TARGET, ON A FILE AND ON A LOOP
# ============================================================================================

A2 = "%s/a2" % GSCRATCH
IMG_MIB = 3

# the fixtures, every one a scratch FILE under A2 (loops attached to them in the guest only)
_SETUP = r"""set -euo pipefail
D=%(d)s
sudo -n rm -rf "$D"; mkdir -p "$D/mnt"
head -c %(img)d /dev/urandom > "$D/img"
for n in good typed fixed root mounted; do head -c 8388608 /dev/urandom > "$D/$n.file"; done
head -c 16777216 /dev/urandom > "$D/part.file"
head -c 1048576 /dev/urandom > "$D/small.file"
head -c 8388608 /dev/urandom > "$D/nonblock.img"
sgdisk -o -n 1:2048:0 "$D/part.file" >/dev/null
echo "LOSETUP-BEFORE-ATTACH:"; losetup -l
declare -A L
for n in good typed fixed root mounted small; do L[$n]=$(sudo -n losetup --find --show "$D/$n.file"); done
L[part]=$(sudo -n losetup --find --show -P "$D/part.file")
sleep 0.5; sudo -n partprobe "${L[part]}" >/dev/null 2>&1 || true; sleep 0.5
sudo -n mkfs.vfat "${L[mounted]}" >/dev/null
sudo -n mount "${L[mounted]}" "$D/mnt"
echo "LOSETUP-BEFORE-WRITE:"; losetup -l
printf '{' ; for n in "${!L[@]}"; do printf '"%%s":"%%s",' "$n" "${L[$n]}"; done; printf '"dir":"%%s"}\n' "$D"
"""


class TestA2WriterRefusesEveryWrongTarget(unittest.TestCase):
    CLASSES = ("not-block", "not-whole-disk", "not-removable-usb", "root-disk", "mounted", "too-small", "typed-back")

    @classmethod
    def setUpClass(cls):
        _require_guest()
        cls.lock = _GuestLock()
        cls.tmp = tempfile.mkdtemp(prefix="c9-p2i-a2-")
        try:
            cls._run()
        except BaseException:
            cls._cleanup()
            raise

    @classmethod
    def _put(cls, local, remote):
        with open(local, "rb") as f:
            r = _ssh("cat > %s && chmod +x %s" % (remote, remote), data=f.read())
        assert r.returncode == 0

    @classmethod
    def _head_sha(cls, path, mib):
        r = _ssh("sudo -n dd if=%s bs=1M count=%d iflag=direct status=none | sha256sum" % (path, mib), timeout=60)
        assert r.returncode == 0, r.stderr.decode(errors="replace")
        return r.stdout.decode().split()[0]

    @classmethod
    def _tool(cls, tool, target, answer):
        cmd = "cd %s && printf '%%s\\n' '%s' | WRITE_STICK_TEST_HOOK='%s' bash %s %s/img %s" % (
            A2, answer, cls.hook, tool, A2, target)
        r = _ssh(cmd, timeout=300)
        return {"rc": r.returncode, "out": r.stdout.decode(errors="replace"), "err": r.stderr.decode(errors="replace")}

    @classmethod
    def _run(cls):
        r = _ssh(_SETUP % {"d": A2, "img": IMG_MIB * 1048576}, timeout=300)
        assert r.returncode == 0, r.stdout.decode(errors="replace") + r.stderr.decode(errors="replace")
        cls.setup_log = r.stdout.decode(errors="replace")
        L = json.loads(cls.setup_log.strip().splitlines()[-1])
        cls.L = L
        cls.part_target = L["part"] + "p1"
        nb = "%s/nonblock.img" % A2
        cls.hook = " ".join(["usb:" + L[n] for n in ("good", "typed", "root", "mounted", "small", "part")]
                            + ["fixed:" + L["fixed"], "root:" + L["root"], "usb:" + nb])
        cls._put(WRITE_STICK, "%s/write-stick.sh" % A2)
        for g in cls.CLASSES:
            cls._put(_mutant(WRITE_STICK, g, cls.tmp), "%s/mutant-%s.sh" % (A2, g))
        cls.img_sha = cls._head_sha("%s/img" % A2, IMG_MIB)
        cls.img_first = cls._head_sha("%s/img" % A2, 1)
        cls.cases = {   # class -> (target, typed-back answer)
            "not-block": (nb, nb),
            "not-whole-disk": (cls.part_target, cls.part_target),
            "not-removable-usb": (L["fixed"], L["fixed"]),
            "root-disk": (L["root"], L["root"]),
            "mounted": (L["mounted"], L["mounted"]),
            "too-small": (L["small"], L["small"]),
            "typed-back": (L["typed"], "/dev/sdz"),
        }
        tool = "%s/write-stick.sh" % A2
        # 1 every refusal, with each target's head hashed before and after
        cls.refused = {}
        for g, (tgt, ans) in cls.cases.items():
            mib = 1 if g == "too-small" else IMG_MIB
            before = cls._head_sha(tgt, mib)
            res = cls._tool(tool, tgt, ans)
            res["before"], res["after"] = before, cls._head_sha(tgt, mib)
            cls.refused[g] = res
        # 2 the correct write; the other fixtures' first MiB hashed by this test too
        fixtures = [L[n] for n in ("typed", "fixed", "root", "mounted", "small", "part")] + [nb]
        pre = {f: cls._head_sha(f, 1) for f in fixtures}
        cls.good = cls._tool(tool, L["good"], L["good"])
        cls.good_head = cls._head_sha(L["good"], IMG_MIB)
        cls.fixtures_pre, cls.fixtures_post = pre, {f: cls._head_sha(f, 1) for f in fixtures}
        # 3 the plants: each guard deleted, the same bad target, the right name typed back
        cls.planted = {}
        for g, (tgt, ans) in cls.cases.items():
            mib = 1 if g == "too-small" else IMG_MIB
            before = cls._head_sha(tgt, mib)
            res = cls._tool("%s/mutant-%s.sh" % (A2, g), tgt, ans)
            res["before"], res["after"] = before, cls._head_sha(tgt, mib)
            res["want"] = cls.img_first if g == "too-small" else cls.img_sha
            cls.planted[g] = res
        log = os.environ.get("C9_P2I_A2_LOG")
        if log:
            with open(log, "w") as f:
                f.write(cls.setup_log)
                for g, res in cls.refused.items():
                    f.write("=== REFUSAL %s rc=%d head %s -> %s\n%s%s" % (g, res["rc"], res["before"][:12],
                            res["after"][:12], res["out"], res["err"]))
                f.write("=== CORRECT %s rc=%d\n%s%s" % (L["good"], cls.good["rc"], cls.good["out"], cls.good["err"]))
                for g, res in cls.planted.items():
                    f.write("=== PLANT guard %s deleted rc=%d head %s -> %s (image %s)\n%s%s" % (
                        g, res["rc"], res["before"][:12], res["after"][:12], res["want"][:12],
                        res["out"][-400:], res["err"][-400:]))

    @classmethod
    def _cleanup(cls):
        r = _ssh("D=%s; sudo -n umount -l \"$D/mnt\" 2>/dev/null || true; "
                 "for l in $(losetup -l -n -O NAME,BACK-FILE | awk -v d=\"$D/\" 'index($2,d)==1{print $1}'); do "
                 "sudo -n losetup -d \"$l\"; done; sleep 0.3; echo LOSETUP-AFTER:; losetup -l; "
                 "losetup -l -n -O BACK-FILE | grep -c \"^$D/\" || true; sudo -n rm -rf \"$D\"" % A2, timeout=120)
        cls.teardown_log = r.stdout.decode(errors="replace")
        log = os.environ.get("C9_P2I_A2_LOG")
        if log and os.path.exists(log):
            with open(log, "a") as f:
                f.write("=== TEARDOWN\n" + cls.teardown_log)
        shutil.rmtree(cls.tmp, ignore_errors=True)
        cls.lock.close()

    @classmethod
    def tearDownClass(cls):
        cls._cleanup()

    def check_refused(self, res, g):
        want_rc = 8 if g == "typed-back" else 7
        assert res["rc"] == want_rc, "class %s: rc %d, expected %d: %s" % (g, res["rc"], want_rc, res["err"][-500:])
        assert "REFUSED[%s]" % g in res["err"], "class %s: refusal not named: %s" % (g, res["err"][-500:])
        assert "NOTHING WRITTEN" in res["err"]
        assert res["before"] == res["after"], "class %s: the target moved" % g

    def test_the_loop_conditions_hold(self):
        before = self.setup_log.split("LOSETUP-BEFORE-WRITE:")[1]
        for name in ("good", "typed", "fixed", "root", "mounted", "small", "part"):
            self.assertIn(self.L[name], before)
        for ln in before.splitlines()[1:-1]:
            if ln.startswith("/dev/loop") and A2 in ln:
                self.assertIn(ln.split()[0], self.L.values())

    def test_every_wrong_target_is_refused(self):
        for g in self.CLASSES:
            with self.subTest(refusal=g):
                self.check_refused(self.refused[g], g)

    def test_the_correct_target_is_written_and_read_back(self):
        self.assertEqual(self.good["rc"], 0, self.good["err"][-800:])
        self.assertIn("TEST HOOK ACTIVE", self.good["err"])
        self.assertIn("TARGET: %s" % self.L["good"], self.good["out"])
        self.assertIn("READBACK-MATCH", self.good["out"])
        self.assertIn("READBACK: %s (image %s)" % (self.img_sha, self.img_sha), self.good["out"])
        self.assertEqual(self.good_head, self.img_sha)

    def test_the_other_fixtures_first_mib_is_unchanged(self):
        self.assertEqual(self.fixtures_pre, self.fixtures_post)
        other = [ln for ln in self.good["out"].splitlines() if ln.startswith("OTHER: ")]
        for name in ("typed", "fixed", "root", "mounted", "small", "part"):
            hit = [ln for ln in other if ln.split()[1] == self.L[name]]
            self.assertEqual(len(hit), 1, "the tool did not record %s" % self.L[name])
            self.assertTrue(hit[0].endswith(" EQUAL"), hit[0])
        self.assertFalse([ln for ln in other if ln.endswith(" CHANGED")], other)
        # a CHANGED-LIVE line may name only a device with a filesystem mounted on it (the guest's own /)
        for ln in other:
            if "CHANGED-LIVE" in ln:
                self.assertNotIn(ln.split()[1], [self.L[n] for n in self.L if n != "dir"], ln)

    def test_each_guard_deleted_writes_its_bad_target_and_reds(self):
        for g in self.CLASSES:
            with self.subTest(plant=g):
                res = self.planted[g]
                self.assertNotEqual(res["before"], res["after"], "plant %s: the target was not written" % g)
                self.assertEqual(res["after"], res["want"], "plant %s: the target does not hold the image" % g)
                with self.assertRaises(AssertionError):
                    self.check_refused(res, g)


# ============================================================================================
# A2b -- THE WRITER COMPARES A PUBLISHED HASH BEFORE IT WRITES (SH1-K17), in its OWN folder and targets
# ============================================================================================

A2P = "%s/a2p" % GSCRATCH


class TestA2bWriterComparesAPublishedHash(unittest.TestCase):
    """Five writing runs of the command, each over a FRESH folder A2P (the module's _SETUP formatted again, its
    loops detached first): a SHA256SUMS beside the image that names it with its true hash, with a wrong hash,
    one that names other files only, none at all, and the command with its published-hash line removed."""

    @classmethod
    def setUpClass(cls):
        _require_guest()
        cls.lock = _GuestLock()
        cls.tmp = tempfile.mkdtemp(prefix="c9-p2i-a2b-")
        cls.log = []
        try:
            cls._run()
        except BaseException:
            cls._cleanup()
            raise

    @classmethod
    def _put(cls, local, remote):
        with open(local, "rb") as f:
            r = _ssh("cat > %s && chmod +x %s" % (remote, remote), data=f.read())
        assert r.returncode == 0

    @classmethod
    def _head_sha(cls, path, mib):
        r = _ssh("sudo -n dd if=%s bs=1M count=%d iflag=direct status=none | sha256sum" % (path, mib), timeout=60)
        assert r.returncode == 0, r.stderr.decode(errors="replace")
        return r.stdout.decode().split()[0]

    @classmethod
    def _tool(cls, tool, target, answer):
        cmd = "cd %s && printf '%%s\\n' '%s' | WRITE_STICK_TEST_HOOK='usb:%s' bash %s %s/img %s" % (
            A2P, answer, target, tool, A2P, target)
        r = _ssh(cmd, timeout=300)
        return {"rc": r.returncode, "out": r.stdout.decode(errors="replace"), "err": r.stderr.decode(errors="replace")}

    @classmethod
    def _detach(cls):
        r = _ssh("D=%s; sudo -n umount -l \"$D/mnt\" 2>/dev/null || true; "
                 "for l in $(losetup -l -n -O NAME,BACK-FILE | awk -v d=\"$D/\" 'index($2,d)==1{print $1}'); do "
                 "sudo -n losetup -d \"$l\"; done; sleep 0.3; echo LOSETUP-AFTER:; losetup -l; "
                 "losetup -l -n -O BACK-FILE | grep -c \"^$D/\" || true; sudo -n rm -rf \"$D\"" % A2P, timeout=120)
        return r.stdout.decode(errors="replace")

    @classmethod
    def _fresh(cls, mutant=None, sums=None):
        """detach the last run's loops, format the module's _SETUP over A2P (a new image, new targets), put the
        command (or its mutant) and the run's SHA256SUMS (a function of the image's sha256) beside the image."""
        cls.log.append(cls._detach())
        r = _ssh(_SETUP % {"d": A2P, "img": IMG_MIB * 1048576}, timeout=300)
        assert r.returncode == 0, r.stdout.decode(errors="replace") + r.stderr.decode(errors="replace")
        L = json.loads(r.stdout.decode(errors="replace").strip().splitlines()[-1])
        img_sha = cls._head_sha("%s/img" % A2P, IMG_MIB)
        tool = "%s/write-stick.sh" % A2P
        cls._put(mutant or WRITE_STICK, tool)
        if sums is not None:
            local = os.path.join(cls.tmp, "SHA256SUMS")
            with open(local, "w") as f:
                f.write(sums(img_sha))
            cls._put(local, "%s/SHA256SUMS" % A2P)
        return L, img_sha, tool

    @classmethod
    def _one(cls, name, sums, mutant=None):
        L, img_sha, tool = cls._fresh(mutant, sums)
        tgt = L["good"]
        before = cls._head_sha(tgt, IMG_MIB)
        res = cls._tool(tool, tgt, tgt)
        res["before"], res["after"], res["img_sha"], res["target"] = before, cls._head_sha(tgt, IMG_MIB), img_sha, tgt
        cls.res[name] = res

    @classmethod
    def _run(cls):
        cls.res = {}
        wrong = lambda h: ("0" if h[0] != "0" else "1") + h[1:]
        cls._one("true", lambda h: "%s  img\n" % h)
        cls._one("wrong", lambda h: "%s  img\n" % wrong(h))
        cls._one("star", lambda h: "%s *img\n" % h)
        cls._one("other", lambda h: "%s  img2\n%s  other.img\n%s  Aimg\n" % (h, h, h))
        cls._one("none", None)
        cls._one("mutant", lambda h: "%s  img\n" % wrong(h),
                 mutant=_mutant(WRITE_STICK, "published-hash", cls.tmp))
        log = os.environ.get("C9_P2I_A2P_LOG")
        if log:
            with open(log, "w") as f:
                for n, res in cls.res.items():
                    f.write("=== RUN %s rc=%d head %s -> %s (image %s)\n%s%s" % (
                        n, res["rc"], res["before"][:12], res["after"][:12], res["img_sha"][:12], res["out"], res["err"]))

    @classmethod
    def _cleanup(cls):
        t = cls._detach()
        log = os.environ.get("C9_P2I_A2P_LOG")
        if log and os.path.exists(log):
            with open(log, "a") as f:
                f.write("=== TEARDOWN\n" + t)
        shutil.rmtree(cls.tmp, ignore_errors=True)
        cls.lock.close()

    @classmethod
    def tearDownClass(cls):
        cls._cleanup()

    def check_written(self, res):
        self.assertEqual(res["rc"], 0, res["err"][-800:])
        self.assertIn("READBACK-MATCH", res["out"])
        self.assertNotEqual(res["before"], res["after"])
        self.assertEqual(res["after"], res["img_sha"])

    def check_refused(self, res):
        assert res["rc"] == 7, "rc %d, expected 7: %s" % (res["rc"], res["err"][-500:])
        assert "REFUSED[published-hash]" in res["err"], "refusal not named: %s" % res["err"][-500:]
        assert "NOTHING WRITTEN" in res["err"]
        assert res["before"] == res["after"], "the target moved"

    def test_a_published_hash_that_equals_the_images_is_said_and_the_write_goes_on(self):
        self.assertIn("PUBLISHED: SHA256SUMS names img: EQUAL", self.res["true"]["out"])
        self.check_written(self.res["true"])
        self.assertIn("PUBLISHED: SHA256SUMS names img: EQUAL", self.res["star"]["out"])
        self.check_written(self.res["star"])

    def test_a_published_hash_that_differs_refuses_and_nothing_is_written(self):
        res = self.res["wrong"]
        self.assertIn("PUBLISHED: SHA256SUMS names img: DIFFERENT", res["out"])
        self.assertNotIn("WRITING:", res["out"])
        self.check_refused(res)
        self.assertNotEqual(res["after"], res["img_sha"])

    def test_no_line_naming_the_image_says_so_and_the_write_goes_on(self):
        for name in ("other", "none"):
            with self.subTest(run=name):
                res = self.res[name]
                self.assertIn("PUBLISHED: no SHA256SUMS beside the image names img:", res["out"])
                self.assertNotIn("EQUAL", res["out"].split("IMAGE:")[0])
                self.check_written(res)

    def test_the_published_hash_line_removed_prints_different_and_writes(self):
        res = self.res["mutant"]
        self.assertIn("PUBLISHED: SHA256SUMS names img: DIFFERENT", res["out"])
        self.check_written(res)
        with self.assertRaises(AssertionError):
            self.check_refused(res)


if __name__ == "__main__":
    unittest.main()
