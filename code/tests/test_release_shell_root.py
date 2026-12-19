#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary (a release
# render, a stamp, a tree checksum, one list of files, a root). NON-GOAL: no offensive capability: it checks that a
# rendering holds the files its source commit holds, by reading and comparing bytes. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SH1 R1 - THE RELEASE RENDER TAKES THE FILES THAT THE SHELL'S STICK TREE CARRIES.

THE ONE ACCEPTANCE: the release render holds exactly the stick tree's files. The stick's list is SHELL_TREE_LIST in
tools/probe/make-stick.sh. This module renders one commit to a scratch folder outside the repository, expands that list
by its OWN reading of `git show` and `git ls-tree` (never the render's function), and compares:

  A1  every file of the list is in the render (experiment files under experiment/, tools files under tools/) and its
      bytes equal the commit's blob.
  A2  the render's experiment files are exactly the list's experiment files; none lies under experiment/shell/tests/
      or experiment/shell/make/.
  A3  the stamp's experiment_files equals the files on disk; its experiment_tree_checksum recomputes; FREEZE.txt names
      it; the three-key tree_checksums set stays, and the shipped runner's own gate still accepts the folder.
  A4  render_extra_tree with no list walks as before: the tools root it writes is the stamp's tools root.
  A5  the render text types no second copy of the list.
  A6  the render writes text files only.

THE PLANTS (each in a scratch copy of the render text, run once on the real commit; a check is only shown by watching it
refuse something):
  P1  the list read drops its last name AND an exclusion takes that name: the render's own refusal is blind and A1 reds
      on the file. (The list read dropping a tools name alone changes no byte, since the tools root is a whole folder.)
  P2  one experiment name of the list (writer.py) is left out of the render's input: A1 and A2 red on it.
  P3  a file in a scratch tree that carries one private-literal class is rewritten: the render stops, naming it.
  P4  the refusals: an exclusion that takes a tools entry; a list name that names nothing; no assignment; a name under
      the shell's tests folder; a list that is not one assignment.

Every private form this file needs is ASSEMBLED at runtime from fragments, so this source carries none contiguous.
It skips by name where git or the stick's command is absent (the shipped tree has neither).
"""
import contextlib
import fnmatch
import hashlib
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import types
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RENDER_PATH = os.path.join(ROOT, "tools", "release", "render.py")
STICK_COMMAND = "tools/probe/make-stick.sh"
LIST_NAME = "SHELL_TREE_LIST"
NOT_CARRIED = ("src/", "tests/", "experiment/shell/tests/", "experiment/shell/make/")


def _git(*args, **kw):
    return subprocess.check_output(["git", "-C", ROOT] + list(args), **kw)


def _load_render(replacements=()):
    """The render's text, each (old, new) pair applied once, run as a module whose __file__ is the real one (so its
    folders resolve as they do for the real render). With no pairs it is the real render, loaded without bytecode."""
    with open(RENDER_PATH, encoding="utf-8") as fh:
        text = fh.read()
    for old, new in replacements:
        if text.count(old) != 1:
            raise AssertionError("plant anchor not found exactly once: %r" % old)
        text = text.replace(old, new)
    mod = types.ModuleType("_r1_render_variant")
    mod.__file__ = RENDER_PATH
    exec(compile(text, RENDER_PATH, "exec"), mod.__dict__)
    return mod


def own_list(sha):
    """The list's names and the expanded paths, by this module's own reading: the assignment from `git show`, the
    three forms (a closing slash is a folder whole, a star is a pattern over one folder, any other name is one file)
    over `git ls-tree`. Returns (names, sorted paths)."""
    text = _git("show", "%s:%s" % (sha, STICK_COMMAND)).decode("utf-8")
    lines = text.split("\n")
    first = [i for i, ln in enumerate(lines) if ln.startswith(LIST_NAME + '="')]
    assert len(first) == 1, "the list is not one assignment in the stick's command"
    parts = []
    i = first[0]
    ln = lines[i][len(LIST_NAME) + 2:]
    while True:
        if ln.endswith("\\"):
            parts.append(ln[:-1])
            i += 1
            ln = lines[i]
            continue
        assert ln.endswith('"'), "the assignment does not close"
        parts.append(ln[:-1])
        break
    names = " ".join(parts).split()
    tracked = _git("ls-tree", "-r", "--name-only", sha).decode("utf-8").split("\n")
    paths = set()
    for ent in names:
        if ent.endswith("/"):
            found = [t for t in tracked if t.startswith(ent)]
        elif "*" in ent:
            top, pat = ent.rsplit("/", 1)
            found = [t for t in tracked if t.rsplit("/", 1)[0] == top and fnmatch.fnmatchcase(t.rsplit("/", 1)[1], pat)]
        else:
            found = [ent] if ent in tracked else []
        assert found, "the list names nothing: %s" % ent
        paths.update(found)
    return names, sorted(paths)


def blobs(sha, paths):
    """{path: bytes} of the commit's blobs, by one `git cat-file --batch`."""
    req = "".join("%s:%s\n" % (sha, p) for p in paths).encode("utf-8")
    proc = subprocess.run(["git", "-C", ROOT, "cat-file", "--batch"], input=req, stdout=subprocess.PIPE, check=True)
    data, pos, out = proc.stdout, 0, {}
    for p in paths:
        nl = data.index(b"\n", pos)
        head = data[pos:nl].split()
        assert head[1] == b"blob", "not a blob: %s" % p
        size = int(head[2])
        out[p] = data[nl + 1:nl + 1 + size]
        pos = nl + 1 + size + 1
    return out


def walk_files(root, prefix):
    """{prefix + relpath: bytes} of every file under root."""
    out = {}
    for r, ds, ns in os.walk(root):
        for n in ns:
            p = os.path.join(r, n)
            with open(p, "rb") as fh:
                out[prefix + os.path.relpath(p, root).replace(os.sep, "/")] = fh.read()
    return out


def problems(paths, want, out_dir):
    """What the render at out_dir lacks or gets wrong against the commit: a list file absent or not byte-equal to the
    commit's blob, an experiment file the list does not name, a file of the carried tree under the shell's tests or make."""
    found = []
    for p in paths:
        f = os.path.join(out_dir, p)
        if not os.path.isfile(f):
            found.append("missing: " + p)
        else:
            with open(f, "rb") as fh:
                if fh.read() != want[p]:
                    found.append("bytes differ: " + p)
    on_disk = walk_files(os.path.join(out_dir, "experiment"), "experiment/") if os.path.isdir(os.path.join(out_dir, "experiment")) else {}
    exp_list = {p for p in paths if p.startswith("experiment/")}
    for p in sorted(set(on_disk) - exp_list):
        found.append("not on the list: " + p)
    for p in sorted(on_disk):
        if p.startswith(NOT_CARRIED):
            found.append("a path the tree does not carry: " + p)
    return found


def tree_checksum(files):
    h = hashlib.sha256()
    for rel in sorted(files):
        h.update(rel.encode("utf-8") + b"\x00" + files[rel].encode("ascii") + b"\n")
    return h.hexdigest()


def _skip_reason():
    try:
        _git("rev-parse", "--verify", "HEAD^{commit}", stderr=subprocess.DEVNULL)
        sha = _git("rev-parse", "HEAD").decode().strip()
        _git("cat-file", "-e", "%s:%s" % (sha, STICK_COMMAND), stderr=subprocess.DEVNULL)
    except (OSError, subprocess.CalledProcessError):
        return "git or the stick's command (%s) is absent from this tree" % STICK_COMMAND
    return None


class TestReleaseShellRoot(unittest.TestCase):
    """THE ONE ACCEPTANCE over one real render of one commit, and the plants over scratch copies of the render text."""

    @classmethod
    def setUpClass(cls):
        reason = _skip_reason()
        if reason:
            raise unittest.SkipTest(reason)
        cls.made = []
        cls.sha = _git("rev-parse", "HEAD").decode().strip()
        cls.names, cls.paths = own_list(cls.sha)
        cls.want = blobs(cls.sha, cls.paths)
        cls.exp_paths = [p for p in cls.paths if p.startswith("experiment/")]
        cls.tool_paths = [p for p in cls.paths if p.startswith("tools/")]
        cls.out = tempfile.mkdtemp(prefix="awig-r1-render-")
        cls.made.append(cls.out)
        proc = subprocess.run([sys.executable, "-I", RENDER_PATH, "--commit", cls.sha, "--with-tests-tools", "--out", cls.out],
                              cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        cls.render_rc, cls.render_text = proc.returncode, proc.stdout + proc.stderr
        if cls.render_rc == 0:
            with open(os.path.join(cls.out, "RENDER-STAMP.json"), encoding="utf-8") as fh:
                cls.stamp = json.load(fh)
        cls.RENDER = _load_render()
        cls.tokens = cls.RENDER.load_placeholder_map()
        cls.patterns = cls.RENDER._tt_class_patterns()

    @classmethod
    def tearDownClass(cls):
        for d in getattr(cls, "made", []):
            shutil.rmtree(d, ignore_errors=True)

    def scratch(self):
        d = tempfile.mkdtemp(prefix="awig-r1-scratch-")
        self.made.append(d)
        return d

    # ---- the acceptance ----
    def test_a0_the_render_ran_and_wrote_outside_the_repository(self):
        self.assertEqual(self.render_rc, 0, self.render_text[-400:])
        self.assertFalse(os.path.abspath(self.out).startswith(ROOT + os.sep))
        self.assertTrue(self.exp_paths and self.tool_paths, "the list holds files of both roots")
        for ent in self.names:
            if not ent.endswith("/") and "*" not in ent:
                self.assertIn(ent, self.paths)

    def test_a1_every_file_of_the_list_is_in_the_render_byte_equal_to_the_commit(self):
        self.assertEqual([x for x in problems(self.paths, self.want, self.out) if x.startswith(("missing", "bytes"))], [])
        for p in self.tool_paths:
            self.assertIn(p, self.stamp["tools_files"], p)

    def test_a2_the_experiment_files_are_exactly_the_lists_and_none_of_the_shells_tests_or_make(self):
        disk = walk_files(os.path.join(self.out, "experiment"), "experiment/")
        self.assertEqual(sorted(disk), self.exp_paths)
        self.assertEqual([p for p in disk if p.startswith(NOT_CARRIED)], [])
        self.assertEqual(problems(self.paths, self.want, self.out), [])

    def test_a3_the_stamp_names_the_root_and_the_three_key_set_stays(self):
        disk = walk_files(os.path.join(self.out, "experiment"), "experiment/")
        self.assertEqual(self.stamp["experiment_files"], {p: hashlib.sha256(b).hexdigest() for p, b in disk.items()})
        self.assertEqual(self.stamp["experiment_tree_checksum"], tree_checksum(self.stamp["experiment_files"]))
        self.assertEqual(set(self.stamp["tree_checksums"]), {"src", "tests", "tools"})
        self.assertNotIn("experiment", self.stamp["tree_checksums"])
        with open(os.path.join(self.out, "FREEZE.txt"), encoding="utf-8") as fh:
            freeze = fh.read()
        self.assertIn(self.stamp["experiment_tree_checksum"], freeze)
        for key in ("src", "tests", "tools"):
            self.assertIn(self.stamp["tree_checksums"][key], freeze)
        self.assertEqual(self.stamp["summary"]["experiment_files"], len(self.stamp["experiment_files"]))

    def test_a3b_the_shipped_runners_gate_still_accepts_the_folder(self):
        spec = importlib.util.spec_from_file_location("_r1_public_runner", os.path.join(self.out, "run_public_suite.py"))
        mod = importlib.util.module_from_spec(spec)
        was, sys.dont_write_bytecode = sys.dont_write_bytecode, True
        try:
            spec.loader.exec_module(mod)
        finally:
            sys.dont_write_bytecode = was
        self.assertEqual(set(mod._integrity_gate()), {"src", "tests", "tools"})

    def test_a4_render_extra_tree_with_no_list_walks_as_before(self):
        src = self.extract()
        out = self.scratch()
        files, _hits = self.RENDER.render_extra_tree("tools", src, out, self.patterns, self.tokens)
        self.assertEqual(files, self.stamp["tools_files"])
        again, _ = self.RENDER.render_extra_tree("tools", src, self.scratch(), self.patterns, self.tokens, only=set(files))
        self.assertEqual(again, files)

    def test_a5_the_render_text_types_no_second_copy_of_the_list(self):
        with open(RENDER_PATH, encoding="utf-8") as fh:
            text = fh.read()
        for p in self.exp_paths + self.tool_paths:
            if "/blobs/" not in p:
                self.assertNotIn(p, text, "a name of the list is typed in the render: " + p)
        self.assertIn(STICK_COMMAND, text)

    def test_a6_the_render_writes_text_files_only(self):
        for rel, data in walk_files(os.path.join(self.out, "experiment"), "experiment/").items():
            self.assertNotIn(b"\x00", data, rel)
        for p in self.tool_paths:
            self.assertNotIn(b"\x00", self.want[p], p)
        bad = [n for r, ds, ns in os.walk(os.path.join(self.out, "experiment")) for n in ns
               if n.endswith((".img", ".qcow2", ".iso", ".raw", ".tar", ".gz", ".zip", ".pack"))]
        self.assertEqual(bad, [])

    # ---- the plants ----
    def extract(self):
        """The commit's tree, by the render's own extractor, once for the class."""
        if not hasattr(self.__class__, "_src"):
            _full, tmp = self.RENDER.extract_commit(self.sha)
            self.__class__._src = tmp
            self.made.append(tmp)
        return self.__class__._src

    def plant_roots(self, variant):
        """Run the variant's tools root and its shell root over the commit's tree into a fresh folder. Returns
        (out folder, the exit text or None)."""
        out = self.scratch()
        patterns, tokens = variant._tt_class_patterns(), variant.load_placeholder_map()
        src = self.extract()
        tools_files, _ = variant.render_extra_tree("tools", src, out, patterns, tokens)
        err = io.StringIO()
        try:
            with contextlib.redirect_stderr(err):
                variant.render_shell_root(src, out, patterns, tokens, tools_files)
        except SystemExit:
            return out, err.getvalue()
        return out, None

    def test_p1_the_list_read_drops_its_last_name_and_an_exclusion_takes_it_a1_reds(self):
        last = self.names[-1]
        self.assertTrue(last.startswith("tools/") and not last.endswith("/") and "*" not in last, last)
        exclusion = ('EXCLUDE_TOOL_FILES = ("tools/brief/briefcheck.py",', 'EXCLUDE_TOOL_FILES = ("%s", "tools/brief/briefcheck.py",' % last)
        drop = ('        fail("SHELL_TREE_LIST in %s is empty" % SHELL_TREE_COMMAND)\n    return names\n',
                '        fail("SHELL_TREE_LIST in %s is empty" % SHELL_TREE_COMMAND)\n    return names[:-1]\n')
        out, text = self.plant_roots(_load_render([exclusion, drop]))
        self.assertIsNone(text, "the render's own refusal is blind in this plant")
        found = problems(self.paths, self.want, out)
        self.assertIn("missing: " + last, found)
        # the control: the render's own refusal fires when only the exclusion stands
        out2, text2 = self.plant_roots(_load_render([exclusion]))
        self.assertIsNotNone(text2)
        self.assertIn(last, text2)
        # and the drop alone changes no byte: the tools root is a whole folder
        out3, text3 = self.plant_roots(_load_render([drop]))
        self.assertIsNone(text3)
        self.assertEqual(problems(self.paths, self.want, out3), [])

    def test_p2_one_experiment_name_left_out_of_the_renders_input_reds_a1_and_a2(self):
        name = "experiment/shell/writer.py"
        self.assertIn(name, self.exp_paths)
        anchor = '    exp_paths = [p for p in paths if p.startswith("experiment/")]\n'
        plant = '    exp_paths = [p for p in paths if p.startswith("experiment/") and p != "%s"]\n' % name
        out, text = self.plant_roots(_load_render([(anchor, plant)]))
        self.assertIsNone(text, "the render completed without the file")
        found = problems(self.paths, self.want, out)
        self.assertIn("missing: " + name, found)
        self.assertNotIn(name, walk_files(os.path.join(out, "experiment"), "experiment/"))

    def tree(self, files, list_text=None):
        """A scratch source tree: the stick's command with a one-assignment list, and the given files."""
        d = self.scratch()
        names = list_text if list_text is not None else " ".join(files)
        os.makedirs(os.path.join(d, "tools", "probe"))
        with open(os.path.join(d, STICK_COMMAND), "w", encoding="utf-8") as fh:
            fh.write("#!/bin/sh\n" + LIST_NAME + '="' + names + '"\n')
        for rel, data in files.items():
            os.makedirs(os.path.dirname(os.path.join(d, rel)), exist_ok=True)
            with open(os.path.join(d, rel), "wb") as fh:
                fh.write(data)
        return d

    def run_root(self, src, tools_files=None):
        out = self.scratch()
        err = io.StringIO()
        try:
            with contextlib.redirect_stderr(err):
                files = self.RENDER.render_shell_root(src, out, self.patterns, self.tokens, tools_files or {})
        except SystemExit as exc:
            self.assertEqual(exc.code, 2)
            return out, None, err.getvalue()
        return out, files, None

    def test_p3_a_carried_file_that_a_private_class_would_rewrite_stops_the_render_naming_it(self):
        private = ("/home/" + "somebody").encode("ascii")               # the home-path class, assembled
        control = {"experiment/shell/ok.py": b"x = 1\n"}
        out, files, text = self.run_root(self.tree(control))
        self.assertIsNone(text)                                          # the control carries and is byte-equal
        with open(os.path.join(out, "experiment/shell/ok.py"), "rb") as fh:
            self.assertEqual(fh.read(), control["experiment/shell/ok.py"])
        planted = {"experiment/shell/ok.py": b"x = 1\n", "experiment/shell/planted.py": b'p = "' + private + b'"\n'}
        out, files, text = self.run_root(self.tree(planted))
        self.assertIsNone(files)
        self.assertIn("experiment/shell/planted.py", text)
        self.assertIn("rewrite changed", text)
        self.assertNotIn("experiment/shell/ok.py", text)
        # the same stop for a tools entry of the list that the tools root rewrote
        tools_rendered = {"tools/constitution/t.py": hashlib.sha256(b'q = "<rewritten>"\n').hexdigest()}
        out, files, text = self.run_root(self.tree({"tools/constitution/t.py": b'q = "' + private + b'"\n'}), tools_rendered)
        self.assertIsNone(files)
        self.assertIn("tools/constitution/t.py", text)

    def test_p4_the_refusals_name_the_cause(self):
        # a list name that names nothing
        out, files, text = self.run_root(self.tree({"experiment/shell/a.py": b"a\n"}, "experiment/shell/a.py experiment/shell/gone.py"))
        self.assertIn("names nothing: experiment/shell/gone.py", text)
        # a pattern over a folder that is not there
        out, files, text = self.run_root(self.tree({"experiment/shell/a.py": b"a\n"}, "experiment/none/shell_*.py"))
        self.assertIn("names nothing", text)
        # a tools entry that the tools root did not carry (an exclusion took it)
        out, files, text = self.run_root(self.tree({"tools/constitution/t.py": b"t\n"}), {})
        self.assertIn("tools/constitution/t.py", text)
        self.assertIn("exclusion", text)
        # a name under the shell's tests folder, and one under src/
        out, files, text = self.run_root(self.tree({"experiment/shell/tests/t.py": b"t\n"}))
        self.assertIn("must not carry", text)
        out, files, text = self.run_root(self.tree({"src/x.py": b"x\n"}))
        self.assertIn("must not carry", text)
        # no assignment, an empty list, two assignments
        d = self.scratch()
        os.makedirs(os.path.join(d, "tools", "probe"))
        for body, want in (("# nothing\n", "not one double-quoted assignment"),
                           (LIST_NAME + '=""\n', "is empty"),
                           (LIST_NAME + '="a"\n' + LIST_NAME + '="b"\n', "not one double-quoted assignment")):
            with open(os.path.join(d, STICK_COMMAND), "w", encoding="utf-8") as fh:
                fh.write(body)
            out, files, text = self.run_root(d)
            self.assertIn(want, text)
        # the stick's command absent
        out, files, text = self.run_root(self.scratch())
        self.assertIn("cannot be read", text)

    def test_p5_the_own_expansion_can_fail(self):
        # the comparator names a missing file, a changed file and an unlisted file on a folder built to differ
        d = self.scratch()
        os.makedirs(os.path.join(d, "experiment", "shell"))
        want = {"experiment/shell/a.py": b"a\n", "experiment/shell/b.py": b"b\n"}
        with open(os.path.join(d, "experiment/shell/a.py"), "wb") as fh:
            fh.write(b"changed\n")
        with open(os.path.join(d, "experiment/shell/extra.py"), "wb") as fh:
            fh.write(b"e\n")
        found = problems(sorted(want), want, d)
        self.assertIn("bytes differ: experiment/shell/a.py", found)
        self.assertIn("missing: experiment/shell/b.py", found)
        self.assertIn("not on the list: experiment/shell/extra.py", found)


if __name__ == "__main__":
    unittest.main()
