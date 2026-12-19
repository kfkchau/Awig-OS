# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# AWIG-SW6E RELEASE COPY (board :13725; order (B) at :13734). NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E RELEASE COPY: the release carries the made copy, and no carried byte goes unscanned.

tools/release/render.py, under --with-tests-tools and a pinned commit, carries beside the shell's code the made copy of that
commit's seed (experiment/shell/copy/, texts/, programs/). The copy is named by tools/probe/stick_copy.py find and checked by its
check --by-seed against THE PINNED COMMIT. Claims of this module:
  a1  the made copy of the pinned commit (HEAD, where a copy stands on this host) is named, and it checks against that commit;
  a2  PLANT: a carried file with a private literal stops the carry, and the refusal names the file and the class;
  a3  PLANT: a second class (a loopback port) stops it the same way;
  a4  CONTROL: a clean carry is staged byte for byte, each file with its own sha256;
  a5  CONTROL at scale: the real made copy is carried in full, each file's sha256 is the one its list names, and the facts the
      stamp takes name no path of this laptop.
  a6  PLANT at the carry (the render's own entry): a scratch "one place" holds the made copy of HEAD plus ONE more carried file, listed in
      the copy's list and record so that check --by-seed ACCEPTS it; the file holds a private literal; carry_made_copy stops, names the file and
      the class, and writes no byte under the output folder;
  a7  CONTROL of a6: the same scratch place with the file clean is carried, the file's sha256 in the facts' list and on disk.
The plant literals are joined at run time from parts: the shipped tests/ are rewritten at render, so a literal written here would
become a placeholder there. Binding read: tools/release/render.py (this module loads it by that path).
"""
import contextlib
import hashlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RENDER_PATH = os.path.join(ROOT, "tools", "release", "render.py")
STICK_COPY_PATH = os.path.join(ROOT, "tools", "probe", "stick_copy.py")

HOME_PARTS = ("/", "home", "/", "planted-user", "/notes.txt")      # a home_laptop_path form, joined at run time
LOOPBACK_PARTS = ("127.0.0.1", ":", "2222")                         # a loopback_port form, joined at run time
PLANT_REL = "experiment/shell/copy/zz-planted-scratch-note.txt"     # the one file that a6 and a7 add to a scratch copy of the made copy
PLACE_ENV = "AWIG_MADE_COPIES"                                       # the finder's one place, read by stick_copy.py when it is loaded


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _bytes_of(parts):
    return "".join(parts).encode("ascii")


class MadeCopyCarry(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.render = _load("_awigos_render_sw6e_carry", RENDER_PATH)
        cls.sc = _load("_awigos_stick_copy_sw6e_carry", STICK_COPY_PATH)
        cls.scratch = tempfile.mkdtemp(prefix="sw6e-carry-")
        try:
            cls.head = subprocess.check_output(["git", "-C", ROOT, "rev-parse", "--verify", "HEAD^{commit}"],
                                               text=True, stderr=subprocess.DEVNULL).strip()
        except (OSError, subprocess.CalledProcessError):
            cls.head = None

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.scratch, ignore_errors=True)

    def _real_folder(self):
        if self.head is None:
            raise unittest.SkipTest("git is absent from this tree, so the pinned commit cannot be named")
        try:
            return self.sc.find(self.head)
        except self.sc.CopyRefused as exc:
            raise unittest.SkipTest("no made copy of the pinned commit stands on this host: %s" % exc)

    def _carry(self, files):
        folder = tempfile.mkdtemp(dir=self.scratch)
        for rel, data in files.items():
            dest = os.path.join(folder, "carry", rel)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with open(dest, "wb") as fh:
                fh.write(data)
        return folder

    def _scratch_place(self, body):
        """-> (place, folder): a scratch "one place" that holds a copy of the real made copy of HEAD and ONE more carried file (PLANT_REL, holding body),
        listed in the copy's files list and in its record (the digest and the count) so that check --by-seed ACCEPTS the folder."""
        real = self._real_folder()
        place = tempfile.mkdtemp(dir=self.scratch)
        folder = os.path.join(place, os.path.basename(real))
        shutil.copytree(real, folder)
        carry = os.path.join(folder, "carry")
        with open(os.path.join(carry, PLANT_REL), "wb") as fh:
            fh.write(body)
        entries = self.sc.carried_entries(carry)
        with open(os.path.join(folder, self.sc.FILES_NAME), "w", newline="") as fh:
            fh.write(self.sc.list_text(entries))
        rec_path = os.path.join(folder, self.sc.RECORD_NAME)
        with open(rec_path, encoding="utf-8") as fh:
            lines = fh.read().split("\n")
        done = set()
        for i, line in enumerate(lines):
            key = line.split(" ", 1)[0]
            if key in ("copy-digest", "files") and key not in done:
                lines[i] = "copy-digest " + self.sc.list_digest(entries) if key == "copy-digest" else "files %d" % len(entries)
                done.add(key)
        with open(rec_path, "w", encoding="utf-8", newline="") as fh:
            fh.write("\n".join(lines))
        self.sc.check(self.head, folder, by_seed=True)           # the plant is consistent with its record: what refuses it below is the render's scan
        return place, folder

    def _carry_from(self, place, out):
        """carry_made_copy with the finder pointed at the scratch place (stick_copy.py reads PLACE_ENV when the render loads it, once for each call)."""
        before = os.environ.get(PLACE_ENV)
        os.environ[PLACE_ENV] = place
        try:
            return self.render.carry_made_copy(self.head, out, {})
        finally:
            if before is None:
                os.environ.pop(PLACE_ENV, None)
            else:
                os.environ[PLACE_ENV] = before

    def _refused(self, folder):
        buf = io.StringIO()
        with contextlib.redirect_stderr(buf):
            with self.assertRaises(SystemExit) as caught:
                self.render.stage_made_copy(folder, self.sc)
        self.assertEqual(caught.exception.code, 2)
        return buf.getvalue()

    def test_a1_the_made_copy_of_the_pinned_commit_is_named_and_checks(self):
        folder = self._real_folder()
        rec = self.sc.check(self.head, folder, by_seed=True)
        self.assertIn("copy-digest", rec)
        self.assertEqual(int(rec["files"]), len(self.sc.carried_entries(os.path.join(folder, "carry"))))

    def test_a2_plant_a_private_literal_stops_the_carry_and_names_it(self):
        folder = self._carry({
            "experiment/shell/copy/clean.py": b"x = 1\n",
            "experiment/shell/copy/planted.py": b"PATH = '" + _bytes_of(HOME_PARTS) + b"'\n",
        })
        message = self._refused(folder)
        self.assertIn("experiment/shell/copy/planted.py", message)
        self.assertIn("home_laptop_path", message)

    def test_a3_plant_a_loopback_port_stops_the_carry_too(self):
        folder = self._carry({"experiment/shell/texts/planted.tsv": b"row\t" + _bytes_of(LOOPBACK_PARTS) + b"\n"})
        message = self._refused(folder)
        self.assertIn("experiment/shell/texts/planted.tsv", message)
        self.assertIn("loopback_port", message)

    def test_a4_control_a_clean_carry_stages_byte_for_byte(self):
        files = {"experiment/shell/copy/clean.py": b"x = 1\n",
                 "experiment/shell/texts/clean.tsv": b"a\tb\n",
                 "experiment/shell/programs/clean.txt": b"p\n"}
        staged = self.render.stage_made_copy(self._carry(files), self.sc)
        self.assertEqual(sorted(rel for rel, _data, _digest in staged), sorted(files))
        for rel, data, digest in staged:
            self.assertEqual(data, files[rel])
            self.assertEqual(digest, hashlib.sha256(files[rel]).hexdigest())

    def test_a5_control_the_real_made_copy_is_carried_in_full(self):
        folder = self._real_folder()
        rec = self.sc.check(self.head, folder, by_seed=True)
        out = tempfile.mkdtemp(dir=self.scratch)
        facts = {}
        made = self.render.carry_made_copy(self.head, out, facts)
        self.assertEqual(len(made), int(rec["files"]))
        for rel, digest in made.items():
            with open(os.path.join(out, rel), "rb") as fh:
                self.assertEqual(hashlib.sha256(fh.read()).hexdigest(), digest)
        self.assertEqual(facts["copy_digest"], rec["copy-digest"])
        self.assertNotIn("/", json.dumps(facts, sort_keys=True))

    def test_a6_plant_the_carry_refuses_a_private_literal_and_writes_no_byte(self):
        place, _folder = self._scratch_place(b"a scratch note at " + _bytes_of(HOME_PARTS))
        out = tempfile.mkdtemp(dir=self.scratch)
        buf = io.StringIO()
        with contextlib.redirect_stderr(buf):
            with self.assertRaises(SystemExit) as caught:
                self._carry_from(place, out)
        self.assertEqual(caught.exception.code, 2)
        self.assertIn(PLANT_REL, buf.getvalue())
        self.assertIn("home_laptop_path", buf.getvalue())
        self.assertEqual(os.listdir(out), [])

    def test_a7_control_the_same_scratch_place_with_the_file_clean_is_carried(self):
        body = b"a scratch note\n"
        place, folder = self._scratch_place(body)
        out = tempfile.mkdtemp(dir=self.scratch)
        made = self._carry_from(place, out)
        listed = len(self.sc.carried_entries(os.path.join(folder, "carry")))
        self.assertEqual(len(made), listed)
        self.assertEqual(made[PLANT_REL], hashlib.sha256(body).hexdigest())
        with open(os.path.join(out, PLANT_REL), "rb") as fh:
            self.assertEqual(fh.read(), body)


if __name__ == "__main__":
    unittest.main()
