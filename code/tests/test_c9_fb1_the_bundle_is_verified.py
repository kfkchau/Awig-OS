# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary
# (a reader that re-takes the content hashes of a bundle's blocks against a manifest and a fingerprint file and
# refuses by name, a bundle naming file with five slots, a miniature tree the test builds, plants that make each
# refusal red). NON-GOAL: no offensive capability. Validate by running the module. Full declaration: SCOPE-STATEMENT.md.
"""C9-FB1 — THE BUNDLE IS VERIFIED BY OUR OWN CODE (planning/exec/C9-FB1-THE-BUNDLE-IS-VERIFIED-BY-OUR-OWN-CODE.md).

Host only, no guest, no sweep.  Every world is a MINIATURE tree this module builds in a temp dir: a gui/ of eight pack
files (three graphic rows, one of them binary; five text rows), kit/PIN.txt, ids/pack-versions.json, a manifest this
module's OWN writer cuts in the documented form, and an installer-prototype folder of five files with a fingerprint file
written by the formula (the formula re-implemented here by a walk, not by the tool's glob, so two implementations of
one written sentence meet).

  A0 (iv)  the miniature is ACCEPTED before any plant is run.
  A1       verify_manifest: each plant on a copy REDS with its own code, the first failing line named; the control
           (the untouched copy) is accepted before every plant, so a plant is a change and not a state.
  A2       verify_installer: the plants and the controls (a __pycache__ file ignored; CRLF normalised).
  A3       blocks_file: five slot lines then one PIN line, the byte grammar of the plan re-computed here; two runs
           byte-equal; a changed input changes exactly the slot it belongs to; a tool that drops the desktop line
           fails the five-slot check.
  A5       the tool opens nothing for writing but --out (by AST, with a planted writer proving the guard can fail),
           and a run leaves the miniature GUI tree's mtimes and bytes equal.

NO TEST HERE READS THE REAL GUI TREE: it is another repo's state (A4 prints its verdict into the evidence file).
EVERY refusal code the module can raise has a plant here (`test_every_code_has_a_plant`, by AST).
"""
import ast
import contextlib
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
import time
import unittest
import unittest.mock

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
_TOOL = os.path.join(_ROOT, "tools", "bundle", "verify_bundle.py")
_SPEC = importlib.util.spec_from_file_location("awigos_verify_bundle", _TOOL)
vb = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(vb)

FV = "1.85.0"
PIN = "70a1a32bbf52345480073b0b93fd2121b466d9435c2f9a9bc9448b66f593aadb"
PNG = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\r\n\x00end"

GRAPHIC_FILES = {"kit/shapes.json": b'{"shape_version": 1, "n": "shapes"}\n',
                 "kit/blocks.json": b'{"shape_version": 1, "n": "blocks"}\n'}
GRAPHIC_IMAGES = {"design-system/screens/mark.png": PNG}
TEXT_FILES = {"installer-prototype/words/words-lang.json": b'{"a": "one",\n "b": "two"}\n',
              "installer-prototype/prototype/data/zones.json": b'{"zones": ["x", "y"]}\n',
              "ids/lists/a.csv": b"a,b\n1,2\n",
              "ids/lists/b.txt": b"line one\nline two\n",
              "design-system/words/words-x.json": b'{"x": 1}\n'}
INSTALLER_FILES = {"prototype/__init__.py": b"# init\n", "prototype/app.py": b"def run():\n    return 1\n",
                   "scenarios/s1.json": b'{"scenario": 1}\n'}      # + words-lang.json and zones.json (pack members too)


# ---- the miniature's own writers (a second implementation of the documented forms) --------------------------------

def _put(gui, rel, data):
    path = os.path.join(gui, *rel.split("/"))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(data)


def _get(gui, rel):
    with open(os.path.join(gui, *rel.split("/")), "rb") as fh:
        return fh.read()


def _sha(b):
    return hashlib.sha256(b).hexdigest()


def declare(gui, graphic_files, graphic_images, text_files, sv=(1, 1)):
    win = lambda rel: "gui\\" + rel.replace("/", "\\")
    table = {"about": "the pack version line",
             "text_pack": {"shape_version": sv[1], "files": [win(r) for r in sorted(text_files)]},
             "graphic_pack": {"shape_version": sv[0], "files": [win(r) for r in sorted(graphic_files)],
                              "images": [{"name": os.path.basename(r), "file": win(r), "bytes": len(d), "sha256": _sha(d)}
                                         for r, d in sorted(graphic_images.items())]}}
    _put(gui, "ids/pack-versions.json", (json.dumps(table, indent=1) + "\n").encode())


def rows_from_disk(gui):
    """The manifest rows the documented writer would cut: name | pack | shape version | bytes | sha256, sorted."""
    table = json.loads(_get(gui, "ids/pack-versions.json"))
    entries = []
    for pack in ("graphic_pack", "text_pack"):
        e = table[pack]
        names = {f.split("\\", 1)[1].replace("\\", "/") for f in e["files"]}
        names |= {i["file"].split("\\", 1)[1].replace("\\", "/") for i in e.get("images", [])}
        for n in names:
            entries.append((pack, n, e["shape_version"]))
    out = []
    for pack, n, sv in sorted(entries):
        raw = _get(gui, n)
        out.append("%s | %s | %d | %d | %s" % (n, pack, sv, len(raw), _sha(raw)))
    return out


def write_manifest(gui, body, rid=None, ver=FV, sha=None, release=None, eol="\n", final=True, omit_release=False):
    if release is None:
        release = "RELEASE | %s | %s | %s" % (rid or PIN[:8], ver, sha or _sha("\n".join(body).encode()))
    lines = list(body) + ([] if omit_release else [release])
    text = eol.join(lines) + (eol if final else "")
    _put(gui, "ids/bundle-manifest.txt", text.encode("utf-8"))


def manifest_lines(gui):
    return _get(gui, "ids/bundle-manifest.txt").decode().split("\n")[:-1]


def recut(gui, ver=FV, pin=PIN):
    _put(gui, "kit/PIN.txt", ("kit pin %s\nfiles 8\nbytes 100\n" % pin).encode())
    write_manifest(gui, rows_from_disk(gui), rid=pin[:8], ver=ver)


def _covered(root):
    """The installer's covered files by a WALK (the tool uses glob): prototype/**/*.py, words/words-*.json,
    scenarios/*.json, prototype/data/*.json and *.png; never under __pycache__."""
    out = []
    for dirpath, dirs, files in os.walk(root):
        rel_dir = os.path.relpath(dirpath, root).replace(os.sep, "/")
        if "__pycache__" in rel_dir.split("/"):
            continue
        for f in files:
            rel = f if rel_dir == "." else rel_dir + "/" + f
            if (rel.startswith("prototype/") and rel.endswith(".py")) \
               or (rel_dir == "words" and f.startswith("words-") and f.endswith(".json")) \
               or (rel_dir == "scenarios" and f.endswith(".json")) \
               or (rel_dir == "prototype/data" and (f.endswith(".json") or f.endswith(".png"))):
                out.append(rel)
    return sorted(out)


def _print12(root, rel):
    with open(os.path.join(root, *rel.split("/")), "rb") as fh:
        data = fh.read().replace(b"\r\n", b"\n")
    return hashlib.sha256(rel.encode() + data).hexdigest()[:12]


def recut_installer(gui):
    root = os.path.join(gui, "installer-prototype")
    files = {rel: _print12(root, rel) for rel in _covered(root)}
    doc = {"manifest": "mini", "form": "mini", "files": dict(sorted(files.items()))}
    _put(gui, "installer-prototype/prototype/manifest.json", (json.dumps(doc, indent=1) + "\n").encode())
    return files


def build_mini(base):
    gui = os.path.join(base, "gui")
    os.makedirs(gui)
    for rel, d in {**GRAPHIC_FILES, **GRAPHIC_IMAGES, **TEXT_FILES}.items():
        _put(gui, rel, d)
    for rel, d in INSTALLER_FILES.items():
        _put(gui, "installer-prototype/" + rel, d)
    declare(gui, GRAPHIC_FILES, GRAPHIC_IMAGES, TEXT_FILES)
    recut(gui)
    recut_installer(gui)
    return gui


def build_images(base, tag="img"):
    d = os.path.join(base, tag)
    os.makedirs(d)
    for n, b in (("body.img", b"BODY" * 100), ("sealed.img", b"SEALED" * 50), ("core.img", b"\x00CORE\r\n" * 70)):
        with open(os.path.join(d, n), "wb") as fh:
            fh.write(b)
    return d


def founding_pack(base, version=FV):
    p = os.path.join(base, "founding-pack.json")
    with open(p, "w") as fh:
        json.dump({"founding_version": version, "rules": []}, fh)
    return p


class _Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="fb1-")
        cls.gui = build_mini(cls.tmp)
        cls.images = build_images(cls.tmp)
        cls.pack = founding_pack(cls.tmp)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def copy(self):
        """A fresh copy of the accepted miniature (gui + images + pack)."""
        d = tempfile.mkdtemp(prefix="fb1c-")
        self.addCleanup(shutil.rmtree, d, True)
        shutil.copytree(self.tmp, d, dirs_exist_ok=True)
        return d, os.path.join(d, "gui"), os.path.join(d, "img"), os.path.join(d, "founding-pack.json")


# ---- A1: the manifest plants --------------------------------------------------------------------------------------

def _row(gui, n):
    return manifest_lines(gui)[n - 1]


def _set_row(gui, n, text):
    lines = manifest_lines(gui)
    lines[n - 1] = text
    write_manifest(gui, lines[:-1], release=lines[-1])


def _mut_lines(gui, fn):
    lines = manifest_lines(gui)
    body = fn(lines[:-1])
    write_manifest(gui, body, rid=PIN[:8])        # RELEASE re-cut over the changed rows: only the plant is wrong


def _bump_size(row):
    parts = row.split(" | ")
    parts[3] = str(int(parts[3]) + 1)
    return " | ".join(parts)


def _flip(gui, rel):
    b = bytearray(_get(gui, rel))
    b[0] ^= 0x01
    _put(gui, rel, bytes(b))


def _crlf_cut_manifest(gui, rel):
    """The finding of the plan: a manifest cut from a Windows tree (CRLF form) over a checkout that is LF."""
    lines = manifest_lines(gui)
    crlf = _get(gui, rel).replace(b"\n", b"\r\n")
    for i, l in enumerate(lines[:-1]):
        if l.startswith(rel + " | "):
            name, pack, sv, _, _ = l.split(" | ")
            lines[i] = "%s | %s | %s | %d | %s" % (name, pack, sv, len(crlf), _sha(crlf))
    write_manifest(gui, lines[:-1], rid=PIN[:8])


def _declare_changed(gui, **kw):
    t = dict(graphic_files=GRAPHIC_FILES, graphic_images=GRAPHIC_IMAGES, text_files=TEXT_FILES)
    t.update(kw)
    declare(gui, **t)


WORDS = "installer-prototype/words/words-lang.json"
# (label, mutate(gui) or None, founding version asked, expected code, expected line or None)
A1_PLANTS = [
    ("GUI tree absent", lambda g: shutil.rmtree(g), FV, "GUI_ABSENT", 0),
    ("manifest absent", lambda g: os.remove(os.path.join(g, "ids", "bundle-manifest.txt")), FV, "MANIFEST_ABSENT", 0),
    ("manifest not utf-8", lambda g: _put(g, "ids/bundle-manifest.txt", b"\xff\xfe\n"), FV, "MANIFEST_ENCODING", 1),
    ("a CR in the manifest", lambda g: write_manifest(g, manifest_lines(g)[:-1], release=manifest_lines(g)[-1], eol="\r\n"),
     FV, "MANIFEST_CR", 1),
    ("no final LF", lambda g: write_manifest(g, manifest_lines(g)[:-1], release=manifest_lines(g)[-1], final=False),
     FV, "MANIFEST_NO_FINAL_LF", 9),
    ("no RELEASE line last", lambda g: write_manifest(g, manifest_lines(g)[:-1], omit_release=True),
     FV, "MANIFEST_NO_RELEASE", 8),
    ("ZERO rows (only a RELEASE line)", lambda g: write_manifest(g, [], rid=PIN[:8]), FV, "MANIFEST_ZERO_ROWS", 1),
    ("a row not of the shape", lambda g: _set_row(g, 2, "kit/x | graphic_pack | 1 | 5"), FV, "ROW_SHAPE", 2),
    ("a pack that is not graphic_pack or text_pack",
     lambda g: _set_row(g, 1, _row(g, 1).replace("graphic_pack", "video_pack")), FV, "PACK_UNKNOWN", 1),
    ("a row's shape version other than 1",
     lambda g: _set_row(g, 1, _row(g, 1).replace(" | graphic_pack | 1 |", " | graphic_pack | 2 |")), FV, "SHAPE_VERSION", 1),
    ("pack-versions.json declares shape_version 2 for text_pack",
     lambda g: declare(g, GRAPHIC_FILES, GRAPHIC_IMAGES, TEXT_FILES, sv=(1, 2)), FV, "PACK_SHAPE_VERSION", 4),
    ("a name with a leading slash", lambda g: _set_row(g, 1, "/etc/hosts" + _row(g, 1)[_row(g, 1).index(" | "):]),
     FV, "NAME_UNSAFE", 1),
    ("a name with ..", lambda g: _set_row(g, 1, "kit/../x" + _row(g, 1)[_row(g, 1).index(" | "):]), FV, "NAME_UNSAFE", 1),
    ("a name with a backslash", lambda g: _set_row(g, 1, "kit\\shapes.json" + _row(g, 1)[_row(g, 1).index(" | "):]),
     FV, "NAME_UNSAFE", 1),
    ("a file missing", lambda g: os.remove(os.path.join(g, "kit", "blocks.json")), FV, "FILE_MISSING", 2),
    ("a size that differs (manifest says one more)",
     lambda g: _set_row(g, 3, _bump_size(_row(g, 3))),
     FV, "SIZE_DIFFERS", 3),
    ("a sha256 that differs (one byte flipped in a file)", lambda g: _flip(g, "kit/shapes.json"), FV, "SHA256_DIFFERS", 3),
    ("words-lang.json in CRLF form on disk (the K1 A strict plant)",
     lambda g: _put(g, WORDS, _get(g, WORDS).replace(b"\n", b"\r\n")), FV, "SHA256_DIFFERS", 8),
    ("words-lang.json cut CRLF in the manifest over an LF checkout (the finding's direction)",
     lambda g: _crlf_cut_manifest(g, WORDS), FV, "SHA256_DIFFERS", 8),
    ("rows out of order", lambda g: _mut_lines(g, lambda b: b[:3] + [b[4], b[3]] + b[5:]), FV, "ROW_ORDER", 5),
    ("a row repeated", lambda g: _mut_lines(g, lambda b: b[:2] + [b[1]] + b[2:]), FV, "ROW_ORDER", 3),
    ("a file added (declared and present, no manifest row)",
     lambda g: (_put(g, "ids/lists/c.csv", b"c\n"), _declare_changed(g, text_files={**TEXT_FILES, "ids/lists/c.csv": b"c\n"})),
     FV, "NAME_SET", 7),
    ("a file dropped (a manifest row removed)", lambda g: _mut_lines(g, lambda b: b[:5] + b[6:]), FV, "NAME_SET", 6),
    ("a row for a file nothing declares",
     lambda g: _declare_changed(g, text_files={k: v for k, v in TEXT_FILES.items() if k != "ids/lists/b.txt"}),
     FV, "NAME_SET", 6),
    ("a RELEASE line of the wrong shape",
     lambda g: write_manifest(g, manifest_lines(g)[:-1], release="RELEASE | nothex | 1.85.0 | abc"), FV, "RELEASE_SHAPE", 9),
    ("a RELEASE sha that is not the sha of the rows above",
     lambda g: write_manifest(g, manifest_lines(g)[:-1], rid=PIN[:8], sha="0" * 64), FV, "RELEASE_SHA", 9),
    ("a RELEASE id that is not the first 8 hex of the kit pin",
     lambda g: write_manifest(g, manifest_lines(g)[:-1], rid="deadbeef"), FV, "RELEASE_ID", 9),
    ("a kit/PIN.txt without 'kit pin <64 hex>' first", lambda g: _put(g, "kit/PIN.txt", b"files 1005\n"), FV, "PIN_FILE", 9),
    ("a kit/PIN.txt absent", lambda g: os.remove(os.path.join(g, "kit", "PIN.txt")), FV, "PIN_FILE", 9),
    ("a founding version that is not ours (the control is accepted at its own)", None, "1.85.1", "FOUNDING_VERSION", 9),
    ("ids/pack-versions.json absent", lambda g: os.remove(os.path.join(g, "ids", "pack-versions.json")), FV, "PACK_VERSIONS", 0),
    ("ids/pack-versions.json not json", lambda g: _put(g, "ids/pack-versions.json", b"{not json"), FV, "PACK_VERSIONS", 0),
]

# (label, mutate(gui), expected code)
A2_PLANTS = [
    ("fingerprint file absent", lambda g: os.remove(os.path.join(g, "installer-prototype", "prototype", "manifest.json")),
     "INSTALLER_ABSENT"),
    ("fingerprint file not json", lambda g: _put(g, "installer-prototype/prototype/manifest.json", b"{no"), "INSTALLER_SHAPE"),
    ("fingerprint file without a files object", lambda g: _put(g, "installer-prototype/prototype/manifest.json", b'{"files": 3}'),
     "INSTALLER_SHAPE"),
    ("a name that leaves the folder", lambda g: _put(g, "installer-prototype/prototype/manifest.json",
                                                    json.dumps({"files": {"../x.py": "0" * 12}}).encode()), "INSTALLER_NAME_UNSAFE"),
    ("a print that is not 12 lowercase hex", lambda g: _put(g, "installer-prototype/prototype/manifest.json",
                                                            json.dumps({"files": {"prototype/app.py": "XYZ"}}).encode()),
     "INSTALLER_PRINT_SHAPE"),
    ("one byte added to a file", lambda g: _put(g, "installer-prototype/prototype/app.py",
                                                _get(g, "installer-prototype/prototype/app.py") + b"#"), "INSTALLER_MISMATCH"),
    ("a covered file added", lambda g: _put(g, "installer-prototype/prototype/extra.py", b"x = 1\n"), "INSTALLER_UNNAMED"),
    ("a named file removed", lambda g: os.remove(os.path.join(g, "installer-prototype", "scenarios", "s1.json")),
     "INSTALLER_FILE_ABSENT"),
    ("a named file that is not of the covered patterns",
     lambda g: (_put(g, "installer-prototype/notes.txt", b"n\n"),
                _put(g, "installer-prototype/prototype/manifest.json", json.dumps(
                    {"files": {**json.loads(_get(g, "installer-prototype/prototype/manifest.json"))["files"],
                               "notes.txt": _print12(os.path.join(g, "installer-prototype"), "notes.txt")}}).encode())),
     "INSTALLER_NOT_COVERED"),
]

# codes planted outside the two tables
EXTRA_CODES = {"FOUNDING_PACK", "IMAGE_MISSING", "OUT_IN_GUI"}


class TestA0MiniatureAccepted(_Base):
    def test_a0_iv_the_miniature_is_accepted(self):
        man = vb.verify_manifest(self.gui, FV)
        inst = vb.verify_installer(self.gui)
        print("A0 (iv) the miniature tree is ACCEPTED: manifest rows=%d (graphic %d, text %d) release=%s kit_pin=%s…; "
              "installer files=%d" % (len(man["rows"]), len(man["pack_rows"]["graphic_pack"]), len(man["pack_rows"]["text_pack"]),
                                      man["release"], man["kit_pin"][:8], inst["count"]))
        self.assertEqual((len(man["pack_rows"]["graphic_pack"]), len(man["pack_rows"]["text_pack"])), (3, 5))
        self.assertEqual(man["release"][:2], (PIN[:8], FV))
        self.assertEqual(inst["count"], 5)
        self.assertEqual(len(GRAPHIC_FILES) + len(GRAPHIC_IMAGES) + len(TEXT_FILES), 8)

    def test_a0_iv_the_binary_row_keeps_its_crlf_bytes_and_is_accepted(self):
        self.assertIn(b"\r\n", PNG)
        self.assertEqual(vb.verify_manifest(self.gui, FV)["rows"][0].split(" | ")[0], "design-system/screens/mark.png")


class TestA1ManifestRefusals(_Base):
    def test_a1_every_plant_reds_with_its_own_code_and_line(self):
        table = []
        for label, mut, fv, code, line in A1_PLANTS:
            with self.subTest(label):
                d, gui, _, _ = self.copy()
                vb.verify_manifest(gui, FV)                    # the control: the untouched copy is ACCEPTED first
                if mut:
                    mut(gui)
                with self.assertRaises(vb.Refusal) as cm:
                    vb.verify_manifest(gui, fv)
                r = cm.exception
                self.assertEqual(r.code, code, "%s: got %s: %s" % (label, r.code, r.message))
                if line is not None:
                    self.assertEqual(r.line, line, "%s: line" % label)
                self.assertTrue(r.message)
                table.append((label, r.code, r.line, r.message))
        print("A1 REFUSAL TABLE (%d plants; each control accepted first):" % len(table))
        for label, code, line, msg in table:
            print("  %-86s | %-22s | line %-2s | %s" % (label, code, line, msg))

    def test_a1_a_text_file_in_crlf_form_is_a_sha256_refusal_not_a_second_accepted_form(self):
        d, gui, _, _ = self.copy()
        _put(gui, WORDS, _get(gui, WORDS).replace(b"\n", b"\r\n"))
        with self.assertRaises(vb.Refusal) as cm:
            vb.verify_manifest(gui, FV)
        self.assertEqual(cm.exception.code, "SHA256_DIFFERS")
        self.assertIn("words-lang.json", cm.exception.message)

    def test_a1_one_row_is_accepted_the_lone_row_case(self):
        d = tempfile.mkdtemp(prefix="fb1-lone-")
        self.addCleanup(shutil.rmtree, d, True)
        gui = os.path.join(d, "gui")
        os.makedirs(gui)
        _put(gui, "kit/only.json", b'{"shape_version": 1}\n')
        declare(gui, {"kit/only.json": b""}, {}, {})
        recut(gui)
        man = vb.verify_manifest(gui, FV)
        print("A1 the lone-row case ACCEPTED: rows=%s release=%s" % (man["rows"], man["release"]))
        self.assertEqual(len(man["rows"]), 1)
        self.assertEqual(man["pack_rows"]["text_pack"], [])

    def test_a1_the_control_at_its_own_version_and_refused_at_the_next(self):
        vb.verify_manifest(self.gui, FV)
        with self.assertRaises(vb.Refusal) as cm:
            vb.verify_manifest(self.gui, "1.85.1")
        self.assertEqual(cm.exception.code, "FOUNDING_VERSION")
        self.assertIn("1.85.0", cm.exception.message)
        self.assertIn("1.85.1", cm.exception.message)

    def test_a1_a_refusal_names_the_FIRST_failing_line(self):
        d, gui, _, _ = self.copy()
        _flip(gui, "kit/shapes.json")                          # row 3
        _flip(gui, "kit/blocks.json")                          # row 2: earlier
        with self.assertRaises(vb.Refusal) as cm:
            vb.verify_manifest(gui, FV)
        self.assertEqual((cm.exception.code, cm.exception.line), ("SHA256_DIFFERS", 2))


class TestA2InstallerLogic(_Base):
    def test_a2_the_miniature_verifies(self):
        inst = vb.verify_installer(self.gui)
        self.assertEqual(sorted(inst["files"]), sorted(_covered(os.path.join(self.gui, "installer-prototype"))))
        self.assertEqual(inst["files"], json.loads(_get(self.gui, "installer-prototype/prototype/manifest.json"))["files"])

    def test_a2_every_plant_reds_with_its_own_code(self):
        print("A2 INSTALLER PLANTS:")
        for label, mut, code in A2_PLANTS:
            with self.subTest(label):
                d, gui, _, _ = self.copy()
                vb.verify_installer(gui)                       # control accepted first
                mut(gui)
                with self.assertRaises(vb.Refusal) as cm:
                    vb.verify_installer(gui)
                self.assertEqual(cm.exception.code, code, "%s: %s" % (label, cm.exception.message))
                print("  %-60s | %-24s | %s" % (label, cm.exception.code, cm.exception.message))

    def test_a2_controls_pycache_ignored_and_crlf_normalised(self):
        d, gui, _, _ = self.copy()
        _put(gui, "installer-prototype/prototype/__pycache__/app.cpython-312.py", b"junk\n")
        _put(gui, "installer-prototype/prototype/app.py",
             _get(gui, "installer-prototype/prototype/app.py").replace(b"\n", b"\r\n"))
        self.assertEqual(vb.verify_installer(gui)["count"], 5)     # the formula takes CRLF as LF; __pycache__ is not covered

    def test_a2_the_print_formula_is_pinned_to_the_documented_sentence(self):
        root = os.path.join(self.gui, "installer-prototype")
        want = hashlib.sha256(b"prototype/app.py" + b"def run():\n    return 1\n").hexdigest()[:12]
        self.assertEqual(vb._file_print(root, "prototype/app.py"), want)


# ---- A3: the five slots -------------------------------------------------------------------------------------------

def _expected_blocks(gui, images, fv=FV):
    """The plan's A3 grammar, one sentence at a time, re-computed here from the disk."""
    img = "".join("%s %s\n" % (n, _sha(_slurp(os.path.join(images, n)))) for n in ("body.img", "sealed.img", "core.img"))
    prints = json.loads(_get(gui, "installer-prototype/prototype/manifest.json"))["files"]
    inst = "".join("%s %s\n" % (p, prints[p]) for p in sorted(prints, key=lambda s: s.encode()))
    rows = [l for l in manifest_lines(gui)[:-1]]
    g = [l for l in rows if l.split(" | ")[1] == "graphic_pack"]
    t = [l for l in rows if l.split(" | ")[1] == "text_pack"]
    rel = manifest_lines(gui)[-1].split(" | ")
    pin = _get(gui, "kit/PIN.txt").decode().split("\n")[0].split()[2]
    return ["awig-os | 3 | %s | -" % _sha(img.encode()),
            "installer-logic | %d | %s | -" % (len(prints), _sha(inst.encode())),
            "desktop-logic | 0 | EMPTY | -",
            "graphic-pack | %d | %s | 1" % (len(g), _sha("\n".join(g).encode())),
            "text-pack | %d | %s | 1" % (len(t), _sha("\n".join(t).encode())),
            "PIN | %s | %s | %s" % (pin, rel[3], fv)]


def five_slot_check(text):
    """The five-slot-line check: returns a list of defects (empty = holds)."""
    bad = []
    if not text.endswith("\n") or "\r" in text:
        bad.append("not LF-terminated LF-only")
    lines = text.split("\n")[:-1]
    if len(lines) != 6:
        bad.append("%d lines, want 6" % len(lines))
        return bad
    names = [l.split(" | ")[0] for l in lines[:5]]
    if names != ["awig-os", "installer-logic", "desktop-logic", "graphic-pack", "text-pack"]:
        bad.append("slot lines %r" % names)
    for l in lines[:5]:
        if len(l.split(" | ")) != 4:
            bad.append("fields of %r" % l)
    if "desktop-logic | 0 | EMPTY | -" not in lines:
        bad.append("the desktop's EMPTY slot is absent")
    if not re.fullmatch(r"PIN \| [0-9a-f]{64} \| [0-9a-f]{64} \| \d+\.\d+\.\d+", lines[5]):
        bad.append("PIN line %r" % lines[5])
    return bad


class TestA3FiveSlots(_Base):
    def test_a3_the_grammar_is_recomputed_independently_and_byte_equal(self):
        text = vb.blocks_file(self.gui, self.pack, self.images)
        self.assertEqual(text, "\n".join(_expected_blocks(self.gui, self.images)) + "\n")
        self.assertEqual(five_slot_check(text), [])
        print("A3 the blocks file of the miniature:\n" + text, end="")

    def test_a3_two_runs_are_byte_equal_hash_printed_twice(self):
        a = vb.blocks_file(self.gui, self.pack, self.images)
        b = vb.blocks_file(self.gui, self.pack, self.images)
        print("A3 blocks file sha256, run 1: %s" % _sha(a.encode()))
        print("A3 blocks file sha256, run 2: %s" % _sha(b.encode()))
        self.assertEqual(a, b)

    def test_a3_the_desktop_slot_is_explicitly_empty_and_the_pin_line_carries_both_pins(self):
        text = vb.blocks_file(self.gui, self.pack, self.images)
        self.assertIn("\ndesktop-logic | 0 | EMPTY | -\n", text)
        pin_line = text.split("\n")[5].split(" | ")
        self.assertEqual(pin_line[1], PIN)                                       # the kit pin (K2)
        self.assertEqual(pin_line[2], manifest_lines(self.gui)[-1].split(" | ")[3])   # the RELEASE sha (K2)
        self.assertEqual(pin_line[3], FV)

    def test_a3_a_changed_input_changes_exactly_its_slot(self):
        base = vb.blocks_file(self.gui, self.pack, self.images).split("\n")[:5]
        names = [l.split(" | ")[0] for l in base]
        changes = {
            "awig-os": lambda d, g, i: _flip_file(os.path.join(i, "core.img")),
            "installer-logic": lambda d, g, i: (_put(g, "installer-prototype/prototype/app.py", b"def run():\n    return 2\n"),
                                                recut_installer(g)),
            "graphic-pack": lambda d, g, i: (_put(g, "kit/blocks.json", b'{"shape_version": 1, "n": "CHANGED"}\n'), recut(g)),
            "text-pack": lambda d, g, i: (_put(g, "ids/lists/a.csv", b"a,b\n9,9\n"), recut(g)),
        }
        print("A3 PER-SLOT CHANGE TEST (one input changed per run; the other slot lines compared):")
        for slot, change in changes.items():
            with self.subTest(slot):
                d, gui, images, pack = self.copy()
                change(d, gui, images)
                now = vb.blocks_file(gui, pack, images).split("\n")[:5]
                diff = [names[k] for k in range(5) if now[k] != base[k]]
                print("  change under %-16s -> slots changed: %s" % (slot, diff))
                self.assertEqual(diff, [slot])
        # the desktop slot has no input to change: it is the same line in every run above (compared in the lines
        # of `diff`: it never appears), and in the base
        self.assertEqual(base[2], "desktop-logic | 0 | EMPTY | -")

    def test_a3_a_missing_image_is_a_refusal(self):
        for name in vb.IMAGE_NAMES:
            with self.subTest(name):
                d, gui, images, pack = self.copy()
                os.remove(os.path.join(images, name))
                with self.assertRaises(vb.Refusal) as cm:
                    vb.blocks_file(gui, pack, images)
                self.assertEqual(cm.exception.code, "IMAGE_MISSING")
                self.assertIn(name, cm.exception.message)

    def test_a3_the_founding_pack_is_read_or_refused(self):
        d, gui, images, pack = self.copy()
        for label, content in (("absent", None), ("not json", "{x"), ("no key", '{"a": 1}'), ("not dotted", '{"founding_version": "v1"}')):
            with self.subTest(label):
                if content is None:
                    os.remove(pack)
                else:
                    with open(pack, "w") as fh:
                        fh.write(content)
                with self.assertRaises(vb.Refusal) as cm:
                    vb.blocks_file(gui, pack, images)
                self.assertEqual(cm.exception.code, "FOUNDING_PACK")

    def test_a3_no_blocks_file_for_a_tree_that_does_not_verify(self):
        d, gui, images, pack = self.copy()
        _flip(gui, "kit/shapes.json")
        with self.assertRaises(vb.Refusal) as cm:
            vb.blocks_file(gui, pack, images)
        self.assertEqual(cm.exception.code, "SHA256_DIFFERS")
        d2, gui2, images2, pack2 = self.copy()
        _put(gui2, "installer-prototype/prototype/app.py", b"changed\n")
        with self.assertRaises(vb.Refusal) as cm:
            vb.blocks_file(gui2, pack2, images2)
        self.assertEqual(cm.exception.code, "INSTALLER_MISMATCH")

    def test_a3_PLANT_a_tool_that_drops_the_desktop_line_fails_the_five_slot_check(self):
        good = vb.blocks_file(self.gui, self.pack, self.images)
        self.assertEqual(five_slot_check(good), [])
        # (a) the module's own slot order with the desktop removed: its output must FAIL the check
        with unittest.mock.patch.object(vb, "SLOT_ORDER", tuple(s for s in vb.SLOT_ORDER if s != "desktop-logic")):
            dropped = vb.blocks_file(self.gui, self.pack, self.images)
        defects = five_slot_check(dropped)
        self.assertTrue(defects, "the five-slot check passed a file without the desktop line")
        # (b) the line struck from the text, and a slot line replaced by a non-empty desktop line
        self.assertTrue(five_slot_check(good.replace("desktop-logic | 0 | EMPTY | -\n", "")))
        self.assertTrue(five_slot_check(good.replace("desktop-logic | 0 | EMPTY | -", "desktop-logic | 1 | " + "0" * 64 + " | -")))
        print("A3 the planted drop of the desktop line is refused by the check: %s" % defects)

    def test_a3_the_command_line_exit_codes_and_stdout(self):
        d, gui, images, pack = self.copy()
        ok = subprocess.run([sys.executable, _TOOL, "--gui", gui, "--founding-pack", pack, "--images", images],
                            capture_output=True, text=True)
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.assertEqual(ok.stdout, vb.blocks_file(gui, pack, images))
        self.assertIn("MANIFEST OK", ok.stderr)
        self.assertIn("CAP desktop-logic: EMPTY", ok.stderr)
        _flip(gui, "kit/shapes.json")
        bad = subprocess.run([sys.executable, _TOOL, "--gui", gui, "--founding-pack", pack, "--images", images],
                             capture_output=True, text=True)
        self.assertEqual(bad.returncode, 3)
        self.assertEqual(bad.stdout, "")
        self.assertRegex(bad.stderr, r"REFUSED SHA256_DIFFERS line 3: kit/shapes.json")
        self.assertIn("CAP desktop-logic: EMPTY", bad.stderr)         # the caps print with a refusal too

    def test_a3_out_writes_a_file_but_never_inside_the_gui_tree(self):
        d, gui, images, pack = self.copy()
        out = os.path.join(d, "blocks.txt")
        r = subprocess.run([sys.executable, _TOOL, "--gui", gui, "--founding-pack", pack, "--images", images, "--out", out],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(_slurp(out).decode("utf-8"), vb.blocks_file(gui, pack, images))
        self.assertIn(_sha(_slurp(out)), r.stderr)
        for inside in (os.path.join(gui, "blocks.txt"), os.path.join(gui, "kit", "x.txt")):
            before = _snapshot(gui)
            r = subprocess.run([sys.executable, _TOOL, "--gui", gui, "--founding-pack", pack, "--images", images, "--out", inside],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 3)
            self.assertIn("REFUSED OUT_IN_GUI", r.stderr)
            self.assertFalse(os.path.exists(inside))
            self.assertEqual(_snapshot(gui), before)


def _flip_file(path):
    b = bytearray(_slurp(path))
    b[0] ^= 0x01
    with open(path, "wb") as fh:
        fh.write(bytes(b))


def _slurp(path):
    with open(path, "rb") as fh:
        return fh.read()


def _snapshot(root):
    out = {}
    for dirpath, dirs, files in os.walk(root):
        for n in dirs + files:
            p = os.path.join(dirpath, n)
            st = os.stat(p)
            out[os.path.relpath(p, root)] = (st.st_mtime_ns, st.st_size, _sha(_slurp(p)) if os.path.isfile(p) else None)
    return out


# ---- A5: read-only, and every code planted -----------------------------------------------------------------------

_WRITERS = {"write_text", "write_bytes", "remove", "unlink", "rename", "rmdir", "mkdir", "makedirs", "utime",
            "chmod", "truncate", "rmtree", "copyfile", "copytree", "symlink", "touch", "removedirs"}
_WRITERS_ON_MODULES = {"replace", "copy", "move", "link"}      # ambiguous names (str.replace): a writer only on os / shutil


def writers_in(source):
    """[(enclosing function, what)] for every file-writing construct: an open() whose mode is not 'rb' and any call
    named like a writer."""
    tree = ast.parse(source)
    out = []

    class V(ast.NodeVisitor):
        def __init__(self):
            self.stack = []

        def visit_FunctionDef(self, n):
            self.stack.append(n.name)
            self.generic_visit(n)
            self.stack.pop()

        def visit_Call(self, n):
            where = self.stack[-1] if self.stack else "<module>"
            f = n.func
            if isinstance(f, ast.Name) and f.id == "open":
                mode = None
                if len(n.args) > 1 and isinstance(n.args[1], ast.Constant):
                    mode = n.args[1].value
                for kw in n.keywords:
                    if kw.arg == "mode" and isinstance(kw.value, ast.Constant):
                        mode = kw.value.value
                if mode != "rb":
                    out.append((where, "open mode %r" % (mode,)))
            elif isinstance(f, ast.Attribute) and (f.attr in _WRITERS or (
                    f.attr in _WRITERS_ON_MODULES and isinstance(f.value, ast.Name) and f.value.id in ("os", "shutil"))):
                out.append((where, "." + f.attr))
            elif isinstance(f, ast.Name) and f.id in _WRITERS:
                out.append((where, f.id))
            self.generic_visit(n)

    V().visit(tree)
    return out


class TestA5ReadOnlyAndCoverage(_Base):
    def test_a5_the_only_writer_in_the_tool_is_main_out(self):
        found = writers_in(_slurp(_TOOL).decode("utf-8"))
        print("A5 writers in tools/bundle/verify_bundle.py (AST):", found)
        self.assertEqual(found, [("main", "open mode 'w'")])

    def test_a5_PLANT_the_guard_can_fail(self):
        planted = "def verify_x(p):\n    open(p, 'w').write('x')\n"
        self.assertEqual(writers_in(planted), [("verify_x", "open mode 'w'")])
        self.assertEqual(writers_in("def f(p):\n    p.write_text('x')\n"), [("f", ".write_text")])
        self.assertEqual(writers_in("def f(p):\n    os.remove(p)\n"), [("f", ".remove")])
        self.assertEqual(writers_in("def f(p):\n    open(p, mode='ab')\n"), [("f", "open mode 'ab'")])
        self.assertEqual(writers_in("def f(p):\n    open(p, 'rb').read()\n"), [])
        self.assertEqual(writers_in("def f(p):\n    return p.replace(b'a', b'b')\n"), [])           # str.replace is not a writer
        self.assertEqual(writers_in("def f(p):\n    os.replace(p, p)\n"), [("f", ".replace")])

    def test_a5_a_run_leaves_the_gui_tree_byte_and_mtime_equal(self):
        d, gui, images, pack = self.copy()
        before = _snapshot(gui)
        time.sleep(0.01)
        vb.verify_manifest(gui, FV)
        vb.verify_installer(gui)
        vb.blocks_file(gui, pack, images)
        r = subprocess.run([sys.executable, _TOOL, "--gui", gui, "--founding-pack", pack, "--images", images],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(_snapshot(gui), before)
        print("A5 the miniature GUI tree after a run: %d paths, mtimes and bytes equal" % len(before))

    def test_a5_the_snapshot_can_fail(self):
        d, gui, _, _ = self.copy()
        before = _snapshot(gui)
        _put(gui, "kit/blocks.json", b"x")
        self.assertNotEqual(_snapshot(gui), before)

    def test_every_code_has_a_plant(self):
        """Every refusal code the module can raise appears in a plant table (A1, A2) or in the extra set."""
        tree = ast.parse(_slurp(_TOOL).decode("utf-8"))
        raised = set()
        for n in ast.walk(tree):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "Refusal" and n.args \
               and isinstance(n.args[0], ast.Constant):
                raised.add(n.args[0].value)
        planted = {p[3] for p in A1_PLANTS} | {p[2] for p in A2_PLANTS} | EXTRA_CODES
        print("A5 refusal codes in the tool: %d; planted: %d; unplanted: %s" % (len(raised), len(planted & raised), sorted(raised - planted)))
        self.assertEqual(sorted(raised - planted), [])
        self.assertEqual(sorted(planted - raised), [])

    def test_a5_the_standing_caps_are_printed(self):
        caps = vb.standing_caps(self.gui)
        self.assertTrue(any("desktop-logic: EMPTY" in c for c in caps))
        self.assertTrue(any("simulated marks" in c and "absent" in c for c in caps))        # the miniature has no marks file
        d, gui, _, _ = self.copy()
        _put(gui, "ids/lists/truth/simulated-marks-in-shapes.csv", b"# c\nplace,mark\nA,b\nC,d\n")
        self.assertEqual(vb.marks_row_count(gui), 2)


if __name__ == "__main__":
    unittest.main()
