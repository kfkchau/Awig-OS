# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the segment maker of the new constitution, tools/probe/cutseg.py). HOST ONLY: reads files, runs the tool in subprocesses, no guest, no boot, no lock.
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E CUTSEG - tools/probe/cutseg.py re-cuts the stick's segment over a KEPT segment and imports nothing of the old part.

(a) the kept segment <HOME>/Documents/Claude/stick-of-the-switch-2026-12-14/probeseg.img, fed its OWN artifact hashes, comes out BYTE FOR BYTE
    (through cutseg.cut_bytes, the library path; the three real built files are not on this host's tree, so the test feeds the kept artifact shas);
(b) one artifact changed gives a new digest and a new artifacts member, and every other member is value- and byte-identical;
(c) importing the tool loads no module whose name starts with 'awigos' (subprocess, sys.modules), with a control that shows the probe can see one;
(d) the command line, on three temporary files, writes a segment and a four-line sidecar whose hashes match the files;
(e) plants: a kept segment whose digest does not follow the rule is refused; an artifact set missing one name is refused.
"""

import hashlib
import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
CUTSEG = os.path.join(REPO, "tools", "probe", "cutseg.py")
KEPT = "<HOME>/Documents/Claude/stick-of-the-switch-2026-12-14/probeseg.img"
KEPT_SIDECAR = KEPT + ".sidecar"


def _load_cutseg():
    spec = importlib.util.spec_from_file_location("cutseg_under_test", CUTSEG)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


cs = _load_cutseg()


def _read_kept():
    with open(KEPT, "rb") as fh:
        return fh.read()


def _other_sha(h):
    return "sha256:" + ("0" if h[-1] != "0" else "1") * 64


class TestCutsegLibrary(unittest.TestCase):

    def test_a_kept_segment_is_reproduced_byte_for_byte_from_its_own_artifact_shas(self):
        self.assertTrue(os.path.isfile(KEPT), "the kept segment is not at %s" % KEPT)
        kept = _read_kept()
        arts = cs.kept_artifacts(kept)
        out = cs.cut_bytes(kept, arts)
        self.assertEqual(len(out), len(kept))
        self.assertTrue(out == kept, "re-cut differs from the kept segment")
        # the kept sidecar's segment line is the whole-file sha of the kept file
        with open(KEPT_SIDECAR, "r", encoding="ascii") as fh:
            lines = fh.read().splitlines()
        self.assertEqual(lines[3], "segment " + hashlib.sha256(kept).hexdigest())

    def test_b_one_artifact_changed_moves_the_digest_and_only_the_artifacts_and_digest_members(self):
        kept = _read_kept()
        old = cs.decode_segment(kept)
        arts = dict(cs.kept_artifacts(kept))
        arts["core"] = _other_sha(arts["core"])
        out = cs.cut_bytes(kept, arts)
        new = cs.decode_segment(out)
        self.assertEqual(out[:8], cs.MAGIC)
        self.assertEqual(sorted(new), sorted(old), "the member names changed")
        self.assertEqual(new["artifacts"]["core"], arts["core"])
        self.assertNotEqual(new["artifacts"], old["artifacts"], "the artifacts member did not change")
        self.assertNotEqual(new["digest"], old["digest"], "the digest did not move")
        self.assertEqual(new["digest"], cs.canonical_hash({"sealed": old["sealed"], "artifacts": arts}))
        for name in sorted(old):
            if name in ("artifacts", "digest"):
                continue
            self.assertEqual(cs.canonical_bytes(new[name]), cs.canonical_bytes(old[name]),
                             "member %r changed" % name)

    def test_e1_plant_a_kept_segment_whose_digest_does_not_follow_the_rule_is_refused(self):
        kept = _read_kept()
        seg = cs.decode_segment(kept)
        seg["sealed"] = dict(seg["sealed"])
        first = sorted(seg["sealed"])[0]
        seg["sealed"][first] = dict(seg["sealed"][first])
        seg["sealed"][first]["PLANT"] = 1          # one changed value; the kept digest is now stale
        bad = cs.MAGIC + cs.canonical_bytes(seg)
        with self.assertRaises(cs.CutRefused):
            cs.cut_bytes(bad, cs.kept_artifacts(kept))

    def test_e2_plant_an_artifact_set_missing_one_name_is_refused(self):
        kept = _read_kept()
        arts = dict(cs.kept_artifacts(kept))
        del arts["tree"]
        with self.assertRaises(cs.CutRefused):
            cs.cut_bytes(kept, arts)


class TestCutsegImports(unittest.TestCase):

    def _probe(self, prelude):
        code = (prelude + "\nimport runpy\n"
                "runpy.run_path(%r, run_name='cutseg_probe')\n"
                "print('|'.join(sorted(m for m in sys.modules if m.startswith('awigos'))))\n") % CUTSEG
        res = subprocess.run([sys.executable, "-I", "-B", "-c", code], capture_output=True, text=True, timeout=120)
        self.assertEqual(res.returncode, 0, res.stderr)
        return res.stdout.strip()

    def test_c_running_the_tool_loads_no_awigos_module(self):
        self.assertEqual(self._probe("import sys"), "")

    def test_c_control_the_probe_does_see_an_awigos_module_when_one_is_loaded(self):
        prelude = "import sys; sys.path.insert(0, %r); import awigos" % os.path.join(REPO, "src")
        self.assertIn("awigos", self._probe(prelude).split("|"))


class TestCutsegCommandLine(unittest.TestCase):

    def test_d_the_command_line_writes_a_segment_and_a_four_line_sidecar(self):
        tmp = tempfile.mkdtemp(prefix="cutseg-cli-")
        try:
            files = {}
            for name, body in (("core", b"core image bytes"), ("sealed", b"sealed image bytes"),
                               ("probetree", b"tree image bytes")):
                p = os.path.join(tmp, name + ".img")
                with open(p, "wb") as fh:
                    fh.write(body)
                files[name] = p
            out = os.path.join(tmp, "probeseg.img")
            res = subprocess.run([sys.executable, "-I", "-B", CUTSEG, "--kept", KEPT, "--core", files["core"],
                                  "--sealed", files["sealed"], "--probetree", files["probetree"], "--out", out],
                                 capture_output=True, text=True, timeout=120)
            self.assertEqual(res.returncode, 0, res.stderr)
            with open(out, "rb") as fh:
                data = fh.read()
            seg = cs.decode_segment(data)
            self.assertEqual(seg["artifacts"]["core"], "sha256:" + hashlib.sha256(b"core image bytes").hexdigest())
            self.assertEqual(seg["artifacts"]["interpreter"], "sha256:" + hashlib.sha256(b"sealed image bytes").hexdigest())
            self.assertEqual(seg["artifacts"]["tree"], "sha256:" + hashlib.sha256(b"tree image bytes").hexdigest())
            with open(out + ".sidecar", "r", encoding="ascii") as fh:
                lines = fh.read().splitlines()
            self.assertEqual(lines, [
                "core " + hashlib.sha256(b"core image bytes").hexdigest(),
                "sealed " + hashlib.sha256(b"sealed image bytes").hexdigest(),
                "probetree " + hashlib.sha256(b"tree image bytes").hexdigest(),
                "segment " + hashlib.sha256(data).hexdigest(),
            ])
            again = subprocess.run([sys.executable, "-I", "-B", CUTSEG, "--kept", KEPT, "--core", files["core"],
                                    "--sealed", files["sealed"], "--probetree", files["probetree"], "--out", out],
                                   capture_output=True, text=True, timeout=120)
            self.assertEqual(again.returncode, 1, "an existing pinned segment must be refused")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
