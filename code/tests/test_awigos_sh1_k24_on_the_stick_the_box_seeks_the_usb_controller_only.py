# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary (the box's reach for
# the devices on the PCI bus: on the stick it presents the USB host controller only, and says once that it found an NVM
# Express function it did not present). NON-GOAL: no offensive capability. The host half compiles the body's one unit
# per form with the body's own flags and reads each object's strings; the lab half boots the stick with an NVMe drive
# attached. Validated by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SH1-K24-ON-THE-STICK-THE-BOX-SEEKS-AND-PRESENTS-THE-USB-CONTROLLER-ONLY-V3 (planning/exec/AWIG-SH1-K24-ON-THE-STICK-THE-BOX-SEEKS-AND-PRESENTS-THE-USB-CONTROLLER-ONLY-V3.md).

THE ONE CLAIM: on the stick the box presents the USB host controller only. Where its reach finds an NVM Express function beside it, the stick's build (SHELL_ON_STICK, and
not PLANT_SH1_K24_OFF) leaves that function unseen and says once 'BOX-PCI-SECOND: found, not presented (the stick presents the USB controller only)'; every other build
compiles byte for byte as at the start commit.

  HOST HALF   the one marked block after the reach line; the objects' strings per build form; the objects equal to the start commit's where the part is off; the verdict
              of the lab half over serials of its own making (each check can fail); the sabotage plant (a scratch copy whose stick form is the two-function reach again reds
              the host case).
  LAB HALF    the stick made from the tree, booted with an NVMe drive on the machine's bus 0: the USB controller presented, the line once, no NVMe class line, the shell's first
              screen and the tested act ALLOWED.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
if HERE not in sys.path:
    sys.path.append(HERE)

import pin_family  # noqa: E402
import test_awigos_sh1_s3b_the_shell_as_the_bodys_one_program_on_the_stick as s3b  # noqa: E402  the body's compile flags, forms and stick: imported, never copied

BODY = os.path.join(ROOT, "src", "awigos", "body")
MARK = "sh1_k24"
START = "83587548c"      # the commit the part started from (the last autosync commit before its first edit)
OFF = "-DPLANT_SH1_K24_OFF"
STICK = "-DSHELL_ON_STICK"
LINE = "BOX-PCI-SECOND: found, not presented (the stick presents the USB controller only)"
REACH = "    if (lnx) { pcx_reach(&pre, PCX_CLS_XHCI); pcx_reach(&pre2, PCX_CLS_NVME); }"
BLOCK = ("#if defined(SHELL_ON_STICK) && !defined(PLANT_SH1_K24_OFF)   /* sh1_k24 */\n"
         "    if (pre2.seen) { pre2.seen = 0; serial_puts(\"" + LINE + "\\n\"); }   /* sh1_k24 */\n"
         "#endif   /* sh1_k24 */\n")


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def _bytes(path):
    with open(path, "rb") as f:
        return f.read()


def _cc(tree, form, extra, out):
    """vmx.c of one tree, built with the body's flags from inside the folder (so the object's file symbol is equal in both trees)."""
    flags = [("-I" + tree) if f.startswith("-I") else f for f in s3b._flags()]
    r = subprocess.run(["gcc"] + flags + s3b.FORMS[form] + list(extra) + ["-c", "vmx.c", "-o", out], capture_output=True, cwd=tree, timeout=300)
    return r.returncode, r.stderr.decode()[-800:]


def stick_says_it(tree, tmp):
    """-> True when the stick's object over `tree` holds the line (the check the plant must be able to red)."""
    out = os.path.join(tmp, "chk.o")
    rc, err = _cc(tree, "ledger", (STICK,), out)
    if rc != 0:
        raise AssertionError(err)
    return LINE.encode() in _bytes(out)


# ═══════════════ THE LAB HALF's VERDICT, over a serial's text ═══════════════
def lab_problems(serial):
    """-> the problems of a stick's serial booted with an NVMe drive: the USB controller presented once, the line once, no line of an NVM Express function presented or refused."""
    ls = serial.replace("\r", "").split("\n")
    probs = []
    if ls.count(LINE) != 1:
        probs.append("the line stands %d times, not once" % ls.count(LINE))
    if [ln.startswith("BOX-PCI: host-bridge=") for ln in ls].count(True) != 1:
        probs.append("the USB controller is not presented exactly once")
    if [ln.startswith("BOX-PCI-REGS: when=before-guest") for ln in ls].count(True) != 1:
        probs.append("the registers are not read exactly once before the guest")
    for word in ("class=nvme", "CSTS=", "BOX-PCI: not presented"):
        if any(word in ln for ln in ls):
            probs.append("a line names the NVM Express function: " + word)
    fns = set()
    for ln in ls:
        if ln.startswith("P3M4D-"):
            fns |= set(re.findall(r"\bfn=(\S+)", ln))
    if len(fns) > 1:
        probs.append("the message switch-over names more than the one function: %s" % sorted(fns))
    return probs


BAR = re.compile(r"\bBAR0=0x[0-9a-f]+")


def _bar_unnamed(text):
    """the controller's BAR0 value taken out of every line that names it: the NVMe drive on the bus takes the first 64-bit window, so the controller's own window moves; every other character of each such line stays compared."""
    return BAR.sub("BAR0=0x?", text)


def lab_verdict(serial, sha, ended="marker"):
    """the whole verdict of the lab half over one serial: the part's checks, then SW6-T3's standing verdict over the serial without the part's one line (the span against the host sitting, the stored line, the body's lines against S3B's main boot), then the act ALLOWED on the screen."""
    t3 = _t3()
    probs = lab_problems(serial)
    if probs:
        return probs
    rest = without_the_line(serial)
    probs += t3.boot_problems(_bar_unnamed(rest), t3._host_sitting(), _bar_unnamed(t3._base_serial()), sha, ended=ended)
    act, _end = t3.screen_lines(rest)
    if "ALLOWED" not in act:
        probs.append("the tested act is not ALLOWED on the screen")
    return probs


def without_the_line(serial):
    """the serial with the part's one line taken out (the body's lines before the handover are then S3B's own, which SW6-T3's compare reads); anything but one line is refused."""
    ls = serial.replace("\r", "").split("\n")
    if ls.count(LINE) != 1:
        raise AssertionError("the line stands %d times, not once" % ls.count(LINE))
    ls.remove(LINE)
    return "\n".join(ls)


def nvme_image():
    """a small disk image of the shape of C9-P3m1's own: sector 0 the text AWIG-K24 zero-padded; sector n 'AWIG-K24-SECTOR<nnnn>' zero-padded; no 0x55 0xAA."""
    out = bytearray()
    for n in range(64):
        s = bytearray(512)
        t = b"AWIG-K24" if n == 0 else b"AWIG-K24-SECTOR%04d" % n
        s[:len(t)] = t
        out += s
    return bytes(out)


class TestK24TheBlock(unittest.TestCase):
    def test_the_reach_line_stands_once_unchanged_and_the_block_stands_once_right_after_it(self):
        t = _read(os.path.join(BODY, "vmx.c"))
        self.assertEqual(t.count(REACH), 1)
        at = t.index(REACH)
        rest = t[t.index("\n", at) + 1:]
        self.assertTrue(rest.startswith(BLOCK), "the block follows the reach line at once")
        self.assertEqual(t.count(BLOCK), 1)
        self.assertEqual(len([ln for ln in t.split("\n") if "sh1_k24" in ln]), 3, "the block's three lines carry the mark, and no other line does")
        self.assertEqual(t.count("PLANT_SH1_K24_OFF"), 1)
        self.assertEqual(sum(1 for f in os.listdir(BODY) if f.endswith((".c", ".h", ".sh", ".S")) and re.search(r"sh1_k24\b|SH1_K24", _read(os.path.join(BODY, f)))), 1, "vmx.c alone holds the mark")

    def test_the_family_holds_the_mark_directly_after_sh1_k25_and_the_cut_beside_it_equals_the_start_commits(self):
        self.assertEqual(pin_family.FAMILY[pin_family.FAMILY.index("sh1_k25") + 1], MARK)      # the mark stands in the registry directly after sh1_k25 (a later unit appends after it)
        rel = "src/awigos/body/vmx.c"
        base = pin_family._git_show(ROOT, START, rel)
        if base is None:
            raise unittest.SkipTest("SKIP NO-GIT: the start commit is not in this checkout")
        self.assertEqual(pin_family.beside(_read(os.path.join(ROOT, rel)), MARK), pin_family.beside(base, MARK))
        r = subprocess.run(["git", "-C", ROOT, "diff", "-U0", START, "--", rel], capture_output=True, timeout=60)
        removed = [ln for ln in r.stdout.decode().split("\n") if ln.startswith("-") and not ln.startswith("---")]
        self.assertEqual(removed, [], "the part adds lines only")


class TestK24TheObjects(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not (shutil.which("gcc") and shutil.which("git") and shutil.which("tar")):
            raise unittest.SkipTest("SKIP NO-TOOLS")
        cls.tmp = tempfile.mkdtemp(prefix="k24-obj-")
        cls.then = os.path.join(cls.tmp, "then")
        os.makedirs(cls.then)
        r = subprocess.run("git -C %s archive %s src/awigos/body | tar -x -C %s" % (ROOT, START, cls.then), shell=True, capture_output=True)
        if r.returncode != 0:
            shutil.rmtree(cls.tmp, ignore_errors=True)
            raise unittest.SkipTest("SKIP NO-GIT: the start commit is not in this checkout")
        cls.then = os.path.join(cls.then, "src", "awigos", "body")
        cls.now = os.path.join(cls.tmp, "now")
        shutil.copytree(BODY, cls.now, ignore=shutil.ignore_patterns("__pycache__"))
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def obj(self, tree, form, extra=()):
        type(self).n += 1
        out = os.path.join(self.tmp, "vmx-%d.o" % self.n)
        rc, err = _cc(tree, form, extra, out)
        self.assertEqual(rc, 0, err)
        return _bytes(out)

    def test_the_stick_object_holds_the_line_and_every_other_object_does_not(self):
        for form in s3b.FORMS:
            self.assertIn(LINE.encode(), self.obj(self.now, form, (STICK,)), form)
            for extra in ((), (OFF,), (STICK, OFF)):
                self.assertNotIn(b"BOX-PCI-SECOND", self.obj(self.now, form, extra), "%s %s" % (form, extra))

    def test_without_the_stick_s_define_every_object_equals_the_start_commits(self):
        for form in s3b.FORMS:
            self.assertEqual(self.obj(self.now, form), self.obj(self.then, form), form)
            self.assertEqual(self.obj(self.now, form, (OFF,)), self.obj(self.then, form), form + " with the off word")

    def test_with_the_stick_s_define_and_the_off_word_every_object_equals_the_start_commits_stick_object(self):
        for form in s3b.FORMS:
            self.assertEqual(self.obj(self.now, form, (STICK, OFF)), self.obj(self.then, form, (STICK,)), form)

    def test_the_stick_object_differs_from_the_start_commits(self):
        self.assertNotEqual(self.obj(self.now, "ledger", (STICK,)), self.obj(self.then, "ledger", (STICK,)))

    def test_the_sabotage_plant_the_stick_form_put_back_to_the_two_function_reach_reds_the_host_case(self):
        """in a scratch copy (never the real file): the block taken out, so the stick seeks, and says nothing of, the second function again; the check that the stick says it fails; the real copy passes it."""
        scratch = os.path.join(self.tmp, "plant")
        shutil.copytree(BODY, scratch, ignore=shutil.ignore_patterns("__pycache__"))
        self.assertTrue(stick_says_it(BODY, self.tmp))
        p = os.path.join(scratch, "vmx.c")
        t = _read(p)
        self.assertEqual(t.count(BLOCK), 1)
        with open(p, "w", encoding="utf-8") as f:
            f.write(t.replace(BLOCK, ""))
        self.assertFalse(stick_says_it(scratch, self.tmp), "the plant must red the stick case")
        with open(p, "w", encoding="utf-8") as f:
            f.write(t)
        self.assertTrue(stick_says_it(scratch, self.tmp), "restored, green")


class TestK24TheLabVerdictCanFail(unittest.TestCase):
    OK = "BODY\nBOX-PCI: host-bridge=00:00.0 id=0x1 class=0x2 controller=00:4.0 id=0x3 class=0xc0330 capabilities=hidden\n" + LINE + "\nBOX-PCI-REGS: when=before-guest real-command=0x7 USBCMD=0x0 USBSTS=0x9\nshell\n"

    def test_a_serial_that_says_it_once_with_the_usb_controller_presented_has_no_problem(self):
        self.assertEqual(lab_problems(self.OK), [])

    def test_each_check_reds_a_serial_that_breaks_it(self):
        self.assertNotEqual(lab_problems(self.OK.replace(LINE + "\n", "")), [], "no line")
        self.assertNotEqual(lab_problems(self.OK + LINE + "\n"), [], "the line twice")
        self.assertNotEqual(lab_problems(self.OK.replace("BOX-PCI: host-bridge=", "BOX-PCI: host-bridgx=")), [], "no USB controller presented")
        self.assertNotEqual(lab_problems(self.OK + "BOX-PCI: host-bridge=00:00.0 controller=00:5.0 class=0x10802\n"), [], "a second function presented")
        self.assertNotEqual(lab_problems(self.OK + "BOX-PCI: not presented: x (the answer is all-ones, as before) function=00:5.0 class=0x10802\n"), [])
        self.assertNotEqual(lab_problems(self.OK + "P3M4D-BLOCK: fn=00:5.0 class=nvme\n"), [], "a class=nvme line")
        self.assertNotEqual(lab_problems(self.OK + "P3M4D-W fn=00:04.0 n=1\nP3M4D-W fn=00:05.0 n=1\n"), [], "the switch-over names a second function")
        self.assertEqual(lab_problems(self.OK + "P3M4D-BLOCK: fn=00:04.0 class=xhci has-msi=1\nP3M4D-W fn=00:04.0 n=1\n"), [], "the one function's own lines are no problem")
        self.assertNotEqual(lab_problems(self.OK + "BOX-PCI-REGS: when=before-guest real-command=0x7 CC=0x0 CSTS=0x0\n"), [], "the NVMe registers read")

    def test_the_line_is_taken_out_once_and_only_once(self):
        self.assertEqual(without_the_line(self.OK), self.OK.replace(LINE + "\n", ""))
        for bad in (self.OK.replace(LINE + "\n", ""), self.OK + LINE + "\n"):
            with self.assertRaises(AssertionError):
                without_the_line(bad)

    def test_the_nvme_image_is_the_small_sectored_shape(self):
        img = nvme_image()
        self.assertTrue(img.startswith(b"AWIG-K24\0"))
        self.assertEqual(img[512:512 + 20], b"AWIG-K24-SECTOR0001\0")
        self.assertEqual(img[510:512], b"\0\0")


# ═══════════════ THE LAB HALF ═══════════════
def _guest_window(name):
    def deco(cls):
        @classmethod
        def setUpClass(c):
            sel = os.environ.get("AWIGOS_K24_CLASSES")
            if sel is not None and name not in [x.strip() for x in sel.split(",")]:
                raise unittest.SkipTest("not in this window (AWIGOS_K24_CLASSES)")
            s3b._p2i()._require_guest()
            s3b._mem_wait()
        cls.setUpClass = setUpClass
        return cls
    return deco


def _t3():
    import test_awigos_sw6_t3_the_stick_writes_an_act_and_reads_it_back as m
    return m


@_guest_window("nvme")
class TestK24TheStickWithAnNvmeDrive(unittest.TestCase):
    """A2 (4): the stick made from the tree, booted with an NVMe drive on the machine's bus 0 (no bus word: the default machine's own): the USB controller presented, the line once, no NVMe class line, the shell's first screen and the act ALLOWED."""

    def test_the_stick_presents_the_usb_controller_only(self):
        res = s3b.make_stick("k24")      # the stick over HEAD, as every part's lab boot (the commit carries the part: the part's block is the one this class reads)
        drive = "%s/k24-nv0.img" % s3b.GSCRATCH
        rc, _o, err = s3b.g("mkdir -p %s; cat > %s" % (s3b.GSCRATCH, drive), timeout=120, data=nvme_image())
        self.assertEqual(rc, 0, err)
        saved = (s3b.CTRL, s3b.SENDER_PY)
        s3b.CTRL = saved[0] + " -drive if=none,id=nv0,format=raw,file=%s,readonly=on -device nvme,drive=nv0,serial=k24nv0" % drive
        s3b.SENDER_PY = _t3().SENDER_PY      # SW6-T3's sender: it types the act and the word 'end' (S3B's own types the word alone)
        try:
            b = s3b._boot_stick("%s/probe.img" % res["gdir"], "k24", s3b.BOOT_BASE_S, sender_sock=True)
        finally:
            s3b.CTRL, s3b.SENDER_PY = saved
        self.assertEqual(lab_verdict(b["serial"], s3b._worker_sha(res), b["ended"]), [])


KEPT = os.path.join(ROOT, "planning", "evidence", "AWIG-SH1-K24-ON-THE-STICK-THE-BOX-SEEKS-AND-PRESENTS-THE-USB-CONTROLLER-ONLY-V1", "lab-evid", "serial-k24.txt")      # the lab half's own serial (S3B writes it under AWIGOS_S3B_KEEP and AWIGOS_S3B_EVID)


class TestK24TheKeptLabSerial(unittest.TestCase):
    """the serial the lab half kept (the stick booted with an NVMe drive): the whole verdict passes over it, and each of its checks reds a serial cut from it that breaks the check."""

    @classmethod
    def setUpClass(cls):
        if not os.path.isfile(KEPT):
            raise unittest.SkipTest("SKIP NO-KEPT-SERIAL")
        cls.serial = _read(KEPT).replace("\r", "")
        m = re.search(r"^GUEST-DECLARED: standing sha256=([0-9a-f]+) equal$", cls.serial, re.M)
        cls.sha = m.group(1)      # the worker's digest as the boot's own line declares it (a lab run reads it from the guest's file)

    def test_the_verdict_passes_over_the_kept_serial(self):
        self.assertEqual(lab_verdict(self.serial, self.sha), [])

    def test_each_check_reds_a_kept_serial_cut_to_break_it(self):
        self.assertNotEqual(lab_verdict(self.serial.replace(LINE + "\n", ""), self.sha), [], "no line")
        self.assertNotEqual(lab_verdict(self.serial.replace(LINE + "\n", LINE + "\n" + LINE + "\n"), self.sha), [], "the line twice")
        self.assertNotEqual(lab_verdict(self.serial + "P3M4D-BLOCK: fn=00:05.0 class=nvme\n", self.sha), [], "a class=nvme line")
        self.assertNotEqual(lab_verdict(self.serial.replace("\nALLOWED\n", "\nREFUSED\n"), self.sha), [], "the act not allowed")
        self.assertNotEqual(lab_verdict(self.serial, "0" * 64), [], "a worker digest that is not the declared one")
        self.assertNotEqual(lab_verdict(self.serial.replace("USBSTS=0x0000000000000009", "USBSTS=0x000000000000000a"), self.sha), [], "a register value of the controller's line changed: only the BAR0 value is unnamed")


class TestK24TheSuiteEntry(unittest.TestCase):
    def test_the_module_is_one_line_of_the_census_with_a_read_of_its_own(self):
        import suite_classes
        entry = suite_classes.SUITE_CLASSES["test_awigos_sh1_k24_on_the_stick_the_box_seeks_the_usb_controller_only"]
        self.assertEqual(entry[0], suite_classes.TREE_BOUND)
        self.assertIn(entry[1], _read(os.path.abspath(__file__)), "the binding read is a literal of this file")


if __name__ == "__main__":
    unittest.main()
