# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture and hardware
# virtualisation vocabulary as in the Qubes/Xen/seL4 literature (a CPU feature bit read by CPUID, a
# model-specific register read at ring 0, a lab guest's CPU model chosen on its launch line). NON-GOAL: no
# offensive capability — this DRIVES the acceptance of C9 P3b (the body READS two machine facts and prints
# them; it enters no virtualisation mode). Built and booted in the lab guest's nested qemu only, never on
# real hardware, never a host kernel load. Full declaration: SCOPE-STATEMENT.md.
"""C9-P3b-THE-BODY-SEES-VMX (planning/exec/C9-P3b-THE-BODY-SEES-VMX.md, archi :6032 form (b)).

A1  THE LAB OFFERS VMX: the canonical launch line carries `-cpu host` (memory 4096 and smp 2 unchanged),
    the installed copy is byte-identical, and inside the guest /proc/cpuinfo carries vmx, /dev/kvm exists,
    kvm_intel nested reads Y, the kernel is 6.8.0-134-generic.
A2  THE BODY SEES VMX, TWO SOURCES AND A CASE THAT READS 0: ONE body image, booted nested twice —
      KVM  `-enable-kvm -cpu qemu64,+vmx,-svm,enforce` -> `VMX: cpuid=1 featctl=0x<16 hex>` (RE-MINT 1:
           qemu64 carries AMD svm, which an Intel host cannot offer; `-svm` removes it, measured :6040)
      TCG  `-cpu qemu64` (unchanged from today)   -> `VMX: cpuid=0 featctl=none`
    The check compares the PRINTED bit with the QEMU LINE (+vmx present or not), never with itself.
    PLANT (L19): a PLANT_VMX_CONSTANT build prints cpuid=1 without executing CPUID; its TCG boot reds.

/dev/kvm in the guest is root:kvm 0660 and the ssh user is not in the kvm group, so the KVM boot alone
runs its qemu under `sudo -n` (no persistent guest change; the TCG boots stay unprivileged). Every boot
is one nested boot under the shared lock (body_boot_guard.LOCKED), its own pidfile, guest memory checked
first (the host-memory cap law: never stacked).
"""
import hashlib
import os
import re
import subprocess
import sys
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
SRC = os.path.join(ROOT, "src")
LAB = os.path.join(ROOT, "planning", "vm", "lab")
M3_BOOT = os.path.join(LAB, "m3-boot.sh")
M3_BOOT_PRE_EDIT_SHA = "5c97f495077a112bc9108a2a167d764b038dfaceaf7dfff72b633c482ab5c506"   # the revert target
GUEST_KERNEL = "6.8.0-134-generic"

_KEY = "<HOME><KEYPATH>"
_SSH = ["<SSH-INVOCATION>", "-i", _KEY, "-o", "StrictHostKeyChecking=no", "-o", "UserKnownHostsFile=/dev/null",
        "-o", "LogLevel=ERROR", "-o", "ConnectTimeout=8", "-o", "BatchMode=yes", "<GUEST>"]
_WD = "/tmp/c9p3b-accept"
if HERE not in sys.path:
    sys.path.append(HERE)
import body_boot_guard as _bbg  # noqa: E402  one body boot at a time; cleanup stops only its own

_TAIL = "-serial stdio -display none -no-reboot -m 256 -rtc base=utc"
QEMU_KVM = "qemu-system-x86_64 -enable-kvm -cpu qemu64,+vmx,-svm,enforce " + _TAIL   # RE-MINT 1 (:6040)
QEMU_TCG = "qemu-system-x86_64 -cpu qemu64 " + _TAIL
M3_PRE_EDIT_SHA256 = "5c97f495077a112bc9108a2a167d764b038dfaceaf7dfff72b633c482ab5c506"   # A4
MIN_AVAIL_MIB = 700          # one nested boot (-m 256) plus headroom; below this the boot WAITS (stop f)

VMX_RE = re.compile(r"^VMX: cpuid=([01]) featctl=(0x[0-9a-f]{16}|none)$", re.M)

_GDB_BASE = 6000 + (os.getpid() % 1500)
_boot_n = [0]


def _next_gdb_port():
    p = _GDB_BASE + (_boot_n[0] % 1400)
    _boot_n[0] += 1
    return p


# ── the checkers (pure: they read text, so each can be planted) ─────────────────────────────────────
def lab_line_verdict(script_text):
    """A1 host half: the qemu launch line carries -cpu host with -m 4096 -smp 2 unchanged."""
    line = next((ln for ln in script_text.splitlines() if ln.startswith("qemu-system-x86_64")), "")
    return ("-enable-kvm" in line and " -cpu host " in line + " " and "-m 4096" in line and "-smp 2" in line)


def guest_vmx_verdict(four_lines):
    """A1 guest half over the four lines: vmx count >= 1, /dev/kvm a char device, nested Y, the pinned kernel.
    Returns (ok, reasons)."""
    ln = four_lines.strip().splitlines()
    why = []
    if len(ln) != 4:
        return False, ["expected four lines, got %d" % len(ln)]
    if not (ln[0].strip().isdigit() and int(ln[0]) >= 1):
        why.append("vmx count %r" % ln[0])
    if not (ln[1].startswith("c") and "/dev/kvm" in ln[1]):
        why.append("/dev/kvm %r" % ln[1])
    if ln[2].strip() != "Y":
        why.append("nested %r" % ln[2])
    if ln[3].strip() != GUEST_KERNEL:
        why.append("kernel %r" % ln[3])
    return (not why), why


def vmx_verdict(serial, qemu_line):
    """A2's check: the body's VMX line exists exactly once, directly after LONGMODE, is internally consistent
    (cpuid=1 <-> a featctl hex; cpuid=0 <-> none), and its bit EQUALS what the qemu line offers (+vmx).
    Returns (ok, cpuid_or_None, featctl_or_None, reason)."""
    found = VMX_RE.findall(serial)
    if len(found) != 1:
        return False, None, None, "VMX line count %d" % len(found)
    cpuid, featctl = int(found[0][0]), found[0][1]
    lines = serial.splitlines()
    i = next((k for k, s in enumerate(lines) if s.startswith("VMX: ")), -1)
    if i < 1 or not lines[i - 1].startswith("LONGMODE: "):
        return False, cpuid, featctl, "VMX line does not follow LONGMODE"
    if (cpuid == 1) != (featctl != "none"):
        return False, cpuid, featctl, "cpuid/featctl inconsistent"
    offered = 1 if "+vmx" in qemu_line else 0
    if cpuid != offered:
        return False, cpuid, featctl, "printed cpuid=%d but the qemu line offers %d" % (cpuid, offered)
    return True, cpuid, featctl, "ok"


def decode_featctl(featctl):
    v = int(featctl, 16)
    return {"lock(bit0)": v & 1, "vmx_in_smx(bit1)": (v >> 1) & 1, "vmx_outside_smx(bit2)": (v >> 2) & 1}


# ── the nested-guest bridge ─────────────────────────────────────────────────────────────────────────
def _guest_reachable():
    try:
        r = subprocess.run(_SSH + ["uname -r; command -v qemu-system-x86_64 >/dev/null && echo QEMU"],
                           capture_output=True, timeout=20)
    except Exception:
        return False
    out = r.stdout.decode(errors="replace")
    return r.returncode == 0 and GUEST_KERNEL in out and "QEMU" in out


GUEST = _guest_reachable()
_SEEDED = {"done": False}
_BUILT = {}
_SERIAL = {}


def _seed_guest():
    if _SEEDED["done"]:
        return
    tar = subprocess.run(["tar", "-czf", "-", "-C", SRC, "awigos/body"], capture_output=True, timeout=60)
    subprocess.run(_SSH + ["rm -rf %s && mkdir -p %s/src && tar -xzf - -C %s/src" % (_WD, _WD, _WD)],
                   input=tar.stdout, capture_output=True, timeout=60, check=True)
    _SEEDED["done"] = True


def _guest_build(fault=""):
    if fault in _BUILT:
        return _BUILT[fault]
    _seed_guest()
    out = _WD + "/out" + (("-" + fault) if fault else "")
    b = subprocess.run(_SSH + ["cd %s/src/awigos && bash body/build.sh body %s %s" % (_WD, out, fault)],
                       capture_output=True, timeout=240)
    if b.returncode != 0:
        raise AssertionError("guest build failed: " + b.stderr.decode(errors="replace")[-1500:])
    _BUILT[fault] = out
    return out


def _await_memory(polls=40, step_s=15):
    """free -h checked FIRST; a short guest WAITS (stop f), it never stacks a boot. Bounded by POLLS (not wall
    time) so a stubbed runner cannot spin it."""
    for _ in range(polls):
        r = subprocess.run(_SSH + ["awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo"],
                           capture_output=True, timeout=20)
        try:
            avail = int(r.stdout.decode().strip())
        except ValueError:
            avail = 0
        if avail >= MIN_AVAIL_MIB:
            return avail
        time.sleep(step_s)
    raise AssertionError("guest MemAvailable %d MiB < %d after %d polls" % (avail, MIN_AVAIL_MIB, polls))


def _guest_boot(outdir, kvm=False, timeout_s=16):
    """Memory first, then one nested boot."""
    _await_memory()
    return _nested_boot(outdir, kvm, timeout_s)


def _nested_boot(outdir, kvm=False, timeout_s=16):
    """One nested -kernel body boot under the shared lock, its own pidfile; returns (serial, qemu_stderr)."""
    qemu = QEMU_KVM if kvm else QEMU_TCG
    pf = "%s/qemu%s.pid" % (outdir, "-kvm" if kvm else "")
    err = "%s/qemu%s.err" % (outdir, "-kvm" if kvm else "")
    priv = "sudo -n " if kvm else ""
    boot = subprocess.run(
        _SSH + [_bbg.LOCKED + "%stimeout --signal=KILL %d %s -gdb tcp::%d -kernel %s/body.img -pidfile %s "
                "</dev/null 2>%s; %s"
                % (priv, timeout_s, qemu, _next_gdb_port(), outdir, pf, err, _bbg.kill_own(pf))],
        capture_output=True, timeout=timeout_s + 20 + _bbg.LOCK_WAIT_S)
    e = subprocess.run(_SSH + ["cat %s 2>/dev/null; rm -f %s" % (err, err)], capture_output=True, timeout=20)
    return boot.stdout.decode(errors="replace").replace("\r", ""), e.stdout.decode(errors="replace")


def _serial(fault="", kvm=False):
    key = (fault, kvm)
    if key not in _SERIAL:
        _SERIAL[key] = _guest_boot(_guest_build(fault), kvm=kvm)
    return _SERIAL[key]


def tearDownModule():
    """Leave the guest as found: no nested boot of this module survives; its own scratch removed."""
    if GUEST:
        subprocess.run(_SSH + [_bbg.kill_own_under(_WD)], capture_output=True, timeout=20)
        subprocess.run(_SSH + [_bbg.remove_own(_WD)], capture_output=True, timeout=120)


# ── A1 ──────────────────────────────────────────────────────────────────────────────────────────────
class TestA1TheLabLaunchLine(unittest.TestCase):
    def test_the_canonical_launch_line_carries_cpu_host_and_nothing_else_moved(self):
        with open(M3_BOOT) as f:
            text = f.read()
        self.assertTrue(lab_line_verdict(text), "m3-boot.sh's qemu line lacks -cpu host or moved -m/-smp")
        self.assertIn(":6032", text, "the provenance line cites archi :6032")

    def test_the_line_check_reds_the_pre_edit_line_and_a_moved_memory(self):
        # PLANT (L19): today's pre-edit line (no -cpu) and a line whose memory moved must both red
        self.assertFalse(lab_line_verdict("qemu-system-x86_64 -enable-kvm -m 4096 -smp 2 \\\n"))
        self.assertFalse(lab_line_verdict("qemu-system-x86_64 -enable-kvm -cpu host -m 8192 -smp 2 \\\n"))
        self.assertTrue(lab_line_verdict("qemu-system-x86_64 -enable-kvm -cpu host -m 4096 -smp 2 \\\n"))

    def test_the_revert_restores_the_pre_edit_bytes(self):
        # A4 (L19-shaped): dropping the one provenance line and "-cpu host " must give back the pre-edit script
        # byte for byte (sha 5c97f495...), so the change is exactly one line plus its comment and nothing else moved.
        with open(M3_BOOT) as f:
            text = f.read()
        kept = [ln for ln in text.splitlines(True) if not ln.startswith("# C9-P3b (archi :6032")]
        reverted = "".join(kept).replace("-enable-kvm -cpu host -m 4096", "-enable-kvm -m 4096", 1)
        self.assertEqual(hashlib.sha256(reverted.encode()).hexdigest(), M3_PRE_EDIT_SHA256)
        self.assertNotEqual(hashlib.sha256(text.encode()).hexdigest(), M3_PRE_EDIT_SHA256)

    def test_the_guest_check_reds_each_missing_fact(self):
        good = "4\ncrw-rw---- 1 root kvm 10, 232 Oct  2 04:06 /dev/kvm\nY\n%s\n" % GUEST_KERNEL
        self.assertEqual(guest_vmx_verdict(good), (True, []))
        for planted in ("0\n" + good.split("\n", 1)[1],
                        good.replace("crw-rw----", "ls: cannot access '/dev/kvm'", 1),
                        good.replace("\nY\n", "\nN\n"),
                        good.replace(GUEST_KERNEL, "6.8.0-1-generic")):
            self.assertFalse(guest_vmx_verdict(planted)[0], planted)


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: A1 needs the pinned guest (6.8.0-134) over SSH -p 2222")
class TestA1TheGuestOffersVmx(unittest.TestCase):
    def test_the_installed_launch_script_is_the_reviewed_one(self):
        with open(M3_BOOT, "rb") as f:
            repo = f.read()
        with open(os.path.expanduser("~/gov-lab/m3-boot.sh"), "rb") as f:
            installed = f.read()
        self.assertEqual(repo, installed, "install.sh not run: the lab runs a copy that was not reviewed")

    def test_vmx_kvm_nested_and_the_pinned_kernel_inside_the_guest(self):
        r = subprocess.run(_SSH + ["grep -c -w vmx /proc/cpuinfo; ls -l /dev/kvm 2>&1; "
                                   "cat /sys/module/kvm_intel/parameters/nested 2>&1; uname -r"],
                           capture_output=True, timeout=30)
        four = r.stdout.decode(errors="replace")
        print("\nA1 guest four lines:\n" + four.rstrip())
        ok, why = guest_vmx_verdict(four)
        self.assertTrue(ok, "the lab does not offer VMX: %s" % why)


# ── A2 ──────────────────────────────────────────────────────────────────────────────────────────────
class TestA2TheCheckCanFail(unittest.TestCase):
    """The comparison is against the QEMU LINE, so each of these must red on text alone."""
    S1 = "MULTIBOOT: OK\nLONGMODE: OK (EFER.LMA=1, ptr=0x00000008)\nVMX: cpuid=1 featctl=0x0000000000000005\nPMM: x\n"
    S0 = "MULTIBOOT: OK\nLONGMODE: OK (EFER.LMA=1, ptr=0x00000008)\nVMX: cpuid=0 featctl=none\nPMM: x\n"

    def test_green_when_the_bit_matches_the_line(self):
        self.assertTrue(vmx_verdict(self.S1, QEMU_KVM)[0])
        self.assertTrue(vmx_verdict(self.S0, QEMU_TCG)[0])

    def test_red_on_mismatch_absence_inconsistency_and_misplacement(self):
        self.assertFalse(vmx_verdict(self.S1, QEMU_TCG)[0])      # a constant 1 on a line without +vmx
        self.assertFalse(vmx_verdict(self.S0, QEMU_KVM)[0])      # a 0 on a line offering +vmx
        self.assertFalse(vmx_verdict(self.S0.replace("VMX: cpuid=0 featctl=none\n", ""), QEMU_TCG)[0])
        self.assertFalse(vmx_verdict(self.S0.replace("featctl=none", "featctl=0x0000000000000000"), QEMU_TCG)[0])
        moved = "VMX: cpuid=0 featctl=none\nMULTIBOOT: OK\nLONGMODE: OK\n"
        self.assertFalse(vmx_verdict(moved, QEMU_TCG)[0])

    def test_the_kvm_line_is_the_re_minted_one(self):
        # RE-MINT 1 regression (stop (c) of the first run, :6040): qemu REFUSED `qemu64,+vmx,enforce` for the AMD
        # svm bit qemu64 carries, not for vmx. The KVM line must drop svm, keep enforce, offer vmx, and stay qemu64.
        cpu = QEMU_KVM.split(" -cpu ", 1)[1].split(" ", 1)[0]
        self.assertEqual(cpu, "qemu64,+vmx,-svm,enforce")
        self.assertIn("-enable-kvm", QEMU_KVM)
        self.assertNotIn("+vmx", QEMU_TCG)
        self.assertNotIn("-enable-kvm", QEMU_TCG)

    def test_featctl_decodes_its_named_bits(self):
        self.assertEqual(decode_featctl("0x0000000000000005"),
                         {"lock(bit0)": 1, "vmx_in_smx(bit1)": 0, "vmx_outside_smx(bit2)": 1})


@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: A2 needs the pinned guest (6.8.0-134) + nested qemu over SSH -p 2222")
class TestA2TheBodySeesVmx(unittest.TestCase):
    def test_kvm_line_offers_vmx_and_the_body_reads_cpuid_1_with_featctl(self):
        serial, err = _serial("", kvm=True)
        ok, cpuid, featctl, why = vmx_verdict(serial, QEMU_KVM)
        print("\nA2 KVM qemu line: %s\nA2 KVM serial: %s\nA2 KVM qemu stderr: %r"
              % (QEMU_KVM, [m.group(0) for m in VMX_RE.finditer(serial)],
                 err.strip()[:300]))
        self.assertTrue(ok, "KVM boot: %s\n%s\n%s" % (why, err[-600:], serial[-1200:]))
        self.assertEqual(cpuid, 1)
        print("A2 featctl decoded: %s" % decode_featctl(featctl))

    def test_tcg_line_unchanged_and_the_same_image_reads_cpuid_0(self):
        serial, err = _serial("", kvm=False)
        ok, cpuid, featctl, why = vmx_verdict(serial, QEMU_TCG)
        print("\nA2 TCG qemu line: %s\nA2 TCG serial: %s"
              % (QEMU_TCG, [m.group(0) for m in VMX_RE.finditer(serial)]))
        self.assertTrue(ok, "TCG boot: %s\n%s" % (why, serial[-1200:]))
        self.assertEqual((cpuid, featctl), (0, "none"))
        self.assertIn("LONGMODE: OK", serial)

    def test_the_planted_constant_reds_on_its_tcg_boot(self):
        serial, err = _serial("PLANT_VMX_CONSTANT", kvm=False)
        ok, cpuid, featctl, why = vmx_verdict(serial, QEMU_TCG)
        print("\nA2 PLANT TCG serial: %s -> %s"
              % ([m.group(0) for m in VMX_RE.finditer(serial)], why))
        self.assertFalse(ok, "the planted constant was not caught:\n" + serial[-1200:])
        self.assertEqual(cpuid, 1, "the plant must PRINT cpuid=1 (caught by the comparison, not by absence)")


if __name__ == "__main__":
    unittest.main()
