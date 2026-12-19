# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (a frame pool's cap, a direct map, a build define). NON-GOAL: no offensive capability.
# Validate by reading and by running it. Full declaration: SCOPE-STATEMENT.md.
"""tests/test_awigos_sw6_t0_the_sticks_frame_pool_takes_memory_up_to_the_direct_map.py - AWIG-SW6-T0 (host half).

THE ONE ACCEPTANCE: under SHELL_ON_STICK the body's frame pool is capped by the direct map's reach (DIRECT_MAP_MAX, typed nowhere else),
every other build byte for byte. The lab half is S3B's main stick boot (mgr's window); this module reads and compiles pmm.c only.
  A  the literal MAX_PHYS line and the clamp line stand; the block is one region under the define, from DIRECT_MAP_MAX, no second figure.
  B  gcc -E: MAX_FRAMES 262,144 under the define and 65,536 without it.
  C  pmm.o without the define equals pmm.o of the file with the region cut, over several define forms (byte for byte).
  D  PLANT 1: the block left out reds B (65,536 under the define).  PLANT 2: the block moved outside the define reds C.
"""
import os
import re
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
BODY = os.path.join(ROOT, "src", "awigos", "body")
PMM = os.path.join(BODY, "pmm.c")
CF = ("-m64 -mno-red-zone -mno-mmx -mno-sse -mno-sse2 -ffreestanding -fno-pie -fno-stack-protector -fno-asynchronous-unwind-tables "
      "-fno-unwind-tables -nostdlib -Wall -Wextra -O2 -std=gnu11 -I" + BODY).split()
REGION = re.compile(r"/\* sh1_sw6t0 BEGIN.*?/\* sh1_sw6t0 END \*/\n\n", re.S)

FORMS = ([], ["-DLEDGER_ON_BODY"], ["-DGATE_ON_BODY"], ["-DWORKER_MODULE"], ["-DGATE_ON_BODY", "-DLEDGER_ON_BODY"])


def _read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def _c_int(expr):
    """a C integer constant expression of products, as body.h and pmm.c write them (u, ull suffixes), evaluated."""
    return eval(re.sub(r"(\d+)(ull|u)\b", r"\1", expr))


# the two caps, READ from the source and never typed here: the literal line of pmm.c and DIRECT_MAP_MAX of body.h
OLD_CAP = _c_int(re.search(r"#define MAX_PHYS   \((.*)\)\n", _read(PMM)).group(1))
NEW_CAP = _c_int(re.search(r"#define DIRECT_MAP_MAX\s+\((.*?)\)\s", _read(os.path.join(BODY, "body.h"))).group(1))
FRAME = _c_int(re.search(r"#define FRAME_SIZE (\d+u)", _read(os.path.join(BODY, "body.h"))).group(1))


def _write(d, name, text):
    p = os.path.join(d, name)
    with open(p, "w", encoding="utf-8") as f:
        f.write(text)
    return p


def frames(path, define):
    """MAX_FRAMES as the preprocessor leaves it: the bitmap's array bound, evaluated, times 8."""
    out = subprocess.run(["gcc"] + CF + define + ["-E", "-P", path], capture_output=True, check=True).stdout.decode()
    m = re.search(r"frame_bitmap\[(.*)\];", out)
    e = re.sub(r"\(uint32_t\)", "", m.group(1))
    e = re.sub(r"(\d+)(ull|u)\b", r"\1", e).replace("/", "//")
    return eval(e) * 8


def obj(path, define, out):
    subprocess.run(["gcc"] + CF + define + ["-c", path, "-o", out], capture_output=True, check=True)
    with open(out, "rb") as f:
        return f.read()


class TestThePoolUnderTheStickDefine(unittest.TestCase):
    def setUp(self):
        self.text = _read(PMM)
        self.d = tempfile.mkdtemp(prefix="sw6t0-")
        self.addCleanup(subprocess.run, ["rm", "-rf", self.d])

    def test_a_the_literal_lines_stand_and_the_block_is_one_region_from_the_direct_map(self):
        self.assertIn("#define MAX_PHYS   (256u * 1024u * 1024u)\n", self.text)
        self.assertIn("if (f < MAX_FRAMES && bm_test(f)) {", self.text)
        regions = REGION.findall(self.text)
        self.assertEqual(len(regions), 1)
        r = regions[0]
        self.assertIn("#if defined(SHELL_ON_STICK)\n#undef MAX_PHYS\n#define MAX_PHYS   ((uint32_t)DIRECT_MAP_MAX)\n#endif\n", r)
        self.assertEqual(len(re.findall(r"\b(1024u?l*|0x40000000|0x40000000u|\(1u? ?<< ?30\))\b", r)), 0, "the figure is DIRECT_MAP_MAX, typed nowhere else")
        self.assertLess(self.text.index("#define MAX_PHYS"), self.text.index("/* sh1_sw6t0 BEGIN"), "the block follows the literal line")

    def test_b_one_gib_of_frames_under_the_define_and_the_old_cap_without_it(self):
        self.assertEqual(frames(PMM, ["-DSHELL_ON_STICK"]), NEW_CAP // FRAME)
        self.assertEqual(frames(PMM, []), OLD_CAP // FRAME)

    def test_c_a_build_without_the_define_is_byte_for_byte_the_file_without_the_region(self):
        cut = _write(self.d, "pmm.c", REGION.sub("", self.text))
        for i, f in enumerate(FORMS):
            a = obj(PMM, f, os.path.join(self.d, "a%d.o" % i))
            b = obj(cut, f, os.path.join(self.d, "b%d.o" % i))
            self.assertEqual(a, b, "pmm.o differs without the define, form %r" % f)

    def test_d_plant_1_the_block_left_out_reds_the_frame_count(self):
        cut = _write(self.d, "pmm.c", REGION.sub("", self.text))
        self.assertNotEqual(frames(cut, ["-DSHELL_ON_STICK"]), NEW_CAP // FRAME)
        self.assertEqual(frames(cut, ["-DSHELL_ON_STICK"]), OLD_CAP // FRAME)

    def test_d_plant_2_the_block_moved_outside_the_define_reds_the_byte_compare(self):
        moved = self.text.replace("#if defined(SHELL_ON_STICK)\n#undef MAX_PHYS", "#undef MAX_PHYS", 1)
        self.assertNotEqual(moved, self.text)
        moved = moved.replace("((uint32_t)DIRECT_MAP_MAX)\n#endif\n/* sh1_sw6t0 END */", "((uint32_t)DIRECT_MAP_MAX)\n/* sh1_sw6t0 END */", 1)
        p = _write(self.d, "pmm.c", moved)
        cut = _write(self.d, "pmm_cut.c", REGION.sub("", self.text))
        self.assertNotEqual(obj(p, [], os.path.join(self.d, "m.o")), obj(cut, [], os.path.join(self.d, "c.o")))
        self.assertEqual(frames(p, []), NEW_CAP // FRAME)


if __name__ == "__main__":
    unittest.main()
