# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary
# (the freestanding kernel body composes Awig OS's OWN gate as content off the record disk and records the
# network-open as a rule-citing decision FIRST, then hands ONLY a granted decision to the enclosed borrowed
# worker for one guest-local connection — exactly as a real kernel decides an access on its record before
# performing it) as in the seL4/gVisor/Fuchsia literature. NON-GOAL: no offensive capability — Awig OS's own
# record-decided open on our core, ONE guest-local connection on a grant, NOTHING on a refusal; the server
# socket and the production-performer step stay OUT. Validate by building/reading, never by attack. Every
# kernel touch is the guest's nested qemu; the host kernel is never touched (L11 / EP-00 rule 9 / §A21).
"""C7 P3b-6c slice (iii) A1 — GRANT-FIRST: Awig OS DECIDES THE OPEN ON ITS OWN RECORD, ON THE BODY.

The mgr sub-split of slice (iii)'s A1 on the spike findings (planning/evidence/
C7-P3b-6c-iii-A1-GRANT-FIRST-SPIKE/FINDINGS.md). The LEDGER-class GRANT boot carries the whole-stdlib sealed
image (so build_full_kernel's 30-module closure composes Awig OS's gate off the AWIGOS_TREE record disk) AND
the SOCKET_ACT relay + enclosed lwIP op-server (so a GRANTED record-decision reaches one real guest-local
connection). The -c grant program (enclosure.c g_grant_script) runs Awig OS's OWN gate: build_full_kernel ->
CREATE-ACCOUNT -> open_real_socket_under_grant. The VEHICLE is test_ep48g's grant test's own operations,
run on the body (a REAL gate, never a fitted prover).

  A1  THE GRANT REACHES Awig OS's GATE ON THE BODY. build_full_kernel composes; an opener is established
      (CREATE-ACCOUNT); open_real_socket_under_grant(..., guest_check->False) records SOCKET-OPEN citing
      NET-LAW-GRANT (RealSocketOnHostRefused, no host fd needed to prove the DECISION). PLANT (can fail):
      an UNESTABLISHED opener -> OpError at the gate, NO SOCKET-OPEN row, no socket.
  A2  A GRANTED DECISION -> ONE REAL CONNECTION VIA THE PROVEN RELAY. on the granted decision the family is
      handed to the already-proven 6c relay (the interpreter's socket-family shapes cross to the enclosed
      lwIP worker), one guest-local connection completes over nested SLIRP, peer-witnessed. PLANT: a refused
      grant reaches no relay call (no socket() crossing).
  A3  A REFUSED GRANT -> NO SOCKET, NO RELAY, ON THE RECORD. a refused grant (unestablished opener) raises at
      the gate with EACCES (NET-LAW-GRANT -> EACCES) and no worker call is made. PLANT (can fail):
      PLANT_GRANT_BYPASS drives the relay on a refusal ANYWAY -> the refused-decision verdict reds.
  A4  NOTHING ELSE MOVES. src/awigos/kernel/** untouched (the gate runs AS CONTENT from the record disk); ACT_KINDS
      12; ATTESTED 88 (no new src/awigos/body member); no bodyfs.c/disk.h/founding change; every GRANT addition is
      #ifdef GRANT_FIRST-gated (a plain SOCKET_ACT boot is byte-identical); the production step NOT taken.

A1-A4 build+boot in the NESTED guest and skip when the pinned guest is not reachable. ONE nested boot at a
time (the boot lane is serialized). Register: an OS deciding an access on its own record before performing
it, described by function — validated by building/reading, never by attack.
"""

import os
import re
import subprocess
import sys
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
SRC = os.path.join(ROOT, "src")
BODY = os.path.join(SRC, "awigos", "body")
sys.path.insert(0, SRC)

# the config-only fixtures (content, NEVER attested members — under tests/, not src/awigos/body). Reused byte-for-
# byte: the socket-act op-server glue (I3) + 6b's lwipopts.
SOCKET_GLUE = os.path.join(HERE, "c7_p3b_6c_iii_socket_worker_glue.c")
LWIPOPTS_FIXTURE = os.path.join(HERE, "c7_p3b_6b_lwipopts.h")

# the pinned lwIP 2.2.0 SOURCE provenance (the 6b/6c-ii unit's, unchanged).
DSC_SHA = "7c2a3c003375653b24e7f59ea2192a445b3d68c5a61c989ad8eca0a693752b97"
ORIG_SHA = "3a56474c26be8efe05c6b626a256c67bd9ee3739084e2844a4c989be031e7786"

_KEY = "<HOME><KEYPATH>"
_SSH = ["<SSH-INVOCATION>", "-i", _KEY, "-o", "StrictHostKeyChecking=no",
        "-o", "ConnectTimeout=15", "-o", "BatchMode=yes", "-o", "UserKnownHostsFile=/dev/null",
        "-o", "LogLevel=ERROR", "<GUEST>"]
_WD = "/tmp/p3b6ciii-a1-accept"
_TESTS_DIR = os.path.dirname(os.path.abspath(__file__))   # tests/: the shared body-boot guard
if _TESTS_DIR not in sys.path:
    sys.path.append(_TESTS_DIR)
import body_boot_guard as _bbg  # noqa: E402  one body boot at a time; cleanup stops only its own
import era_base  # noqa: E402  AWIG-RENAME-R2: a pathspec that names nothing is refused (tests/era_base.py)
# the combined GRANT boot: the whole-stdlib sealed interpreter is a MODULE (-initrd sealed.img); the lwIP
# worker is the second MODULE worker.img (C9-MAINT-4: "GOVWORK1" + prover.elf; it no longer fits incbin'd
# under the 4 MiB wall); the AWIGOS_TREE record disk is an IDE drive (so /rec serves Awig OS source +
# /rec/tmp); virtio-net on a USER-MODE (SLIRP) network routes the guest-local connection to a plain echo
# listener in the OUTER guest at 10.0.2.2:5001. -cpu qemu64 (SSE2, no AVX — the interpreter floor keeps
# CR4.OSXSAVE clear). -m 256 (the 5b LEDGER boot's cap). Serialized: one nested qemu at a time.
_QEMU = ("qemu-system-x86_64 -cpu qemu64 -display none -no-reboot -m 256 -rtc base=utc "
         "-netdev user,id=n1 -device virtio-net-pci,netdev=n1")
_BOOT_WAIT = 300   # the whole-stdlib interpreter boot in nested TCG is slow; a generous BODY-HALT budget.


def _guest_reachable():
    try:
        r = subprocess.run(_SSH + ["uname -r; command -v qemu-system-x86_64 >/dev/null && echo QEMU; "
                                   "command -v gcc >/dev/null && echo GCC; "
                                   "command -v python3.12 >/dev/null && echo PY; "
                                   "command -v strace >/dev/null && echo STRACE"],
                           capture_output=True, timeout=25)
    except Exception:
        return False
    out = r.stdout.decode(errors="replace")
    return (r.returncode == 0 and "6.8.0-134-generic" in out and "QEMU" in out
            and "GCC" in out and "PY" in out and "STRACE" in out)


GUEST = _guest_reachable()
_SEEDED = {"done": False, "lwip": None}
_BUILT = {}      # tag -> (outdir, buildtxt)
_DISK = {"path": None}
_BOOTED = {}     # tag -> (serial, peer_bytes)


def _seed():
    """Stage src+tests (the tree the disk is built from AND the body source), the socket-act glue + lwipopts
    + cc.h, and fetch the pinned lwIP 2.2.0 SOURCE (provenance-checked). Once per run."""
    if _SEEDED["done"]:
        return
    tar = subprocess.run(["tar", "-czf", "-", "-C", ROOT, "src", "tests"], capture_output=True, timeout=180)
    subprocess.run(_SSH + ["rm -rf %s && mkdir -p %s/port/arch" % (_WD, _WD)],
                   capture_output=True, timeout=30, check=True)
    subprocess.run(_SSH + ["tar -xzf - -C %s" % _WD], input=tar.stdout, capture_output=True,
                   timeout=180, check=True)
    for src_path, dst in ((SOCKET_GLUE, _WD + "/port/socket_glue.c"),
                          (LWIPOPTS_FIXTURE, _WD + "/port/lwipopts.h")):
        with open(src_path, "rb") as f:
            subprocess.run(_SSH + ["cat > %s" % dst], input=f.read(), capture_output=True,
                           timeout=30, check=True)
    cc_h = (b"#ifndef LWIP_ARCH_CC_H\n#define LWIP_ARCH_CC_H\n#include <stdio.h>\n#include <stdlib.h>\n"
            b"#include <endian.h>\n#define LWIP_PLATFORM_DIAG(x)   do { } while (0)\n"
            b"#define LWIP_PLATFORM_ASSERT(x) do { } while (0)\n#endif\n")
    subprocess.run(_SSH + ["cat > %s/port/arch/cc.h" % _WD], input=cc_h, capture_output=True,
                   timeout=30, check=True)
    fetch = ("set -e; rm -rf %s/lwipsrc; mkdir -p %s/lwipsrc; cd %s/lwipsrc; "
             "apt-get source liblwip-dev >/tmp/aptsrc-6ciii-a1.log 2>&1; "
             "sha256sum *.dsc *.orig.tar.* ; ls -d lwip-*/" % (_WD, _WD, _WD))
    r = subprocess.run(_SSH + [fetch], capture_output=True, timeout=240)
    out = r.stdout.decode(errors="replace")
    assert DSC_SHA in out and ORIG_SHA in out, "lwIP source provenance mismatch:\n" + out
    m = re.search(r"(lwip-\S+)/", out)
    assert m, "lwIP source tree not found:\n" + out
    _SEEDED["lwip"] = "%s/lwipsrc/%s" % (_WD, m.group(1))
    _SEEDED["done"] = True


def _build(tag, refused=False, plant=""):
    """Build the LEDGER-class GRANT body (GRANT=1) in the guest, staging the whole-stdlib sealed image + the
    lwIP op-server worker. GRANT_REFUSED builds the refused-decision variant; `plant` rides the FAULT arg.
    Cached per tag. Returns (outdir, buildtxt)."""
    if tag in _BUILT:
        return _BUILT[tag]
    _seed()
    out = "%s/out-%s" % (_WD, tag)
    env = ("GRANT=1 %sLWIP_SRC=%s GLUE_SRC=%s/port/socket_glue.c LWIP_PORT=%s/port"
           % (("GRANT_REFUSED=1 " if refused else ""), _SEEDED["lwip"], _WD, _WD))
    b = subprocess.run(_SSH + ["cd %s/src && %s bash awigos/body/build.sh awigos/body %s %s"
                               % (_WD, env, out, plant)], capture_output=True, timeout=420)
    txt = b.stdout.decode(errors="replace") + "\n" + b.stderr.decode(errors="replace")
    if b.returncode != 0:
        raise AssertionError("guest GRANT build failed (%s):\n%s" % (tag, txt[-2000:]))
    assert "sealed image seal sha256" in txt, "the whole-stdlib sealed image was not staged:\n" + txt[-2000:]
    _BUILT[tag] = (out, txt)
    return _BUILT[tag]


def _mkdisk():
    """Build the AWIGOS_TREE record disk ONCE (the same disk for every GRANT mode) — the whole Awig OS
    source+tests tree the on-body gate imports from /rec/src, resolved by serve.c's finder."""
    if _DISK["path"]:
        return _DISK["path"]
    _seed()
    img = "%s/grant-disk.img" % _WD
    m = subprocess.run(
        _SSH + ["cd %s && AWIGOS_TREE=1 PYTHONPATH=%s/src python3 src/awigos/body/mkdisk.py %s" % (_WD, _WD, img)],
        capture_output=True, timeout=120)
    if m.returncode != 0:
        raise AssertionError("guest mkdisk (AWIGOS_TREE) failed: " + m.stderr.decode(errors="replace"))
    _DISK["path"] = img
    return img


_ELAPSED = {}    # tag -> seconds from launch to the halt line (C9-MAINT-4: group (4)'s measured figure)
# C9-MAINT-4 — the GRANT build carries its lwIP worker as the boot module worker.img ("GOVWORK1" + prover.elf),
# recognised by content after mods[0]; mods[0] stays the sealed image. The default module list, by name in <out>.
_DEFAULT_INITRD = ("sealed.img", "worker.img")
_HALTS = ("BODY-HALT", "BODY-REFUSED-HALT")


def _magic_file(magic):
    """A guest file of the 8 magic bytes + 4088 zero bytes (C9-MAINT-4 A2/A3 (d): the scan reads only the
    leading 8 bytes, so magic + padding is enough to stand in a module position). Returns its path."""
    path = "%s/magic-%s.bin" % (_WD, magic)
    subprocess.run(_SSH + ["printf %s > %s && head -c 4088 /dev/zero >> %s" % (magic, path, path)],
                   capture_output=True, timeout=30, check=True)
    return path


def _boot(tag, refused=False, plant="", initrd=None, build_tag=None, until=None, own_disk=False):
    """Boot the GRANT body in a NESTED qemu with the AWIGOS_TREE disk + virtio-net + a plain ECHO listener in
    the OUTER guest (the relay's 'ping'->'pong' peer). DETACHED (setsid) with serial to a file, POLLed until
    BODY-HALT or BODY-REFUSED-HALT (the whole-stdlib boot is slow — the detached+poll pattern is the reliable
    one), or until `until` appears (a plant whose witness line is early). ONE nested qemu at a time (the guest
    lock; its OWN qemu stopped after, by pid). `initrd` is the module list (names in the build's out dir, or
    absolute paths; default sealed.img,worker.img); `build_tag` reuses another tag's build; `own_disk` boots a
    private copy of the record disk (a boot that may write rows the shared disk must not carry). Returns
    (serial, peer_bytes). Cached per tag."""
    if tag in _BOOTED:
        return _BOOTED[tag]
    out, _ = _build(build_tag or tag, refused=refused, plant=plant)   # BUILD first (no lane needed)
    disk = _mkdisk()
    if own_disk:
        own = "%s/disk-%s.img" % (_WD, tag)
        subprocess.run(_SSH + ["cp %s %s" % (disk, own)], capture_output=True, timeout=120, check=True)
        disk = own
    mods = ",".join(m if m.startswith("/") else "%s/%s" % (out, m) for m in (initrd or _DEFAULT_INITRD))
    marks = _HALTS + ((until,) if until else ())
    _acquire_lane()                                      # then wait for the boot lane (never stack/kill)
    ser = "%s/serial-%s.txt" % (_WD, tag)
    run = "%s/run-%s.sh" % (_WD, tag)
    pf = "%s/qemu-%s.pid" % (_WD, tag)   # this boot's OWN pidfile: cleanup stops this pid only
    # the echo peer: accept, echo every recv back (the relay's 'ping' -> 'pong'), record the byte count.
    # accept timeout DERIVED (archi :6313 (3), :6236 (a)): connects measured 55-65 s (C9-MAINT-4 close :6309; planning/evidence/C9-MAINT-4-THE-GRANT-WORKER-AS-A-BOOT-MODULE/A2-A3-boots.txt:13,140,148); 65 x 2 = 130 s
    peer = (
        "import socket,sys\n"
        "s=socket.socket();s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)\n"
        "s.bind(('0.0.0.0',5001));s.listen(1);s.settimeout(130)\n"
        "total=0\n"
        "try:\n"
        " c,a=s.accept();c.settimeout(30)\n"
        " while True:\n"
        "  d=c.recv(4096)\n"
        "  if not d: break\n"
        "  total+=len(d)\n"
        "  c.sendall(b'pong')\n"
        " c.close()\n"
        "except Exception as e: sys.stderr.write('PEER-ERR '+repr(e)+chr(10))\n"
        "open('/tmp/peer6ciii.log','w').write('PEER-BYTES='+str(total)+chr(10))\n")
    body = (
        "#!/bin/bash\n"
        "rm -f %s\n"
        "exec %s -pidfile %s -serial file:%s -kernel %s/body.img -initrd %s "
        "-drive file=%s,format=raw,if=ide,index=0 </dev/null >/dev/null 2>&1\n"
        % (ser, _QEMU, pf, ser, out, mods, disk))
    launch = (
        _bbg.LOCK_SHELL +   # this shell takes the guest lock BEFORE the peer and the boot; the qemu inherits it
        "pkill -9 -f peer6ciii.py 2>/dev/null; rm -f %s; "
        "rm -f /tmp/peer6ciii.log; cat > /tmp/peer6ciii.py <<'PYEOF'\n" % pf + peer + "PYEOF\n"
        "nohup python3 /tmp/peer6ciii.py >/tmp/peer6ciii.out 2>&1 9>&- & sleep 1; "
        "cat > %s <<'EOS'\n%sEOS\nchmod +x %s; setsid timeout --signal=TERM %d %s >/dev/null 2>&1 & sleep 1; echo launched"
        % (run, body, run, _BOOT_WAIT + 120, run))
    t0 = time.time()                                     # elapsed counts the launch (its 1 s settles included)
    subprocess.run(_SSH + ["bash -s"], input=launch.encode(), capture_output=True, timeout=40 + _bbg.LOCK_WAIT_S)
    deadline = time.time() + _BOOT_WAIT
    grep = "grep -q %s %s 2>/dev/null && echo HALTED || true" % (" ".join("-e '%s'" % m for m in marks), ser)
    while time.time() < deadline:
        r = subprocess.run(_SSH + [grep], capture_output=True, timeout=20)
        if b"HALTED" in r.stdout:
            break
        time.sleep(3)
    _ELAPSED[tag] = round(time.time() - t0, 1)
    sys.stderr.write("GRANT-BOOT-ELAPSED %s %.1fs\n" % (tag, _ELAPSED[tag]))
    r = subprocess.run(
        _SSH + ["cat %s 2>/dev/null; echo '=====PEER====='; cat /tmp/peer6ciii.log /tmp/peer6ciii.out 2>/dev/null; "
                "%s; pkill -9 -f peer6ciii.py 2>/dev/null; true"
                % (ser, _bbg.kill_own(pf))], capture_output=True, timeout=40)
    text = r.stdout.decode(errors="replace").replace("\r", "")
    serial, _, peerpart = text.partition("=====PEER=====")
    m = re.search(r"PEER-BYTES=(\d+)", peerpart)
    _BOOTED[tag] = (serial, int(m.group(1)) if m else 0)
    if os.environ.get("AWIGOS_GRANT_SERIAL_DIR"):          # optional evidence copy of this boot's serial (host)
        with open(os.path.join(os.environ["AWIGOS_GRANT_SERIAL_DIR"], "serial-%s.txt" % tag), "w") as f:
            f.write("# elapsed %.1fs initrd %s\n%s=====PEER=====%s" % (_ELAPSED[tag], mods, serial, peerpart))
    return _BOOTED[tag]


def _acquire_lane(timeout_s=1200):
    """LANE DISCIPLINE: ONE nested qemu at a time across the estate. Poll until the guest shows 0 nested
    qemu for a sustained window BEFORE this unit boots — so a concurrent boot (another
    seat's) is WAITED FOR, never killed and never stacked on. Returns when the lane is free; raises on
    timeout (the caller reports a lane-blocked STOP rather than forcing a second concurrent boot)."""
    deadline = time.time() + timeout_s
    clear = 0
    while time.time() < deadline:
        r = subprocess.run(_SSH + ["pgrep -f '[q]emu-system-x86_64' | wc -l"],
                           capture_output=True, timeout=20)
        n = int((r.stdout.decode(errors="replace").strip() or "1"))
        clear = clear + 1 if n == 0 else 0
        if clear >= 2:                       # two consecutive 0-nested reads: the lane is genuinely free
            return
        time.sleep(5)
    raise AssertionError("boot lane never freed within %ds (a concurrent nested boot holds it) — STOP, "
                         "do not stack a second boot" % timeout_s)


def tearDownModule():
    if GUEST:
        subprocess.run(_SSH + [_bbg.kill_own_under(_WD) + "; "
                               "pkill -9 -f peer6ciii.py 2>/dev/null; true"], capture_output=True, timeout=20)
        # remove this module's OWN scratch folder, by its exact path, its boots stopped first [C7-MAINT-BODY-TEST-REMOVES-ITS-SCRATCH]
        subprocess.run(_SSH + [_bbg.remove_own(_WD)], capture_output=True, timeout=120)
        # remove this module's OWN loose guest files, by exact name [C7-MAINT-EP29-REMOVES-ITS-GUEST-SCRATCH]
        subprocess.run(_SSH + ["rm -f -- /tmp/peer6ciii.py /tmp/peer6ciii.log /tmp/peer6ciii.out /tmp/aptsrc-6ciii-a1.log; true"], capture_output=True, timeout=60)


# ═══════════════════════════════════════════════════════════════════════════════════════════════════════
# A1 + A2 — the GRANTED boot: Awig OS's gate decides the open, then hands the granted decision to the relay.
# ═══════════════════════════════════════════════════════════════════════════════════════════════════════
def _git_history_available():                                          # SKIP RENDER-NO-GIT precondition
    import os as _os, subprocess as _sp
    _root = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
    try:
        return _sp.run(["git", "-C", _root, "rev-parse", "--verify", "HEAD"],
                       capture_output=True, timeout=10).returncode == 0
    except Exception:
        return False


_GIT_OK = _git_history_available()


# the skip guards the class it was written for (archi :6313 (4)); commit 776fd30f4 had slid the helper in between.
@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: the GRANT boot needs the pinned guest (6.8.0-134) + nested qemu over SSH :2222")
class TestGrantFirstGranted(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.serial, cls.peer_bytes = _boot("granted")

    def test_A1_the_gate_composes_on_the_body_and_records_the_grant(self):
        s = self.serial
        self.assertIn("BODY-HALT", s, "the body must reach BODY-HALT:\n" + s[-1500:])
        self.assertIn("GRANT-COMPOSED", s, "build_full_kernel must compose Awig OS's gate on the body")
        # the grant is on the record, citing NET-LAW-GRANT (the decision, no host fd).
        self.assertRegex(s, r"GRANT-A1-GRANTED granted=True rule=NET-LAW-GRANT",
                         "the record must decide SOCKET-OPEN citing NET-LAW-GRANT:\n" + s[-1500:])

    def test_A1_plant_an_unestablished_opener_operrors_with_no_row(self):
        # the PLANT (can fail): an unestablished opener -> OpError at the gate, NO SOCKET-OPEN row, no socket.
        self.assertIn("GRANT-A1-PLANT-OPERROR plant_ok=True", self.serial,
                      "an unestablished opener must OpError with no g1 row:\n" + self.serial[-1500:])
        # NET-LAW-GRANT renders EACCES from the rule-errno pack (A3's errno, read on the body).
        self.assertIn("GRANT-ERRNO EACCES", self.serial)

    def test_A2_the_granted_decision_hands_to_the_relay_one_real_connection(self):
        s = self.serial
        self.assertIn("GRANT-A2-HANDOFF", s, "a granted decision hands to the relay")
        self.assertRegex(s, r"PYSOCK-CONNECT 0", "the relayed connect completes (0):\n" + s[-1500:])
        self.assertRegex(s, r"PYSOCK-CYCLES 12", "twelve send/recv cycles over the one connection")
        self.assertIn("PYSOCK-DONE", s, "the interpreter closed the connection and continued")
        # the body's relay verdict: the relay ran and a REAL exchange completed (frames both ways + bytes).
        self.assertIn("CHECK SA-CONNECTION: PASS", s)
        self.assertIn("SOCKET-ACT: PASS", s)
        # the peer in the outer guest received REAL bytes over nested SLIRP (peer-witnessed).
        self.assertGreater(self.peer_bytes, 0,
                           "the outer-guest listener received real bytes over the relayed connection")

    def test_A2_awigos_gate_ran_as_content_not_a_stub(self):
        # GRANT-COMPOSED + the grant decision came from build_full_kernel off the record disk (no LOADERROR):
        # the whole gate ran as content, the decision is real, not a fitted reply (L19).
        self.assertNotIn("GRANT-LOADERROR", self.serial, "the on-body gate must not error:\n" + self.serial[-2000:])
        self.assertIn("GRANT-DONE", self.serial)

    def test_A4_act_kinds_stays_twelve_on_the_body(self):
        # A4 on-body witness: the grant program founds nothing — the body's twelve-row digest count is 0x0c.
        self.assertIn("ROWS-COUNT: 0000000c", self.serial, "ACT_KINDS must stay twelve:\n" + self.serial[-1500:])

    def test_maint4_A2_the_worker_module_is_recognised_and_the_seal_is_the_same(self):
        # C9-MAINT-4 A2: booted -initrd sealed.img,worker.img — the worker is recognised BY CONTENT, its line
        # names the ELF bytes after the magic, and the loader's digest is the SAME seal as prover.elf's.
        _assert_worker_loaded(self, self.serial, _built_shas("granted"))

    def test_maint4_A3c_the_worker_module_is_never_the_core_image(self):
        # C9-MAINT-4 A3 (c), the unplanted half: with the worker module present, NO CORE-MODULE line prints.
        self.assertNotIn("CORE-MODULE:", self.serial, "the worker module must never be taken as the core image")


# ═══════════════════════════════════════════════════════════════════════════════════════════════════════
# A3 — the REFUSED boot: a refused grant -> EACCES on the record, NO relay, no socket crossing.
# ═══════════════════════════════════════════════════════════════════════════════════════════════════════
@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: the GRANT boot needs the pinned guest + nested qemu")
class TestGrantFirstRefused(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.serial, cls.peer_bytes = _boot("refused", refused=True)

    def test_A3_a_refused_grant_reaches_no_socket_no_relay_EACCES_on_the_record(self):
        s = self.serial
        self.assertIn("BODY-HALT", s, "the refused body reaches BODY-HALT (a completed run):\n" + s[-1500:])
        self.assertIn("GRANT-COMPOSED", s)
        # the gate raised BEFORE any socket (unestablished opener); the refusal renders EACCES; g1 never lived.
        self.assertRegex(s, r"GRANT-A3-REFUSED raised=True g1-live=False errno=EACCES",
                         "the refused grant must raise with EACCES and no g1 socket:\n" + s[-1500:])
        self.assertIn("GRANT-A3-NO-RELAY", s, "a refused grant drives no relay")
        # the body's grant-first verdict: ZERO relays, ZERO frames -> no socket crossed on the refusal.
        self.assertRegex(s, r"GRANT-REFUSED-RELAYS: 0x0+ FRAMES: 0x0+",
                         "no socket-family shape crossed on a refusal:\n" + s[-1500:])
        self.assertIn("GRANT-REFUSED: PASS", s)
        self.assertEqual(self.peer_bytes, 0, "no connection reached the outer-guest listener on a refusal")


# ═══════════════════════════════════════════════════════════════════════════════════════════════════════
# A2/A3 PLANT — a check that can fail: PLANT_GRANT_BYPASS drives the relay on a refusal -> the verdict reds.
# ═══════════════════════════════════════════════════════════════════════════════════════════════════════
@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: the GRANT boot needs the pinned guest + nested qemu")
class TestGrantFirstBypassPlant(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.serial, cls.peer_bytes = _boot("plant", refused=True, plant="PLANT_GRANT_BYPASS")

    def test_the_plant_drives_the_relay_on_a_refusal_and_the_verdict_reds(self):
        s = self.serial
        self.assertIn("BODY-HALT", s, "even the plant reaches BODY-HALT (a completed run):\n" + s[-1500:])
        # the refusal still happened on the record...
        self.assertRegex(s, r"GRANT-A3-REFUSED raised=True")
        # ...but the plant drove the relay anyway -> a socket crossed on a refusal -> the verdict REDS (L19).
        self.assertGreater(_relays(s), 0, "the plant drove the relay on a refusal:\n" + s[-1500:])
        self.assertIn("GRANT-REFUSED: FAIL", s, "a socket crossing on a refused grant must red the verdict")
        self.assertNotIn("GRANT-REFUSED: PASS", s)


def _relays(serial):
    m = re.search(r"GRANT-REFUSED-RELAYS: 0x([0-9a-f]+)", serial)
    return int(m.group(1), 16) if m else -1


# ═══════════════════════════════════════════════════════════════════════════════════════════════════════
# C9-MAINT-4 — THE WORKER AS A BOOT MODULE (archi :6236 (c); plan C9-MAINT-4-THE-GRANT-WORKER-AS-A-BOOT-MODULE
# re-mint 1). The GRANT image no longer incbins the ~0.9 MB lwIP worker (it crossed the 4 MiB wall); the worker
# rides as worker.img = "GOVWORK1" + the unchanged prover.elf, recognised by content after mods[0], checked
# against the same seal. A2: recognised in either position after mods[0]. A3: the guard can fail, four ways.
# ═══════════════════════════════════════════════════════════════════════════════════════════════════════
_SHAS = {}


def _built_shas(build_tag):
    """sha256 of the build's prover.elf, of worker.img's bytes after the 8-byte magic, the module's leading
    8 bytes, its length, and the seal build.sh printed (= the -DPROVER_IMG_SHA256HEX it embedded)."""
    if build_tag in _SHAS:
        return _SHAS[build_tag]
    out, txt = _build(build_tag)
    r = subprocess.run(_SSH + ["cd %s && sha256sum prover.elf | cut -d' ' -f1; tail -c +9 worker.img | sha256sum "
                               "| cut -d' ' -f1; head -c 8 worker.img; echo; stat -c %%s worker.img" % out],
                       capture_output=True, timeout=60)
    lines = r.stdout.decode(errors="replace").split("\n")
    m = re.search(r"prover image seal sha256 ([0-9a-f]{64})", txt)
    _SHAS[build_tag] = {"prover": lines[0].strip(), "worker_elf": lines[1].strip(), "magic": lines[2],
                        "module_len": int(lines[3].strip() or "0"), "seal": m.group(1) if m else None}
    return _SHAS[build_tag]


def _assert_worker_loaded(tc, s, shas):
    tc.assertIn("BODY-HALT", s, "the body must reach BODY-HALT:\n" + s[-1500:])
    tc.assertEqual(shas["magic"], "GOVWORK1", "worker.img leads with the 8 magic bytes")
    tc.assertEqual(shas["worker_elf"], shas["prover"], "worker.img after the magic IS prover.elf")
    tc.assertEqual(shas["seal"], shas["prover"], "the embedded seal is sha256(prover.elf)")
    m = re.search(r"WORKER-MODULE: len=0x([0-9a-f]+) sha256=([0-9a-f]{64})", s)
    tc.assertTrue(m, "the worker module is recognised by content:\n" + s[-2500:])
    tc.assertEqual(int(m.group(1), 16), shas["module_len"] - 8, "the line's len is the ELF part's")
    tc.assertEqual(m.group(2), shas["prover"], "the line's sha256 is over the ELF bytes after the magic")
    f = re.search(r"FLOOR-IMG-SHA256: ([0-9a-f]{64})", s)
    tc.assertTrue(f, "the loader hashed the worker:\n" + s[-2500:])
    tc.assertEqual(f.group(1), shas["prover"], "FLOOR-IMG-SHA256 equals sha256sum prover.elf (the same seal)")
    tc.assertIn("FLOOR-LOAD: OK", s)
    tc.assertNotIn("EXC: vector", s, "no body fault")


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: the GRANT boot needs the pinned guest + nested qemu")
class TestMaint4WorkerSecondAfterSlotZero(unittest.TestCase):
    """A2 — content, not position: the worker placed SECOND after mods[0] (a tree-magic module first, which
    the body records and never serves on a tree-alone boot) is recognised and the granted run completes."""

    @classmethod
    def setUpClass(cls):
        cls.serial, cls.peer_bytes = _boot("order", build_tag="granted",
                                           initrd=("sealed.img", _magic_file("GOVPROB1"), "worker.img"))

    def test_the_worker_in_the_second_position_after_mods0_loads_and_the_grant_runs(self):
        s = self.serial
        _assert_worker_loaded(self, s, _built_shas("granted"))
        self.assertIn("TREE-MODULE:", s, "the module before the worker was recognised as the tree module")
        self.assertNotIn("CORE-MODULE:", s, "neither the tree nor the worker module is the core image")
        self.assertRegex(s, r"GRANT-A1-GRANTED granted=True rule=NET-LAW-GRANT")
        self.assertIn("GRANT-FIRST:", s)
        self.assertIn("SOCKET-ACT: PASS", s)
        self.assertGreater(self.peer_bytes, 0)


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: the GRANT boot needs the pinned guest + nested qemu")
class TestMaint4GuardTamperedWorker(unittest.TestCase):
    """A3 (a) — one byte of the ELF part of worker.img flipped: the loader refuses on the digest and the GRANT
    verdict is not OK."""

    @classmethod
    def setUpClass(cls):
        out, _ = _build("granted")
        bad = "%s/worker-tampered.img" % _WD
        subprocess.run(_SSH + ["python3 -c \"b=bytearray(open('%s/worker.img','rb').read()); "
                               "b[8+(len(b)-8)//2]^=0xff; open('%s','wb').write(b)\"" % (out, bad)],
                       capture_output=True, timeout=60, check=True)
        cls.serial, _ = _boot("tamper", build_tag="granted", initrd=("sealed.img", bad))

    def test_a_flipped_worker_byte_is_refused_at_load_and_the_verdict_is_not_ok(self):
        s = self.serial
        self.assertIn("WORKER-MODULE:", s, "the tampered module still carries the magic, so it is recognised")
        self.assertIn("FLOOR-LOAD: REFUSED (digest mismatch", s, "the seal refuses the altered bytes:\n" + s[-2000:])
        self.assertNotIn("FLOOR-LOAD: OK", s)
        self.assertIn("SOCKET-ACT: FAIL", s)
        self.assertNotIn("SOCKET-ACT: PASS", s)
        self.assertNotIn("GRANT-FIRST:", s, "no grant-first verdict on a refused worker")
        self.assertIn("BODY-HALT", s)
        self.assertNotIn("EXC: vector", s)


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: the GRANT boot needs the pinned guest + nested qemu")
class TestMaint4GuardNoWorkerModule(unittest.TestCase):
    """A3 (b) — booted with sealed.img only: the refusal names itself and the boot reaches BODY-HALT."""

    @classmethod
    def setUpClass(cls):
        cls.serial, _ = _boot("noworker", build_tag="granted", initrd=("sealed.img",))

    def test_no_worker_module_is_refused_by_name_and_the_boot_halts_cleanly(self):
        s = self.serial
        self.assertIn("NET-WORKER: FAIL (no worker module attached)", s, "the refusal names itself:\n" + s[-2000:])
        self.assertNotIn("WORKER-MODULE:", s)
        self.assertNotIn("FLOOR-LOAD", s)
        self.assertIn("SOCKET-ACT: FAIL", s)
        self.assertIn("BODY-HALT", s, "no hang: the boot reaches BODY-HALT")
        self.assertNotIn("EXC: vector", s, "no fault")


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: the GRANT boot needs the pinned guest + nested qemu")
class TestMaint4PlantWorkerAsCore(unittest.TestCase):
    """A3 (c) PLANT (L19) — PLANT_WORKER_AS_CORE drops the worker from the core rule's skip list, so the worker
    module is taken as the core image and a CORE-MODULE line prints: the check (no CORE-MODULE line) reds. The
    boot is stopped once the scan is past (HEAP: init) and runs on a private copy of the record disk."""

    @classmethod
    def setUpClass(cls):
        cls.serial, _ = _boot("ascore", plant="PLANT_WORKER_AS_CORE", until="HEAP: init", own_disk=True)

    def test_the_plant_takes_the_worker_as_the_core_image(self):
        s = self.serial
        self.assertIn("WORKER-MODULE:", s)
        m = re.search(r"CORE-MODULE: phys=0x[0-9a-f]+ len=0x([0-9a-f]+)", s)
        self.assertTrue(m, "the plant prints a CORE-MODULE line:\n" + s[-2000:])
        self.assertEqual(int(m.group(1), 16), _built_shas("ascore")["module_len"],
                         "the core image taken is the worker module (its whole length)")


_SLOT0_REFUSAL = ("BOOT-REFUSED: MODULE-SLOT-0 (a %s module sits where the sealed image belongs; "
                  "the start is refused before any governed act)")


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: the GRANT boot needs the pinned guest + nested qemu")
class TestMaint4SlotZeroGuard(unittest.TestCase):
    """A3 (d) (archi raise (4), :6289) — the module scan's ONE positional slot, guarded in the GRANT image: a
    module at mods[0] carrying any of the four content magics is refused by name before it is taken as the
    sealed image, and never reaches a FLOOR-LOAD or GRANT line. One boot per magic, each timed."""

    MAGICS = ("GOVWORK1", "GOVGUES1", "GOVPROB1", "GOVSEGM1")

    @classmethod
    def setUpClass(cls):
        cls.serials = {}
        for magic in cls.MAGICS:
            cls.serials[magic], _ = _boot("slot0-" + magic, build_tag="granted",
                                          initrd=(_magic_file(magic), "sealed.img"))

    def test_each_content_magic_at_mods0_is_refused_by_name_before_any_governed_act(self):
        for magic in self.MAGICS:
            s = self.serials[magic]
            with self.subTest(magic=magic):
                self.assertIn(_SLOT0_REFUSAL % magic, s, "slot 0 refused by name:\n" + s[-1500:])
                self.assertIn("BODY-REFUSED-HALT", s)
                self.assertNotIn("MODULE: count=", s, "the module was never taken as the sealed image")
                self.assertNotIn("FLOOR-LOAD", s)
                self.assertNotIn("GRANT-", s)
                self.assertNotIn("BODY-HALT\n", s.replace("BODY-REFUSED-HALT", ""))
                sys.stderr.write("SLOT0 %s elapsed %.1fs\n" % (magic, _ELAPSED.get("slot0-" + magic, -1)))


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: the GRANT boot needs the pinned guest + nested qemu")
class TestMaint4PlantSlotZeroUnguarded(unittest.TestCase):
    """A3 (d) PLANT (L19) — PLANT_SLOT0_UNGUARDED removes the slot-0 guard: the GOVWORK1-first boot is NOT
    refused, the magic module is taken as the sealed image BY POSITION (and sealed.img, carrying no magic, as the
    core), and the boot runs past the scan into GOVERNED ACTS — measured 2026-10-04: it writes the two
    sealed-artifact rows to the record, then the floor refuses the interpreter seal; no FLOOR-LOAD and no GRANT-
    line appears, because the floor checks the sealed image before it loads the worker. The check (the refusal
    line) reds. Private record-disk copy (this boot writes rows)."""

    @classmethod
    def setUpClass(cls):
        cls.serial, _ = _boot("slot0-plant", plant="PLANT_SLOT0_UNGUARDED", own_disk=True,
                              initrd=(_magic_file("GOVWORK1"), "sealed.img"))

    def test_without_the_guard_the_slot_zero_module_is_taken_as_the_sealed_image(self):
        s = self.serial
        self.assertNotIn(_SLOT0_REFUSAL % "GOVWORK1", s, "the plant removed the refusal")
        self.assertNotIn("MODULE-SLOT-0", s)
        self.assertIn("MODULE: count=", s, "the magic module was taken as the sealed image:\n" + s[-2000:])
        self.assertIn("SEALED-ARTIFACT WROTE", s, "a governed act (a record write) ran past the slot:\n" + s[-2000:])
        self.assertIn("SOCKET-ACT-SEAL: REFUSED", s, "the floor then refuses the misplaced sealed image")


# ═══════════════════════════════════════════════════════════════════════════════════════════════════════
# A4 — NOTHING ELSE MOVES (static, off-body; runs everywhere).
# ═══════════════════════════════════════════════════════════════════════════════════════════════════════
class TestA4NothingElseMoves(unittest.TestCase):

    def test_every_grant_change_is_gated_so_a_plain_socket_act_boot_is_unchanged(self):
        with open(os.path.join(BODY, "enclosure.c")) as f:
            enc = f.read()
        with open(os.path.join(BODY, "build.sh")) as f:
            bld = f.read()
        self.assertIn("#if defined(GRANT_FIRST)", enc, "the grant program is GRANT_FIRST-gated")
        self.assertIn("g_grant_script", enc)
        # the grant program and the grant verdict are BOTH under GRANT_FIRST — a non-GRANT build never
        # compiles them (byte-identical plain SOCKET_ACT / single-enclosure boot).
        self.assertIn("defined(GRANT_FIRST) && defined(GRANT_REFUSED)", enc, "the refused verdict is gated")
        self.assertIn("-DGRANT_FIRST", bld, "build.sh adds GRANT_FIRST only for the GRANT boot")



if __name__ == "__main__":
    unittest.main()
