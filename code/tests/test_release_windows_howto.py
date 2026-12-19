# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (a release pack folder, its packed image, a hash, a text written from the folder's files).
# NON-GOAL: no offensive capability. Validate by reading and by running. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SH1-K19 acceptance, host only: tools/release/windows_howto.py writes a Windows text whose every
figure is read from the pack folder's own files.

  T1  on a scratch pack the text holds the image name, size, both hashes and the commit, as computed here.
  T2  a differing hash, size or commit: the script refuses and writes nothing into the folder.
  T3  the script holds no 64-hex literal and no size literal.
  T4  SHA256SUMS gains one line, the others kept byte for byte; the text says no seat tested Windows.
  T5  PLANT: a scratch copy of the script with the packed-file hash check made to pass lets a differing
      SHA256SUMS through (so T2 can fail); the real script refuses.
"""
import hashlib
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
SCRIPT = os.path.join(ROOT, "tools", "release", "windows_howto.py")
COMMIT = hashlib.sha256(b"k20-test-commit").hexdigest()[:40]
IMG = "awig-os-stick-test.img"


def _load(path, name="windows_howto_under_test"):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _sha(b):
    return hashlib.sha256(b).hexdigest()


READY = ("a) In the firmware setup, turn Secure Boot OFF. The image is unsigned.",
         "b) In the firmware setup, turn the processor's virtualization ON. The road runs by Intel VT-x.",
         "c) Put the USB keyboard in BEFORE you power on. The worker waits with no limit of time.",
         "SHOWN ON ONE REAL LAPTOP, with an Intel processor. NOT SHOWN on other computers.")


TOUCH = ("WHAT THE STICK TOUCHES ON YOUR COMPUTER: by its build the C part reads and writes no disk; "
         "the rows you make are gone when the power goes off.")


def make_pack(d, commit=COMMIT, size_in_howto=None, sums_xz_hash=None, commit_clean=None, drop=None):
    data = os.urandom(5000) + b"\0" * 3000
    with open(os.path.join(d, IMG), "wb") as f:
        f.write(data)
    subprocess.run(["xz", "-k", "-f", os.path.join(d, IMG)], check=True)
    xzb = open(os.path.join(d, IMG + ".xz"), "rb").read()
    os.remove(os.path.join(d, IMG))
    n = len(data) if size_in_howto is None else size_in_howto
    with open(os.path.join(d, "HOW-TO.txt"), "w") as f:
        f.write("Title\nImage: %s, {:,} bytes, built from commit %s.\n".format(n) % (IMG, commit))
        f.write("The act is typed in CAPITAL LETTERS: DO-IT ONE TWO\n")
        f.write("".join(l + "\n" for l in READY if l != drop))
        if drop != TOUCH:
            f.write(TOUCH + "\n")
    cc = commit if commit_clean is None else commit_clean
    with open(os.path.join(d, "clean-rebuild-output.txt"), "w") as f:
        f.write("MAKE-STICK: commit=%s guest-dir=/x\nmore\nCOMMIT: %s\n" % (cc, cc))
    with open(os.path.join(d, "boot-answers.txt"), "w") as f:
        f.write("# head\n\n=== THE FIRST SCREEN (x) ===\n\nLine one.\nTry: ?\n\n=== TYPED LINE 1: ? ===\n> ?\n"
                "ALLOWED\n  stored:  w1-2.rows, 2 rows, read back equal\nThis shell runs from its source files and carries no stamp of a made image.\n")
    with open(os.path.join(d, "write-stick.sh"), "w") as f:
        f.write("x\n")
    lines = ["%s  %s\n" % (sums_xz_hash or _sha(xzb), IMG + ".xz"),
             "%s  %s\n" % (_sha(open(os.path.join(d, "write-stick.sh"), "rb").read()), "write-stick.sh"),
             "%s  %s\n" % (_sha(data), IMG)]
    with open(os.path.join(d, "SHA256SUMS"), "w") as f:
        f.write("".join(lines))
    return data


DIRECT = "On a computer with more than 1 GB of memory one line says DIRECTMAP: FAIL. The start goes on."
SCREEN = ("Line one of the screen.", "Try: ?", "started in 9.9 s")


def make_pack_b(d, stamp=COMMIT, with_serial=True, **kw):
    """FORM B: boot-answers.txt as a lab-reads module writes it (no first-screen block); the serial in lab-records."""
    make_pack(d, **kw)
    with open(os.path.join(d, "HOW-TO.txt"), "a") as f:
        f.write(DIRECT + "\n")
    with open(os.path.join(d, "boot-answers.txt"), "w") as f:
        f.write("# head\n\n=== TYPED LINE 1: ? ===\n> ?\nthe axis operation\ntime: 0.1 s\n\n"
                "=== TYPED LINE 2: x ===\n> x\nno\n\n"
                "=== TYPED LINE 3: DO-IT ONE TWO ===\n> DO-IT ONE TWO\nALLOWED\n  cite:   L1\n"
                "  stored:  w1-2.rows, 2 rows, read back equal\n\n"
                "=== TYPED LINE 7: about ===\n> about\nThis is the part.\n"
                "  stamp, the commit of the source:  %s\ntime: 0.5 s\n" % stamp)
    if with_serial:
        os.makedirs(os.path.join(d, "lab-records", "boot-2"))
        with open(os.path.join(d, "lab-records", "boot-2", "serial-boot-full.txt"), "w") as f:
            f.write("# ended=marker\nFLOOR3C-HANDOVER: entry=0x1\n" + "\n".join(SCREEN[:2]) + "\n\n" + SCREEN[2]
                    + "\n> ?\nthe axis operation\n")
    sp = os.path.join(d, "SHA256SUMS")
    return sp


def snapshot(d):
    out = {}
    for root, _dirs, names in os.walk(d):
        for n in sorted(names):
            p = os.path.join(root, n)
            out[os.path.relpath(p, d)] = open(p, "rb").read()
    return out


class T(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="k19-test-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.mod = _load(SCRIPT)

    def run_main(self, mod, pack):
        err = sys.stderr
        sys.stderr = open(os.devnull, "w")
        out = sys.stdout
        sys.stdout = open(os.devnull, "w")
        try:
            return mod.main(["x", pack])
        finally:
            sys.stderr.close(); sys.stdout.close()
            sys.stderr = err; sys.stdout = out

    def test_t1_t4_text_and_sums(self):
        data = make_pack(self.tmp)
        before = open(os.path.join(self.tmp, "SHA256SUMS"), "rb").read()
        xzh = _sha(open(os.path.join(self.tmp, IMG + ".xz"), "rb").read())
        self.assertEqual(self.run_main(self.mod, self.tmp), 0)
        text = open(os.path.join(self.tmp, "WINDOWS-HOW-TO.txt")).read()
        for want in (IMG, IMG + ".xz", "{:,} bytes".format(len(data)), _sha(data), xzh, COMMIT):
            self.assertIn(want, text)
        self.assertIn("DO-IT ONE TWO", text)
        self.assertIn("NO SEAT HAS TESTED WRITING THIS IMAGE FROM WINDOWS", text)
        self.assertEqual(text.count(_sha(data)), 1)
        after = open(os.path.join(self.tmp, "SHA256SUMS"), "rb").read()
        self.assertTrue(after.startswith(before))
        self.assertEqual(after[len(before):].decode(),
                         "%s  WINDOWS-HOW-TO.txt\n" % _sha(text.encode()))
        self.assertFalse(any(n.endswith(".new") for n in os.listdir(self.tmp)))

    def refuses(self, **kw):
        make_pack(self.tmp, **kw)
        snap = snapshot(self.tmp)
        self.assertEqual(self.run_main(self.mod, self.tmp), 1)
        self.assertEqual(snapshot(self.tmp), snap)

    def test_t2_differing_hash(self):
        self.refuses(sums_xz_hash="0" * 64)

    def test_t2_differing_size(self):
        self.refuses(size_in_howto=1234)

    def test_t2_differing_commit(self):
        self.refuses(commit_clean="b" * 40)

    def test_t6_the_three_readiness_sentences_and_the_fact_are_in_the_text(self):
        make_pack(self.tmp)
        self.assertEqual(self.run_main(self.mod, self.tmp), 0)
        text = open(os.path.join(self.tmp, "WINDOWS-HOW-TO.txt")).read()
        for want in ("Secure Boot must be OFF", "virtualization ON", "VT-x", "BEFORE you power on",
                     "no limit of time", "the screen shows no line for that wait", READY[3]):
            self.assertIn(want, text)

    def test_t6_a_howto_without_one_readiness_sentence_is_refused(self):
        for i in range(len(READY)):
            with self.subTest(dropped=READY[i][:12]):
                shutil.rmtree(self.tmp)
                os.makedirs(self.tmp)
                make_pack(self.tmp, drop=READY[i])
                snap = snapshot(self.tmp)
                self.assertEqual(self.run_main(self.mod, self.tmp), 1)
                self.assertEqual(snapshot(self.tmp), snap)

    def test_t7_the_touch_paragraph_is_copied_once_after_the_readiness_sentences(self):
        make_pack(self.tmp)
        self.assertEqual(self.run_main(self.mod, self.tmp), 0)
        text = open(os.path.join(self.tmp, "WINDOWS-HOW-TO.txt")).read()
        self.assertEqual(text.count(TOUCH), 1)
        self.assertGreater(text.index(TOUCH), text.index(READY[3]))

    def test_t7_a_howto_without_the_touch_paragraph_is_refused_folder_byte_equal(self):
        make_pack(self.tmp, drop=TOUCH)
        snap = snapshot(self.tmp)
        self.assertEqual(self.run_main(self.mod, self.tmp), 1)
        self.assertEqual(snapshot(self.tmp), snap)

    def test_k30_form_b_is_accepted_with_the_first_screen_from_the_serial_and_no_untrue_sentence(self):
        make_pack_b(self.tmp)
        self.assertEqual(self.run_main(self.mod, self.tmp), 0)
        text = open(os.path.join(self.tmp, "WINDOWS-HOW-TO.txt")).read()
        self.assertNotIn("ONE UNTRUE SENTENCE", text)
        self.assertNotIn("That sentence is wrong", text)
        self.assertIn("The word about prints the commit the image was made from:", text)
        self.assertIn("    stamp, the commit of the source:  %s" % COMMIT, text)
        for l in SCREEN:
            self.assertIn("    " + l, text)
        self.assertNotIn("the axis operation", text)
        self.assertIn("The first time, the shell answers ALLOWED.", text)
        self.assertIn("    stored:  w1-2.rows, 2 rows, read back equal", text)
        self.assertEqual(text.count(DIRECT), 1)
        self.assertGreater(text.index(DIRECT), text.index(READY[3]))
        self.assertLess(text.index(DIRECT), text.index(TOUCH))

    def test_k30_form_a_keeps_its_untrue_sentence_paragraph_and_no_form_b_line(self):
        make_pack(self.tmp)
        self.assertEqual(self.run_main(self.mod, self.tmp), 0)
        text = open(os.path.join(self.tmp, "WINDOWS-HOW-TO.txt")).read()
        self.assertIn("ONE UNTRUE SENTENCE. The word about prints this sentence:", text)
        self.assertIn("    This shell runs from its source files and carries no stamp of a made image.", text)
        self.assertIn("That sentence is wrong for this image.", text)
        self.assertNotIn("The word about prints the commit the image was made from:", text)
        self.assertNotIn("DIRECTMAP", text)

    def test_k30_form_b_stamp_differing_from_the_rebuild_commit_is_refused_folder_byte_equal(self):
        make_pack_b(self.tmp, stamp="c" * 40)
        snap = snapshot(self.tmp)
        self.assertEqual(self.run_main(self.mod, self.tmp), 1)
        self.assertEqual(snapshot(self.tmp), snap)

    def test_k30_form_b_without_the_serial_is_refused_folder_byte_equal(self):
        make_pack_b(self.tmp, with_serial=False)
        snap = snapshot(self.tmp)
        self.assertEqual(self.run_main(self.mod, self.tmp), 1)
        self.assertEqual(snapshot(self.tmp), snap)

    def test_k30_control_the_stamp_check_can_fail(self):
        # PLANT: a scratch copy without the stamp check lets a differing stamp through; the real script refuses.
        src = open(SCRIPT).read()
        needle = "if form_b and about[1] != commit:"
        self.assertEqual(src.count(needle), 1)
        plant = os.path.join(self.tmp, "planted.py")
        open(plant, "w").write(src.replace(needle, "if False:"))
        pm = _load(plant, "windows_howto_planted_k30")
        pack = os.path.join(self.tmp, "p")
        os.makedirs(pack)
        make_pack_b(pack, stamp="c" * 40)
        self.assertEqual(self.run_main(self.mod, pack), 1)
        self.assertEqual(self.run_main(pm, pack), 0)

    def test_t3_no_literals(self):
        src = open(SCRIPT).read()
        self.assertIsNone(re.search(r"[0-9a-fA-F]{64}", src))
        self.assertIsNone(re.search(r"\b\d{1,3}(,\d{3}){2,}\b", src))
        self.assertIsNone(re.search(r"\b\d{7,}\b", src))
        self.assertIsNone(re.search(r"\b[0-9a-f]{40}\b", src))

    def test_t5_plant_hash_check_removed_lets_a_differing_sums_pass(self):
        src = open(SCRIPT).read()
        needle = 'if _hash_file(xz_path) != sums[xz]:'
        self.assertEqual(src.count(needle), 1)
        plant = os.path.join(self.tmp, "planted.py")
        open(plant, "w").write(src.replace(needle, "if False:"))
        pm = _load(plant, "windows_howto_planted")
        # the planted copy no longer refuses on the packed file's hash (the later image check still sees the image line),
        # so make only the packed-file line differ: the real script refuses, the planted one writes.
        make_pack(self.tmp, sums_xz_hash="0" * 64)
        self.assertEqual(self.run_main(self.mod, self.tmp), 1)
        self.assertEqual(self.run_main(pm, self.tmp), 0)


if __name__ == "__main__":
    unittest.main()
