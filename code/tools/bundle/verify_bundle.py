# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary
# (a reader that re-takes the content hashes of a bundle's blocks against a manifest and a fingerprint file and
# refuses by name, a bundle naming file with five slots, one hash per slot). C9-FB1
# (planning/exec/C9-FB1-THE-BUNDLE-IS-VERIFIED-BY-OUR-OWN-CODE.md; archi :6553 Q1-Q4, :6556 K1-K3, :6565).
# Hosted (Python) estate only, stdlib only, tools/ only: NOT an attested member (outside src/). It READS the GUI tree
# (every open there is mode "rb") and WRITES NOTHING there; its one write is --out, refused inside the GUI tree.
# NON-GOAL: no offensive capability. Validate by running the module. Full declaration: SCOPE-STATEMENT.md.
"""tools/bundle/verify_bundle.py — THE BUNDLE IS VERIFIED BY OUR OWN CODE (C9-FB1).

Given a GUI tree, our founding pack and a directory of the three awig-os images, name FIVE SLOTS with a content hash
each, or refuse by name with the first failing row.  Three readers, each its own function:

  verify_manifest(gui, founding_version)   the drawing estate's gui/ids/bundle-manifest.txt, re-taken row by row
  verify_installer(gui)                    the installer's gui/installer-prototype/prototype/manifest.json, re-taken
  blocks_file(gui, founding_pack, images)  the blocks file: five slot lines then one PIN line (K1-K3, archi :6556)

K1 (A) STRICT: one byte-form per hash.  A row's sha256 is taken over the file's RAW bytes; a text file whose LF was
turned into CRLF is a sha256 refusal.  Nothing here accepts a second form.  K2: a run's pin is the kit pin AND the
RELEASE sha, both recorded in the PIN line and both checked.  K3: the byte grammar of every slot is frozen in the
plan's A3 and restated at blocks_file.

THE DESKTOP'S SLOT IS EXPLICITLY EMPTY (design/61 B6: the desktop's logic is not a program yet): the line
`desktop-logic | 0 | EMPTY | -` is always written, and a writer that drops it is a defect the test plants.

STANDING CAPS (printed on every command-line run): the row count of ids/lists/truth/simulated-marks-in-shapes.csv
(the marks the pack carries; stage one proves the journey WITH them showing) and "desktop-logic: EMPTY".

Exit codes of the command line: 0 verified (the blocks file on stdout, or in --out); 3 REFUSED (one line
`REFUSED <CODE> line <n>: <message>` on stderr); 2 a usage error (argparse's own).
"""
import argparse
import csv
import hashlib
import io
import json
import os
import re
import sys

KNOWN_SHAPES = {"graphic_pack": (1,), "text_pack": (1,)}
SLOT_ORDER = ("awig-os", "installer-logic", "desktop-logic", "graphic-pack", "text-pack")
IMAGE_NAMES = ("body.img", "sealed.img", "core.img")
MANIFEST_REL = ("ids", "bundle-manifest.txt")
PACKVERSIONS_REL = ("ids", "pack-versions.json")
PIN_REL = ("kit", "PIN.txt")
INSTALLER_REL = ("installer-prototype", "prototype", "manifest.json")
MARKS_REL = ("ids", "lists", "truth", "simulated-marks-in-shapes.csv")
INSTALLER_PATTERNS = (("prototype", "**/*.py"), ("words", "words-*.json"), ("scenarios", "*.json"),
                      ("prototype/data", "*.json"), ("prototype/data", "*.png"))
PRINT_DIGITS = 12

LINE_RE = re.compile(r"^(\S+) \| (\S+) \| (\d+) \| (\d+) \| ([0-9a-f]{64})$")
RELEASE_RE = re.compile(r"^RELEASE \| ([0-9a-f]{8}) \| (\S+) \| ([0-9a-f]{64})$")
PIN_RE = re.compile(r"^kit pin ([0-9a-f]{64})\n")
VERSION_RE = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+")
PRINT_RE = re.compile(r"^[0-9a-f]{12}$")


class Refusal(Exception):
    """A refusal by name: .code is the stable name, .line the 1-based line of the first failing line (0 for a
    refusal that is not a line of one file), .message the sentence."""

    def __init__(self, code, line, message):
        self.code = code
        self.line = line
        self.message = message
        Exception.__init__(self, "%s line %s: %s" % (code, line, message))


# ---- small readers (every open of the GUI tree is "rb") --------------------------------------------------------

def _read(path):
    with open(path, "rb") as fh:
        return fh.read()


def _sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            chunk = fh.read(1 << 20)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _join(gui, parts):
    return os.path.join(gui, *parts)


def _safe_name(name):
    """A path inside the tree: relative, forward slashes, no empty part, no '..'."""
    if not name or name.startswith("/") or "\\" in name:
        return False
    parts = name.split("/")
    return all(p not in ("", "..", ".") for p in parts)


def _rel(rel):
    """pack-versions.json's own form (gui\\kit\\x.json) to the manifest's (kit/x.json)."""
    parts = rel.split("\\")
    if parts and parts[0] == "gui":
        parts = parts[1:]
    return "/".join(parts)


# ---- the founding version --------------------------------------------------------------------------------------

def read_founding_version(founding_pack):
    """Our own founding pack's `founding_version` (a dotted three-number version), or a refusal."""
    try:
        data = json.loads(_read(founding_pack).decode("utf-8"))
    except OSError:
        raise Refusal("FOUNDING_PACK", 0, "the founding pack %s cannot be read" % founding_pack)
    except ValueError:
        raise Refusal("FOUNDING_PACK", 0, "the founding pack %s is not readable json" % founding_pack)
    value = data.get("founding_version") if isinstance(data, dict) else None
    if not isinstance(value, str) or not VERSION_RE.fullmatch(value):
        raise Refusal("FOUNDING_PACK", 0, "the founding pack %s has no dotted three-number founding_version (%r)"
                      % (founding_pack, value))
    return value


# ---- THE MANIFEST ----------------------------------------------------------------------------------------------

def _pack_versions(gui):
    path = _join(gui, PACKVERSIONS_REL)
    try:
        table = json.loads(_read(path).decode("utf-8"))
    except OSError:
        raise Refusal("PACK_VERSIONS", 0, "ids/pack-versions.json is absent or unreadable (%s)" % path)
    except ValueError:
        raise Refusal("PACK_VERSIONS", 0, "ids/pack-versions.json is not readable json")
    if not isinstance(table, dict):
        raise Refusal("PACK_VERSIONS", 0, "ids/pack-versions.json is not an object")
    return table


def _expected_entries(table):
    """[(name, pack, shape_version)] sorted by (pack, name): each known pack's files UNION its images' files."""
    out = []
    for pack in sorted(KNOWN_SHAPES):
        entry = table.get(pack)
        if not isinstance(entry, dict):
            continue
        names = {_rel(f) for f in entry.get("files", [])}
        names |= {_rel(i["file"]) for i in entry.get("images", []) if isinstance(i, dict) and "file" in i}
        out += [(n, pack, entry.get("shape_version")) for n in sorted(names)]
    return sorted(out, key=lambda e: (e[1], e[0]))


def verify_manifest(gui, founding_version):
    """Re-take gui/ids/bundle-manifest.txt against the tree.  Returns {"rows": [row text], "pack_rows": {pack:
    [row text]}, "release": (id, version, sha), "kit_pin": 64 hex}, or raises ONE Refusal naming the first failing
    line and a code.  STRICT (K1 A): every sha256 is over the file's raw bytes."""
    if not os.path.isdir(gui):
        raise Refusal("GUI_ABSENT", 0, "the GUI tree %s is absent" % gui)
    mpath = _join(gui, MANIFEST_REL)
    try:
        raw_manifest = _read(mpath)
    except OSError:
        raise Refusal("MANIFEST_ABSENT", 0, "ids/bundle-manifest.txt is absent (%s)" % mpath)
    try:
        text = raw_manifest.decode("utf-8")
    except UnicodeDecodeError:
        raise Refusal("MANIFEST_ENCODING", 1, "the manifest is not utf-8")
    if "\r" in text:
        raise Refusal("MANIFEST_CR", text[:text.index("\r")].count("\n") + 1, "the manifest has a CR; it is LF only")
    if not text.endswith("\n"):
        raise Refusal("MANIFEST_NO_FINAL_LF", len(text.split("\n")), "the manifest does not end with LF")
    lines = text[:-1].split("\n")
    if not lines[-1].startswith("RELEASE"):
        raise Refusal("MANIFEST_NO_RELEASE", len(lines), "the manifest does not close with the RELEASE line")
    body = lines[:-1]
    if not body:
        raise Refusal("MANIFEST_ZERO_ROWS", 1, "the manifest holds a RELEASE line and no row")
    table = _pack_versions(gui)
    for pack in sorted(KNOWN_SHAPES):
        entry = table.get(pack)
        sv = entry.get("shape_version") if isinstance(entry, dict) else None
        if sv not in KNOWN_SHAPES[pack]:
            first = next((i for i, l in enumerate(body, 1) if l.split(" | ")[1:2] == [pack]), len(lines))
            raise Refusal("PACK_SHAPE_VERSION", first,
                          "ids/pack-versions.json declares shape_version %r for %s; this reader knows %s"
                          % (sv, pack, list(KNOWN_SHAPES[pack])))
    parsed = []
    for i, line in enumerate(body, 1):
        m = LINE_RE.match(line)
        if not m:
            raise Refusal("ROW_SHAPE", i, "not of the shape name | pack | shape version | bytes | sha256: %r" % line)
        name, pack, sv, size, sha = m.group(1), m.group(2), int(m.group(3)), int(m.group(4)), m.group(5)
        if pack not in KNOWN_SHAPES:
            raise Refusal("PACK_UNKNOWN", i, "pack %r is not a pack this reader knows (%s)" % (pack, name))
        if sv not in KNOWN_SHAPES[pack]:
            raise Refusal("SHAPE_VERSION", i, "shape version %d of pack %r is not one this reader knows (%s)"
                          % (sv, pack, name))
        if not _safe_name(name):
            raise Refusal("NAME_UNSAFE", i, "the name %s is not a path inside the GUI tree" % name)
        try:
            raw = _read(_join(gui, name.split("/")))
        except OSError:
            raise Refusal("FILE_MISSING", i, "%s does not exist" % name)
        # sha256 first, so a text file whose LF became CRLF is named for what it is, a sha256 that differs
        if _sha(raw) != sha:
            raise Refusal("SHA256_DIFFERS", i, "%s has a sha256 other than the manifest's (raw bytes, one form: K1 A)"
                          % name)
        if len(raw) != size:
            raise Refusal("SIZE_DIFFERS", i, "%s is %d bytes, the manifest says %d" % (name, len(raw), size))
        parsed.append((name, pack, sv))
    keys = [(p, n) for n, p, _ in parsed]
    for i in range(1, len(keys)):
        if keys[i] <= keys[i - 1]:
            raise Refusal("ROW_ORDER", i + 1, "%s is out of order or repeated (the order is pack, then name)"
                          % parsed[i][0])
    expected = _expected_entries(table)
    for i in range(max(len(expected), len(parsed))):
        got = parsed[i] if i < len(parsed) else None
        want = expected[i] if i < len(expected) else None
        if got != want:
            raise Refusal("NAME_SET", i + 1, "pack-versions.json declares %s here, the manifest has %s"
                          % (want[0] if want else "nothing", got[0] if got else "nothing"))
    n = len(lines)
    rm = RELEASE_RE.match(lines[-1])
    if not rm:
        raise Refusal("RELEASE_SHAPE", n, "the release line is not of the shape RELEASE | id | version | sha256")
    rid, ver, sha = rm.groups()
    if _sha("\n".join(body).encode("utf-8")) != sha:
        raise Refusal("RELEASE_SHA", n, "the release line's sha256 is not the sha256 of the rows above it")
    try:
        pin_text = _read(_join(gui, PIN_REL)).decode("utf-8")
    except (OSError, UnicodeDecodeError):
        raise Refusal("PIN_FILE", n, "kit/PIN.txt is absent or unreadable")
    pm = PIN_RE.match(pin_text)
    if not pm:
        raise Refusal("PIN_FILE", n, "kit/PIN.txt has no 'kit pin <64 hex>' first line")
    kit_pin = pm.group(1)
    if rid != kit_pin[:8]:
        raise Refusal("RELEASE_ID", n, "the release id %s is not the first 8 hex of the kit pin %s" % (rid, kit_pin[:8]))
    if ver != founding_version:
        raise Refusal("FOUNDING_VERSION", n, "the release line's founding version %s is not our founding_version %s"
                      % (ver, founding_version))
    pack_rows = {p: [] for p in sorted(KNOWN_SHAPES)}
    for (name, pack, sv), line in zip(parsed, body):
        pack_rows[pack].append(line)
    return {"rows": body, "pack_rows": pack_rows, "release": (rid, ver, sha), "kit_pin": kit_pin}


# ---- THE INSTALLER'S LOGIC -------------------------------------------------------------------------------------

def _file_print(root, rel):
    """sha256 over the path relative to installer-prototype, then the text (CRLF as LF); first 12 hex."""
    h = hashlib.sha256()
    h.update(rel.encode("utf-8"))
    h.update(_read(os.path.join(root, *rel.split("/"))).replace(b"\r\n", b"\n"))
    return h.hexdigest()[:PRINT_DIGITS]


def _covered_files(root):
    """Every file of the covered patterns under the installer-prototype folder, relative, forward slashes."""
    import pathlib
    base = pathlib.Path(root)
    out = set()
    for folder, pattern in INSTALLER_PATTERNS:
        for p in (base / folder).glob(pattern):
            if p.is_file() and "__pycache__" not in p.parts:
                out.add(p.relative_to(base).as_posix())
    return out


def verify_installer(gui):
    """Recompute each fingerprint of gui/installer-prototype/prototype/manifest.json by the formula and refuse by
    name on a mismatch, a named file that is absent, a covered file the file does not name.  Returns
    {"files": {path: print}, "count": n}."""
    if not os.path.isdir(gui):
        raise Refusal("GUI_ABSENT", 0, "the GUI tree %s is absent" % gui)
    root = _join(gui, ("installer-prototype",))
    fpath = _join(gui, INSTALLER_REL)
    try:
        raw = _read(fpath)
    except OSError:
        raise Refusal("INSTALLER_ABSENT", 0, "the installer's fingerprint file is absent (%s)" % fpath)
    try:
        doc = json.loads(raw.decode("utf-8"))
    except ValueError:
        raise Refusal("INSTALLER_SHAPE", 0, "the installer's fingerprint file is not readable json")
    files = doc.get("files") if isinstance(doc, dict) else None
    if not isinstance(files, dict):
        raise Refusal("INSTALLER_SHAPE", 0, "the installer's fingerprint file has no 'files' object")
    for rel in sorted(files):
        if not _safe_name(rel):
            raise Refusal("INSTALLER_NAME_UNSAFE", 0, "the name %s is not a path inside installer-prototype/" % rel)
        if not isinstance(files[rel], str) or not PRINT_RE.match(files[rel]):
            raise Refusal("INSTALLER_PRINT_SHAPE", 0, "the print of %s is not 12 lowercase hex: %r" % (rel, files[rel]))
    covered = _covered_files(root)
    for rel in sorted(set(files) | covered):
        if rel not in files:
            raise Refusal("INSTALLER_UNNAMED", 0, "%s is a file of the covered patterns the fingerprint file does not name"
                          % rel)
        path = os.path.join(root, *rel.split("/"))
        if not os.path.isfile(path):
            raise Refusal("INSTALLER_FILE_ABSENT", 0, "the fingerprint file names %s, which is absent" % rel)
        if rel not in covered:
            raise Refusal("INSTALLER_NOT_COVERED", 0, "%s is named but is not of the covered patterns" % rel)
        got = _file_print(root, rel)
        if got != files[rel]:
            raise Refusal("INSTALLER_MISMATCH", 0, "%s has the print %s, the fingerprint file says %s"
                          % (rel, got, files[rel]))
    return {"files": dict(files), "count": len(files)}


# ---- THE FIVE SLOTS ---------------------------------------------------------------------------------------------

def _image_block(images_dir):
    """The awig-os block hash (K3): sha256 over `body.img <sha256>`, `sealed.img <sha256>`, `core.img <sha256>`,
    one space between, LF-joined with a trailing LF, each file hashed over its RAW bytes."""
    lines = []
    for name in IMAGE_NAMES:
        path = os.path.join(images_dir, name)
        if not os.path.isfile(path):
            raise Refusal("IMAGE_MISSING", 0, "the image %s is absent from %s" % (name, images_dir))
        lines.append("%s %s" % (name, _sha256_file(path)))
    return _sha(("\n".join(lines) + "\n").encode("utf-8"))


def blocks_file(gui, founding_pack, images_dir):
    """The blocks file as text: five slot lines `slot | files | sha256 | pin`, in the order awig-os, installer-logic,
    desktop-logic, graphic-pack, text-pack, then one line `PIN | <kit pin> | <RELEASE sha> | <founding version>`;
    fields separated by ' | ', every line ends with LF.  The tree is verified first (manifest, installer) and a
    refusal from either is raised: no blocks file is made for a tree that does not verify."""
    fv = read_founding_version(founding_pack)
    man = verify_manifest(gui, fv)
    inst = verify_installer(gui)
    awig_hash = _image_block(images_dir)
    prints = inst["files"]
    inst_lines = ["%s %s" % (p, prints[p]) for p in sorted(prints, key=lambda s: s.encode("utf-8"))]
    inst_hash = _sha(("\n".join(inst_lines) + "\n").encode("utf-8"))
    table = _pack_versions(gui)
    slots = {
        "awig-os": "awig-os | 3 | %s | -" % awig_hash,
        "installer-logic": "installer-logic | %d | %s | -" % (inst["count"], inst_hash),
        "desktop-logic": "desktop-logic | 0 | EMPTY | -",
    }
    for pack, slot in (("graphic_pack", "graphic-pack"), ("text_pack", "text-pack")):
        rows = man["pack_rows"][pack]
        slots[slot] = "%s | %d | %s | %d" % (slot, len(rows), _sha("\n".join(rows).encode("utf-8")),
                                             table[pack]["shape_version"])
    rid, ver, rsha = man["release"]
    out = [slots[s] for s in SLOT_ORDER]
    out.append("PIN | %s | %s | %s" % (man["kit_pin"], rsha, ver))
    return "\n".join(out) + "\n"


# ---- the standing caps ------------------------------------------------------------------------------------------

def marks_row_count(gui):
    """Data rows of ids/lists/truth/simulated-marks-in-shapes.csv (the first non-comment row is the header), or
    None where the file is absent."""
    try:
        text = _read(_join(gui, MARKS_REL)).decode("utf-8")
    except (OSError, UnicodeDecodeError):
        return None
    body = "".join(l for l in io.StringIO(text) if not l.startswith("#"))
    rows = list(csv.reader(io.StringIO(body)))
    return max(len(rows) - 1, 0)


def standing_caps(gui):
    marks = marks_row_count(gui)
    return ["CAP simulated marks carried by the pack: %s rows (ids/lists/truth/simulated-marks-in-shapes.csv); "
            "stage one proves the journey WITH them showing" % ("absent" if marks is None else marks),
            "CAP desktop-logic: EMPTY (design/61 B6)"]


# ---- the command line --------------------------------------------------------------------------------------------

def _inside(path, folder):
    path, folder = os.path.realpath(path), os.path.realpath(folder)
    return path == folder or path.startswith(folder + os.sep)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Verify the drawing estate's bundle by our own code and name the five slots.")
    ap.add_argument("--gui", required=True, help="the GUI tree (apps/awig-deploy/gui); read only")
    ap.add_argument("--founding-pack", required=True, help="our founding-pack.json")
    ap.add_argument("--images", required=True, help="a directory holding body.img, sealed.img and core.img")
    ap.add_argument("--out", help="write the blocks file here (never inside the GUI tree); default stdout")
    args = ap.parse_args(argv)
    code = 0
    try:
        if args.out and _inside(args.out, args.gui):
            raise Refusal("OUT_IN_GUI", 0, "--out %s is inside the GUI tree, which is read only" % args.out)
        fv = read_founding_version(args.founding_pack)
        man = verify_manifest(args.gui, fv)
        sys.stderr.write("MANIFEST OK rows=%d release=%s|%s|%s kit_pin=%s\n"
                         % (len(man["rows"]), man["release"][0], man["release"][1], man["release"][2], man["kit_pin"]))
        inst = verify_installer(args.gui)
        sys.stderr.write("INSTALLER OK files=%d\n" % inst["count"])
        text = blocks_file(args.gui, args.founding_pack, args.images)
        if args.out:
            with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
            sys.stderr.write("BLOCKS FILE written to %s sha256=%s\n" % (args.out, _sha(text.encode("utf-8"))))
        else:
            sys.stdout.write(text)
        sys.stderr.write("VERIFIED\n")
    except Refusal as r:
        sys.stderr.write("REFUSED %s line %s: %s\n" % (r.code, r.line, r.message))
        code = 3
    try:
        for cap in standing_caps(args.gui):
            sys.stderr.write(cap + "\n")
    except Exception as e:                      # a cap line must never hide the verdict
        sys.stderr.write("CAP unreadable: %s\n" % e)
    return code


if __name__ == "__main__":
    sys.exit(main())
