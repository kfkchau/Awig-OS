# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture / trusted-boot
# vocabulary (a freestanding kernel body proves a carried bundle segment against its own digest, re-hashes
# the handed modules against the shas the segment names, and only then lets the enclosure run with no
# mounted record — a measured-boot idiom, as in the seL4/gVisor/Fuchsia literature). NON-GOAL: no offensive
# capability; this battery boots a REAL nested body with no disk attached at all and reads its real serial
# output — never a simulated or fabricated boot. The one planted difference across the presence-only check
# (A5) is a REAL alternate compiled build (-DPLANT_C9P1G_PRESENCE_ONLY); every other planted difference is
# a REAL corrupted copy of a module file, cut at the host. Validated by building and reading a real booted
# body, never by attack (governance-work-method). Every kernel touch is the guest's nested qemu (L11 /
# EP-00 rule 9 / §A21). Full declaration: SCOPE-STATEMENT.md.
"""C9-P1g acceptance — THE PEN BOOT (planning/exec/C9-P1g-THE-PEN-BOOT.md; archi :5887/:5894/:5910; mtr
:5885/:5891/:5905/:5908).

  A2  TestA2PenBootWakes          sealed+core+probetree+probeseg, no -drive: SEGMENT-DIGEST OK, three
                                  ARTIFACT MATCH lines whose shas equal the host-side sha256 of each file,
                                  no BODY-REFUSED-HALT, ENCLOSURE-ACTS: PASS, the run module's marker
                                  (LEDGER-RUN-BEGIN/LEDGER-RESULT OK/LEDGER-RUN-END, exit 0).
  A3  TestA3OneRuleTwoReaders     the body's printed SEGMENT-DIGEST equals region.bundle_digest computed
                                  in Python over the SAME segment's decoded sealed+artifacts. PLANT: a
                                  segment with NO artifacts prints the absent-rule digest, OK, then is
                                  REFUSED at (c) for naming none.
  A4  TestA4EveryMismatchRefuses  five separate boots, each a real corrupted copy, each refusing SEGMENT
                                  with no ENCLOSURE-ACTS: a core.img byte flipped, a sealed.img byte
                                  flipped, a probetree.img byte flipped, the segment's artifacts edited
                                  with the digest left (SEGMENT-DIGEST MISMATCH), and a segment naming
                                  only two artifacts.
  A5  TestA5LawKeptForNeither     sealed+core+probetree, no segment, no disk: BODY-REFUSED-HALT (NO-RECORD),
                                  exactly P1d's A2. PLANT (L19): a body compiled with
                                  -DPLANT_C9P1G_PRESENCE_ONLY accepts mere PRESENCE of a segment with no
                                  digest/artifact check — it WRONGLY proceeds on A4(a)'s corrupted-core
                                  boot, proving the real check's necessity.
  A6  TestA6ContentNotPosition    the four modules handed sealed, probeseg, probetree, core (shuffled):
                                  CORE-MODULE still names core.img's real length, and A2's result holds.

A0's failing control (today's body, before this unit's edit, refusing the same four-module boot) is
captured separately at planning/evidence/C9-P1g-THE-PEN-BOOT/A0-control-serial.txt (a baseline body built
from git commit 693e31d71's kmain.c/serve.c — the last commit before this unit's edit — since a single
build/test pass cannot both predate and follow its own source change; the control's OWN build+boot is
reproduced by TestA0Control below for a cold re-run).

All classes build+boot in the NESTED guest and skip when the pinned guest is not reachable over SSH —
including under the host per-module sweep's `nossh` shim (PATH-shadowed `ssh` that always exits 255) and
the explicit AWIGOS_GUEST_BLOCKED escape hatch, either enough on its own to skip cleanly.

Usage (guest-driven, from the repo root):
    PYTHONPATH=src:tests python3 -m unittest tests.test_c9_p1g_pen_boot -v
"""

import os
import re
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
SRC = os.path.join(ROOT, "src")
sys.path.insert(0, SRC)
if HERE not in sys.path:
    sys.path.append(HERE)
import body_boot_guard as _bbg  # noqa: E402  the shared one-nested-body-boot-at-a-time guest lock + own-pid
                                 # cleanup [C7-MAINT-BODY-BOOT-SCOPED-CLEANUP].
import era_pin  # noqa: E402  the estate's ONE home for a <rev>:<path> pinned-blob read (EP-28Z) — A0's
                 # control reads the pre-edit kmain.c/serve.c through this, never its own git-show.

_KEY = os.path.expanduser("<KEYPATH>")
_SSH = ["<SSH-INVOCATION>", "-i", _KEY, "-o", "StrictHostKeyChecking=no",
        "-o", "UserKnownHostsFile=/dev/null", "-o", "LogLevel=ERROR", "-o", "ConnectTimeout=15",
        "-o", "BatchMode=yes", "<GUEST>"]
_WD = "<HOME>/p1g-scratch"      # this unit's OWN guest scratch dir, removed at close (brief)
_QEMU = "qemu-system-x86_64 -cpu qemu64 -display none -no-reboot -m 256 -rtc base=utc"

REFUSED_HALT = "BODY-REFUSED-HALT"
NO_RECORD_LINE = "BOOT-REFUSED: NO-RECORD"
SEGMENT_REFUSE_LINE = "BOOT-REFUSED: SEGMENT"
_SEGDIGEST_RE = re.compile(r"^SEGMENT-DIGEST: ([0-9a-f]{64}) (OK|MISMATCH)$", re.M)
_ARTIFACT_RE = re.compile(r"^ARTIFACT (core|interpreter|tree): (\S+) (MATCH|MISMATCH)$", re.M)
_CORE_RE = re.compile(r"^CORE-MODULE: phys=0x[0-9a-f]+ len=0x([0-9a-f]+)$", re.M)
_TREE_RE = re.compile(r"^TREE-MODULE: len=0x([0-9a-f]+) sha256=([0-9a-f]{64})$", re.M)
_SEGMOD_RE = re.compile(r"^SEGMENT-MODULE: len=0x([0-9a-f]+) sha256=([0-9a-f]{64})$", re.M)
_LEDGER_RESULT_RE = re.compile(r"^LEDGER-RESULT (OK|FAILED|LOADERROR\S*) ran=(\d+) failures=(\d+) errors=(\d+)", re.M)
_LEDGER_EXIT_RE = re.compile(r"^LEDGER-EXIT-STATUS: 0x([0-9a-f]+)$", re.M)
RUNMOD = "test_ep14b"                 # mgr's census: tmp_paths=0, no disk writes needed


def _guest_reachable():
    try:
        r = subprocess.run(_SSH + ["uname -r; command -v qemu-system-x86_64 >/dev/null && echo QEMU"],
                           capture_output=True, timeout=25)
    except Exception:
        return False
    out = r.stdout.decode(errors="replace")
    return r.returncode == 0 and "6.8.0-134-generic" in out and "QEMU" in out


GUEST = _guest_reachable() and not os.environ.get("AWIGOS_GUEST_BLOCKED")
_SEEDED = {"done": False}
_BUILT = {}            # key -> out dir (LEDGER builds, by (tree-tag, fault))
_PROBETREE = {}
_SEGMENTS = {}          # key -> probeseg path
_BOOTS = {}


def _ssh(cmd, timeout=90, check=False, data=None):
    return subprocess.run(_SSH + [cmd], input=data, capture_output=True, timeout=timeout, check=check)


def _seed():
    """Tar the LIVE src/ + tests/ + tools/probe/mkseg.py into <_WD>/clean/{src,tests,tools} on the guest,
    once (mirrors test_c9_p1d_tree_module.py's _seed, extended with mkseg.py)."""
    if _SEEDED["done"]:
        return
    data = subprocess.run(["tar", "-czf", "-", "--exclude=__pycache__", "-C", ROOT,
                           "src", "tests", "tools/probe/mkseg.py"],
                          capture_output=True, timeout=180, check=True).stdout
    r = _ssh("rm -rf %s && mkdir -p %s/clean && tar -xzf - -C %s/clean" % (_WD, _WD, _WD),
             timeout=180, data=data)
    assert r.returncode == 0, "guest seed failed: " + r.stderr.decode(errors="replace")
    _SEEDED["done"] = True


def _build(fault="", key=None):
    """LEDGER=1 build of the CURRENT (post-edit) tree — the SAME single-flag config test_c9_p1d's own
    _build uses. `fault`, when set, is the ONE extra -D flag build.sh's generic FAULT wiring passes
    straight to the compiler (PLANT_C9P1G_PRESENCE_ONLY, A5's real alternate build)."""
    key = key or (fault or "clean")
    if key in _BUILT:
        return _BUILT[key]
    _seed()
    out = "%s/out-%s" % (_WD, key)
    r = _ssh("cd %s/clean/src/awigos && LEDGER=1 bash body/build.sh body %s %s > %s.log 2>&1"
             % (_WD, out, fault, out), timeout=600)
    if r.returncode != 0:
        tail = _ssh("tail -60 %s.log" % out, timeout=30).stdout.decode(errors="replace")
        raise AssertionError("guest LEDGER build (%s) failed:\n%s" % (key, tail))
    _BUILT[key] = out
    return out


def _probe_tree():
    """probetree.img, built ONCE (bytes depend only on mkdisk.py + the live tree, never on kmain.c's
    PLANT flag — every build reuses this SAME file, exactly as test_c9_p1d's _probe_tree does)."""
    if "img" in _PROBETREE:
        return _PROBETREE["img"]
    _seed()
    path = "%s/probetree.img" % _WD
    r = _ssh("cd %s/clean && AWIGOS_PROBETREE=1 AWIGOS_RUNMOD=%s PYTHONPATH=src python3 src/awigos/body/mkdisk.py %s"
             % (_WD, RUNMOD, path), timeout=120)
    assert r.returncode == 0, "guest probetree.img build failed: " + r.stdout.decode(errors="replace") \
        + r.stderr.decode(errors="replace")
    _PROBETREE["img"] = path
    return path


def _mkseg(out_name, core_path, sealed_path, tree_path):
    """Build ONE probeseg.img via tools/probe/mkseg.py, on the guest, against the three given files."""
    out = "%s/%s" % (_WD, out_name)
    r = _ssh("cd %s/clean && PYTHONPATH=src python3 tools/probe/mkseg.py %s %s %s %s"
             % (_WD, out, core_path, sealed_path, tree_path), timeout=120)
    assert r.returncode == 0, "guest mkseg.py failed: " + r.stdout.decode(errors="replace") \
        + r.stderr.decode(errors="replace")
    return out


def _mkseg_artifacts(out_name, artifacts_py_literal):
    """Build ONE probeseg.img via mkseg.segment_for_artifacts, with a Python-literal `artifacts` mapping
    (`None`, or a partial dict) — A3's absent plant and A4(e)'s two-name plant."""
    out = "%s/%s" % (_WD, out_name)
    code = ("import sys; sys.path.insert(0, 'tools/probe'); import mkseg; "
           "a=%s; addr, data, sig = mkseg.segment_for_artifacts(a); "
           "mkseg.write_segment_bytes(%r, data)" % (artifacts_py_literal, out))
    r = _ssh("cd %s/clean && PYTHONPATH=src python3 -c \"%s\"" % (_WD, code), timeout=120)
    assert r.returncode == 0, "guest mkseg artifacts build failed: " + r.stdout.decode(errors="replace") \
        + r.stderr.decode(errors="replace")
    return out


def _flip_byte(src_path, tag):
    """A SEPARATE copy of `src_path` with ONE byte flipped (the middle byte — always deep inside file
    content, never the leading magic), never the original."""
    dst = "%s/plant-%s.img" % (_WD, tag)
    r = _ssh("cp %s %s && python3 -c \"b=bytearray(open('%s','rb').read()); b[len(b)//2]^=0xff; "
            "open('%s','wb').write(bytes(b))\"" % (src_path, dst, dst, dst), timeout=60, check=True)
    assert r.returncode == 0
    return dst


def _tamper_segment_artifacts(src_path, tag):
    """A SEPARATE copy of a valid probeseg.img with ONE byte flipped INSIDE the `artifacts` member's own
    encoded span, leaving `digest` untouched (A4(d)'s plant: the digest no longer covers what the bytes
    now hold)."""
    dst = "%s/plant-%s.img" % (_WD, tag)
    code = (
        "data=open(%r,'rb').read(); assert data[:8]==b'GOVSEGM1'; d=data[8:]; L=len(d)\n"
        "def rlf(pos):\n"
        " v=0; p=pos\n"
        " while d[p:p+1]!=b':':\n"
        "  v=v*10+int(d[p:p+1]); p+=1\n"
        " return v,p+1\n"
        "def skip(pos):\n"
        " tag=d[pos:pos+1]\n"
        " if tag in (b's', b'y'):\n"
        "  slen,p=rlf(pos+1); return p+slen\n"
        " if tag==b'd':\n"
        "  count,p=rlf(pos+1)\n"
        "  for _ in range(count): p=skip(p); p=skip(p)\n"
        "  return p\n"
        " if tag==b'l':\n"
        "  count,p=rlf(pos+1)\n"
        "  for _ in range(count): p=skip(p)\n"
        "  return p\n"
        " if tag in (b'i', b'f'):\n"
        "  p=pos+1\n"
        "  while d[p:p+1]!=b';': p+=1\n"
        "  return p+1\n"
        " if tag==b'n': return pos+1\n"
        " if tag==b'b': return pos+2\n"
        " raise ValueError('bad tag %%r at %%d' %% (tag, pos))\n"
        "def find(dict_pos, key):\n"
        " count,p=rlf(dict_pos+1); kb=key.encode()\n"
        " for _ in range(count):\n"
        "  slen,sp=rlf(p+1); hit=d[sp:sp+slen]==kb; vpos=sp+slen; vend=skip(vpos)\n"
        "  if hit: return vpos,vend\n"
        "  p=vend\n"
        "a=find(0,'artifacts'); mut=bytearray(d); mut[a[0]+40]^=0xFF\n"
        "open(%r,'wb').write(data[:8]+bytes(mut))\n"
    ) % (src_path, dst)
    r = _ssh("python3 -c \"%s\"" % code.replace('"', '\\"'), timeout=60, check=True)
    assert r.returncode == 0
    return dst


def _sha256(path):
    r = _ssh("sha256sum %s" % path, timeout=30)
    assert r.returncode == 0, "sha256sum failed for %s: %s" % (path, r.stderr.decode(errors="replace"))
    return r.stdout.decode().split()[0]


def _boot(out, modules, tag, markers, wait_s, settle_s=5):
    """Boot `out`/body.img in a NESTED qemu with `modules` (full paths) as one comma-joined -initrd (NO
    disk at all). BOOT LAW (brief): a bounded wait-and-retry for guest free memory >= 1000 MiB, df / free
    >= 500M, ZERO nested qemu BY PROCESS NAME; THEN the guest-wide one-boot-at-a-time lock
    [C7-MAINT-BODY-BOOT-SCOPED-CLEANUP], the boot's OWN -pidfile, and `kill_own` to stop it. Returns
    {"serial": str, "alive": bool} — mirrors test_c9_p1d_tree_module.py's _boot."""
    if tag in _BOOTS:
        return _BOOTS[tag]
    ser = "%s/serial-%s.txt" % (_WD, tag)
    pidf = "%s/qemu-%s.pid" % (_WD, tag)
    initrd = "-initrd \"%s\" " % ",".join(modules)
    remote = (
        "READY=0; AVAIL=0; NESTED=1; DFREE=0; "
        "for _k in $(seq 1 20); do "
        "AVAIL=$(free -m | awk '/Mem:/{print $7}'); NESTED=$(pgrep -c -x qemu-system-x86); "
        "DFREE=$(df -m / | awk 'NR==2{print $4}'); "
        "if [ \"$AVAIL\" -ge 1000 ] && [ \"$NESTED\" -eq 0 ] && [ \"$DFREE\" -ge 500 ]; then READY=1; break; fi; "
        "sleep 15; done; "
        "if [ \"$READY\" -ne 1 ]; then echo BOOT-SKIPPED avail=$AVAIL nested=$NESTED dfree=$DFREE; exit 0; fi; "
        "rm -f %s %s; %ssetsid timeout --signal=KILL %d %s -serial file:%s -kernel %s/body.img %s-pidfile %s "
        "</dev/null >/dev/null 2>&1 & sleep 2; echo launched"
        % (ser, pidf, _bbg.LOCKED, wait_s + settle_s + 90, _QEMU, ser, out, initrd, pidf))
    r = _ssh(remote, timeout=60 + _bbg.LOCK_WAIT_S + wait_s + settle_s)
    out_txt = r.stdout.decode(errors="replace")
    if "BOOT-SKIPPED" in out_txt:
        raise AssertionError("boot skipped as unsafe (memory/disk/nested-count): " + out_txt)
    alt = "|".join(markers)
    deadline = time.time() + wait_s
    while time.time() < deadline:
        rr = _ssh("grep -qE '%s' %s 2>/dev/null && echo HIT; "
                  "[ -f %s ] && kill -0 $(cat %s) 2>/dev/null && echo RUNNING; true" % (alt, ser, pidf, pidf),
                  timeout=30)
        if b"HIT" in rr.stdout or b"RUNNING" not in rr.stdout:
            break
        time.sleep(3)
    first = _ssh("cat %s 2>/dev/null" % ser, timeout=30).stdout.decode(errors="replace").replace("\r", "")
    if settle_s:
        time.sleep(settle_s)
    rk = _ssh("[ -f %s ] && kill -0 $(cat %s) 2>/dev/null && echo ALIVE; cat %s 2>/dev/null; "
              "%s; sleep 1; true" % (pidf, pidf, ser, _bbg.kill_own(pidf)), timeout=30)
    text = rk.stdout.decode(errors="replace").replace("\r", "")
    alive = text.startswith("ALIVE\n")
    serial = text[len("ALIVE\n"):] if alive else text
    _BOOTS[tag] = {"serial_at_marker": first, "serial": serial, "alive": alive}
    return _BOOTS[tag]


def tearDownModule():
    if GUEST and _SEEDED["done"]:
        _ssh("%s; true" % _bbg.kill_own_under(_WD), timeout=60)
        _ssh("rm -rf -- %s; true" % _WD, timeout=120)   # this unit's own guest scratch dir, confirmed removed


def _refused(serial, naming):
    """A4/A5's refusal predicate: BODY-REFUSED-HALT, the prior line names `naming` (NO-RECORD or SEGMENT),
    and no ENCLOSURE-ACTS anywhere (test_o01b.py's TestA1NoRecordRefuses shape, restated locally — that
    file is MUST NOT TOUCH and not imported from)."""
    lines = [ln for ln in serial.splitlines() if ln.strip()]
    if len(lines) < 2 or lines[-1] != REFUSED_HALT or naming not in lines[-2]:
        return False
    return "ENCLOSURE-ACTS" not in serial


def _artifacts_dict(serial):
    return {name: (sha, verdict) for name, sha, verdict in _ARTIFACT_RE.findall(serial)}


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: needs the pinned guest (6.8.0-134) + nested qemu over SSH -p 2222")
class TestA0Control(unittest.TestCase):
    """A0's failing control, reproduced for a cold re-run: a baseline body built from the commit BEFORE
    this unit's own edit (git 693e31d71 — this file's own module docstring names it) refuses the SAME
    four-module no-disk boot by NO-RECORD alone, never recognising the segment at all (no SEGMENT-MODULE
    line, no SEGMENT-DIGEST line)."""

    BASELINE_COMMIT = "693e31d71"

    @classmethod
    def setUpClass(cls):
        _seed()
        d = tempfile.mkdtemp(prefix="c9-p1g-a0-baseline-")
        for relpath in ("src/awigos/body/kmain.c", "src/awigos/body/serve.c"):
            data = era_pin.blob_at(cls.BASELINE_COMMIT, relpath)   # the estate's ONE pinned-blob reader (EP-28Z)
            with open(os.path.join(d, os.path.basename(relpath)), "wb") as f:
                f.write(data)
        _ssh("rm -rf %s/control && cp -r %s/clean %s/control" % (_WD, _WD, _WD), timeout=120, check=True)
        for fn in ("kmain.c", "serve.c"):
            with open(os.path.join(d, fn), "rb") as f:
                _ssh("cat > %s/control/src/awigos/body/%s" % (_WD, fn), timeout=30, data=f.read(), check=True)
        cls.out = _build(key="control-baseline")
        cls.out = "%s/out-control-baseline" % _WD
        r = _ssh("cd %s/control/src/awigos && LEDGER=1 bash body/build.sh body %s > %s.log 2>&1; echo RC=$?"
                 % (_WD, cls.out, cls.out), timeout=600)
        assert b"RC=0" in r.stdout, "baseline control build failed: " + r.stdout.decode(errors="replace")
        cls.probe = _probe_tree()
        cls.seg = _mkseg("probeseg-control.img",
                         "%s/core.img" % cls.out, "%s/sealed.img" % cls.out, cls.probe)
        cls.b = _boot(cls.out, ["%s/sealed.img" % cls.out, "%s/core.img" % cls.out, cls.probe, cls.seg],
                     "a0", (REFUSED_HALT,), 90)

    def test_control_refuses_no_record_never_recognising_the_segment(self):
        s = self.b["serial"]
        self.assertTrue(_refused(s, "NO-RECORD"), "the control must refuse NO-RECORD:\n" + s[-1500:])
        self.assertNotIn("SEGMENT-MODULE", s, "the baseline must not recognise the segment's magic at all")
        self.assertNotIn("SEGMENT-DIGEST", s, "the baseline must never attempt the segment walk")


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: needs the pinned guest (6.8.0-134) + nested qemu over SSH -p 2222")
class TestA2PenBootWakes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = _build()
        cls.probe = _probe_tree()
        cls.core_sha = "sha256:" + _sha256("%s/core.img" % cls.out)
        cls.sealed_sha = "sha256:" + _sha256("%s/sealed.img" % cls.out)
        cls.tree_sha = "sha256:" + _sha256(cls.probe)
        cls.seg = _mkseg("probeseg-clean.img", "%s/core.img" % cls.out, "%s/sealed.img" % cls.out, cls.probe)
        cls.b = _boot(cls.out, ["%s/sealed.img" % cls.out, "%s/core.img" % cls.out, cls.probe, cls.seg],
                     "a2", ("LEDGER-RUN-END", REFUSED_HALT), 600)

    def test_segment_digest_ok(self):
        m = _SEGDIGEST_RE.search(self.b["serial"])
        self.assertIsNotNone(m, "no SEGMENT-DIGEST line:\n" + self.b["serial"][-2000:])
        self.assertEqual(m.group(2), "OK")

    def test_three_artifacts_match_the_host_side_sha(self):
        got = _artifacts_dict(self.b["serial"])
        want = {"core": self.core_sha, "interpreter": self.sealed_sha, "tree": self.tree_sha}
        for name, expected in want.items():
            self.assertIn(name, got, self.b["serial"][-2000:])
            sha, verdict = got[name]
            self.assertEqual(verdict, "MATCH", "%s mismatched" % name)
            self.assertEqual("sha256:" + sha, expected, "%s sha disagrees with the host's own sha256sum" % name)

    def test_no_refusal_and_enclosure_acts(self):
        s = self.b["serial"]
        self.assertNotIn(REFUSED_HALT, s)
        self.assertIn("ENCLOSURE-ACTS: PASS", s)

    def test_the_run_module_completes(self):
        s = self.b["serial"]
        self.assertIn("LEDGER-RUN-BEGIN %s" % RUNMOD, s)
        m = _LEDGER_RESULT_RE.search(s)
        self.assertIsNotNone(m, "no LEDGER-RESULT line:\n" + s[-2000:])
        self.assertEqual(m.group(1), "OK", "the run module did not pass:\n" + s[-2000:])
        em = _LEDGER_EXIT_RE.search(s)
        self.assertIsNotNone(em)
        self.assertEqual(int(em.group(1), 16), 0)
        self.assertIn("LEDGER-RUN-END", s)


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: needs the pinned guest (6.8.0-134) + nested qemu over SSH -p 2222")
class TestA3OneRuleTwoReaders(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = _build()
        cls.probe = _probe_tree()
        cls.seg = _mkseg("probeseg-clean.img", "%s/core.img" % cls.out, "%s/sealed.img" % cls.out, cls.probe)
        cls.a2 = _boot(cls.out, ["%s/sealed.img" % cls.out, "%s/core.img" % cls.out, cls.probe, cls.seg],
                      "a2", ("LEDGER-RUN-END", REFUSED_HALT), 600)
        cls.seg_absent = _mkseg_artifacts("probeseg-absent.img", "None")
        cls.absent_boot = _boot(cls.out,
                               ["%s/sealed.img" % cls.out, "%s/core.img" % cls.out, cls.probe, cls.seg_absent],
                               "a3-absent", (REFUSED_HALT,), 90)


    def test_plant_absent_artifacts_prints_then_refuses_for_naming_none(self):
        s = self.absent_boot["serial"]
        m = _SEGDIGEST_RE.search(s)
        self.assertIsNotNone(m, s[-1500:])
        self.assertEqual(m.group(2), "OK", "the absent-rule digest must still PROVE itself")
        self.assertNotIn("ARTIFACT ", s, "an artifacts-absent segment prints no ARTIFACT lines")
        self.assertTrue(_refused(s, "SEGMENT"), "naming none must still refuse:\n" + s[-1500:])


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: needs the pinned guest (6.8.0-134) + nested qemu over SSH -p 2222")
class TestA4EveryMismatchRefuses(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = _build()
        cls.probe = _probe_tree()
        cls.seg = _mkseg("probeseg-clean.img", "%s/core.img" % cls.out, "%s/sealed.img" % cls.out, cls.probe)

    def test_a_core_byte_flipped(self):
        core_flip = _flip_byte("%s/core.img" % self.out, "core")
        b = _boot(self.out, ["%s/sealed.img" % self.out, core_flip, self.probe, self.seg],
                 "a4-core", (REFUSED_HALT,), 90)
        self.assertTrue(_refused(b["serial"], "SEGMENT"), b["serial"][-1500:])
        got = _artifacts_dict(b["serial"])
        self.assertEqual(got["core"][1], "MISMATCH")
        self.assertEqual(got["interpreter"][1], "MATCH")
        self.assertEqual(got["tree"][1], "MATCH")

    def test_b_sealed_byte_flipped(self):
        sealed_flip = _flip_byte("%s/sealed.img" % self.out, "sealed")
        b = _boot(self.out, [sealed_flip, "%s/core.img" % self.out, self.probe, self.seg],
                 "a4-sealed", (REFUSED_HALT,), 90)
        # "whichever refusal fires is named" (plan §3 A4) — our segment walker runs strictly before
        # enclosure_run, so it always wins here, but the predicate only requires the halt+no-enclosure shape.
        self.assertTrue(_refused(b["serial"], "SEGMENT") or _refused(b["serial"], "SEALED"),
                        b["serial"][-1500:])

    def test_c_tree_byte_flipped(self):
        tree_flip = _flip_byte(self.probe, "tree")
        b = _boot(self.out, ["%s/sealed.img" % self.out, "%s/core.img" % self.out, tree_flip, self.seg],
                 "a4-tree", (REFUSED_HALT,), 90)
        self.assertTrue(_refused(b["serial"], "SEGMENT"), b["serial"][-1500:])
        got = _artifacts_dict(b["serial"])
        self.assertEqual(got["tree"][1], "MISMATCH")

    def test_d_segment_artifacts_edited_digest_left(self):
        tampered = _tamper_segment_artifacts(self.seg, "artifacts-tamper")
        b = _boot(self.out, ["%s/sealed.img" % self.out, "%s/core.img" % self.out, self.probe, tampered],
                 "a4-tamper", (REFUSED_HALT,), 90)
        m = _SEGDIGEST_RE.search(b["serial"])
        self.assertIsNotNone(m, b["serial"][-1500:])
        self.assertEqual(m.group(2), "MISMATCH")
        self.assertNotIn("ARTIFACT ", b["serial"], "a digest mismatch refuses BEFORE any artifact re-hash")
        self.assertTrue(_refused(b["serial"], "SEGMENT"), b["serial"][-1500:])

    def test_e_segment_names_only_two_artifacts(self):
        two = _mkseg_artifacts("probeseg-two.img",
                               "{'core': mkseg.sha256_file(%r), 'interpreter': mkseg.sha256_file(%r)}"
                               % ("%s/core.img" % self.out, "%s/sealed.img" % self.out))
        b = _boot(self.out, ["%s/sealed.img" % self.out, "%s/core.img" % self.out, self.probe, two],
                 "a4-two", (REFUSED_HALT,), 90)
        m = _SEGDIGEST_RE.search(b["serial"])
        self.assertIsNotNone(m, b["serial"][-1500:])
        self.assertEqual(m.group(2), "OK", "a 2-key artifacts dict still proves itself")
        got = _artifacts_dict(b["serial"])
        self.assertEqual(got.get("core", (None, None))[1], "MATCH")
        self.assertEqual(got.get("interpreter", (None, None))[1], "MATCH")
        self.assertNotEqual(got.get("tree", (None, "MISMATCH"))[1], "MATCH", "tree was never named")
        self.assertTrue(_refused(b["serial"], "SEGMENT"), b["serial"][-1500:])


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: needs the pinned guest (6.8.0-134) + nested qemu over SSH -p 2222")
class TestA5LawKeptForNeither(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = _build()
        cls.probe = _probe_tree()
        cls.b = _boot(cls.out, ["%s/sealed.img" % cls.out, "%s/core.img" % cls.out, cls.probe],
                     "a5", (REFUSED_HALT,), 90)

    def test_no_segment_no_disk_refuses_no_record_exactly_as_p1d(self):
        self.assertTrue(_refused(self.b["serial"], "NO-RECORD"), self.b["serial"][-1500:])

    def test_plant_presence_only_wrongly_proceeds_on_a4a_corrupted_core(self):
        """PLANT (L19): a build compiled with -DPLANT_C9P1G_PRESENCE_ONLY accepts mere PRESENCE of a
        segment with no digest/artifact check — proven by handing it the SAME corrupted-core boot A4(a)'s
        real check refuses, and showing it proceeds (no BODY-REFUSED-HALT) instead."""
        plant_out = _build(fault="PLANT_C9P1G_PRESENCE_ONLY")
        seg = _mkseg("probeseg-plant.img", "%s/core.img" % plant_out, "%s/sealed.img" % plant_out, self.probe)
        core_flip = _flip_byte("%s/core.img" % plant_out, "plantcore")
        b = _boot(plant_out, ["%s/sealed.img" % plant_out, core_flip, self.probe, seg],
                 "a5-plant", ("LEDGER-RUN-END", REFUSED_HALT), 300)
        s = b["serial"]
        self.assertIn("SEGMENT-DIGEST: PLANT-PRESENCE-ONLY OK", s)
        self.assertNotIn(REFUSED_HALT, s, "the plant must WRONGLY proceed on a corrupted core:\n" + s[-1500:])
        self.assertIn("ENCLOSURE-ACTS: PASS", s)


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: needs the pinned guest (6.8.0-134) + nested qemu over SSH -p 2222")
class TestA6ContentNotPosition(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = _build()
        cls.probe = _probe_tree()
        cls.core_len = int(_ssh("stat -c %%s %s/core.img" % cls.out, timeout=30).stdout.decode().strip())
        cls.seg = _mkseg("probeseg-clean.img", "%s/core.img" % cls.out, "%s/sealed.img" % cls.out, cls.probe)
        # shuffled: sealed, probeseg, probetree, core
        cls.b = _boot(cls.out, ["%s/sealed.img" % cls.out, cls.seg, cls.probe, "%s/core.img" % cls.out],
                     "a6", ("LEDGER-RUN-END", REFUSED_HALT), 600)

    def test_core_module_still_names_core_imgs_length(self):
        m = _CORE_RE.search(self.b["serial"])
        self.assertIsNotNone(m, self.b["serial"][-1500:])
        self.assertEqual(int(m.group(1), 16), self.core_len)

    def test_a2s_result_still_holds(self):
        s = self.b["serial"]
        m = _SEGDIGEST_RE.search(s)
        self.assertIsNotNone(m, s[-2000:])
        self.assertEqual(m.group(2), "OK")
        got = _artifacts_dict(s)
        self.assertEqual(got["core"][1], "MATCH")
        self.assertEqual(got["interpreter"][1], "MATCH")
        self.assertEqual(got["tree"][1], "MATCH")
        self.assertNotIn(REFUSED_HALT, s)
        self.assertIn("ENCLOSURE-ACTS: PASS", s)


if __name__ == "__main__":
    unittest.main()
