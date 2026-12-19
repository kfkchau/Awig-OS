# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary (a
# freestanding body image under a linker-asserted size wall, a payload carried as a second boot module
# recognised by its own leading magic, a sealed ELF whose digest is checked at load, and an image-identity
# comparison across builds). NON-GOAL: no offensive capability; builds only, in the pinned lab guest, no boot.
# Validate by building and reading (governance-work-method). Full declaration: SCOPE-STATEMENT.md.
"""C9-MAINT-4 acceptance A1 + A4 (1) — THE GRANT WORKER AS A BOOT MODULE, THE BUILDS
(planning/exec/C9-MAINT-4-THE-GRANT-WORKER-AS-A-BOOT-MODULE.md, re-mint 1; archi :6236 (c), countersign :6291).

The GRANT build (GRANT=1: the whole-stdlib LEDGER image + the socket-act relay + the lwIP op-server worker)
crossed the linker's 4 MiB wall (src/awigos/body/linker.ld ASSERT(_bss_end < 0x400000), body.h CANONICAL_BASE)
because the ~0.9 MB worker was incbin'd. The wall stays; the worker moves: under -DWORKER_MODULE (set ONLY by
build.sh's GRANT block) the incbin slot is empty and the worker rides as worker.img = "GOVWORK1" + the
unchanged prover.elf. The boots (A2/A3) live in tests/test_c7_p3b_6c_iii_a1_grant_first.py; this module holds
the builds only.

  A1  the GRANT build exits 0 with 0x400000 - _bss_end > 0; no prover_image symbol is left in the image;
      worker.img leads with GOVWORK1 and its bytes after the magic hash to sha256(prover.elf), the seal
      build.sh embedded; linker.ld is byte-unchanged (its pinned sha256) and body.h still says
      CANONICAL_BASE 0x400000.
  A4 (1)  NOTHING ELSE MOVES: every WORKER_MODULE line sits inside `#ifdef WORKER_MODULE` (or its `#else`),
      so the five non-GRANT images (plain, LEDGER=1, SOCKET_ACT=1, BRIDGE=1, the 6b NET_WORKER=1) built from
      this tree are byte-identical to the same five built from this tree with every WORKER_MODULE region
      stripped (the `#else` side kept). The comparison CAN FAIL (L19): the GRANT image built from the stripped
      tree crosses the wall again (the worker incbin'd), so the stripped build differs exactly where the gate
      is active. The static half (no stripped file still names a WORKER_MODULE token; -DWORKER_MODULE set only
      in the GRANT branch) runs everywhere.

Usage (guest-driven, from a git clone of the repo):
    PYTHONPATH=src:tests python3 -m unittest tests.test_c9_maint4_grant_worker_module -v
"""

import hashlib
import io
import os
import re
import subprocess
import sys
import tarfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
BODY = os.path.join(ROOT, "src", "awigos", "body")
if HERE not in sys.path:
    sys.path.append(HERE)
import body_boot_guard as _bbg  # noqa: E402  (its scratch remover; this module boots nothing)

CANONICAL_BASE = 0x400000
LINKER_LD_SHA256 = "6aa4d5a5506821044cdae5a9d8b3e797688ed3dbd60fdb9bbe6b1267ece4e017"   # pre-P3c1 pin, unchanged (re-hashed after the rename: the transform only)
GATED_FILES = ("kmain.c", "enclosure.c", "enclosure.S", "body.h")
GATED_TOKENS = ("WORKER_MODULE", "g_worker_module", "GOVWORK", "worker_module_elf", "WORKER-MODULE",
                "PLANT_WORKER_AS_CORE", "PLANT_SLOT0_UNGUARDED", "MODULE-SLOT-0", "worker_idx")
KINDS = ("plain", "ledger", "socket", "bridge", "net6b")

DSC_SHA = "7c2a3c003375653b24e7f59ea2192a445b3d68c5a61c989ad8eca0a693752b97"
ORIG_SHA = "3a56474c26be8efe05c6b626a256c67bd9ee3739084e2844a4c989be031e7786"
_KEY = "<HOME><KEYPATH>"
_SSH = ["<SSH-INVOCATION>", "-i", _KEY, "-o", "StrictHostKeyChecking=no", "-o", "ConnectTimeout=15",
        "-o", "BatchMode=yes", "-o", "UserKnownHostsFile=/dev/null", "-o", "LogLevel=ERROR", "<GUEST>"]
_WD = "/tmp/maint4-accept"


# C9-MAINT-8 RE-POINT (its A0 (iv); archi :6455 F1 (A), countersign :6503): the slot-0 guard stopped being a
# GRANT-only feature. Its macro, its worker-magic literal, its helper and its guard block now sit in kmain.c
# OUTSIDE `#ifdef WORKER_MODULE`, inside TWO regions fenced by the exact marker lines below, and they carry three of
# the tokens this module gates ("GOVWORK", "MODULE-SLOT-0", "PLANT_SLOT0_UNGUARDED"). The re-point is by exact
# marker, never a loosening: the marked regions are set aside from kmain.c ALONE, kmain.c must carry exactly two
# of them, and every gated token still has to stay inside its #ifdef everywhere else (a token outside a marked
# region still reds, shown by the control below). Where the guard's own text is held to its new shape is
# tests/test_c9_maint8_the_first_module_slot_refuses_on_every_image.py.
SLOT0_BEGIN = "/* SLOT0-GUARD:BEGIN"
SLOT0_END = "/* SLOT0-GUARD:END */"
SLOT0_REGIONS_IN_KMAIN = 2


def strip_slot0_regions(text):
    """Drop every region from a line holding SLOT0_BEGIN through the line holding SLOT0_END (inclusive). Raises if a
    BEGIN has no END before the next BEGIN, or an END stands alone."""
    out, inside = [], False
    for line in text.splitlines(keepends=True):
        if SLOT0_BEGIN in line:
            if inside:
                raise ValueError("a SLOT0-GUARD:BEGIN inside a region")
            inside = True
            continue
        if SLOT0_END in line:
            if not inside:
                raise ValueError("a SLOT0-GUARD:END outside a region")
            inside = False
            continue
        if not inside:
            out.append(line)
    if inside:
        raise ValueError("an unterminated SLOT0-GUARD region")
    return "".join(out)


def strip_worker_module(text):
    """Drop every `#ifdef WORKER_MODULE` region, keeping its `#else` side; nested conditionals inside a region
    are tracked by depth. Raises on an `#elif` at the region's own depth (not a shape this unit writes)."""
    out, depth, keep = [], 0, True
    for line in text.splitlines(keepends=True):
        d = line.strip()
        if depth == 0:
            if re.match(r"#\s*ifdef\s+WORKER_MODULE\b", d):
                depth, keep = 1, False
                continue
            out.append(line)
            continue
        if re.match(r"#\s*(if|ifdef|ifndef)\b", d):
            depth += 1
        elif re.match(r"#\s*endif\b", d):
            depth -= 1
            if depth == 0:
                keep = True
                continue
        elif depth == 1 and re.match(r"#\s*else\b", d):
            keep = True
            continue
        elif depth == 1 and re.match(r"#\s*elif\b", d):
            raise ValueError("an #elif at a WORKER_MODULE region's own depth")
        if keep:
            out.append(line)
    if depth != 0:
        raise ValueError("an unterminated WORKER_MODULE region")
    return "".join(out)


def _read(name):
    with open(os.path.join(BODY, name), encoding="utf-8") as f:
        return f.read()


class TestMaint4StaticGating(unittest.TestCase):
    """Runs everywhere (no guest): the gating is complete and the wall is untouched."""

    def test_every_worker_module_token_sits_inside_its_ifdef(self):
        for name in GATED_FILES:
            src = _read(name)
            self.assertIn("#ifdef WORKER_MODULE", src, name + " carries the gated code")
            if name == "kmain.c":
                self.assertEqual(src.count(SLOT0_BEGIN), SLOT0_REGIONS_IN_KMAIN, "the marked slot-0 regions (C9-MAINT-8)")
                src = strip_slot0_regions(src)
            else:
                self.assertNotIn(SLOT0_BEGIN, src, name + " carries no marked slot-0 region")
            stripped = strip_worker_module(src)
            for tok in GATED_TOKENS:
                with self.subTest(file=name, token=tok):
                    self.assertNotIn(tok, stripped, "%s names %s outside #ifdef WORKER_MODULE" % (name, tok))

    def test_the_strip_reds_an_ungated_token(self):
        # L19: the checker above can fail — a token outside any region survives the strip.
        planted = "#ifdef WORKER_MODULE\nint a;\n#else\nint b;\n#endif\nint g_worker_module_len;\n"
        self.assertIn("g_worker_module_len", strip_worker_module(planted))
        self.assertEqual(strip_worker_module("#ifdef WORKER_MODULE\n#ifdef X\nq\n#endif\n#else\nk\n#endif\n"), "k\n")

    def test_the_marked_region_set_aside_can_fail_a_token_outside_it_still_reds(self):
        # L19 for the C9-MAINT-8 re-point: set aside ONLY the marked region; a gated token anywhere else survives
        # the set-aside and the strip, so the check above still sees it.
        planted = ("int a;\nstatic int x = 1; /* GOVWORK1 outside */\n" + SLOT0_BEGIN + " (x) */\n"
                   "MODULE-SLOT-0 GOVWORK1 PLANT_SLOT0_UNGUARDED\n" + SLOT0_END + "\nint b;\n")
        kept = strip_worker_module(strip_slot0_regions(planted))
        self.assertIn("GOVWORK1 outside", kept)
        self.assertNotIn("MODULE-SLOT-0", kept)
        with self.assertRaises(ValueError):
            strip_slot0_regions(SLOT0_BEGIN + "\nno end\n")
        with self.assertRaises(ValueError):
            strip_slot0_regions(SLOT0_END + "\n")

    def test_only_the_grant_branch_sets_worker_module(self):
        bld = _read("build.sh")
        # code lines only (a comment may name the flag); the offset is the line's start in the file.
        sets, off = [], 0
        for line in bld.splitlines(keepends=True):
            if "-DWORKER_MODULE" in line and not line.lstrip().startswith("#"):
                sets.append(off)
            off += len(line)
        self.assertEqual(len(sets), 1, "-DWORKER_MODULE is set in exactly one place")
        g = bld.index('elif [ -n "$GRANT" ]; then')
        e = bld.index("\n    else\n", g)
        self.assertTrue(g < sets[0] < e, "-DWORKER_MODULE is set inside the GRANT branch only")
        self.assertIn("printf 'GOVWORK1'", bld[g:e], "the GRANT branch writes worker.img with the magic")

    def test_the_wall_is_untouched(self):
        with open(os.path.join(BODY, "linker.ld"), "rb") as f:
            self.assertEqual(hashlib.sha256(f.read()).hexdigest(), LINKER_LD_SHA256, "linker.ld byte-unchanged")
        self.assertIn("ASSERT(_bss_end < 0x400000,", _read("linker.ld"))
        self.assertRegex(_read("body.h"), r"#define CANONICAL_BASE\s+0x400000ull")
        self.assertIn("#define WORKER_MODULE_MAGIC_BYTES 'G', 'O', 'V', 'W', 'O', 'R', 'K', '1'", _read("body.h"))


def _guest_reachable():
    try:
        r = subprocess.run(_SSH + ["uname -r; command -v gcc >/dev/null && echo GCC; "
                                   "command -v python3.12 >/dev/null && echo PY; "
                                   "command -v strace >/dev/null && echo STRACE"],
                           capture_output=True, timeout=25)
    except Exception:
        return False
    out = r.stdout.decode(errors="replace")
    return r.returncode == 0 and "6.8.0-134-generic" in out and "GCC" in out and "PY" in out and "STRACE" in out


GUEST = _guest_reachable()
_STATE = {}


def _tree_tar(strip):
    """src + the glue fixtures, as a tar; with strip=True the four gated files carry no WORKER_MODULE region."""
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tf:
        tf.add(os.path.join(ROOT, "src"), arcname="src",
               filter=lambda ti: None if "__pycache__" in ti.name else ti)
        if strip:
            for name in GATED_FILES:
                data = strip_worker_module(_read(name)).encode()
                ti = tarfile.TarInfo("src/awigos/body/" + name)
                ti.size, ti.mode = len(data), 0o644
                tf.addfile(ti, io.BytesIO(data))
    return buf.getvalue()


def _run(cmd, inp=None, timeout=600):
    r = subprocess.run(_SSH + [cmd], input=inp, capture_output=True, timeout=timeout)
    return r.returncode, r.stdout.decode(errors="replace") + r.stderr.decode(errors="replace")


_BUILD = r"""
cd %(wd)s/tree/src/awigos
case %(kind)s in
  plain)  E="" ;;
  ledger) E="LEDGER=1" ;;
  socket) E="SOCKET_ACT=1 GLUE_SRC=%(wd)s/port/socket_glue.c" ;;
  bridge) E="BRIDGE=1 GLUE_SRC=%(wd)s/port/bridge_glue.c" ;;
  net6b)  E="NET_WORKER=1 GLUE_SRC=%(wd)s/port/glue6b.c" ;;
  grant)  E="GRANT=1 GLUE_SRC=%(wd)s/port/socket_glue.c" ;;
esac
O=%(wd)s/out-%(side)s-%(kind)s; rm -rf $O
env $E LWIP_SRC=%(lwip)s LWIP_PORT=%(wd)s/port bash body/build.sh body $O > %(wd)s/log-%(side)s-%(kind)s.txt 2>&1
echo "RC=$?"
[ -f $O/body.img ] && echo "IMG=$(sha256sum $O/body.img | cut -d' ' -f1)"
[ -f $O/body.elf ] && echo "BSS=$(nm $O/body.elf | awk '$3=="_bss_end"{print $1}')" && echo "PROVER_SYMS=$(nm $O/body.elf | grep -c prover_image)"
[ -f $O/worker.img ] && echo "MAGIC=$(head -c 8 $O/worker.img)" && echo "WELF=$(tail -c +9 $O/worker.img | sha256sum | cut -d' ' -f1)"
[ -f $O/prover.elf ] && echo "PROVER=$(sha256sum $O/prover.elf | cut -d' ' -f1)"
grep -o 'prover image seal sha256 [0-9a-f]*' %(wd)s/log-%(side)s-%(kind)s.txt | head -1 | sed 's/^/SEAL=/'
grep -c 'crosses the 4 MiB canonical base' %(wd)s/log-%(side)s-%(kind)s.txt | sed 's/^/CROSSES=/'
"""


def _build(side, kind):
    """Build one kind from the tree currently staged under <wd>/tree (the same path for both sides)."""
    rc, out = _run(_BUILD % {"wd": _WD, "kind": kind, "side": side, "lwip": _STATE["lwip"]}, timeout=900)
    facts = dict(line.split("=", 1) for line in out.splitlines() if re.match(r"[A-Z_]+=", line))
    facts["SEAL"] = facts.get("SEAL", "").replace("prover image seal sha256 ", "")
    return facts


def _stage(strip):
    _run("rm -rf %s/tree && mkdir -p %s/tree" % (_WD, _WD), timeout=60)
    rc, out = _run("tar -xzf - -C %s/tree" % _WD, inp=_tree_tar(strip), timeout=300)
    assert rc == 0, out


@unittest.skipUnless(GUEST, "SKIP GUEST-BUILD: needs the pinned guest (6.8.0-134) with gcc/python3.12/strace over SSH :2222")
class TestMaint4Builds(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _run("rm -rf %s && mkdir -p %s/port/arch" % (_WD, _WD), timeout=60)
        for fixture, dst in (("c7_p3b_6c_iii_socket_worker_glue.c", "socket_glue.c"),
                             ("c7_p3b_6c_ii_bridge_worker_glue.c", "bridge_glue.c"),
                             ("c7_p3b_6b_lwip_worker_glue.c", "glue6b.c"),
                             ("c7_p3b_6b_lwipopts.h", "lwipopts.h")):
            with open(os.path.join(HERE, fixture), "rb") as f:
                _run("cat > %s/port/%s" % (_WD, dst), inp=f.read(), timeout=60)
        cc_h = (b"#ifndef LWIP_ARCH_CC_H\n#define LWIP_ARCH_CC_H\n#include <stdio.h>\n#include <stdlib.h>\n"
                b"#include <endian.h>\n#define LWIP_PLATFORM_DIAG(x)   do { } while (0)\n"
                b"#define LWIP_PLATFORM_ASSERT(x) do { } while (0)\n#endif\n")
        _run("cat > %s/port/arch/cc.h" % _WD, inp=cc_h, timeout=60)
        rc, out = _run("set -e; mkdir -p %s/lwipsrc; cd %s/lwipsrc; apt-get source liblwip-dev >/dev/null 2>&1; "
                       "sha256sum *.dsc *.orig.tar.*; ls -d lwip-*/" % (_WD, _WD), timeout=300)
        assert DSC_SHA in out and ORIG_SHA in out, "lwIP source provenance mismatch:\n" + out
        _STATE["lwip"] = "%s/lwipsrc/%s" % (_WD, re.search(r"(lwip-\S+)/", out).group(1))
        cls.edit, cls.strip = {}, {}
        _stage(strip=False)
        for kind in KINDS + ("grant",):
            cls.edit[kind] = _build("edit", kind)
        _stage(strip=True)
        for kind in KINDS + ("grant",):
            cls.strip[kind] = _build("strip", kind)

    @classmethod
    def tearDownClass(cls):
        subprocess.run(_SSH + [_bbg.remove_own(_WD)], capture_output=True, timeout=120)

    def test_A1_the_grant_image_links_under_the_wall(self):
        g = self.edit["grant"]
        self.assertEqual(g.get("RC"), "0", "the GRANT build exits 0: %r" % g)
        bss = int(g["BSS"], 16)
        sys.stderr.write("A1 GRANT _bss_end=0x%x margin=%d B\n" % (bss, CANONICAL_BASE - bss))
        self.assertGreater(CANONICAL_BASE - bss, 0, "0x400000 - _bss_end > 0")
        self.assertEqual(g["PROVER_SYMS"], "0", "no prover_image symbol left: nothing in the image reads the slot")

    def test_A1_worker_img_is_the_magic_then_the_same_sealed_elf(self):
        g = self.edit["grant"]
        self.assertEqual(g["MAGIC"], "GOVWORK1")
        self.assertEqual(g["WELF"], g["PROVER"], "tail -c +9 worker.img == sha256sum prover.elf")
        self.assertEqual(g["SEAL"], g["PROVER"], "the embedded PROVER_IMG_SHA256HEX is sha256(prover.elf)")

    def test_A4_1_the_five_non_grant_images_are_byte_identical_without_the_gated_code(self):
        for kind in KINDS:
            with self.subTest(kind=kind):
                e, s = self.edit[kind], self.strip[kind]
                sys.stderr.write("A4(1) %-6s edit %s strip %s\n" % (kind, e.get("IMG"), s.get("IMG")))
                self.assertEqual(e.get("RC"), "0")
                self.assertTrue(e.get("IMG"))
                self.assertEqual(e.get("IMG"), s.get("IMG"), "%s: an edit escaped its #ifdef" % kind)

    def test_A4_1_the_comparison_can_fail_the_stripped_grant_crosses_the_wall(self):
        # L19: with the gated code removed, the GRANT image incbins the worker again and the wall refuses it.
        s = self.strip["grant"]
        self.assertNotEqual(s.get("RC"), "0", "the stripped GRANT build must fail the wall: %r" % s)
        self.assertEqual(s.get("CROSSES"), "1", "the refusal is the wall's own ASSERT")


if __name__ == "__main__":
    unittest.main()
