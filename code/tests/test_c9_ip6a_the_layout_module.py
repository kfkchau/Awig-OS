# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (a hosted Linux's guest-physical RAM placed at the host-physical address of its backing frames, the first mebibyte
# answered for the early reads of the guest's boot, the memory map the guest is told, a tiny freestanding guest generated from graded
# rows that reads memory and prints the map it was given). NON-GOAL: no offensive capability. The instrument reads and never gates.
# Full declaration: SCOPE-STATEMENT.md.
"""C9-IP6a — THE GUEST'S RAM SITS AT ITS OWN HOST ADDRESS AND THE FIRST MEBIBYTE IS ANSWERED
(planning/exec/C9-IP6a-THE-GUESTS-RAM-SITS-AT-ITS-OWN-HOST-ADDRESS-AND-THE-FIRST-MEBIBYTE-IS-ANSWERED.md, plan sha256
117d8e1dfcbe29427b92d40163d6456c54aaa80a1d84a149c5b52ed9efe91829; archi :6873, mtr :6876; module 2 of planning/exec/C9-IP6-...md).

Every expected value below is written BY HAND from the plan, the spike's held serials and the rows (rule 16: a check that reads its own
answer cannot fail); each plant sits beside a green control and was run once on the real tool before it was written down.

HOST ONLY (these run everywhere, including under the per-module sweep's `nossh` shim and AWIGOS_GUEST_BLOCKED=1):
  A1  the five MEASURED rows of family LX68-MEM are in the store, each graded CONFIRMED against a record that resolves, R1 and R2 are the
      reads the memory player plays and R3's read, which ends the guest, is not played.
  A2  the player's new kind: the act table is READ FROM THE ROWS; an address no row names is not generated; a table with no memory act
      builds the four old players byte for byte (the box's own GUEST-MODULE hash of each filed IP5 boot); the new player is position
      independent (linked at two bases the images differ only in the entry stub's one immediate; the old player, linked at two bases,
      differs everywhere: the check can fail); the three conditions P-a, P-b, P-c are green on a good serial and each red on its plant.
  A4  the referee's five conditions (a) to (e) of the C9-IP6 plan section 3, as a pure function: green on the spike's held V3 serial (the
      same shape booted to the init's line), each red on its plant; and the filed referee serial of THIS unit, when it exists.
  ORDER  the close's file of the order of its runs: the player runs, then the module's diff and its date, then the referee, and no
      stock-kernel boot of the family before the referee.
GUEST-GATED (skip when the pinned guest is not reachable, including under `nossh` and AWIGOS_GUEST_BLOCKED=1): one live memory-player boot
under a product clone of this tree (the box with the module): P-a, P-b and P-c green. The module never boots the stock kernel (A4's
referee is ONE boot, taken by tools/contract/player.py --kernel and filed; the P3e and P3f modules re-drive the kernel after it).

The store these tests write to is always a scratch COPY of the one family file; the real store is never written.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "tools"))
sys.path.insert(0, HERE)
from contract import player as P  # noqa: E402
from contract.join import is_harness_line  # noqa: E402  (the one definition of the harness's `# ` lines, imported and not copied: C9-MAINT-19)
from contract import store as S  # noqa: E402
from contract import tune as T  # noqa: E402

STORE = os.path.join(REPO, "planning", "contracts")     # planning/contracts: the census literal (tests/suite_classes.py)
MEM_FILE = "linux-6.8-mem.jsonl"
FAM = "LX68-MEM"
SPIKE = os.path.join(REPO, "planning", "evidence", "C9-P3g0a-WHERE-A-DEVICES-DMA-LANDS-SPIKE")
IP5 = os.path.join(REPO, "planning", "evidence",
                   "C9-IP5-THE-PLAYER-PLAYS-A-FAMILYS-ROWS-AGAINST-THE-BOX-AND-IS-TUNED-TO-THE-REAL-KERNELS-RECORDED-ACTS")
EVID = os.path.join(REPO, "planning", "evidence",
                    "C9-IP6a-THE-GUESTS-RAM-SITS-AT-ITS-OWN-HOST-ADDRESS-AND-THE-FIRST-MEBIBYTE-IS-ANSWERED")
VMX_C = os.path.join(REPO, "src", "awigos", "body", "vmx.c")
FIXTURE = os.path.join(REPO, "tests", "fixtures", "c9_p5_player")
ONE_MIB = 0x100000
REFEREE_CEILING_S = 180            # 2 x 87.3 s (C9-P3j0 A2's landed first-light control), next 10 s: DERIVED, not measured here
REFEREE_REFUSED_MAX = 241          # the C9-P3j0 base serial's BOX-END refused count


def _read(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def _readb(path):
    with open(path, "rb") as fh:
        return fh.read()


def _scratch_store():
    """A scratch store holding ONLY the memory family's file (a copy); returns the folder."""
    d = tempfile.mkdtemp(prefix="ip6a-")
    shutil.copy2(os.path.join(STORE, MEM_FILE), os.path.join(d, MEM_FILE))
    return d


def _row_lines(path):
    return _read(path).split("\n")[:-1]


# ═══════════════════════════════════════════════════════ A1: the five rows ═══════════════════════════════════════════════════════
class TestTheFiveRows(unittest.TestCase):
    def setUp(self):
        self.store = S.load(STORE)
        self.rows = {ev["id"]: ev for fn, _ln, ev in self.store.events if fn == MEM_FILE and ev.get("ev") == "ROW"}
        self.fold = {f["id"]: f for f in S.fold(self.store) if f["family"] == FAM}

    def test_the_store_is_green_and_the_family_file_holds_one_pin_five_rows_five_grades(self):
        self.assertEqual(S.validate(self.store, git=False), [])
        evs = [ev for fn, _ln, ev in self.store.events if fn == MEM_FILE]
        self.assertEqual([e["ev"] for e in evs], ["PIN"] + ["ROW"] * 5 + ["GRADE"] * 5)
        self.assertEqual(sorted(self.rows), ["LX68-MEM-R%d" % i for i in range(1, 6)])

    def test_each_row_is_measured_in_the_lab_tree_and_cites_a_held_spike_line_that_contains_what_it_says(self):
        want = {"LX68-MEM-R1": ("raw-q1-v1-serial.txt", 93, "gpa=0x000000000000040e read"),
                "LX68-MEM-R2": ("raw-q1-v2-serial.txt", 93, "gpa=0x00000000000e0000 read"),
                "LX68-MEM-R3": ("raw-q1-v4-serial.txt", 93, "gpa=0x0000000000100000 read"),
                "LX68-MEM-R4": ("raw-q1-v3-serial.txt", 33, "SPK-MAP: entries=2 [0x0000000000000000+0x0000000000020000 type=1] [0x0000000001200000+0x0000000008000000 type=1]"),
                "LX68-MEM-R5": ("raw-q1-v3-serial.txt", 381, "INIT-LINE: hello from /init (pid 1) in the box")}
        for rid, (fn, line, quote) in want.items():
            src = self.rows[rid]["source"]
            self.assertEqual((src["kind"], src["tree"]), ("MEASURED", "ubuntu-6.8.0-134-lab"), rid)
            self.assertEqual(src["serial"], "planning/evidence/C9-P3g0a-WHERE-A-DEVICES-DMA-LANDS-SPIKE/" + fn, rid)
            self.assertEqual(src["line"], line, rid)
            self.assertIn(quote, _read(os.path.join(SPIKE, fn)).split("\n")[line - 1], rid)

    def test_each_row_is_confirmed_against_its_own_record_and_the_grade_is_a_models_own_and_unreviewed(self):
        for rid in self.rows:
            f = self.fold[rid]
            self.assertEqual(f["grade"], "CONFIRMED", rid)
            self.assertEqual(f["per_record"], {"C9-P3g0a": "CONFIRMED"}, rid)
        grades = [ev for fn, _ln, ev in self.store.events if fn == MEM_FILE and ev.get("ev") == "GRADE"]
        self.assertTrue(all(g["graded_by"] == "MODEL" and g["unreviewed"] is True and g["head"] for g in grades))

    def test_a_grade_on_a_record_that_does_not_contain_its_quote_is_refused_beside_the_green_control(self):
        d = _scratch_store()
        try:
            good = [ev for _fn, _ln, ev in S.load(STORE).events if ev.get("ev") == "GRADE" and ev.get("row") == "LX68-MEM-R2"][0]
            bad = json.loads(json.dumps(good))
            bad["against"] = "C9-P3g0a-plant"
            bad["record"]["quote"] = "SPK-EPT: gpa=0x00000000000e1000 read"          # the line holds 0xe0000, not 0xe1000
            self.assertEqual(S.append_event(os.path.join(d, MEM_FILE), bad, d, REPO)[0].rule, "RECORD-RESOLVES")
            ok = json.loads(json.dumps(good))
            ok["against"] = "C9-P3g0a-control"                                        # the same grade, quote intact: lawful
            self.assertEqual(S.append_event(os.path.join(d, MEM_FILE), ok, d, REPO), [])
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_r1_and_r2_are_the_reads_the_player_plays_and_r3_is_not(self):
        for rid in P.MEM_READ_ROWS:
            self.assertRegex(self.rows[rid]["act"], P.MEM_ACT, rid)
        self.assertIsNone(P.MEM_ACT.match(self.rows["LX68-MEM-R3"]["act"]), "R3's read ends the guest: it must not match the playable grammar")
        self.assertEqual(P.MEM_READ_ROWS, ("LX68-MEM-R1", "LX68-MEM-R2"))
        self.assertIn("0x100000", self.rows["LX68-MEM-R3"]["act"])

    def test_the_rows_are_appended_after_the_pin_and_the_pin_names_the_family_as_measured_only(self):
        pin = [ev for fn, _ln, ev in self.store.events if fn == MEM_FILE and ev.get("ev") == "PIN"][0]
        self.assertEqual(pin["family"], FAM)
        self.assertIn("NOT READ", pin["read_detail"])
        self.assertEqual(pin["run_tree"], "ubuntu-6.8.0-134-lab")


# ═══════════════════════════════════════════════════════ A2: the player's new kind ═══════════════════════════════════════════════════════
class TestTheActTableIsReadFromTheRows(unittest.TestCase):
    def test_control_the_two_reads_the_rows_name(self):
        acts = P.mem_acts(STORE)
        self.assertEqual([(a["row"], a["addr"], a["size"]) for a in acts], [("LX68-MEM-R1", 0x40e, 1), ("LX68-MEM-R2", 0xe0000, 1)])
        c = P.macts_c(acts)
        self.assertIn("{ 0x40eu, 1u },   /* LX68-MEM-R1 */", c)
        self.assertIn("{ 0xe0000u, 1u },   /* LX68-MEM-R2 */", c)
        self.assertIn("NMACTS __attribute__((visibility(\"hidden\"))) = 2u;", c)

    def test_plant_an_address_no_row_names_is_not_generated(self):
        for ad in (0x500, 0x100000, 0x40f):          # a free address, R3's address (its read ends the guest), the neighbour of R1's
            with self.assertRaises(SystemExit) as cm:
                P.mem_acts(STORE, [ad])
            self.assertIn("no row of LX68-MEM names guest-physical 0x%x" % ad, str(cm.exception))
        self.assertEqual([a["addr"] for a in P.mem_acts(STORE, [0x40e])], [0x40e])                     # beside its green control
        self.assertEqual([a["addr"] for a in P.mem_acts(STORE, [0xe0000, 0x40e])], [0x40e, 0xe0000])    # the table keeps the rows' order

    def test_the_table_follows_the_rows_an_edited_row_changes_it_and_a_row_that_is_not_a_read_is_refused(self):
        d = _scratch_store()
        try:
            f = os.path.join(d, MEM_FILE)
            lines = _row_lines(f)
            i = [k for k, ln in enumerate(lines) if '"id": "LX68-MEM-R1"' in ln and '"ev": "ROW"' in ln][0]
            ev = json.loads(lines[i])
            self.assertEqual(ev["act"], "reads 1 byte at guest-physical 0x40e")
            ev["act"] = "reads 2 bytes at guest-physical 0x41e"
            lines[i] = json.dumps(ev, ensure_ascii=False)
            with open(f, "w", encoding="utf-8") as fh:
                fh.write("\n".join(lines) + "\n")
            acts = P.mem_acts(d)
            self.assertEqual((acts[0]["addr"], acts[0]["size"]), (0x41e, 2))
            self.assertIn("{ 0x41eu, 2u },", P.macts_c(acts))
            ev["act"] = "the kernel reads the BIOS data area"
            lines[i] = json.dumps(ev, ensure_ascii=False)
            with open(f, "w", encoding="utf-8") as fh:
                fh.write("\n".join(lines) + "\n")
            with self.assertRaises(SystemExit) as cm:
                P.mem_acts(d)
            self.assertIn("is not `reads N byte(s) at guest-physical 0xADDR`", str(cm.exception))
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_a_store_with_no_memory_rows_is_refused_by_name(self):
        d = tempfile.mkdtemp(prefix="ip6a-")
        try:
            shutil.copy2(os.path.join(STORE, "linux-6.8-clock.jsonl"), d)
            with self.assertRaises(SystemExit) as cm:
                P.mem_acts(d)
            self.assertIn("has no row LX68-MEM-R1", str(cm.exception))
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_the_cli_builds_a_module_that_carries_the_table_and_refuses_an_unnamed_address(self):
        out = tempfile.mkdtemp(prefix="ip6a-")
        try:
            r = subprocess.run([sys.executable, os.path.join(REPO, "tools", "contract", "player.py"), "--family", "mem", "--build", out],
                               capture_output=True, timeout=300)
            self.assertEqual(r.returncode, 0, r.stderr.decode())
            self.assertIn("MEM LX68-MEM (2 acts: LX68-MEM-R1 0x40e, LX68-MEM-R2 0xe0000)", r.stdout.decode())
            mod = _readb(os.path.join(out, "player.mod"))
            self.assertEqual(mod[:8], b"GOVGUES1")
            self.assertEqual(mod[8:12], b"LNX1")
            img = _readb(os.path.join(out, "memplayer.img"))
            self.assertIn(b"\x0e\x04\x00\x00\x01\x00\x00\x00\x00\x00\x0e\x00\x01\x00\x00\x00", img)       # the table: {0x40e, 1}, {0xe0000, 1}
            self.assertIn(b"MEMPLAYER-READ: i=", img)
            r2 = subprocess.run([sys.executable, os.path.join(REPO, "tools", "contract", "player.py"), "--family", "mem", "--addr", "0x500",
                                 "--build", os.path.join(out, "x")], capture_output=True, timeout=60)
            self.assertNotEqual(r2.returncode, 0)
            self.assertIn("an address no row names is not generated", r2.stderr.decode())
            self.assertFalse(os.path.exists(os.path.join(out, "x", "player.mod")))
        finally:
            shutil.rmtree(out, ignore_errors=True)

    def test_the_build_is_deterministic(self):
        a, b = tempfile.mkdtemp(prefix="ip6a-"), tempfile.mkdtemp(prefix="ip6a-")
        try:
            ma, mb = P.build_mem_module(P.mem_acts(STORE), a), P.build_mem_module(P.mem_acts(STORE), b)
            self.assertEqual(P.sha256_file(ma), P.sha256_file(mb))
        finally:
            shutil.rmtree(a, ignore_errors=True)
            shutil.rmtree(b, ignore_errors=True)


class TestTheOldPlayersBuildByteForByte(unittest.TestCase):
    """A table with no memory act builds the old fixture byte for byte: the module the extended tool builds from each of the four IP5 PLAY
    events is the very module the box printed as `GUEST-MODULE: ... sha256=` in the filed IP5 boots of that family and shape."""
    FILED = {("timer", "controller"): "raw-p-timer-ctl-f1-serial.txt", ("timer", "plain"): "raw-p-timer-plain-f1-serial.txt",
             ("pci", "controller"): "raw-p-pci-ctl-f1-serial.txt", ("pci", "plain"): "raw-p-pci-plain-f1-serial.txt"}

    def _filed_hash(self, fn):
        m = re.search(r"^GUEST-MODULE: len=0x[0-9a-f]+ sha256=([0-9a-f]{64})$", _read(os.path.join(IP5, fn)), re.M)
        self.assertIsNotNone(m, fn)
        return m.group(1)

    def test_the_four_old_modules_equal_the_filed_boots_hashes(self):
        for (fam, shape), fn in self.FILED.items():
            out = tempfile.mkdtemp(prefix="ip6a-")
            try:
                mod = P.build_module(P.play_for(STORE, fam, shape), out)
                self.assertEqual(P.sha256_file(mod), self._filed_hash(fn), "%s %s" % (fam, shape))
            finally:
                shutil.rmtree(out, ignore_errors=True)

    def test_plant_a_changed_old_fixture_does_not_equal_the_filed_hash(self):
        """The equality above can fail: the same build with ONE byte of player.c changed (a scratch copy of the fixture) differs."""
        tmp = tempfile.mkdtemp(prefix="ip6a-")
        try:
            fx = os.path.join(tmp, "fx")
            shutil.copytree(FIXTURE, fx)
            src = _read(os.path.join(fx, "player.c"))
            self.assertIn('uputs("PLAYER-END\\n");', src)
            with open(os.path.join(fx, "player.c"), "w") as fh:
                fh.write(src.replace('uputs("PLAYER-END\\n");', 'uputs("PLAYER-ENd\\n");'))
            play = P.play_for(STORE, "timer", "plain")
            outs = []
            for fixture in (FIXTURE, fx):
                out = os.path.join(tmp, "o-" + os.path.basename(fixture))
                keep = P.FIXTURE
                P.FIXTURE = fixture
                try:
                    outs.append(P.sha256_file(P.build_module(play, out)))
                finally:
                    P.FIXTURE = keep
            self.assertEqual(outs[0], self._filed_hash(self.FILED[("timer", "plain")]))     # the control
            self.assertNotEqual(outs[1], outs[0])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class TestThePlayerIsPositionIndependent(unittest.TestCase):
    """The layout enters a guest at BASE + 0x100000. The old player (linked at 0x100000, absolute data references) cannot run there; the
    memory player can. Host proof: link each at two bases; the memory player's images differ in the entry stub's one immediate (two
    bytes of it here) and nowhere else; the old player's differ in many places."""
    BASES = ("0x100000", "0x1300000")

    def test_the_memory_player_linked_at_two_bases_differs_only_in_the_stubs_immediate(self):
        imgs = []
        tmp = tempfile.mkdtemp(prefix="ip6a-")
        try:
            for i, b in enumerate(self.BASES):
                P.build_mem_module(P.mem_acts(STORE), os.path.join(tmp, str(i)), b)
                imgs.append(_readb(os.path.join(tmp, str(i), "memplayer.img")))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        self.assertEqual(len(imgs[0]), len(imgs[1]))
        diff = [i for i in range(len(imgs[0])) if imgs[0][i] != imgs[1][i]]
        # the stub: cli (1) cld (1) call (5) pop (1) sub $imm32,%ebx (6): the immediate sits at image offset 0x400 + 10; its high bytes move
        self.assertEqual(diff, [0x400 + 12, 0x400 + 13], "the images differ outside the stub's link-address immediate: %r" % diff[:20])
        self.assertEqual(imgs[0][0x400:0x400 + 2], b"\xfa\xfc")                                          # cli; cld: the stub is where the test says

    def test_plant_the_old_player_linked_at_two_bases_differs_in_many_places_so_the_check_can_fail(self):
        tmp = tempfile.mkdtemp(prefix="ip6a-")
        try:
            play = P.play_for(STORE, "timer", "plain")
            acts = os.path.join(tmp, "acts.c")
            with open(acts, "w") as fh:
                fh.write(P.acts_c(play))
            cf = ("-m32 -ffreestanding -fno-pic -fno-pie -fno-stack-protector -fcf-protection=none -mno-sse -mno-mmx "
                  "-fno-asynchronous-unwind-tables -O1 -Wall -Wextra -nostdlib").split()
            for name, src in (("player", os.path.join(FIXTURE, "player.c")), ("acts", acts), ("hdr", os.path.join(FIXTURE, "hdr.S"))):
                r = subprocess.run(["gcc"] + cf + ["-c", src, "-o", os.path.join(tmp, name + ".o")], capture_output=True)
                self.assertEqual(r.returncode, 0, r.stderr.decode())
            ld = _read(os.path.join(FIXTURE, "player.ld"))
            self.assertIn(". = 0x100000;", ld)
            imgs = []
            for i, b in enumerate(self.BASES):
                lds = os.path.join(tmp, "l%d.ld" % i)
                with open(lds, "w") as fh:
                    fh.write(ld.replace(". = 0x100000;", ". = (%s);" % b).replace(". = 0xFFC00;", ". = (%s) - 0x400;" % b))
                img = os.path.join(tmp, "p%d.img" % i)
                r = subprocess.run(["ld", "-m", "elf_i386", "-z", "noexecstack", "--build-id=none", "-T", lds, "--oformat", "binary", "-o", img,
                                    os.path.join(tmp, "hdr.o"), os.path.join(tmp, "player.o"), os.path.join(tmp, "acts.o")], capture_output=True)
                self.assertEqual(r.returncode, 0, r.stderr.decode())
                imgs.append(_readb(img))
            diff = [i for i in range(min(len(imgs[0]), len(imgs[1]))) if imgs[0][i] != imgs[1][i]]
            self.assertGreater(len(diff), 20, "the old player was expected to carry absolute addresses all through")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class TestTheThreeConditions(unittest.TestCase):
    """P-a, P-b, P-c on hand-written serials: a good one under the layout, and the landed box's shape (the A2 control), each plant beside it."""
    ACTS = [{"row": "LX68-MEM-R1", "addr": 0x40e, "size": 1}, {"row": "LX68-MEM-R2", "addr": 0xe0000, "size": 1}]

    def serial(self, base=0x400000, gpa=0x400000, reads=((0x40e, 0), (0xe0000, 0xff)), ents=((0, 0x20000, 1), (0x400000, 0x1000000, 1)),
               end=True, stop="BOX: guest stopped (HLT)", fail=False, load=True):
        out = ["Awig OS body: memory bring-up"]
        if load:
            out.append("BOX-LOAD: ram=16MiB base=0x%016x%s kernel=0x0000000000000550 init_size=0x0000000000020000 initrd=0x0000000000000000+0x0 entry=0x%016x cmdline=\"player=1\""
                       % (base, "" if gpa is None else " gpa-base=0x%016x" % gpa, (gpa or 0) + 0x100000))
        out.append("BOX-START: linux guest entry, stop window 20 s")
        out.append("GCON: MEMPLAYER: start acts=2 esi=0x%016x delta=0x%016x" % ((gpa or 0) + 0x10000, gpa or 0))
        for i, (ad, v) in enumerate(reads):
            out.append("GCON: MEMPLAYER-READ: i=%d gpa=0x%016x size=1 value=0x%016x" % (i, ad, v))
        out.append("GCON: MEMPLAYER-MAP: entries=%d" % len(ents))
        for i, (b, n, t) in enumerate(ents):
            out.append("GCON: MEMPLAYER-E820: i=%d base=0x%016x len=0x%016x type=%d" % (i, b, n, t))
        if end:
            out.append("GCON: MEMPLAYER-END")
        if fail:
            out.append("BOX: FAIL (a plant)")
        out.append(stop)
        out.append("BOX-END: exits=1 served=1 refused=0")
        return "\n".join(out) + "\n"

    def verdict(self, text):
        return {l: ok for l, ok, _t in T.memory_verdict(text, self.ACTS)}

    def test_green_control_under_the_layout(self):
        res = T.memory_verdict(self.serial(), self.ACTS)
        self.assertEqual([(l, ok) for l, ok, _t in res], [("P-a", True), ("P-b", True), ("P-c", True)])
        self.assertIn("gpa 0x40e = 0x0 (LX68-MEM-R1)", res[0][2])
        self.assertIn("gpa 0xe0000 = 0xff (LX68-MEM-R2)", res[0][2])

    def test_the_landed_boxs_shape_is_red_on_p_b_alone_which_is_the_a2_control(self):
        # the landed box: no gpa-base on BOX-LOAD; the map is [0, 0x9f000) usable, [0x9f000+0x61000) reserved, [0x100000, ..) usable; reads complete (RAM at 0)
        landed = self.serial(base=0x400000, gpa=None, ents=((0, 0x9f000, 1), (0x9f000, 0x61000, 2), (0x100000, 0xf00000, 1)))
        res = T.memory_verdict(landed, self.ACTS)
        self.assertEqual({l: ok for l, ok, _t in res}, {"P-a": True, "P-b": False, "P-c": True})
        self.assertIn("carries no gpa-base", res[1][2])
        self.assertIn("no usable range starts at the base 0x400000", res[1][2])
        # the same map WITH a gpa-base printed (a box that printed the field and did not move the RAM) is still red: the map must start at the base
        self.assertFalse(self.verdict(self.serial(base=0x400000, gpa=0x400000, ents=((0, 0x9f000, 1), (0x100000, 0xf00000, 1))))["P-b"])

    def test_p_a_plants(self):
        self.assertFalse(self.verdict(self.serial(reads=((0x40e, 0),)))["P-a"])                                  # the second read never printed
        self.assertFalse(self.verdict(self.serial(reads=((0x40e, 0), (0xe0004, 0xff))))["P-a"])                  # a read of another address
        self.assertFalse(T.memory_verdict(self.serial(), [])[0][1])                                              # an empty act table is red, never vacuously green

    def test_p_b_plants(self):
        self.assertFalse(self.verdict(self.serial(gpa=0x401000))["P-b"])                                         # gpa-base is not the base
        self.assertFalse(self.verdict(self.serial(ents=((0x400000, 0x1000000, 1),)))["P-b"])                     # no usable range below 1 MiB
        self.assertFalse(self.verdict(self.serial(ents=((0, 0x20000, 1), (0x400000, 0x1000000, 2))))["P-b"])     # the range at the base is not usable
        self.assertFalse(self.verdict(self.serial(ents=()))["P-b"])                                              # a player that printed no map
        self.assertFalse(self.verdict(self.serial(load=False))["P-b"])                                           # no BOX-LOAD line
        self.assertTrue(self.verdict(self.serial(ents=((0, 0x20000, 1), (0x400000, 0x1000000, 1), (0xfee00000, 0x1000, 2))))["P-b"])   # extra entries are fine

    def test_p_c_plants(self):
        self.assertFalse(self.verdict(self.serial(end=False))["P-c"])
        self.assertFalse(self.verdict(self.serial(fail=True))["P-c"])
        self.assertFalse(self.verdict(self.serial(stop="BOX: guest stopped (EPT violation)", end=False))["P-c"])
        self.assertFalse(self.verdict(self.serial(stop="BOX: guest stopped (EPT violation)"))["P-c"])            # even with the end line printed

    def test_the_conditions_are_constants_of_the_tuner_and_the_cli_reads_the_rows(self):
        d = tempfile.mkdtemp(prefix="ip6a-")
        try:
            f = os.path.join(d, "good.txt")
            with open(f, "w") as fh:
                fh.write(self.serial())
            ok = subprocess.run([sys.executable, os.path.join(REPO, "tools", "contract", "tune.py"), "--memory", f], capture_output=True, timeout=60)
            self.assertEqual(ok.returncode, 0, ok.stdout.decode())
            self.assertEqual(ok.stdout.decode().count("GREEN"), 3)
            with open(f, "w") as fh:
                fh.write(self.serial(gpa=None))
            red = subprocess.run([sys.executable, os.path.join(REPO, "tools", "contract", "tune.py"), "--memory", f], capture_output=True, timeout=60)
            self.assertEqual(red.returncode, 1)
            self.assertIn("P-b RED", red.stdout.decode())
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_the_table_lists_the_memory_family_as_a_player_of_another_kind_not_as_no_player(self):
        lines = T.table(S.load(STORE), {})
        mem = [ln for ln in lines if ln.startswith(FAM)]
        self.assertEqual(len(mem), 1)
        self.assertIn("MEMORY PLAYER", mem[0])
        self.assertNotIn("NO PLAYER YET", mem[0])


# ═══════════════════════════════════════════════════════ A3: the module, read in the source ═══════════════════════════════════════════════════════
def module_source_verdict(text):
    """What the module (src/awigos/body/vmx.c, C9-IP6a) must say, read from the source: [(name, ok)]. A pure function of text, so each can be planted."""
    out = []

    def has(name, pattern, flags=0):
        out.append((name, re.search(pattern, text, flags) is not None))

    has("map: a usable range at 0 of LNX_LOW_END and the RAM run at G, type 1, two entries",
        r"wr64\(bp, 0x2D0 \+ 20 \* ne, 0\);\s+wr64\(bp, 0x2D0 \+ 20 \* ne \+ 8, LNX_LOW_END\);\s+wr32\(bp, 0x2D0 \+ 20 \* ne \+ 16, 1\); ne\+\+;\s*\n"
        r"\s+wr64\(bp, 0x2D0 \+ 20 \* ne, G\);\s+wr64\(bp, 0x2D0 \+ 20 \* ne \+ 8, L->size\);\s+wr32\(bp, 0x2D0 \+ 20 \* ne \+ 16, 1\); ne\+\+;\s*\n\s+bp\[0x1E8\] = \(uint8_t\)ne;")
    has("no reserved hole entry in the map and alt_mem_k is none", r"wr32\(bp, 0x1E0, 0\);") 
    out.append(("no entry of the old map (the reserved hole, 0x61000 long) survives", "0x61000ull" not in text))
    has("G is the RAM run's own host-physical base", r"uint64_t G = L->base;")
    has("the entry, the command line and the initrd are inside the run at G",
        r"\*entry_gpa = G \+ rd32\(k, 0x214\);.*?wr32\(bp, 0x228, \(uint32_t\)\(G \+ LNX_CMDLINE_GPA\)\);|wr32\(bp, 0x228, \(uint32_t\)\(G \+ LNX_CMDLINE_GPA\)\);.*?\*entry_gpa = G \+ rd32\(k, 0x214\);", re.S)
    has("the initrd address handed to the kernel is G plus its offset", r"uint64_t igpa = G \+ igoff;")
    has("BOX-LOAD prints gpa-base right after base", r'put_hex\(L->base\);\s*serial_puts\(" gpa-base="\); put_hex\(G\);')
    has("the RAM leaves are at the host-physical address in the PD",
        r"pd\[\(L->base \+ o\) >> 21\] = \(L->base \+ o\) \| LNX_EPT_RWX_WB \| \(1ull << 7\);")
    out.append(("the old guest-physical = offset leaf (pd[o >> 21]) is gone", "pd[o >> 21] = (L->base + o)" not in text))
    has("the first mebibyte: LNX_LOW_PAGES frames of their own read-write at the bottom of box.pt",
        r"Ll->low\[i\] = f;\s*ptl\[i\] = f \| LNX_EPT_RWX_WB;")
    has("every other page below 1 MiB is the shared all-ones page, read-only",
        r"for \(uint64_t a = 0; a < LNX_ONE_MIB; a \+= FRAME_SIZE\) \{\s*if \(!\(ptl\[a >> 12\] & 7ull\)\) \{ ptl\[a >> 12\] = Ll->ones \| LNX_EPT_R_WB; \}")
    has("32 low frames", r"#define LNX_LOW_PAGES\s+32u")
    has("a low range of 0x20000", r"#define LNX_LOW_END\s+0x20000ull")
    has("the frames are recorded in the state frame", r"uint64_t low\[LNX_LOW_PAGES\];")
    has("free_all returns every low frame before the run",
        r"for \(uint32_t i = 0; i < LNX_LOW_PAGES; i\+\+\) \{[^}]*\n\s+if \(L->low\[i\] != 0\) \{ pmm_free\(\(uint32_t\)L->low\[i\]\); L->low\[i\] = 0; \}\s*\n\s*\}\s*\n\s*if \(L->base != 0\) \{")
    has("a failed low frame frees everything and says so", r'free_all\(\); none\("out of frames for the first mebibyte\'s low range"\); return;')
    has("a run above the first GiB is refused by name before any table is built", r'LNX_FIRST_GIB\) \{ free_all\(\); none\("the guest\'s RAM run lies above the first GiB')
    has("the stack and esi are inside the run at its guest-physical base",
        r"F_GUEST_RSP, lnx \? \(LNX\(\)->base \+ LNX_STACK_GPA\)[^;]*;.*?box\.g\.r\[5\] = L->base \+ LNX_ZP_GPA;", re.S)
    return out


class TestTheModuleInTheSource(unittest.TestCase):
    def setUp(self):
        self.text = _read(VMX_C)

    def test_control_the_product_source_says_all_of_it(self):
        res = module_source_verdict(self.text)
        self.assertEqual([n for n, ok in res if not ok], [], "the module's source does not say it")
        self.assertGreaterEqual(len(res), 17)

    def test_plants_each_reverted_line_reds_the_check_that_names_it(self):
        plants = [
            ("the hole entry back", "wr64(bp, 0x2D0 + 20 * ne, G);           wr64(bp, 0x2D0 + 20 * ne + 8, L->size);",
             "wr64(bp, 0x2D0 + 20 * ne, 0x9F000ull);  wr64(bp, 0x2D0 + 20 * ne + 8, 0x61000ull);           wr32(bp, 0x2D0 + 20 * ne + 16, 2); ne++;\n    wr64(bp, 0x2D0 + 20 * ne, G);           wr64(bp, 0x2D0 + 20 * ne + 8, L->size);"),
            ("the old offset leaf", "pd[(L->base + o) >> 21] = (L->base + o)", "pd[o >> 21] = (L->base + o)"),
            ("the entry without the base", "*entry_gpa = G + rd32(k, 0x214);", "*entry_gpa = rd32(k, 0x214);"),
            ("no gpa-base print", 'serial_puts(" gpa-base="); put_hex(G);', ""),
            ("the stack at the old address", "F_GUEST_RSP, lnx ? (LNX()->base + LNX_STACK_GPA)", "F_GUEST_RSP, lnx ? LNX_STACK_GPA"),
            ("esi at the old address", "box.g.r[5] = L->base + LNX_ZP_GPA;", "box.g.r[5] = LNX_ZP_GPA;"),
            ("the low frames not returned", "if (L->low[i] != 0) { pmm_free((uint32_t)L->low[i]); L->low[i] = 0; }", ""),
            ("the low range one frame short", "#define LNX_LOW_PAGES      32u", "#define LNX_LOW_PAGES      31u"),
            ("the all-ones window writable", "ptl[a >> 12] = Ll->ones | LNX_EPT_R_WB;", "ptl[a >> 12] = Ll->ones | LNX_EPT_RW_WB;"),
            ("the initrd without the base", "uint64_t igpa = G + igoff;", "uint64_t igpa = igoff;"),
        ]
        base = dict(module_source_verdict(self.text))
        self.assertTrue(all(base.values()))
        for name, old, new in plants:
            self.assertEqual(self.text.count(old), 1, "plant %r: the text to revert is not there exactly once" % name)
            res = module_source_verdict(self.text.replace(old, new))
            self.assertTrue([n for n, ok in res if not ok], "plant %r was not caught by any check" % name)

    def test_the_source_compiles_clean_with_the_bodys_flags_and_the_state_stays_one_frame(self):
        with tempfile.TemporaryDirectory(prefix="ip6a-") as d:
            cf = ("-m64 -mno-red-zone -mno-mmx -mno-sse -mno-sse2 -ffreestanding -fno-pie -fno-stack-protector -fno-asynchronous-unwind-tables "
                  "-fno-unwind-tables -nostdlib -Wall -Wextra -O2 -std=gnu11").split()
            r = subprocess.run(["gcc"] + cf + ["-I", os.path.join(REPO, "src", "awigos", "body"), "-c", VMX_C, "-o", os.path.join(d, "vmx.o")], capture_output=True, timeout=300)
            self.assertEqual(r.returncode, 0, r.stderr.decode())
            self.assertEqual(r.stderr.decode(), "", "the module compiles with warnings")
            self.assertIn('_Static_assert(sizeof(struct lnx) <= 4096, "the Linux state is one frame");', self.text)
            # the plant: the state frame would no longer fit if the low array were 600 entries (the assert is live)
            big = self.text.replace("#define LNX_LOW_PAGES      32u", "#define LNX_LOW_PAGES      600u")
            bad = os.path.join(d, "big.c")
            with open(bad, "w") as fh:
                fh.write(big)
            r2 = subprocess.run(["gcc"] + cf + ["-I", os.path.join(REPO, "src", "awigos", "body"), "-c", bad, "-o", os.path.join(d, "big.o")], capture_output=True, timeout=300)
            self.assertNotEqual(r2.returncode, 0)
            self.assertIn("the Linux state is one frame", r2.stderr.decode())

    def test_the_only_src_file_the_unit_edits_is_the_one_body_source(self):
        self.assertEqual(len([f for f in os.listdir(os.path.join(REPO, "src", "awigos", "body")) if os.path.isfile(os.path.join(REPO, "src", "awigos", "body", f))]), 34)


# ═══════════════════════════════════════════════════════ A4: the referee's five conditions ═══════════════════════════════════════════════════════
E820_USABLE = re.compile(r"BIOS-e820: \[mem 0x([0-9a-f]+)-0x([0-9a-f]+)\] usable")


def referee_verdict(serial, elapsed, vmx_text=None):
    """The C9-IP6 plan's section 3, MODULE 2 conditions (a) to (e) on one stock-kernel serial: [(letter, ok, text)]. A pure function of text minus its
    harness lines (the held file's `# ` lines, tools/contract/join.py is_harness_line): the boot's lines are read, never the harness's (C9-MAINT-19)."""
    import test_c9_p3e_a_linux_kernel_runs_in_the_box as p3e
    text = "\n".join(ln for ln in serial.replace("\r", "").split("\n") if not is_harness_line(ln))
    vmx = vmx_text if vmx_text is not None else _read(VMX_C)
    out = []
    out.append(("a", ("GCON: " + p3e.INIT_LINE) in text, "the init's line is in the serial" if ("GCON: " + p3e.INIT_LINE) in text else "no `%s` line" % p3e.INIT_LINE))
    i = text.find("reboot: System halted")
    j = text.find("BOX: guest stopped (HLT)", i) if i >= 0 else -1
    ok_b = i >= 0 and j > i and text.count("BOX: guest stopped") == 1
    out.append(("b", ok_b, "`reboot: System halted` is followed by `BOX: guest stopped (HLT)`, the only stop" if ok_b else
                "no `reboot: System halted` followed by the one stop `BOX: guest stopped (HLT)`"))
    bl = re.search(r"^BOX-LOAD: ram=\d+MiB base=0x([0-9a-f]+)", text, re.M)
    usable = [(int(a, 16), int(b, 16)) for a, b in E820_USABLE.findall(text)]
    why = []
    if bl is None:
        why.append("no BOX-LOAD line")
    elif not any(a == int(bl.group(1), 16) for a, _b in usable):
        why.append("no BIOS-e820 usable range starts at the BOX-LOAD base 0x%s (usable: %s)" % (bl.group(1), ", ".join("0x%x" % a for a, _b in usable) or "none"))
    if not any(a < ONE_MIB for a, _b in usable):
        why.append("no BIOS-e820 usable range below 1 MiB")
    out.append(("c", not why, "; ".join(why) if why else "BIOS-e820 usable ranges %s, one at the BOX-LOAD base" % ", ".join("[0x%x-0x%x]" % r for r in usable)))
    table = p3e.table_from_source(vmx)
    ends = p3e.END_RE.findall(text)
    classes = {m[0].partition("-")[0] for m in p3e.CLASS_RE.findall(text)}        # a BOX-CLASS name is class-direction (PIT-OUT, IRQ0-L4): the class is the part before the dash
    why = []
    if len(ends) != 1:
        why.append("BOX-END count %d" % len(ends))
    elif int(ends[0][2]) > REFEREE_REFUSED_MAX:
        why.append("refused %s is above the control's %d" % (ends[0][2], REFEREE_REFUSED_MAX))
    if classes - set(table):
        why.append("BOX-CLASS name(s) the table does not declare: %s" % ", ".join(sorted(classes - set(table))))
    if not classes:
        why.append("no BOX-CLASS lines")
    out.append(("d", not why, "; ".join(why) if why else "refused %s <= %d; the %d classes printed are all in the table" % (ends[0][2], REFEREE_REFUSED_MAX, len(classes))))
    out.append(("e", elapsed < REFEREE_CEILING_S, "%.1f s under the %d s ceiling (derived: 2 x 87.3 s, next 10 s, from the landed first-light control, C9-P3j0 A2)" % (elapsed, REFEREE_CEILING_S)
                if elapsed < REFEREE_CEILING_S else "%.1f s is not under the %d s ceiling" % (elapsed, REFEREE_CEILING_S)))
    return out


class TestTheRefereesFiveConditions(unittest.TestCase):
    V3 = os.path.join(SPIKE, "raw-q1-v3-serial.txt")           # the spike's V3: the same shape booted to the init's line (the held real serial, 96.0 s)

    def setUp(self):
        self.v3 = _read(self.V3).replace("\r", "")

    def verdict(self, text, elapsed=96.0):
        return {l: ok for l, ok, _t in referee_verdict(text, elapsed)}

    def test_control_the_held_v3_serial_meets_all_five(self):
        res = referee_verdict(self.v3, 96.0)
        self.assertEqual([(l, ok) for l, ok, _t in res], [(l, True) for l in "abcde"], res)

    def test_plant_a_no_init_line_and_the_v1_stop_red_a_and_b(self):
        v = self.verdict(_read(os.path.join(SPIKE, "raw-q1-v1-serial.txt")))
        self.assertFalse(v["a"])
        self.assertFalse(v["b"])
        self.assertFalse(self.verdict(self.v3.replace("INIT-LINE: hello from /init (pid 1) in the box", "INIT-LINE: hello"))["a"])

    def test_plant_b_the_halt_not_after_the_reboot_line_or_a_second_stop(self):
        self.assertFalse(self.verdict(self.v3.replace("reboot: System halted", "reboot: Power down"))["b"])
        self.assertFalse(self.verdict(self.v3.replace("BOX: guest stopped (HLT)", "BOX: guest stopped (exit cap)"))["b"])
        self.assertFalse(self.verdict(self.v3 + "BOX: guest stopped (HLT)\n")["b"])

    def test_plant_c_the_map_lines_the_base_and_the_low_range(self):
        low = "BIOS-e820: [mem 0x0000000000000000-0x000000000001ffff] usable"
        main = "BIOS-e820: [mem 0x0000000001200000-0x00000000091fffff] usable"
        self.assertIn(low, self.v3)
        self.assertIn(main, self.v3)
        self.assertFalse(self.verdict(self.v3.replace(low, "BIOS-e820: [mem 0x0000000000000000-0x000000000001ffff] reserved"))["c"])
        self.assertFalse(self.verdict(self.v3.replace(main, "BIOS-e820: [mem 0x0000000001400000-0x00000000093fffff] usable"))["c"])
        self.assertFalse(self.verdict(self.v3.replace("BOX-LOAD: ram=128MiB base=0x0000000001200000", "BOX-LOAD: ram=128MiB base=0x0000000001400000"))["c"])

    def test_plant_d_refused_above_the_control_an_undeclared_class_and_a_missing_end(self):
        self.assertIn("refused=241", self.v3)
        self.assertTrue(self.verdict(self.v3)["d"])
        self.assertFalse(self.verdict(self.v3.replace("refused=241", "refused=242"))["d"])
        cls = re.search(r"^BOX-CLASS: (\S+) kind=", self.v3, re.M)
        self.assertIsNotNone(cls)
        self.assertFalse(self.verdict(self.v3.replace("BOX-CLASS: %s kind=" % cls.group(1), "BOX-CLASS: ZZNEW kind=", 1))["d"])
        self.assertFalse(self.verdict(self.v3.replace("BOX-END:", "BOX-END-X:"))["d"])

    def test_plant_e_the_ceiling(self):
        self.assertTrue(self.verdict(self.v3, 179.9)["e"])
        self.assertFalse(self.verdict(self.v3, 180.0)["e"])
        self.assertEqual(REFEREE_CEILING_S, 180)
        self.assertEqual(REFEREE_CEILING_S, int(-(-(2 * 87.3) // 10) * 10), "2 x 87.3 s, next 10 s")

    def test_the_filed_referee_serial_of_this_unit_meets_all_five_when_it_is_filed(self):
        f = os.path.join(EVID, "referee-serial.txt")
        if not os.path.isfile(f):
            self.skipTest("the referee has not been booted yet (A4 comes after A3 by the plan's order)")
        text = _read(f)
        head = text.split("\n", 1)[0]
        m = re.match(r"^# boot \S+: ended=(\S+) elapsed=([0-9.]+) s", head)
        self.assertIsNotNone(m, head)
        res = referee_verdict(text, float(m.group(2)))
        sys.stderr.write("\nREFEREE %s\n" % "; ".join("(%s) %s" % (l, "PASS" if ok else "FAIL") for l, ok, _t in res))
        self.assertEqual([ok for _l, ok, _t in res], [True] * 5, res)


# ═══════════════════════════════════════════════════════ ORDER: the file of the order of runs ═══════════════════════════════════════════════════════
class TestTheOrderOfTheRuns(unittest.TestCase):
    """The close's ORDER.txt (read by the C9-IP6 rating script): rows, the player runs, the module's date, the green player run, then the referee;
    the times never run backwards; no stock-kernel boot of the family before the referee."""
    LINE = re.compile(r"^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) \| (\w+)\s*\| (.*)$")

    def events(self, text):
        return [(m.group(1), m.group(2), m.group(3)) for m in (self.LINE.match(ln) for ln in text.split("\n")) if m]

    @staticmethod
    def verdict(evs):
        """[(ok, why)]: the order law over a list of (time, kind, text)."""
        kinds = [k for _t, k, _x in evs]
        if [t for t, _k, _x in evs] != sorted(t for t, _k, _x in evs):
            return False, "the times run backwards"
        if "REFEREE" not in kinds or "MODULE" not in kinds or "PLAYER" not in kinds:
            return False, "a player run, the module or the referee is missing"
        ref = kinds.index("REFEREE")
        mod = kinds.index("MODULE")
        if not mod < ref:
            return False, "the module is dated after the referee started"
        if not any(k == "PLAYER" and i > mod and "GREEN" in x and "RED" not in x for i, (_t, k, x) in enumerate(evs) if i < ref):
            return False, "no green player run between the module and the referee"
        if any("stock kernel" in x.lower() and k != "REFEREE" for i, (_t, k, x) in enumerate(evs) if i < ref):
            return False, "a stock-kernel boot before the referee (not blind)"
        return True, "ok"

    def test_control_the_filed_order_is_lawful(self):
        evs = self.events(_read(os.path.join(EVID, "ORDER.txt")))
        self.assertEqual(self.verdict(evs), (True, "ok"))
        self.assertEqual([k for _t, k, _x in evs][:3], ["ROWS", "PLAYER", "PLAYER"])
        self.assertEqual(sum(1 for _t, k, _x in evs if k == "REFEREE" and "ended" not in _x), 1, "the referee is booted once")

    def test_plants_each_breach_of_the_order_is_caught(self):
        evs = self.events(_read(os.path.join(EVID, "ORDER.txt")))
        self.assertEqual(self.verdict(evs)[0], True)
        mod = [i for i, e in enumerate(evs) if e[1] == "MODULE"][0]
        ref = [i for i, e in enumerate(evs) if e[1] == "REFEREE"][0]
        swapped = list(evs)
        t_mod, t_ref = evs[mod][0], evs[ref][0]
        swapped[mod] = (t_ref, "MODULE", evs[mod][2])                     # the module dated after the referee began
        swapped[ref] = (t_mod, "REFEREE", evs[ref][2])
        self.assertFalse(self.verdict(swapped)[0])
        self.assertFalse(self.verdict(list(reversed(evs)))[0])             # time running backwards
        self.assertFalse(self.verdict([e for e in evs if e[1] != "MODULE"])[0])
        early = list(evs)
        early.insert(ref, (evs[ref - 1][0], "BOOT", "a stock kernel boot of the memory family"))
        self.assertFalse(self.verdict(early)[0])                           # a stock-kernel boot before the referee: not blind
        no_green = [e if e[1] != "PLAYER" or e[0] < t_mod else (e[0], e[1], e[2].replace("GREEN", "RED")) for e in evs]
        self.assertFalse(self.verdict(no_green)[0])


# ═══════════════════════════════════════════════════════ GUEST-GATED: one live memory-player boot under the module ═══════════════════════════════════════════════════════
def _guest_ready():
    if os.environ.get("AWIGOS_GUEST_BLOCKED") == "1":
        return False
    try:
        P.require_guest()
    except (SystemExit, OSError, subprocess.SubprocessError):
        return False
    return True


class TestTheMemoryPlayerLiveUnderTheModule(unittest.TestCase):
    """A live boot of the memory player under a product clone of THIS tree (the box with the module): P-a, P-b, P-c green. It boots the player
    only, never the stock kernel (the referee is one boot taken and filed by the unit). Takes the guest-wide lock inside P.boot; the caller
    holds the host's locks. Its guest scratch folder is <HOME>/ip6a-w and is removed at the end."""

    @classmethod
    def setUpClass(cls):
        if not _guest_ready():
            raise unittest.SkipTest("the pinned guest is not reachable (or AWIGOS_GUEST_BLOCKED=1)")
        cls.keep_wd = P.WD
        P.WD = "<HOME>/ip6a-w"
        cls.tmp = tempfile.mkdtemp(prefix="ip6a-live-")
        clone = os.path.join(cls.tmp, "clone")
        for cmd in (["git", "clone", "-q", "--shared", "--no-checkout", REPO, clone], ["git", "-C", clone, "checkout", "-q", "HEAD"]):
            subprocess.run(cmd, check=True, capture_output=True)
        shutil.copy2(VMX_C, os.path.join(clone, "src", "awigos", "body", "vmx.c"))         # the tree's file, committed or not
        subprocess.run(["git", "-C", clone, "-c", "user.name=ip6a", "-c", "user.email=ip6a@scratch", "commit", "-q", "-am", "tree vmx.c"], capture_output=True)
        out = P.build_body(clone)
        P.ssh("mkdir -p %s" % P.WD, timeout=40)
        bdir = os.path.join(cls.tmp, "mod")
        local = P.build_mem_module(P.mem_acts(STORE), bdir)
        mod = "%s/mod-live.img" % P.WD
        P.push(local, mod)
        cls.boot = P.boot(out, mod, "live", 20)
        cls.serial = cls.boot["serial"]

    @classmethod
    def tearDownClass(cls):
        if getattr(cls, "tmp", None):
            P.ssh("rm -rf %s" % P.WD, timeout=60)
            P.WD = cls.keep_wd
            shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_the_three_conditions_hold_and_the_pool_comes_back(self):
        res = T.memory_verdict(self.serial, P.mem_acts(STORE))
        self.assertEqual([ok for _l, ok, _t in res], [True, True, True], res)
        m = re.search(r"^BOX-POOL: free frames before=0x([0-9a-f]{8}) after=0x([0-9a-f]{8})$", self.serial, re.M)
        self.assertIsNotNone(m)
        self.assertEqual(m.group(1), m.group(2), "the low range's 32 frames must come back")
        self.assertLess(self.boot["elapsed"], 20)


if __name__ == "__main__":
    unittest.main()
