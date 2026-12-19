#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture
# vocabulary (a test of the release render's leave-out list: which paths of the tools tree the render carries).
# NON-GOAL: no offensive capability. Validated by running this module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SH1-K18: the release render leaves out every folder under tools/probe/ whose path starts with tools/probe/release-pack-.

  A1  a path under tools/probe/release-pack-round-6/ is left out by the render's exclusion function, and by a real walk of a tiny tree.
  A2  a sibling, tools/probe/make-stick.sh, is kept (by both).
  A3  the control: in a scratch copy of render.py with the prefix entry removed, the same path is carried; so A1 can fail.
Every expected value is written by hand. The repository is only read; the scratch tree is made under the system temp folder."""
import importlib.util
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
RENDER_PATH = os.path.join(REPO, "tools", "release", "render.py")
PACK_FILE = "tools/probe/release-pack-round-6/code/tests/archive/00-READ-FIRST.md"
SIBLING = "tools/probe/make-stick.sh"
ENTRY = 'EXCLUDE_PREFIXES = ("tools/probe/release-pack-",)'


def _load(path, name):
    sys.path.insert(0, os.path.dirname(RENDER_PATH))
    try:
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.path.pop(0)


def _tiny_tree(root):
    for rel in (PACK_FILE, "tools/probe/release-pack-round-6/SHA256SUMS", SIBLING):
        full = os.path.join(root, rel)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as fh:
            fh.write("x = 1\n")


def _walk(mod, scratch):
    src = os.path.join(scratch, "src")
    _tiny_tree(src)
    out = os.path.join(scratch, "out")
    os.makedirs(out)
    files, _hits = mod.render_extra_tree("tools", src, out, mod._tt_class_patterns(), mod.load_placeholder_map())
    return files


class RenderLeavesOutPastPacks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scratch = tempfile.mkdtemp(prefix="k18-")
        cls.render = _load(RENDER_PATH, "k18_render_live")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.scratch, ignore_errors=True)

    def test_a1_a_past_pack_path_is_left_out(self):
        self.assertTrue(self.render._excluded(PACK_FILE))
        self.assertTrue(self.render._excluded("tools/probe/release-pack-round-9/SHA256SUMS"))
        d = tempfile.mkdtemp(dir=self.scratch)
        self.assertNotIn(PACK_FILE, _walk(self.render, d))
        self.assertEqual([p for p in _walk(self.render, tempfile.mkdtemp(dir=self.scratch)) if "release-pack-" in p], [])

    def test_a2_the_sibling_is_kept(self):
        self.assertFalse(self.render._excluded(SIBLING))
        self.assertFalse(self.render._excluded("tools/probe/release-pack/x"))      # no dash: not the prefix
        self.assertFalse(self.render._excluded("tools/other/release-pack-round-6/x"))
        d = tempfile.mkdtemp(dir=self.scratch)
        self.assertEqual(sorted(_walk(self.render, d)), [SIBLING])

    def test_a3_control_without_the_entry_the_folder_is_carried(self):
        with open(RENDER_PATH, encoding="utf-8") as fh:
            text = fh.read()
        self.assertEqual(text.count(ENTRY), 1)
        shutil.copy(os.path.join(os.path.dirname(RENDER_PATH), "placeholder-map.json"), self.scratch)
        copy = os.path.join(self.scratch, "render_no_entry.py")
        with open(copy, "w", encoding="utf-8") as fh:
            fh.write(text.replace(ENTRY, "EXCLUDE_PREFIXES = ()"))
        mod = _load(copy, "k18_render_control")
        self.assertFalse(mod._excluded(PACK_FILE))
        got = _walk(mod, tempfile.mkdtemp(dir=self.scratch))
        self.assertIn(PACK_FILE, got)
        self.assertIn(SIBLING, got)


if __name__ == "__main__":
    unittest.main()
