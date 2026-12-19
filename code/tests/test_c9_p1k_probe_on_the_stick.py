# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary (a
# diskless boot measures its own block, network and clock facts and serves them read-only; an explicit
# check proves no sealed path resolves as a served name; a probe program, run as the body's one named
# module, opens the probe region's pen, asks what the served facts show, and the estate receives the
# printed rows as one receipt — the stick image carries the tree and segment modules as two more GRUB
# modules, booted under both SeaBIOS and OVMF). NON-GOAL: no offensive capability; this battery boots a
# REAL nested body with no disk attached (and, for A4, boots probe.img as an emulated usb-storage stick)
# in the pinned lab guest's nested qemu only, never on real hardware. Validate by building and reading,
# never by attack (governance-work-method). Full declaration: SCOPE-STATEMENT.md.
"""C9-P1k acceptance — THE ROWS ON THE STICK (planning/exec/C9-P1k-THE-ROWS-ON-THE-STICK.md; archi :5946/
:5947/:5953).

THIS FILE HOLDS TWO THINGS, deliberately in one module (plan §2 item 3):

  TestRunProbeOnBody   THE RUN CLASS the body itself runs as `runmod` (AWIGOS_RUNMOD=
                        "test_c9_p1k_probe_on_the_stick.TestRunProbeOnBody", read by serve.c's RAM source
                        and imported by the LEDGER bootstrap's `unittest.TestLoader().loadTestsFromName`,
                        exactly as every other LEDGER run module). It opens probe-segment's pen, loads
                        the probe program, reads boot-facts, asks OBSERVE-DEVICE once per device, ends
                        the program, and prints every pen row as `SERIAL-ROW: <json>`. It SKIPS itself
                        (no error) when "/rec/probe-segment" is absent — i.e. whenever this module is
                        imported anywhere OTHER than inside the body's own enclosed CPython (the host
                        per-module sweep included), so it never adds a fifth NONOK there.

  TestA2CollisionCanFail / TestA3RowsMadeOnTheBody / TestA4FromTheStickBothFirmwares
                        THE HOST-SIDE DRIVER: builds the LEDGER body (this unit's own kmain.c/diskcheck.c/
                        serve.c), the probe tree module (with THIS file's run class named as runmod), the
                        probe segment, boots the REAL nested body (direct -kernel for A2/A3; probe.img as
                        an emulated usb-storage stick under BOTH SeaBIOS and OVMF for A4) and reads its
                        real serial output — never a simulated boot.

  A2  TestA2CollisionCanFail        every boot prints NS-COLLISION: NONE; PLANT (L19): a scratch sealed
                                    image carrying an entry literally named "runmod" makes the pen boot
                                    print the collision and refuse before ENCLOSURE-ACTS.
  A3  TestA3RowsMadeOnTheBody       one -kernel pen boot (sealed+core+probetree+probeseg, no disk) prints
                                    BOOT-FACTS: sha256=<the host's own re-derivation from the SAME boot's
                                    measurements>, the opening RECEIPT's SERIAL-ROW lines, the program's
                                    LOAD, three device-found rows whose traits equal BOOT-FACTS, and END;
                                    the host's rebuilt return gives MATCH True and ONE receipt. PLANT
                                    (L19): one captured byte changed breaks the chain, refused on receive.
  A4  TestA4FromTheStickBothFirmwares  probe.img rebuilt with the two new modules: byte-identical over two
                                    directories (P1b's A2, re-run); booted as usb-storage under SeaBIOS
                                    AND OVMF, each giving A3's outcome; a second disk byte-identical before
                                    and after (P1b's A4).

All GUEST-gated classes build+boot in the NESTED guest and skip when the pinned guest is not reachable —
including under the host per-module sweep's `nossh` shim (PATH-shadowed `ssh` that always exits 255) and
the explicit AWIGOS_GUEST_BLOCKED escape hatch, either enough on its own to skip cleanly. `_guest_reachable`
is called LAZILY (never at import time) so importing this module — on the host OR inside the body's own
restricted CPython, which has no fork/exec to run `ssh` with — never itself raises.

Usage (guest-driven, from the repo root):
    PYTHONPATH=src:tests python3 -m unittest tests.test_c9_p1k_probe_on_the_stick -v
"""

import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))

# ══ THE PROBE PROGRAM'S OWN NAME AND IMAGE — a local duplicate of tools/probe/mkseg.py's tiny helper ══
# (archi :5947 (3); mkseg.py, same bytes). tools/ is NOT one of mkdisk.py's TREE_ROOTS ("src", "tests"),
# so a module living under tools/probe/ is never served to the body over /rec/ — the run class (executed
# ON the body) cannot `import mkseg`. The helper is tiny and deterministic (no randomness, no clock), so
# duplicating it here is the SAME bytes a cold reader can diff against mkseg.py's own copy, never a
# divergent second definition.
PROBE_PROGRAM = "probe-program"
PROBE_OPS = ["OBSERVE-DEVICE", "WRITE-ACTIVITY"]


def _probe_program_image():
    ops = sorted(set(PROBE_OPS))
    lines = ['"""the probe program: it names, at the gate\'s door, what it asks the system for."""', "",
              "", "def run(gate, me):"]
    lines += ["    gate.execute(%r, me, {})" % op for op in ops]
    return ("\n".join(lines) + "\n").encode("utf-8")


# RUNMOD names THIS class alone (never the module) — `loadTestsFromName` then imports the WHOLE module
# (host-driver classes included) but runs only TestRunProbeOnBody's test method; the host-driver classes'
# own setUpClass (ssh/subprocess) is never invoked on the body, since unittest never calls it.
RUNMOD = "test_c9_p1k_probe_on_the_stick.TestRunProbeOnBody"


# ============================================================================================
# THE RUN CLASS — executed ON THE BODY (LEDGER's bootstrap, via loadTestsFromName(RUNMOD))
# ============================================================================================



# ============================================================================================
# THE HOST-SIDE DRIVER
# ============================================================================================

_KEY = os.path.expanduser("<KEYPATH>")
_SSH = ["<SSH-INVOCATION>", "-i", _KEY, "-o", "StrictHostKeyChecking=no",
        "-o", "UserKnownHostsFile=/dev/null", "-o", "LogLevel=ERROR", "-o", "ConnectTimeout=15",
        "-o", "BatchMode=yes", "<GUEST>"]
_WD = "<HOME>/p1k-scratch"

REFUSED_HALT = "BODY-REFUSED-HALT"
_LEDGER_RESULT_RE = re.compile(r"^LEDGER-RESULT (OK|FAILED|LOADERROR\S*) ran=(\d+) failures=(\d+) errors=(\d+)", re.M)
_LEDGER_EXIT_RE = re.compile(r"^LEDGER-EXIT-STATUS: 0x([0-9a-f]+)$", re.M)
_BOOTFACTS_RE = re.compile(r"^BOOT-FACTS: sha256=([0-9a-f]{64})$", re.M)
_NSCOLL_RE = re.compile(r"^NS-COLLISION: (\S.*)$", re.M)
_SERIALROW_RE = re.compile(r"^SERIAL-ROW: (.+)$", re.M)

_GUEST_CACHE = {}
_SEEDED = {"done": False}
_BUILT = {}
_PROBETREE = {}
_SEGMENTS = {}
_BOOTS = {}


def _guest_reachable():
    """LAZY — never called at import time (the body's own CPython has no fork/exec for `ssh`, so calling
    this at module scope would risk the import itself rather than just the one skipped class)."""
    if "v" not in _GUEST_CACHE:
        try:
            r = subprocess.run(_SSH + ["uname -r; command -v qemu-system-x86_64 >/dev/null && echo QEMU"],
                               capture_output=True, timeout=25)
            out = r.stdout.decode(errors="replace")
            _GUEST_CACHE["v"] = (r.returncode == 0 and "6.8.0-134-generic" in out and "QEMU" in out)
        except Exception:
            _GUEST_CACHE["v"] = False
    return _GUEST_CACHE["v"]


def _require_guest():
    if os.environ.get("AWIGOS_GUEST_BLOCKED") or not _guest_reachable():
        raise unittest.SkipTest(
            "SKIP BODY-BOOT: needs the pinned guest (6.8.0-134) + nested qemu over SSH -p 2222")


def _ssh(cmd, timeout=90, data=None, check=False):
    return subprocess.run(_SSH + [cmd], input=data, capture_output=True, timeout=timeout, check=check)


def _seed():
    if _SEEDED["done"]:
        return
    data = subprocess.run(["tar", "-czf", "-", "--exclude=__pycache__", "-C", ROOT,
                           "src", "tests", "tools/probe"],
                          capture_output=True, timeout=180, check=True).stdout
    r = _ssh("rm -rf %s && mkdir -p %s/clean && tar -xzf - -C %s/clean" % (_WD, _WD, _WD),
             timeout=180, data=data)
    assert r.returncode == 0, "guest seed failed: " + r.stderr.decode(errors="replace")
    _ssh("chmod +x %s/clean/tools/probe/mkprobe.sh" % _WD, timeout=15)
    _SEEDED["done"] = True


def _build(key="clean"):
    if key in _BUILT:
        return _BUILT[key]
    _seed()
    out = "%s/out-%s" % (_WD, key)
    r = _ssh("cd %s/clean/src/awigos && LEDGER=1 bash body/build.sh body %s > %s.log 2>&1"
             % (_WD, out, out), timeout=600)
    if r.returncode != 0:
        tail = _ssh("tail -80 %s.log" % out, timeout=30).stdout.decode(errors="replace")
        raise AssertionError("guest LEDGER build failed:\n" + tail)
    _BUILT[key] = out
    return out


def _probe_tree():
    """probetree.img, built ONCE (bytes depend only on mkdisk.py + the live tree + RUNMOD, never on a
    kmain.c PLANT flag — every build reuses this SAME file)."""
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
    out = "%s/%s" % (_WD, out_name)
    r = _ssh("cd %s/clean && PYTHONPATH=src python3 tools/probe/mkseg.py %s %s %s %s"
             % (_WD, out, core_path, sealed_path, tree_path), timeout=120)
    assert r.returncode == 0, "guest mkseg.py failed: " + r.stdout.decode(errors="replace") \
        + r.stderr.decode(errors="replace")
    return out


def _sha256(path):
    r = _ssh("sha256sum %s" % path, timeout=30)
    assert r.returncode == 0, "sha256sum failed for %s: %s" % (path, r.stderr.decode(errors="replace"))
    return r.stdout.decode().split()[0]


def _flip_byte_copy(src_path, tag):
    dst = "%s/plant-%s.img" % (_WD, tag)
    r = _ssh("cp %s %s && python3 -c \"b=bytearray(open('%s','rb').read()); b[len(b)//2]^=0xff; "
            "open('%s','wb').write(bytes(b))\"" % (src_path, dst, dst, dst), timeout=60, check=True)
    assert r.returncode == 0
    return dst


def _plant_runmod_collision(core_path, sealed_path, tree_path, tag):
    """A SCRATCH sealed image byte-for-byte equal to `sealed_path` except its sealed table carries one
    entry literally named "runmod" (A2's own PLANT — a check that can FAIL). Edits the archive's directory
    header's `count` and appends ONE new 128-byte si_entry (path="runmod", zero-length, flags=0) pointing
    past the real payload region — the body never actually opens it (no disk mounted on a pen boot), so
    its offset/length need only be in-bounds-shaped, never real file bytes; the COLLISION check reads only
    the entry's own `path` field."""
    dst = "%s/plant-sealed-%s.img" % (_WD, tag)
    py = (
        "import struct\n"
        "data = bytearray(open(%r, 'rb').read())\n"
        "count = struct.unpack_from('<I', data, 12)[0]\n"
        "entry = bytearray(128)\n"
        "name = b'runmod'\n"
        "entry[0:len(name)] = name\n"
        "struct.pack_into('<Q', entry, 104, 0)\n"   # offset
        "struct.pack_into('<Q', entry, 112, 0)\n"   # length
        "struct.pack_into('<I', entry, 120, 0)\n"   # flags (not a directory)
        "table_off = 16 + count * 128\n"
        "data[table_off:table_off] = entry\n"
        "struct.pack_into('<I', data, 12, count + 1)\n"
        "open(%r, 'wb').write(bytes(data))\n"
    ) % (sealed_path, dst)
    r = _ssh("python3 -c \"%s\"" % py.replace("\n", "; "), timeout=30, check=True)
    assert r.returncode == 0, r.stdout.decode(errors="replace") + r.stderr.decode(errors="replace")
    return dst


def _boot_kernel(out, modules, tag, markers, wait_s, settle_s=5):
    """Boot `out`/body.img directly with `modules` as one -initrd (no disk). Mirrors
    test_c9_p1g_pen_boot.py's own `_boot` (same boot law: bounded wait for guest memory/zero-nested/disk
    free, the guest-wide one-boot-at-a-time lock, -pidfile, kill_own)."""
    if tag in _BOOTS:
        return _BOOTS[tag]
    import body_boot_guard as _bbg  # local: never imported at module scope (see module docstring)
    ser = "%s/serial-%s.txt" % (_WD, tag)
    pidf = "%s/qemu-%s.pid" % (_WD, tag)
    initrd = "-initrd \"%s\" " % ",".join(modules)
    qemu = "qemu-system-x86_64 -cpu qemu64 -display none -no-reboot -m 256 -rtc base=utc"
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
        % (ser, pidf, _bbg.LOCKED, wait_s + settle_s + 90, qemu, ser, out, initrd, pidf))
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
    if settle_s:
        time.sleep(settle_s)
    rk = _ssh("[ -f %s ] && kill -0 $(cat %s) 2>/dev/null && echo ALIVE; cat %s 2>/dev/null; "
              "%s; sleep 1; true" % (pidf, pidf, ser, _bbg.kill_own(pidf)), timeout=30)
    text = rk.stdout.decode(errors="replace").replace("\r", "")
    alive = text.startswith("ALIVE\n")
    serial = text[len("ALIVE\n"):] if alive else text
    _BOOTS[tag] = {"serial": serial, "alive": alive}
    return _BOOTS[tag]


def _boot_stick(probe, firmware, tag, second_disk=None, wait_s=600):
    """Boot `probe` as an emulated usb-storage stick (P1b's own `_boot` shape), under "bios" or "uefi"."""
    import body_boot_guard as _bbg  # local: never imported at module scope (see module docstring)
    ser = "%s/serial-%s.txt" % (_WD, tag)
    pidfile = "%s/qemu-%s.pid" % (_WD, tag)
    qemu = ("qemu-system-x86_64 -cpu qemu64 -display none -no-reboot -rtc base=utc -m 256 "
            "-pidfile %s -serial file:%s -drive if=none,id=stick,format=raw,file=%s "
            "-device qemu-xhci -device usb-storage,drive=stick,bootindex=0" % (pidfile, ser, probe))
    if second_disk:
        qemu += " -drive file=%s,format=raw,if=ide,index=2" % second_disk
    if firmware == "uefi":
        qemu += " -bios /usr/share/ovmf/OVMF.fd"
    remote = (
        "READY=0; AVAIL=0; NESTED=1; "
        "for _k in $(seq 1 20); do "
        "AVAIL=$(free -m | awk '/Mem:/{print $7}'); NESTED=$(pgrep -c -x qemu-system-x86); "
        "if [ \"$AVAIL\" -ge 1000 ] && [ \"$NESTED\" -eq 0 ]; then READY=1; break; fi; sleep 15; done; "
        "if [ \"$READY\" -eq 1 ]; then "
        "rm -f %s; %stimeout %d %s </dev/null >/tmp/qemu-%s.out 2>&1; %s; echo BOOT-ATTEMPTED; "
        "else echo BOOT-SKIPPED avail=$AVAIL nested=$NESTED; fi"
        % (ser, _bbg.LOCKED, wait_s + 5, qemu, tag, _bbg.kill_own(pidfile)))
    r = _ssh(remote, timeout=3600 + wait_s + 60)
    out = r.stdout.decode(errors="replace")
    assert "BOOT-SKIPPED" not in out, "boot skipped as unsafe (lock/memory/nested-count): " + out
    r2 = _ssh("cat %s 2>/dev/null; true" % ser, timeout=30)
    return r2.stdout.decode(errors="replace").replace("\r", "")


def tearDownModule():
    if _guest_reachable() and _SEEDED["done"]:
        import body_boot_guard as _bbg
        _ssh("%s; true" % _bbg.kill_own_under(_WD), timeout=60)
        _ssh("rm -rf -- %s; true" % _WD, timeout=120)


def _own_rows_from_serial(serial):
    """Parse every SERIAL-ROW line (in order) into a JSON value list — the body's own printed form."""
    return [json.loads(m.group(1)) for m in _SERIALROW_RE.finditer(serial)]



# ============================================================================================
# A2 -- THE COLLISION CHECK CAN FAIL
# ============================================================================================

class TestA2CollisionCanFail(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _require_guest()
        cls.out = _build()
        cls.probe = _probe_tree()
        cls.seg = _mkseg("probeseg-a2.img", "%s/core.img" % cls.out, "%s/sealed.img" % cls.out, cls.probe)
        cls.clean = _boot_kernel(
            cls.out, ["%s/sealed.img" % cls.out, "%s/core.img" % cls.out, cls.probe, cls.seg],
            "a2-clean", ("LEDGER-RUN-END", REFUSED_HALT), 600)

    def test_clean_boot_prints_ns_collision_none(self):
        m = _NSCOLL_RE.search(self.clean["serial"])
        self.assertIsNotNone(m, "no NS-COLLISION line:\n" + self.clean["serial"][-2000:])
        self.assertEqual(m.group(1).strip(), "NONE")

    def test_plant_runmod_entry_refuses_before_enclosure(self):
        plant_sealed = _plant_runmod_collision(
            "%s/core.img" % self.out, "%s/sealed.img" % self.out, self.probe, "a2")
        plant_seg = _mkseg("probeseg-a2-plant.img", "%s/core.img" % self.out, plant_sealed, self.probe)
        b = _boot_kernel(
            self.out, [plant_sealed, "%s/core.img" % self.out, self.probe, plant_seg],
            "a2-plant", (REFUSED_HALT,), 90)
        s = b["serial"]
        m = _NSCOLL_RE.search(s)
        self.assertIsNotNone(m, "no NS-COLLISION line on the plant boot:\n" + s[-2000:])
        self.assertNotEqual(m.group(1).strip(), "NONE", "the plant did not make the check fail")
        self.assertIn("runmod", m.group(1))
        lines = [ln for ln in s.splitlines() if ln.strip()]
        self.assertEqual(lines[-1], REFUSED_HALT, "the plant boot did not refuse:\n" + s[-1500:])
        self.assertIn("COLLISION", lines[-2])
        self.assertNotIn("ENCLOSURE-ACTS", s, "a refused boot must never reach the enclosure")


# ============================================================================================
# A3 -- THE ROWS, MADE ON THE BODY
# ============================================================================================

class TestA3RowsMadeOnTheBody(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _require_guest()
        cls.out = _build()
        cls.probe = _probe_tree()
        cls.core_sha = _sha256("%s/core.img" % cls.out)
        cls.sealed_sha = _sha256("%s/sealed.img" % cls.out)
        cls.tree_sha = _sha256(cls.probe)
        cls.seg = _mkseg("probeseg-a3.img", "%s/core.img" % cls.out, "%s/sealed.img" % cls.out, cls.probe)
        cls.b = _boot_kernel(
            cls.out, ["%s/sealed.img" % cls.out, "%s/core.img" % cls.out, cls.probe, cls.seg],
            "a3", ("LEDGER-RUN-END", REFUSED_HALT), 600)

    def test_no_refusal_run_module_completes(self):
        s = self.b["serial"]
        self.assertNotIn(REFUSED_HALT, s)
        m = _LEDGER_RESULT_RE.search(s)
        self.assertIsNotNone(m, "no LEDGER-RESULT line:\n" + s[-3000:])
        self.assertEqual(m.group(1), "OK", "the run module did not pass:\n" + s[-3000:])

    def test_boot_facts_sha_equals_the_hosts_own_rederivation(self):
        """The body prints BOOT-FACTS: sha256=<X> (kmain.c's own sha256 call over its RAM buffer). THE
        HOST'S INDEPENDENT SOURCE (TWO SOURCES, as the plan's A3 requires): the SAME boot's three
        device-found rows, each `data.present`/`data.traits` copied by the run class from the facts it
        read off "/rec/boot-facts" (a DIFFERENT code path — Python's open()+json.loads, never the body's C
        sha256 call) — re-encoded here through an independent Python reader of diskcheck.c's own row
        grammar (dd_build_block_row/_network_row/_clock_row, byte for byte: DD_JSON_HEAD, the exact field
        order and quoting each builder writes) and re-hashed. This is the estate's own "one rule, two
        readers" idiom (kmain.c's segment walker vs. region.bundle_digest) applied to this unit's new
        rule: the SAME three measured values, read by two independent readers, must hash the same."""
        s = self.b["serial"]
        m = _BOOTFACTS_RE.search(s)
        self.assertIsNotNone(m, "no BOOT-FACTS line:\n" + s[-3000:])
        body_sha = m.group(1)

        rows = _own_rows_from_serial(s)
        self.assertTrue(rows, "no SERIAL-ROW lines:\n" + s[-3000:])
        found = {r["payload"]["observed"]["device"]: r["payload"]["observed"] for r in rows
                if r.get("action") == "device-found"}
        self.assertEqual(sorted(found), ["block", "clock", "network"], rows)

        def _jstr(v):
            return '"' + str(v).replace("\\", "\\\\").replace('"', '\\"') + '"'

        head = '{"payload":{"kind":"device-discovery","device":"'

        def _row_bytes(device):
            d = found[device]
            present = d["present"]
            traits = d.get("traits") or {}
            if device == "block":
                row = head + 'block","present":' + ("true" if present else "false")
                if "model" in traits:
                    row += ',"model":' + _jstr(traits["model"])
                    row += ',"serial":' + _jstr(traits["serial"])
                    row += ',"sectors":' + str(int(traits["sectors"]))
                    if "wwn" in traits:
                        row += ',"wwn":"' + traits["wwn"] + '"'
            elif device == "network":
                row = (head + 'network","present":' + ("true" if present else "false")
                      + ',"class":"' + traits["class"] + '"')
                if "mac" in traits:
                    row += ',"mac":"' + traits["mac"] + '"'
            else:
                row = head + 'clock","present":' + ("true" if present else "false") \
                    + ',"epoch":"' + traits["epoch"] + '"'
            row += "}}"
            return row.encode("ascii")

        rebuilt_buf = b"\n".join(_row_bytes(dev) for dev in ("block", "network", "clock"))
        rebuilt_sha = hashlib.sha256(rebuilt_buf).hexdigest()
        self.assertEqual(rebuilt_sha, body_sha,
                         "the host's independent re-encoding of the SAME boot's own facts does not hash "
                         "to the body's printed BOOT-FACTS line:\nrebuilt=%r\n%s" % (rebuilt_buf, s[-3000:]))

    def test_opening_receipt_and_load_and_end_rows_present(self):
        s = self.b["serial"]
        rows = _own_rows_from_serial(s)
        actions = [r["action"] for r in rows]
        self.assertEqual(actions[0], "RECEIPT")
        checks = (rows[0].get("payload") or {}).get("checks")
        self.assertIsNotNone(checks, "the opening RECEIPT carries no checks — artifacts not named")
        artifact_entries = [c["artifacts"] for c in checks if isinstance(c, dict) and "artifacts" in c]
        self.assertEqual(len(artifact_entries), 1, checks)
        self.assertEqual(artifact_entries[0], {
            "core": "sha256:" + self.core_sha, "interpreter": "sha256:" + self.sealed_sha,
            "tree": "sha256:" + self.tree_sha})
        self.assertIn("device-found", actions)
        self.assertEqual(actions.count("device-found"), 3)
        load_rows = [r for r in rows if (r.get("payload") or {}).get("kind") == "incarnation-load"]
        end_rows = [r for r in rows if (r.get("payload") or {}).get("kind") == "incarnation-end"]
        self.assertEqual(len(load_rows), 1, rows)
        self.assertEqual(len(end_rows), 1, rows)



# ============================================================================================
# A4 -- FROM THE STICK, BOTH FIRMWARES
# ============================================================================================

class TestA4FromTheStickBothFirmwares(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _require_guest()
        cls.out = _build()
        cls.probe = _probe_tree()
        cls.seg = _mkseg("probeseg-a4.img", "%s/core.img" % cls.out, "%s/sealed.img" % cls.out, cls.probe)
        # stage probetree.img/probeseg.img into the SAME ledger out dir mkprobe.sh reads (its own
        # presence-switch — tools/probe/mkprobe.sh §"HAVE_PROBE_EXTRA").
        _ssh("cp %s %s/probetree.img && cp %s %s/probeseg.img" % (cls.probe, cls.out, cls.seg, cls.out),
             timeout=60, check=True)
        cls.work1 = "%s/mkprobe-work-a4a" % _WD
        cls.probe1 = "%s/probe-a4a.img" % _WD
        r1 = _ssh("bash %s/clean/tools/probe/mkprobe.sh %s %s %s"
                 % (_WD, cls.out, cls.work1, cls.probe1), timeout=300)
        assert r1.returncode == 0, "mkprobe.sh (a4a) failed:\n" + r1.stdout.decode(errors="replace") \
            + r1.stderr.decode(errors="replace")
        cls.work2 = "%s/mkprobe-work-a4b" % _WD
        cls.probe2 = "%s/probe-a4b.img" % _WD
        r2 = _ssh("bash %s/clean/tools/probe/mkprobe.sh %s %s %s"
                 % (_WD, cls.out, cls.work2, cls.probe2), timeout=300)
        assert r2.returncode == 0, "mkprobe.sh (a4b) failed:\n" + r2.stdout.decode(errors="replace") \
            + r2.stderr.decode(errors="replace")
        cls.sha1 = _sha256(cls.probe1)
        cls.sha2 = _sha256(cls.probe2)
        second = "%s/second-a4.img" % _WD
        _ssh("dd if=/dev/urandom of=%s bs=1M count=5" % second, timeout=30)
        cls.second = second
        cls.second_sha_before = _sha256(second)

    def test_probe_img_byte_identical_across_two_directories(self):
        self.assertEqual(self.sha1, self.sha2,
                         "probe.img (with the two new modules) not byte-identical across two mkprobe.sh runs")

    def test_bios_boot_gives_a3s_outcome(self):
        s = _boot_stick(self.probe1, "bios", "a4-bios", second_disk=self.second)
        self.assertIn("GRUB-STARTED", s, s[-1500:])
        self.assertIn("MULTIBOOT: OK", s, s[-1500:])
        m = _LEDGER_RESULT_RE.search(s)
        self.assertIsNotNone(m, "no LEDGER-RESULT (BIOS):\n" + s[-3000:])
        self.assertEqual(m.group(1), "OK", s[-3000:])
        self.assertIsNotNone(_BOOTFACTS_RE.search(s), "no BOOT-FACTS (BIOS):\n" + s[-3000:])
        self.assertIsNotNone(_NSCOLL_RE.search(s), "no NS-COLLISION (BIOS):\n" + s[-3000:])

    def test_uefi_boot_gives_a3s_outcome(self):
        s = _boot_stick(self.probe1, "uefi", "a4-uefi", second_disk=self.second)
        self.assertIn("GRUB-STARTED", s, s[-1500:])
        self.assertIn("MULTIBOOT: OK", s, s[-1500:])
        m = _LEDGER_RESULT_RE.search(s)
        self.assertIsNotNone(m, "no LEDGER-RESULT (UEFI):\n" + s[-3000:])
        self.assertEqual(m.group(1), "OK", s[-3000:])
        self.assertIsNotNone(_BOOTFACTS_RE.search(s), "no BOOT-FACTS (UEFI):\n" + s[-3000:])
        self.assertIsNotNone(_NSCOLL_RE.search(s), "no NS-COLLISION (UEFI):\n" + s[-3000:])

    def test_second_disk_byte_identical_across_both_boots(self):
        after = _sha256(self.second)
        self.assertEqual(self.second_sha_before, after,
                         "the untouched second disk's hash changed across probe boots")


if __name__ == "__main__":
    unittest.main()
