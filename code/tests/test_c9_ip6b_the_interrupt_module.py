# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (a hosted Linux's device interrupt line reaching the guest through the virtual interrupt controller pair, level-triggered,
# with the slave cascade wired, counted at the host, at injection and at the guest's end-of-interrupt; a tiny freestanding guest
# generated from graded rows that waits for the interrupt). NON-GOAL: no offensive capability. The instrument reads and never gates.
# Full declaration: SCOPE-STATEMENT.md.
"""C9-IP6b — THE CONTROLLER'S INTERRUPT LINE REACHES THE GUEST, LEVEL-TRIGGERED, WITH THE CASCADE WIRED
(planning/exec/C9-IP6b-THE-CONTROLLERS-INTERRUPT-LINE-REACHES-THE-GUEST-LEVEL-TRIGGERED-WITH-THE-CASCADE-WIRED.md, plan sha256
432751a04799faf78c4347c85efd9182d39bf04aec548cd95897ba8d9510df6c; archi :6963, mtr :6964; module 1 of planning/exec/C9-IP6-...md).

Every expected value below is written BY HAND from the plan, the spike's held serial and the rows (rule 16: a check that reads its own
answer cannot fail); each plant sits beside a green control and was run once on the real tool before it was written down.

HOST ONLY (these run everywhere, including under the per-module sweep's `nossh` shim and AWIGOS_GUEST_BLOCKED=1):
  A1  the five MEASURED rows of family LX68-DEVIRQ are in the store, each graded CONFIRMED against a record that resolves on a boot line.
  A2  the player's new kind: the act table is READ FROM THE ROWS; a count no row states is not generated; a table with no interrupt act
      builds the four old players, the four position-independent port players and the memory player byte for byte; the new player is
      position independent; the three conditions P-a, P-b, P-c are green on a good serial and each red on its plant, and the landed box's
      shape (no report line, no interrupt reaches the handler) is red on P-a and P-b, which is the A2 control.
  A3  the module, driven: the cascade and the level line's bookkeeping (the part of src/awigos/body/vmx.c between DVX-PURE:BEGIN and END) is
      compiled with the host's compiler and driven through the guest's real sequences; and read in the source with each reverted line red.
  A4  the referee's five conditions (a) to (e) of the C9-IP6 plan section 3 MODULE 1, as a pure function: green on a held real kernel serial
      with the stick's attach lines and a report line, each red on its plant; and the filed referee serial of THIS unit, when it exists.
  ORDER  the close's file of the order of its runs: the player runs, then the module's diff and its date, then the referee, and no
      stock-kernel boot of the family before the referee.
GUEST-GATED (skip when the pinned guest is not reachable, including under `nossh` and AWIGOS_GUEST_BLOCKED=1): one live interrupt-player boot
under a product clone of this tree (the box with the module): P-a, P-b and P-c green. The module never boots the stock kernel (A4's
referee is ONE boot, taken by tools/contract/player.py --kernel and filed; the P3e, P3f, P3j and P3k modules re-drive the kernel after it).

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
DEV_FILE = "linux-6.8-devirq.jsonl"
FAM = "LX68-DEVIRQ"
SPIKE = os.path.join(REPO, "planning", "evidence", "C9-P3g0b-WHAT-AN-MMIO-WINDOW-AND-A-DEVICE-INTERRUPT-COST-SPIKE")
HELD_U2 = os.path.join(SPIKE, "raw-u-2-serial.txt")
IP5 = os.path.join(REPO, "planning", "evidence",
                   "C9-IP5-THE-PLAYER-PLAYS-A-FAMILYS-ROWS-AGAINST-THE-BOX-AND-IS-TUNED-TO-THE-REAL-KERNELS-RECORDED-ACTS")
P3J = os.path.join(REPO, "planning", "evidence", "C9-P3j-THE-BOX-SERVES-AN-IDLE-WAIT-AS-GUEST-TIME")
P3K = os.path.join(REPO, "planning", "evidence", "C9-P3k-THE-BOX-PRESENTS-THE-ONE-CONTROLLER-ON-A-PC-SHAPED-BUS-AND-MAPS-ITS-WINDOW")
EVID = os.path.join(REPO, "planning", "evidence",
                    "C9-IP6b-THE-CONTROLLERS-INTERRUPT-LINE-REACHES-THE-GUEST-LEVEL-TRIGGERED-WITH-THE-CASCADE-WIRED")
VMX_C = os.path.join(REPO, "src", "awigos", "body", "vmx.c")
IDT_C = os.path.join(REPO, "src", "awigos", "body", "idt.c")
FIXTURE = os.path.join(REPO, "tests", "fixtures", "c9_p5_player")
REFEREE_CEILING_S = 200            # the P3k A1 boot's 120.3 s, derived: 200 s (C9-P3k A1's ceiling, labelled as derived from that boot)
P3K_A1_ELAPSED = 120.3


def _read(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def _module_filed():
    """The order of the runs (ORDER.txt, filed with the close) holds the line that dates the module. The plan's order is the player's new kind FIRST, under the
    LANDED box (A2), the module after (A3): until the module's line is filed the tree holds no module, and the tests that read it in the source or drive its
    pure span wait (a skip, never a pass). Once the line is filed they run for real, and a tree without the module then FAILS them."""
    f = os.path.join(EVID, "ORDER.txt")
    return os.path.isfile(f) and re.search(r"^\S+ \S+ \| MODULE\s*\|", _read(f), re.M) is not None


_WAIT = "the module has not landed yet (ORDER.txt carries no MODULE line): A3 follows A2 by the plan's order"


def _readb(path):
    with open(path, "rb") as fh:
        return fh.read()


def _scratch_store():
    """A scratch store holding ONLY the interrupt family's file (a copy); returns the folder."""
    d = tempfile.mkdtemp(prefix="ip6b-")
    shutil.copy2(os.path.join(STORE, DEV_FILE), os.path.join(d, DEV_FILE))
    return d


def _row_lines(path):
    return _read(path).split("\n")[:-1]


# ═══════════════════════════════════════════════════════ A1: the five rows ═══════════════════════════════════════════════════════
class TestTheFiveRows(unittest.TestCase):
    def setUp(self):
        self.store = S.load(STORE)
        self.rows = {ev["id"]: ev for fn, _ln, ev in self.store.events if fn == DEV_FILE and ev.get("ev") == "ROW"}
        self.fold = {f["id"]: f for f in S.fold(self.store) if f["family"] == FAM}

    def test_the_store_is_green_and_the_family_file_holds_one_pin_five_rows_five_grades(self):
        self.assertEqual(S.validate(self.store, git=False), [])
        evs = [ev for fn, _ln, ev in self.store.events if fn == DEV_FILE]
        self.assertEqual([e["ev"] for e in evs], ["PIN"] + ["ROW"] * 5 + ["GRADE"] * 5)
        self.assertEqual(sorted(self.rows), ["LX68-DEVIRQ-R%d" % i for i in range(1, 6)])

    def test_each_row_is_measured_in_the_lab_and_cites_the_held_boots_own_line_that_contains_what_it_says(self):
        want = {"LX68-DEVIRQ-R1": (39, "the route entries that are enabled and name the interrupt-line byte 11: PIRQ C D"),
                "LX68-DEVIRQ-R2": (40, "ELCR (ports 0x4d0,0x4d1) = 0x0000000000000c00 -> line 11 is LEVEL-triggered"),
                "LX68-DEVIRQ-R3": (103, "host legacy PIC opened for the box: master mask 0xfb (only the cascade), slave mask 0xf7 (only IRQ 11)"),
                "LX68-DEVIRQ-R4": (116, "SPK-DEV: host-received(line 11)=1000 ext-int-exits=1000 ext-int-exits-without-flag=0 virtual-raised=1000 injected=1000"),
                "LX68-DEVIRQ-R5": (106, "line 11 = slave bit 3: not asserted")}
        held = _read(HELD_U2).split("\n")
        for rid, (line, quote) in want.items():
            src = self.rows[rid]["source"]
            self.assertEqual((src["kind"], src["tree"]), ("MEASURED", "ubuntu-6.8.0-134-lab"), rid)
            self.assertEqual(src["serial"], "planning/evidence/C9-P3g0b-WHAT-AN-MMIO-WINDOW-AND-A-DEVICE-INTERRUPT-COST-SPIKE/raw-u-2-serial.txt", rid)
            self.assertEqual(src["line"], line, rid)
            self.assertIn(quote, held[line - 1], rid)
            self.assertFalse(held[line - 1].startswith("# "), "%s cites a harness line" % rid)

    def test_each_grade_cites_boot_lines_and_none_is_a_harness_line(self):
        held = _read(HELD_U2).split("\n")
        for _fn, _ln, ev in self.store.events:
            if _fn == DEV_FILE and ev.get("ev") == "GRADE":
                for rec in [ev["record"]] + ev["also"]:
                    self.assertFalse(held[rec["line"] - 1].startswith("# "), (ev["row"], rec["line"]))
                    self.assertIn(rec["quote"], held[rec["line"] - 1], (ev["row"], rec["line"]))

    def test_each_row_is_confirmed_against_its_own_record_and_the_grade_is_a_models_own_and_unreviewed(self):
        for rid in self.rows:
            f = self.fold[rid]
            self.assertEqual(f["grade"], "CONFIRMED", rid)
            self.assertEqual(f["per_record"], {"C9-P3g0b": "CONFIRMED"}, rid)
        grades = [ev for fn, _ln, ev in self.store.events if fn == DEV_FILE and ev.get("ev") == "GRADE"]
        self.assertTrue(all(g["graded_by"] == "MODEL" and g["unreviewed"] is True and g["head"] for g in grades))

    def test_a_grade_on_a_record_that_does_not_contain_its_quote_is_refused_beside_the_green_control(self):
        d = _scratch_store()
        try:
            good = [ev for _fn, _ln, ev in S.load(STORE).events if ev.get("ev") == "GRADE" and ev.get("row") == "LX68-DEVIRQ-R3"][0]
            bad = json.loads(json.dumps(good))
            bad["against"] = "C9-P3g0b-plant"
            bad["record"]["quote"] = "slave mask 0xf6 (only IRQ 11)"                   # the line holds 0xf7
            self.assertEqual(S.append_event(os.path.join(d, DEV_FILE), bad, d, REPO)[0].rule, "RECORD-RESOLVES")
            ok = json.loads(json.dumps(good))
            ok["against"] = "C9-P3g0b-control"                                         # the same grade, quote intact: lawful
            self.assertEqual(S.append_event(os.path.join(d, DEV_FILE), ok, d, REPO), [])
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_a_new_grade_that_cites_a_harness_line_is_refused_beside_the_green_control(self):
        d = _scratch_store()
        try:
            good = [ev for _fn, _ln, ev in S.load(STORE).events if ev.get("ev") == "GRADE" and ev.get("row") == "LX68-DEVIRQ-R3"][0]
            bad = json.loads(json.dumps(good))
            bad["against"] = "C9-P3g0b-plant"
            bad["record"] = {"path": good["record"]["path"], "line": 1, "quote": "# boot u-2: ended=marker"}
            self.assertEqual(S.append_event(os.path.join(d, DEV_FILE), bad, d, REPO)[0].rule, "RECORD-ON-HARNESS-LINE")
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_r1_and_r4_are_the_acts_the_player_reads_and_they_agree_on_the_line(self):
        self.assertRegex(self.rows[P.IRQ_LINE_ROW]["act"], P.IRQ_LINE_ACT)
        self.assertRegex(self.rows[P.IRQ_ACT_ROW]["act"], P.IRQ_ACT)
        self.assertEqual((P.IRQ_LINE_ROW, P.IRQ_ACT_ROW), ("LX68-DEVIRQ-R1", "LX68-DEVIRQ-R4"))

    def test_the_pin_names_the_family_as_measured_only(self):
        pin = [ev for fn, _ln, ev in self.store.events if fn == DEV_FILE and ev.get("ev") == "PIN"][0]
        self.assertEqual(pin["family"], FAM)
        self.assertIn("NOT READ", pin["read_detail"])
        self.assertIn("No Linux kernel ran", pin["run_detail"])


# ═══════════════════════════════════════════════════════ A2: the player's new kind ═══════════════════════════════════════════════════════
class TestTheActTableIsReadFromTheRows(unittest.TestCase):
    def test_control_the_one_act_the_rows_state(self):
        acts = P.irq_acts(STORE)
        self.assertEqual(acts, [{"row": "LX68-DEVIRQ-R4", "n": 1000, "line": 11}])
        c = P.iacts_c(acts)
        self.assertIn("{ 1000u, 11u },   /* LX68-DEVIRQ-R4 */", c)
        self.assertIn('NIACTS __attribute__((visibility("hidden"))) = 1u;', c)

    def test_plant_a_count_no_row_states_is_not_generated(self):
        for n in (1, 999, 1001, 2000):
            with self.assertRaises(SystemExit) as cm:
                P.irq_acts(STORE, n)
            self.assertIn("a count no row states is not generated", str(cm.exception))
        self.assertEqual(P.irq_acts(STORE, 1000)[0]["n"], 1000)                      # beside its green control

    def test_the_table_follows_the_rows_an_edited_row_changes_it_and_a_disagreement_or_a_non_act_is_refused(self):
        d = _scratch_store()
        try:
            f = os.path.join(d, DEV_FILE)
            lines = _row_lines(f)

            def edit(rid, old, new):
                i = [k for k, ln in enumerate(lines) if ('"id": "%s"' % rid) in ln and '"ev": "ROW"' in ln][0]
                ev = json.loads(lines[i])
                self.assertIn(old, ev["act"])
                ev["act"] = ev["act"].replace(old, new)
                lines[i] = json.dumps(ev, ensure_ascii=False)
                with open(f, "w", encoding="utf-8") as fh:
                    fh.write("\n".join(lines) + "\n")

            edit("LX68-DEVIRQ-R4", "issues 1000 No-Op", "issues 40 No-Op")
            self.assertEqual(P.irq_acts(d)[0]["n"], 40)
            self.assertIn("{ 40u, 11u },", P.iacts_c(P.irq_acts(d)))
            edit("LX68-DEVIRQ-R4", "raising line 11", "raising line 10")
            with self.assertRaises(SystemExit) as cm:
                P.irq_acts(d)
            self.assertIn("names line 11 and row LX68-DEVIRQ-R4 names line 10", str(cm.exception))
            edit("LX68-DEVIRQ-R4", "issues 40 No-Op commands on the controller's command ring, each completion raising line 10", "the guest takes interrupts")
            with self.assertRaises(SystemExit) as cm:
                P.irq_acts(d)
            self.assertIn("is not `issues N No-Op commands", str(cm.exception))
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_a_store_with_no_interrupt_rows_is_refused_by_name(self):
        d = tempfile.mkdtemp(prefix="ip6b-")
        try:
            shutil.copy2(os.path.join(STORE, "linux-6.8-clock.jsonl"), d)
            with self.assertRaises(SystemExit) as cm:
                P.irq_acts(d)
            self.assertIn("has no row LX68-DEVIRQ-R1", str(cm.exception))
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_the_cli_builds_a_module_that_carries_the_table_and_refuses_an_unstated_count(self):
        out = tempfile.mkdtemp(prefix="ip6b-")
        try:
            r = subprocess.run([sys.executable, os.path.join(REPO, "tools", "contract", "player.py"), "--family", "irq", "--build", out],
                               capture_output=True, timeout=300)
            self.assertEqual(r.returncode, 0, r.stderr.decode())
            self.assertIn("IRQ LX68-DEVIRQ (1 acts: LX68-DEVIRQ-R4 n=1000 line=11)", r.stdout.decode())
            mod = _readb(os.path.join(out, "player.mod"))
            self.assertEqual(mod[:8], b"GOVGUES1")
            self.assertEqual(mod[8:12], b"LNX1")
            img = _readb(os.path.join(out, "irqplayer.img"))
            self.assertIn(b"\xe8\x03\x00\x00\x0b\x00\x00\x00", img)                      # the table: {1000, 11}
            self.assertIn(b"IRQPLAYER-ACT: i=", img)
            r2 = subprocess.run([sys.executable, os.path.join(REPO, "tools", "contract", "player.py"), "--family", "irq", "--count", "7",
                                 "--build", os.path.join(out, "x")], capture_output=True, timeout=60)
            self.assertNotEqual(r2.returncode, 0)
            self.assertIn("a count no row states is not generated", r2.stderr.decode())
            self.assertFalse(os.path.exists(os.path.join(out, "x", "player.mod")))
        finally:
            shutil.rmtree(out, ignore_errors=True)

    def test_the_build_is_deterministic(self):
        a, b = tempfile.mkdtemp(prefix="ip6b-"), tempfile.mkdtemp(prefix="ip6b-")
        try:
            ma, mb = P.build_irq_module(P.irq_acts(STORE), a), P.build_irq_module(P.irq_acts(STORE), b)
            self.assertEqual(P.sha256_file(ma), P.sha256_file(mb))
        finally:
            shutil.rmtree(a, ignore_errors=True)
            shutil.rmtree(b, ignore_errors=True)


class TestTheOtherPlayersBuildByteForByte(unittest.TestCase):
    """A table with no interrupt act builds every other player byte for byte. The expected hashes are WRITTEN HERE BY HAND from the tool as it stood
    before this unit touched it (the PI port players and the memory player: taken at this unit's start; the old players: the box's own
    `GUEST-MODULE: ... sha256=` of each filed IP5 boot)."""
    FILED = {("timer", "controller"): "raw-p-timer-ctl-f1-serial.txt", ("timer", "plain"): "raw-p-timer-plain-f1-serial.txt",
             ("pci", "controller"): "raw-p-pci-ctl-f1-serial.txt", ("pci", "plain"): "raw-p-pci-plain-f1-serial.txt"}
    PI = {("timer", "plain"): "f993585f66055229ee5ca3f79abde672f10de7c5ef6dd3b3f29162eb080aaa3e",
          ("timer", "controller"): "f993585f66055229ee5ca3f79abde672f10de7c5ef6dd3b3f29162eb080aaa3e",
          ("pci", "plain"): "a05dc81bfcb23989cd340ff37c45ad76c1ea72fa8d3a451bbea111f064bdcfdf",
          ("pci", "controller"): "f647dae4c81d47008f55edaa7c437ab7febda03032d6d94dea20c1617f9900c4"}
    MEM = "38ca6b6152bf5520dc57bb9ff2ad1d485bb7dcd0b4789a48bf2b3a639e729b56"

    def _filed_hash(self, fn):
        m = re.search(r"^GUEST-MODULE: len=0x[0-9a-f]+ sha256=([0-9a-f]{64})$", _read(os.path.join(IP5, fn)), re.M)
        self.assertIsNotNone(m, fn)
        return m.group(1)

    def test_the_four_old_modules_equal_the_filed_boots_hashes(self):
        for (fam, shape), fn in self.FILED.items():
            out = tempfile.mkdtemp(prefix="ip6b-")
            try:
                self.assertEqual(P.sha256_file(P.build_module(P.play_for(STORE, fam, shape), out)), self._filed_hash(fn), "%s %s" % (fam, shape))
            finally:
                shutil.rmtree(out, ignore_errors=True)

    def test_the_four_position_independent_port_players_and_the_memory_player_equal_their_hand_written_hashes(self):
        for (fam, shape), want in self.PI.items():
            out = tempfile.mkdtemp(prefix="ip6b-")
            try:
                self.assertEqual(P.sha256_file(P.build_module_pi(P.play_for(STORE, fam, shape), out)), want, "%s %s" % (fam, shape))
            finally:
                shutil.rmtree(out, ignore_errors=True)
        out = tempfile.mkdtemp(prefix="ip6b-")
        try:
            self.assertEqual(P.sha256_file(P.build_mem_module(P.mem_acts(STORE), out)), self.MEM)
        finally:
            shutil.rmtree(out, ignore_errors=True)

    def test_plant_a_changed_pi_fixture_does_not_equal_the_hand_written_hash(self):
        """The equality above can fail: the same build with ONE byte of playerpi.c changed (a scratch copy of the fixture) differs."""
        tmp = tempfile.mkdtemp(prefix="ip6b-")
        try:
            fx = os.path.join(tmp, "fx")
            shutil.copytree(FIXTURE, fx)
            src = _read(os.path.join(fx, "playerpi.c"))
            self.assertIn('uputs("PLAYER-END\\n");', src)
            with open(os.path.join(fx, "playerpi.c"), "w") as fh:
                fh.write(src.replace('uputs("PLAYER-END\\n");', 'uputs("PLAYER-ENd\\n");'))
            play = P.play_for(STORE, "pci", "plain")
            outs = []
            for fixture in (FIXTURE, fx):
                out = os.path.join(tmp, "o-" + os.path.basename(fixture))
                keep = P.FIXTURE
                P.FIXTURE = fixture
                try:
                    outs.append(P.sha256_file(P.build_module_pi(play, out)))
                finally:
                    P.FIXTURE = keep
            self.assertEqual(outs[0], self.PI[("pci", "plain")])                       # the control
            self.assertNotEqual(outs[1], outs[0])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class TestTheInterruptPlayerIsPositionIndependent(unittest.TestCase):
    """The layout enters a guest at BASE + 0x100000. Linked at two bases the interrupt player's images differ in the entry stub's one immediate and
    nowhere else; the old player's differ in many places (C9-IP6a's plant, the check can fail)."""
    BASES = ("0x100000", "0x1300000")

    def test_the_interrupt_player_linked_at_two_bases_differs_only_in_the_stubs_immediate(self):
        imgs = []
        tmp = tempfile.mkdtemp(prefix="ip6b-")
        try:
            for i, b in enumerate(self.BASES):
                P.build_irq_module(P.irq_acts(STORE), os.path.join(tmp, str(i)), b)
                imgs.append(_readb(os.path.join(tmp, str(i), "irqplayer.img")))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        self.assertEqual(len(imgs[0]), len(imgs[1]))
        diff = [i for i in range(len(imgs[0])) if imgs[0][i] != imgs[1][i]]
        self.assertEqual(len(diff), 2, "the images differ outside the stub's link-address immediate: %r" % diff[:20])
        self.assertTrue(all(0x400 <= d < 0x400 + 32 for d in diff), "the differing bytes are not in the entry stub: %r" % diff)
        self.assertEqual(imgs[0][0x400:0x400 + 2], b"\xfa\xfc")                          # cli; cld: the stub is where the test says

    def test_no_text_reference_is_absolute(self):
        """The disassembly of the linked ELF holds no immediate that is an address in the image (every data and function reference is the distance
        from the table the stub computes): the plant is the old-style absolute link of the same source."""
        tmp = tempfile.mkdtemp(prefix="ip6b-")
        try:
            P.build_irq_module(P.irq_acts(STORE), tmp)
            dis = subprocess.run(["objdump", "-d", os.path.join(tmp, "irqplayer.elf")], capture_output=True, timeout=60).stdout.decode()
            self.assertIn("<isr_dev>", dis)
            absimm = [ln for ln in dis.split("\n") if re.search(r"\$0x1[0-9a-f]{5}\b", ln) and "sub " not in ln]
            self.assertEqual(absimm, [], "an immediate that is an address inside the image: %r" % absimm[:5])
            # the plant: the same source compiled without -fPIC carries absolute references (the check can fail)
            cf = "-m32 -ffreestanding -fno-pic -fno-pie -fno-stack-protector -fcf-protection=none -mno-sse -mno-mmx -fno-asynchronous-unwind-tables -O1 -nostdlib".split()
            r = subprocess.run(["gcc"] + cf + ["-c", os.path.join(FIXTURE, "irqplayer.c"), "-o", os.path.join(tmp, "abs.o")], capture_output=True)
            self.assertEqual(r.returncode, 0, r.stderr.decode())
            od = subprocess.run(["objdump", "-dr", os.path.join(tmp, "abs.o")], capture_output=True, timeout=60).stdout.decode()
            self.assertIn("R_386_32", od)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class TestTheThreeConditions(unittest.TestCase):
    """P-a, P-b, P-c on hand-written serials: a good one under the module, and the landed box's shape (the A2 control), each plant beside it."""
    ACTS = [{"row": "LX68-DEVIRQ-R4", "n": 1000, "line": 11}]

    def serial(self, n=1000, line=11, issued=None, comp=None, handler=None, stall=0, report=(11, 1000, 1000, 1000), end=True,
               stop="BOX: guest stopped (HLT)", fail=False, refused=0, extra=""):
        issued = n if issued is None else issued
        comp = n if comp is None else comp
        handler = n if handler is None else handler
        out = ["Awig OS body: memory bring-up",
               "BOX-LOAD: ram=16MiB base=0x0000000000400000 gpa-base=0x0000000000400000 kernel=0x0000000000000550 init_size=0x0000000000020000 entry=0x0000000000500000 cmdline=\"player=1\"",
               "BOX-START: linux guest entry, stop window 20 s",
               "GCON: IRQPLAYER: start acts=1 esi=0x0000000000410000 delta=0x0000000000400000",
               "GCON: IRQPLAYER-CTL: dev=4 bar=0x00000000febb0000 bar-hi=0x0000000000000000 line=11 pin=1",
               "GCON: IRQPLAYER-ACT: i=0 n=%d line=%d issued=%d completions=%d handler=%d other=0 stray=0 stall=%d" % (n, line, issued, comp, handler, stall)]
        if end:
            out.append("GCON: IRQPLAYER-END")
        if fail:
            out.append("BOX: FAIL (a plant)")
        out.append(stop)
        out.append("BOX-IRQ: vector-base=0x00000020 raised-line0=0 delivered=1000 window-asks=999 injected-while-not-takeable=0")
        if report is not None:
            out.append("BOX-IRQ-DEV: line=%d host-received=%d injected=%d handled=%d" % report)
        out.append("BOX-END: exits=4039 served=3010 refused=%d idle-waits=0 idle-ticks=0" % refused)
        if extra:
            out.append(extra)
        return "\n".join(out) + "\n"

    def verdict(self, text):
        return {l: ok for l, ok, _t in T.irq_verdict(text, self.ACTS)}

    def test_green_control_under_the_module(self):
        res = T.irq_verdict(self.serial(), self.ACTS)
        self.assertEqual([(l, ok) for l, ok, _t in res], [("P-a", True), ("P-b", True), ("P-c", True)], res)
        self.assertIn("line=11 host-received=1000 injected=1000 handled=1000", res[1][2])

    def test_the_landed_boxs_shape_is_red_on_p_a_and_p_b_and_green_on_p_c_which_is_the_a2_control(self):
        # the landed box wires no line: no interrupt reaches the handler (handler 0, completions 0, the player's stall detector ends the run), no report line
        landed = self.serial(handler=0, comp=0, stall=1, report=None)
        res = T.irq_verdict(landed, self.ACTS)
        self.assertEqual({l: ok for l, ok, _t in res}, {"P-a": False, "P-b": False, "P-c": True}, res)
        self.assertIn("the handler ran 0 times", res[0][2])
        self.assertIn("0 BOX-IRQ-DEV lines", res[1][2])

    def test_p_a_plants(self):
        self.assertFalse(self.verdict(self.serial(handler=999))["P-a"])                                        # one short
        self.assertFalse(self.verdict(self.serial(handler=1001))["P-a"])                                       # one over
        self.assertFalse(self.verdict(self.serial(comp=999))["P-a"])                                           # the controller completed fewer
        self.assertFalse(self.verdict(self.serial(stall=1))["P-a"])                                            # a stall, however the counts read
        self.assertFalse(self.verdict(self.serial(n=500))["P-a"])                                              # the player ran another count than the row states
        self.assertFalse(self.verdict(self.serial(line=10))["P-a"])                                            # another line
        self.assertFalse(self.verdict(self.serial().replace("GCON: IRQPLAYER-ACT:", "GCON: IRQPLAYER-ACX:"))["P-a"])   # no act line
        self.assertFalse(T.irq_verdict(self.serial(), [])[0][1])                                               # an empty act table is red, never vacuously green

    def test_p_b_plants(self):
        self.assertFalse(self.verdict(self.serial(report=(11, 1000, 999, 1000)))["P-b"])                       # injected short
        self.assertFalse(self.verdict(self.serial(report=(11, 1000, 1000, 999)))["P-b"])                       # handled short
        self.assertFalse(self.verdict(self.serial(report=(11, 1001, 1000, 1000)))["P-b"])                      # host-received over
        self.assertFalse(self.verdict(self.serial(report=(11, 0, 0, 0)))["P-b"])                               # equal and zero
        self.assertFalse(self.verdict(self.serial(report=(10, 1000, 1000, 1000)))["P-b"])                      # another line than the rows'
        self.assertFalse(self.verdict(self.serial(report=None))["P-b"])                                        # no report line
        twice = self.serial() + "BOX-IRQ-DEV: line=11 host-received=1000 injected=1000 handled=1000\n"
        self.assertFalse(self.verdict(twice)["P-b"])                                                           # two report lines
        self.assertTrue(self.verdict(self.serial(report=(11, 7, 7, 7)))["P-b"])                                # equal and nonzero is the pre-registered condition
        # the report line's FORM is the one the plan named before the build: a different shape does not count
        self.assertFalse(self.verdict(self.serial().replace("host-received=", "received="))["P-b"])

    def test_p_c_plants(self):
        self.assertFalse(self.verdict(self.serial(end=False))["P-c"])
        self.assertFalse(self.verdict(self.serial(fail=True))["P-c"])
        self.assertFalse(self.verdict(self.serial(stop="BOX: guest stopped (EPT violation)"))["P-c"])
        self.assertFalse(self.verdict(self.serial(stop="BOX: guest stopped (no guest exit for 20 s)"))["P-c"])
        self.assertFalse(self.verdict(self.serial(stop="BOX: guest stopped (I/O instruction refused)"))["P-c"])
        self.assertFalse(self.verdict(self.serial(refused=2))["P-c"])                                          # an undeclared access
        self.assertFalse(self.verdict(self.serial(stop="BOX: guest stopped (HLT)\nBOX: guest stopped (HLT)"))["P-c"])   # two stops

    def test_the_conditions_are_constants_of_the_tuner_and_the_cli_reads_the_rows(self):
        d = tempfile.mkdtemp(prefix="ip6b-")
        try:
            f = os.path.join(d, "good.txt")
            with open(f, "w") as fh:
                fh.write(self.serial())
            ok = subprocess.run([sys.executable, os.path.join(REPO, "tools", "contract", "tune.py"), "--irq", f], capture_output=True, timeout=60)
            self.assertEqual(ok.returncode, 0, ok.stdout.decode())
            self.assertEqual(ok.stdout.decode().count("GREEN"), 3)
            with open(f, "w") as fh:
                fh.write(self.serial(handler=0, comp=0, stall=1, report=None))
            red = subprocess.run([sys.executable, os.path.join(REPO, "tools", "contract", "tune.py"), "--irq", f], capture_output=True, timeout=60)
            self.assertEqual(red.returncode, 1)
            self.assertIn("P-a RED", red.stdout.decode())
            self.assertIn("P-b RED", red.stdout.decode())
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_the_table_lists_the_interrupt_family_as_a_player_of_another_kind_not_as_no_player(self):
        lines = T.table(S.load(STORE), {})
        dev = [ln for ln in lines if ln.startswith(FAM)]
        self.assertEqual(len(dev), 1)
        self.assertIn("INTERRUPT PLAYER", dev[0])
        self.assertNotIn("NO PLAYER YET", dev[0])


# ═══════════════════════════════════════════════════════ A3: the module, driven (the pure span) ═══════════════════════════════════════════════════════
def _pure_harness(vmx_text, driver_c):
    """The C text of a host program: struct vpic, the controller's-line state, pic_io, and THE SPAN between DVX-PURE:BEGIN and END of vmx.c, with a
    tiny `struct lnx` of exactly the fields they read and stubs for the host's half; `driver_c` is the main()."""
    a = vmx_text.index("/* DVX-PURE:BEGIN")
    b = vmx_text.index("/* DVX-PURE:END */")
    span = vmx_text[a:b]
    m = re.search(r"^struct vpic \{[^\n]*\};[^\n]*$", vmx_text, re.M)
    pic_io = re.search(r"static uint32_t pic_io\(struct vpic \*p, uint32_t a0, int in, uint32_t val\) \{.*?\n\}\n", vmx_text, re.S)
    a2 = vmx_text.index("/* C9-IP6b BEGIN: the controller's interrupt line (state")
    b2 = vmx_text.index("/* C9-IP6b END */", a2)
    assert m and pic_io
    return ("#include <stdint.h>\n#include <stdio.h>\n#include <string.h>\n#include <stdlib.h>\n" + m.group(0) + "\n" + vmx_text[a2:b2] +
            "struct lnx { struct vpic pic[2]; struct dvx dv; };\n"
            "volatile uint32_t g_hostirq_count; static int g_unmask;\n"
            "uint32_t hostirq_elcr(void) { return 0; } uint32_t hostirq_open(uint32_t l) { return l; } void hostirq_close(void) {}\n"
            "void hostirq_unmask(void) { g_unmask++; } void hostirq_poll(void) {} uint32_t hostirq_take(void) { return 0; } uint32_t hostirq_state(void) { return 0; }\n" +
            pic_io.group(0) + span + driver_c)


DRIVER = r'''
static struct lnx L;
static void state(void) {
    printf("m(irr=%02x imr=%02x isr=%02x) s(irr=%02x imr=%02x isr=%02x) held=%d eoi_s=%d handled=%u raised=%u unmasks=%u host_unmask=%d\n",
           L.pic[0].irr, L.pic[0].imr, L.pic[0].isr, L.pic[1].irr, L.pic[1].imr, L.pic[1].isr, L.dv.held, L.dv.eoi_s, L.dv.handled, L.dv.raised, L.dv.unmasks, g_unmask);
}
int main(void) {
    char cmd[16]; unsigned a, b;
    while (scanf("%15s", cmd) == 1) {
        if (!strcmp(cmd, "reset")) { memset(&L, 0, sizeof L); g_unmask = 0; }
        else if (!strcmp(cmd, "wire")) { scanf("%u", &a); L.dv.wired = 1; L.dv.line = (uint8_t)a; }
        else if (!strcmp(cmd, "icw")) {     /* a guest's PIC initialisation: master base, slave base */
            scanf("%x %x", &a, &b);
            pic_io(&L.pic[0], 0, 0, 0x11); pic_io(&L.pic[0], 1, 0, a); pic_io(&L.pic[0], 1, 0, 4); pic_io(&L.pic[0], 1, 0, 1);
            pic_io(&L.pic[1], 0, 0, 0x11); pic_io(&L.pic[1], 1, 0, b); pic_io(&L.pic[1], 1, 0, 2); pic_io(&L.pic[1], 1, 0, 1);
        }
        else if (!strcmp(cmd, "out")) {     /* the guest writes a PIC port: exactly the box's path (on_io_lnx) */
            scanf("%x %x", &a, &b);
            struct vpic *p = &L.pic[a >= 0xA0u ? 1 : 0];
            uint8_t m0 = L.pic[0].isr, s0 = L.pic[1].isr;
            (void)pic_io(p, a & 1u, 0, b);
            dvx_pic_wrote(&L, m0, s0);
        }
        else if (!strcmp(cmd, "mirr")) { scanf("%x", &a); L.pic[0].irr |= (uint8_t)a; }
        else if (!strcmp(cmd, "receipt")) { L.dv.held = 1; dvx_raise(&L); }     /* the host took the line: the box holds it and raises the virtual line */
        else if (!strcmp(cmd, "req")) { uint32_t pi = 9, ln = 9; int r = pic_req(&L, &pi, &ln); if (r) printf("req pic=%u line=%u\n", pi, ln); else printf("req none\n"); }
        else if (!strcmp(cmd, "ack")) { uint32_t pi = 9, ln = 9; if (pic_req(&L, &pi, &ln)) { pic_ack(&L, pi, ln); printf("ack pic=%u line=%u\n", pi, ln); } else printf("ack none\n"); }
        else if (!strcmp(cmd, "state")) { state(); }
    }
    return 0;
}
'''


def _drive(script, vmx_text=None):
    text = vmx_text if vmx_text is not None else _read(VMX_C)
    with tempfile.TemporaryDirectory(prefix="ip6b-") as d:
        src = os.path.join(d, "h.c")
        with open(src, "w") as fh:
            fh.write(_pure_harness(text, DRIVER))
        exe = os.path.join(d, "h")
        r = subprocess.run(["gcc", "-O1", "-Wall", "-Wextra", "-Werror", "-Wno-unused-function", "-Wno-unused-result", "-o", exe, src], capture_output=True, timeout=120)
        if r.returncode != 0:
            raise AssertionError("the pure span did not compile: " + r.stderr.decode())
        r = subprocess.run([exe], input=script.encode(), capture_output=True, timeout=30)
        return r.stdout.decode().strip().split("\n")


def _states(res):
    """The `state` lines of a driven run, in order (the req/ack answers are the other lines)."""
    return [ln for ln in res if ln.startswith("m(")]


# the guest's two real sequences. THE TINY GUEST (irqplayer.c): initialise both controllers, unmask the cascade and its one line, take the interrupt,
# end it with a non-specific slave then a non-specific master end-of-interrupt. A STOCK KERNEL (i8259.c, handle_level_irq): mask the line, acknowledge
# with the two SPECIFIC end-of-interrupts, run the handler, unmask the line.
INIT = "reset\nwire 11\nicw 20 28\nout 21 fb\nout a1 f7\n"


@unittest.skipUnless(_module_filed(), _WAIT)
class TestTheCascadeAndTheLevelLineAreDriven(unittest.TestCase):
    def test_a_slave_request_reaches_the_master_through_the_cascade_and_is_the_slaves_vector(self):
        res = _drive(INIT + "receipt\nreq\nack\nstate\n")
        self.assertEqual(res[0], "req pic=1 line=3")
        self.assertEqual(res[1], "ack pic=1 line=3")
        self.assertIn("m(irr=00 imr=fb isr=04) s(irr=00 imr=f7 isr=08)", res[2])          # the slave's line and the master's cascade line are in service

    def test_plants_the_masks_and_the_missing_vector_base_keep_it_from_the_master(self):
        self.assertEqual(_drive("reset\nwire 11\nicw 20 28\nout 21 ff\nout a1 f7\nreceipt\nreq\n")[0], "req none")     # the master's cascade line masked
        self.assertEqual(_drive("reset\nwire 11\nicw 20 28\nout 21 fb\nout a1 ff\nreceipt\nreq\n")[0], "req none")     # the slave's line masked
        self.assertEqual(_drive("reset\nwire 11\nreceipt\nreq\n")[0], "req none")                                      # a slave the guest never initialised has no vector
        self.assertEqual(_drive(INIT + "receipt\nreq\n")[0], "req pic=1 line=3")                                       # beside the green control

    def test_the_master_priority_rules_the_cascade(self):
        res = _drive(INIT + "out 21 fa\nreceipt\nmirr 1\nreq\nack\nreq\nout 20 20\nreq\nack\nstate\n")
        self.assertEqual(res[0], "req pic=0 line=0")        # the timer's line 0 outranks the cascade's line 2
        self.assertEqual(res[1], "ack pic=0 line=0")
        self.assertEqual(res[2], "req none")                # line 0 in service blocks the lower priority cascade
        self.assertEqual(res[3], "req pic=1 line=3")        # its end-of-interrupt opens the slave's line
        self.assertEqual(res[4], "ack pic=1 line=3")

    def test_a_line_in_service_blocks_a_second_request_until_both_end_of_interrupts(self):
        res = _drive(INIT + "receipt\nack\nreceipt\nreq\nout a0 20\nreq\nout 20 20\nreq\n")
        self.assertEqual(res[1], "req none")                # the slave's line 3 (and the master's cascade) in service
        self.assertEqual(res[2], "req none")                # the slave alone ended: the master's cascade line is still in service
        self.assertEqual(res[3], "req pic=1 line=3")

    def test_handled_counts_the_slave_then_the_masters_end_of_interrupt_and_only_in_that_order(self):
        res = _states(_drive(INIT + "receipt\nack\nout a0 20\nstate\nout 20 20\nstate\n"))
        self.assertIn("eoi_s=1 handled=0", res[0])
        self.assertIn("eoi_s=0 handled=1", res[1])
        # the plant: the master's end-of-interrupt FIRST (the cascade's line was in service, so it clears), then the slave's: not a pair
        res = _states(_drive(INIT + "receipt\nack\nout 20 20\nout a0 20\nstate\n"))
        self.assertIn("handled=0", res[0])
        # two interrupts, two pairs
        res = _states(_drive(INIT + "receipt\nack\nout a0 20\nout 20 20\nreceipt\nack\nout a0 20\nout 20 20\nstate\n"))
        self.assertIn("handled=2", res[0])

    def test_the_tiny_guests_sequence_reopens_the_host_line_at_its_slave_end_of_interrupt(self):
        res = _states(_drive(INIT + "receipt\nack\nstate\nout a0 20\nstate\n"))
        self.assertIn("held=1", res[0])
        self.assertIn("host_unmask=0", res[0])
        self.assertIn("held=0", res[1])
        self.assertIn("unmasks=1 host_unmask=1", res[1])

    def test_a_stock_kernels_sequence_holds_the_host_line_until_the_kernel_unmasks_it(self):
        # mask the line (0xa1: bit 3 set), specific EOI of slave line 3 (0x63), specific EOI of master line 2 (0x62), handler, unmask
        res = _states(_drive(INIT + "receipt\nack\nout a1 ff\nout a0 63\nout 20 62\nstate\nout a1 f7\nstate\n"))
        self.assertIn("held=1", res[0])
        self.assertIn("handled=1", res[0])
        self.assertIn("host_unmask=0", res[0])                # the line is still held: the cause is not yet cleared as far as the box can tell
        self.assertIn("held=0", res[1])
        self.assertIn("host_unmask=1", res[1])

    def test_plants_a_request_still_pending_or_the_line_still_in_service_keeps_the_host_line_held(self):
        # a second receipt arrived before the guest ended the first (impossible while held, but the bookkeeping must not reopen on an irr that is set)
        res = _states(_drive(INIT + "receipt\nack\nreceipt\nout a0 20\nstate\n"))
        self.assertIn("held=1", res[0])
        self.assertIn("host_unmask=0", res[0])
        # a guest that never unmasks the line: the host line stays held, no storm
        res = _states(_drive(INIT + "receipt\nack\nout a1 ff\nout a0 20\nout 20 20\nstate\n"))
        self.assertIn("held=1", res[0])
        self.assertIn("host_unmask=0", res[0])

    def test_with_no_line_wired_nothing_counts_or_reopens(self):
        res = _states(_drive("reset\nicw 20 28\nout 21 fb\nout a1 f7\nmirr 1\nack\nout 20 20\nstate\n"))
        self.assertIn("handled=0 raised=0 unmasks=0 host_unmask=0", res[0])


# ═══════════════════════════════════════════════════════ A3: the module, read in the source ═══════════════════════════════════════════════════════
def module_source_verdict(vmx, idt):
    """What the module (src/awigos/body/vmx.c and idt.c, C9-IP6b) must say, read from the source: [(name, ok)]. A pure function of text, so each can be planted."""
    out = []

    def has(name, pattern, text=vmx, flags=0):
        out.append((name, re.search(pattern, text, flags) is not None))

    has("pic_req: the slave's request becomes master line 2 only when line 2 is unmasked", r"if \(sl >= 0 && !\(m->imr & 4u\)\) \{ req \|= 4u; \}")
    has("pic_req: a slave line in service blocks the slave's lower lines", r"if \(s->isr & \(1u << j\)\) \{ break; \}")
    has("pic_req: line 2 delivers the slave's vector", r"if \(i == 2u && sl >= 0\) \{ \*pic = 1u; \*line = \(uint32_t\)sl; \}")
    has("pic_req: a slave without a vector base delivers nothing", r"uint8_t sreq = s->base \?")
    has("pic_ack: a slave line in service puts the master's cascade line in service", r"if \(pi\) \{ L->pic\[0\]\.isr \|= 4u; \}")
    has("lnx_inject takes the vector from the controller the request is on", r"int vec = \(int\)\(L->pic\[pi\]\.base \+ line\);\s*pic_ack\(L, pi, line\);")
    has("lnx_inject counts the controller's line", r"if \(pi && L->dv\.wired && line == \(uint32_t\)L->dv\.line - 8u\) \{ L->dv\.injected\+\+; \}")
    has("the injection counts in an existing class slot (the class table is another unit's)", r"CL_IRQ \* 2u \+ \(pi == 0u && line == 0u \? 0u : 1u\)")
    out.append(("no new class: cl_name still ends at IDLE", '"LEGACY", "IDLE" };' in vmx))
    has("the external-interrupt exit is served only when a line is wired", r"case R_EXT_INTR:[^\n]*\n\s+if \(L->dv\.wired\) \{ return dvx_extint\(L\); \}")
    has("the external-interrupt exit with no line wired is the refusal it was", r"case R_EXT_INTR:.*?L->stopmsg = \"an exit the box does not serve\";\s*return 1;", flags=re.S)
    has("the host's line is not the guest's own ask (the stop window's exit count)", r"reason != R_PREEMPT && reason != R_INTR_WINDOW && reason != R_EXT_INTR")
    has("dvx_extint lets the host take its interrupt, raises on a receipt, delivers, and counts an undelivered exit once",
        r"hostirq_poll\(\);[^\n]*\n\s+if \(hostirq_take\(\)\) \{ d->held = 1; dvx_raise\(L\); \} else \{ d->noflag\+\+; \}\n\s+if \(!lnx_deliver\(L, R_EXT_INTR\)\) \{ lnx_note\(CL_TICK, 2u, R_EXT_INTR")
    # SH1-K21 RE-POINT (same property): SH1-K14 adds ONE line between the `pic_pick` break and the rule, marked `sh1_k14` (`SH1_K14_WAIT`, which is `if (sh1_k14_wait() != 0) { break; }`: it only leaves the wait where the shell's turn is due, a wake path that ends no halt); the pattern allows a line carrying the C9-P3m4b or the sh1_k14 mark there, nothing else.
    # C9-P3m4b RE-POINT (A0-named): the idle wait's rule is unchanged and still reads `&& !L->dv.wired)`; the unit adds ONE marked line (a jump over the rule when message service is armed) between the
    # `pic_pick` break and the rule, which the pattern now allows (only a line that carries the C9-P3m4b mark may stand there).
    has("the idle wait polls the line and does not end a halt the line can wake", r"dvx_poll\(L\);[^\n]*\n\s+if \(pic_pick\(L\) >= 0\) \{ break; \}\n(?:[^\n]*(?:C9-P3m4b|sh1_k14)[^\n]*\n)*\s+if \(\(ch0_next\(L, now\) == 0 \|\| \(L->pic\[0\]\.imr & 1u\)\) && !L->dv\.wired\) \{")
    has("the guest's PIC write is watched, and the host's line re-armed from it", r"if \(!in\) \{ dvx_pic_wrote\(L, isr_m0, isr_s0\); \}")
    has("the PIC write line itself is the one the P3f module plants on", r"else \{ val = rax & mask; \(void\)pic_io\(p, port & 1u, 0, \(uint32_t\)val\); \}")
    has("wired only for a slave line (8 to 15) held LEVEL by the trigger register, from the controller's real interrupt-line byte",
        r"line = x->cx\[0x3C\].*?line < 8u \|\| line > 15u.*?!\(\(d->elcr >> line\) & 1u\)", flags=re.S)
    has("the line is opened after the host's master mask is saved and the legacy PIC masked", r"vx_outb\(0x21, 0xFF\);\n\s+if \(lnx\) \{ dvx_open\(LNX\(\)\); \}")
    has("the line is closed before the master's mask is put back", r"dvx_close\(LNX\(\)\); \}[^\n]*\n\s+vx_outb\(0x21, pic_mask\);")
    has("the report line is the one the plan named before the build",
        r'serial_puts\("BOX-IRQ-DEV: line="\); put_dec64\(d->line\); serial_puts\(" host-received="\); put_dec64\(g_hostirq_count\);\s*'
        r'serial_puts\(" injected="\); put_dec64\(d->injected\); serial_puts\(" handled="\); put_dec64\(d->handled\); serial_puts\("\\n"\);')
    has("the report is silent when no line is wired", r"static void dvx_final\(const struct lnx \*L\) \{\s*const struct dvx \*d = &L->dv;\s*if \(!d->wired\) \{ return; \}")
    has("the report follows the BOX-IRQ line", r'injected-while-not-takeable="\); put_dec64\(L->nbad\); serial_puts\("\\n"\);\s*dvx_final\(L\);')
    has("the state is one member of the one frame", r"struct dvx dv;")
    # idt.c: the host's half
    has("idt: the handler counts, holds the line masked at the slave, flags it, and ends the interrupt",
        r"f->int_no == 32u \+ g_hostirq_line\) \{[^\n]*\n\s+g_hostirq_count\+\+;\n\s+outb\(PIC2_DATA, \(uint8_t\)\(inb\(PIC2_DATA\) \| \(1u << \(g_hostirq_line - 8u\)\)\)\);\n\s+g_hostirq_flag = 1;\n\s+pic_eoi\(g_hostirq_line\);", idt)
    has("idt: the handler is only for an open line (g_hostirq_line nonzero) and sits before the generic IRQ branch",
        r"g_hostirq_line != 0 && f->int_no == 32u \+ g_hostirq_line.*?else if \(f->int_no >= 32 && f->int_no < 48\)", idt, re.S)
    has("idt: open takes only the controller's line at the slave and the cascade at the master and saves the slave's mask",
        r"g_hostirq_save = inb\(PIC2_DATA\);.*?outb\(PIC2_DATA, \(uint8_t\)\(0xFFu & ~\(1u << \(line - 8u\)\)\)\);.*?outb\(PIC1_DATA, 0xFB\);", idt, re.S)
    has("idt: close puts the slave's mask back", r"void hostirq_close\(void\) \{\s*if \(g_hostirq_line == 0\) \{ return; \}\s*outb\(PIC2_DATA, g_hostirq_save\);", idt)
    has("idt: the re-open clears only the line's own mask bit", r"outb\(PIC2_DATA, \(uint8_t\)\(inb\(PIC2_DATA\) & ~\(1u << \(g_hostirq_line - 8u\)\)\)\);", idt)
    has("idt: only the slave's lines are opened", r"if \(line < 8u \|\| line > 15u\) \{ return 0; \}", idt)
    return out


@unittest.skipUnless(_module_filed(), _WAIT)
class TestTheModuleInTheSource(unittest.TestCase):
    def setUp(self):
        self.vmx = _read(VMX_C)
        self.idt = _read(IDT_C)

    def test_control_the_product_source_says_all_of_it(self):
        res = module_source_verdict(self.vmx, self.idt)
        self.assertEqual([n for n, ok in res if not ok], [], "the module's source does not say it")
        self.assertGreaterEqual(len(res), 25)

    def test_plants_each_reverted_line_reds_the_check_that_names_it(self):
        v, i = self.vmx, self.idt
        plants = [
            ("the cascade masked line not honoured", v, "if (sl >= 0 && !(m->imr & 4u)) { req |= 4u; }", "if (sl >= 0) { req |= 4u; }"),
            ("the slave's in-service line does not block", v, "if (s->isr & (1u << j)) { break; }", ""),
            ("the cascade delivers the master's own vector", v, "if (i == 2u && sl >= 0) { *pic = 1u; *line = (uint32_t)sl; }", "if (i == 2u && sl >= 0) { *pic = 0u; *line = i; }"),
            ("the uninitialised slave delivers", v, "uint8_t sreq = s->base ? (uint8_t)(s->irr & ~s->imr) : 0u;", "uint8_t sreq = (uint8_t)(s->irr & ~s->imr);"),
            ("the master's cascade line not put in service", v, "if (pi) { L->pic[0].isr |= 4u; }", ""),
            ("the vector from the master's base", v, "int vec = (int)(L->pic[pi].base + line);", "int vec = (int)(L->pic[0].base + line);"),
            ("the injections not counted", v, "L->dv.injected++;", ""),
            ("a new class", v, '"LEGACY", "IDLE" };', '"LEGACY", "IDLE", "DEVIRQ" };'),
            ("the exit served when no line is wired", v, "if (L->dv.wired) { return dvx_extint(L); }", "return dvx_extint(L);"),
            ("the host's line is the guest's ask", v, "reason != R_PREEMPT && reason != R_INTR_WINDOW && reason != R_EXT_INTR", "reason != R_PREEMPT && reason != R_INTR_WINDOW"),
            ("the receipt not flagged", v, "if (hostirq_take()) { d->held = 1; dvx_raise(L); } else { d->noflag++; }", "d->held = 1; dvx_raise(L);"),
            ("the idle wait does not poll", v, "dvx_poll(L);                                  /* C9-IP6b: the controller's line is a wake source too */\n", ""),
            ("the idle wait ends a halt the line can wake", v, " && !L->dv.wired) {\n            row_add(R_HLT", ") {\n            row_add(R_HLT"),
            ("the PIC write not watched", v, "if (!in) { dvx_pic_wrote(L, isr_m0, isr_s0); }", ""),
            ("wired for an edge line", v, "!((d->elcr >> line) & 1u)", "0"),
            ("wired for a master line", v, "line < 8u || line > 15u", "line > 15u"),
            ("the line opened before the legacy PIC is masked", v, "vx_outb(0x21, 0xFF);\n    if (lnx) { dvx_open(LNX()); }", "if (lnx) { dvx_open(LNX()); }\n    vx_outb(0x21, 0xFF);"),
            ("the line never closed", v, "dvx_close(LNX()); }", "}"),
            ("the report line's form changed", v, 'serial_puts(" host-received=");', 'serial_puts(" received=");'),
            ("the report always printed", v, "    if (!d->wired) { return; }\n    serial_puts(\"BOX-IRQ-DEV: line=\")", "    serial_puts(\"BOX-IRQ-DEV: line=\")"),
            ("the host handler does not hold the line", i, "outb(PIC2_DATA, (uint8_t)(inb(PIC2_DATA) | (1u << (g_hostirq_line - 8u))));", ""),
            ("the host handler does not flag", i, "g_hostirq_flag = 1;\n        pic_eoi(g_hostirq_line);", "pic_eoi(g_hostirq_line);"),
            ("the host handler for any line", i, "g_hostirq_line != 0 && f->int_no == 32u + g_hostirq_line", "f->int_no == 32u + g_hostirq_line"),
            ("the host's master opened wider", i, "outb(PIC1_DATA, 0xFB);", "outb(PIC1_DATA, 0x00);"),
            ("the host's slave mask not put back", i, "outb(PIC2_DATA, g_hostirq_save);", ""),
            ("the re-open clears every bit", i, "outb(PIC2_DATA, (uint8_t)(inb(PIC2_DATA) & ~(1u << (g_hostirq_line - 8u))));", "outb(PIC2_DATA, 0);"),
        ]
        base = dict(module_source_verdict(v, i))
        self.assertTrue(all(base.values()))
        for name, which, old, new in plants:
            self.assertEqual(which.count(old), 1, "plant %r: the text to revert is not there exactly once" % name)
            res = module_source_verdict(v.replace(old, new) if which is v else v, i.replace(old, new) if which is i else i)
            self.assertTrue([n for n, ok in res if not ok], "plant %r was not caught by any check" % name)

    def test_the_source_compiles_clean_with_the_bodys_flags_and_the_state_stays_one_frame(self):
        with tempfile.TemporaryDirectory(prefix="ip6b-") as d:
            cf = ("-m64 -mno-red-zone -mno-mmx -mno-sse -mno-sse2 -ffreestanding -fno-pie -fno-stack-protector -fno-asynchronous-unwind-tables "
                  "-fno-unwind-tables -nostdlib -Wall -Wextra -O2 -std=gnu11").split()
            for src, name in ((VMX_C, "vmx"), (IDT_C, "idt")):
                r = subprocess.run(["gcc"] + cf + ["-I", os.path.join(REPO, "src", "awigos", "body"), "-c", src, "-o", os.path.join(d, name + ".o")], capture_output=True, timeout=300)
                self.assertEqual(r.returncode, 0, r.stderr.decode())
                self.assertEqual(r.stderr.decode(), "", "%s compiles with warnings" % name)
            self.assertIn('_Static_assert(sizeof(struct lnx) <= 4096, "the Linux state is one frame");', self.vmx)
            big = self.vmx.replace("    const char *why;                                      /* why a presented controller's line was not wired */",
                                   "    uint8_t pad[4096];\n    const char *why;")
            self.assertNotEqual(big, self.vmx)
            bad = os.path.join(d, "big.c")
            with open(bad, "w") as fh:
                fh.write(big)
            r2 = subprocess.run(["gcc"] + cf + ["-I", os.path.join(REPO, "src", "awigos", "body"), "-c", bad, "-o", os.path.join(d, "big.o")], capture_output=True, timeout=300)
            self.assertNotEqual(r2.returncode, 0)
            self.assertIn("the Linux state is one frame", r2.stderr.decode())

    def test_the_hosts_port_writes_in_vmx_c_are_the_four_it_was_the_new_ones_are_in_idt_c(self):
        outs = sorted(set(re.findall(r"vx_outb\(([^,]+),", re.sub(r"/\*.*?\*/", "", self.vmx, flags=re.S))))
        self.assertEqual(outs, ["(uint16_t)port", "0x21", "0x70", "uint16_t port"])
        self.assertIn("outb(PIC2_DATA", self.idt)

    def test_the_only_src_files_the_unit_edits_are_the_two_body_sources(self):
        self.assertEqual(len([f for f in os.listdir(os.path.join(REPO, "src", "awigos", "body")) if os.path.isfile(os.path.join(REPO, "src", "awigos", "body", f))]), 34)


# ═══════════════════════════════════════════════════════ A4: the referee's five conditions ═══════════════════════════════════════════════════════
REPORT_RE = re.compile(r"^BOX-IRQ-DEV: line=(\d+) host-received=(\d+) injected=(\d+) handled=(\d+)$", re.M)


def referee_verdict(serial, elapsed):
    """The C9-IP6 plan's section 3, MODULE 1 conditions (a) to (e) on one stock-kernel serial: [(letter, ok, text)]. A pure function of text minus its
    harness lines (the held file's `# ` lines, tools/contract/join.py is_harness_line): the boot's lines are read, never the harness's (C9-MAINT-19)."""
    import test_c9_p3e_a_linux_kernel_runs_in_the_box as p3e
    import test_c9_p3k_the_box_presents_the_controller as p3k
    text = "\n".join(ln for ln in serial.replace("\r", "").split("\n") if not is_harness_line(ln))
    out = []
    a1, a2 = "usb 2-1: new SuperSpeed" in text, "[sda] Attached SCSI disk" in text
    out.append(("a", a1 and a2, "the kernel prints the stick's attach: `usb 2-1: new SuperSpeed` and `[sda] Attached SCSI disk`" if a1 and a2 else
                "missing: %s" % ", ".join(n for n, ok in (("usb 2-1: new SuperSpeed", a1), ("[sda] Attached SCSI disk", a2)) if not ok)))
    rep = REPORT_RE.findall(text)
    if len(rep) != 1:
        out.append(("b", False, "%d BOX-IRQ-DEV lines (the report is one)" % len(rep)))
    else:
        line, h, i, e = (int(x) for x in rep[0])
        ok = (h == i == e) and h > 0
        out.append(("b", ok, "BOX-IRQ-DEV line=%d host-received=%d injected=%d handled=%d: equal and nonzero" % (line, h, i, e) if ok else
                    "host-received %d, injected %d, handled %d are not equal and nonzero" % (h, i, e)))
    stops = re.findall(r"BOX: guest stopped \(([^)]*)\)", text)
    und = p3k.undeclared_port_rows(text)
    why = []
    if "no guest exit for" in text:
        why.append("the stop window ended the guest")
    if stops != ["HLT"]:
        why.append("the stop is %r, not the guest's own HLT" % (stops,))
    if und:
        why.append("undeclared access(es): %r" % und[:2])
    if "BOX: FAIL" in text:
        why.append("BOX: FAIL")
    out.append(("c", not why, "; ".join(why) if why else "the one stop is the guest's own HLT; no stop window, no undeclared access"))
    init = ("GCON: " + p3e.INIT_LINE) in text
    i_ = text.find("reboot: System halted")
    j_ = text.find("BOX: guest stopped (HLT)", i_) if i_ >= 0 else -1
    ok_d = init and i_ >= 0 and j_ > i_ and text.count("BOX: guest stopped") == 1
    out.append(("d", ok_d, "module 2's (a) the init's line and (b) `reboot: System halted` then the one `BOX: guest stopped (HLT)` hold" if ok_d else
                "module 2's (a) or (b) does not hold (init line %s, reboot halted then HLT %s)" % (init, i_ >= 0 and j_ > i_)))
    out.append(("e", elapsed < REFEREE_CEILING_S, "%.1f s under the %d s ceiling (derived from the C9-P3k A1 boot, %.1f s)" % (elapsed, REFEREE_CEILING_S, P3K_A1_ELAPSED)
                if elapsed < REFEREE_CEILING_S else "%.1f s is not under the %d s ceiling" % (elapsed, REFEREE_CEILING_S)))
    return out


class TestTheRefereesFiveConditions(unittest.TestCase):
    A1 = os.path.join(P3K, "S-a1-bus-and-window.txt")         # the P3k A1 boot: a held real kernel serial with the controller and the stick, 120.3 s
    ATTACH = os.path.join(P3J, "raw-c-a5-q6-serial.txt")      # the held A5 serial that holds the stick's attach lines

    def setUp(self):
        a = _read(self.A1).replace("\r", "")
        att = _read(self.ATTACH).replace("\r", "").split("\n")
        l515 = [ln for ln in att if not is_harness_line(ln) and "usb 2-1: new SuperSpeed" in ln][0]       # the boot's own lines (515 and 545), not the harness's progress line 53
        l545 = [ln for ln in att if not is_harness_line(ln) and "[sda] Attached SCSI disk" in ln][0]
        # the control: the held A1 serial, with the two REAL attach lines of the held A5 serial and a report line added before BOX-VT
        self.good = a.replace("BOX-VT:", l515 + "\n" + l545 + "\nBOX-IRQ-DEV: line=11 host-received=57 injected=57 handled=57\nBOX-VT:", 1)

    def verdict(self, text, elapsed=120.3):
        return {l: ok for l, ok, _t in referee_verdict(text, elapsed)}

    def test_control_the_held_serial_with_the_attach_lines_and_a_report_meets_all_five(self):
        res = referee_verdict(self.good, 120.3)
        self.assertEqual([(l, ok) for l, ok, _t in res], [(l, True) for l in "abcde"], res)

    def test_the_held_a1_serial_alone_fails_a_and_b_which_is_the_landed_box(self):
        v = self.verdict(_read(self.A1))
        self.assertFalse(v["a"])
        self.assertFalse(v["b"])
        self.assertTrue(v["c"] and v["d"] and v["e"])

    def test_plant_a_one_attach_line_missing(self):
        self.assertFalse(self.verdict(self.good.replace("usb 2-1: new SuperSpeed", "usb 2-1: new Speed"))["a"])
        self.assertFalse(self.verdict(self.good.replace("[sda] Attached SCSI disk", "[sda] Attached SCSI"))["a"])

    def test_plant_b_the_three_counts(self):
        self.assertFalse(self.verdict(self.good.replace("injected=57", "injected=56"))["b"])
        self.assertFalse(self.verdict(self.good.replace("handled=57", "handled=56"))["b"])
        self.assertFalse(self.verdict(self.good.replace("host-received=57", "host-received=58"))["b"])
        self.assertFalse(self.verdict(self.good.replace("line=11 host-received=57 injected=57 handled=57", "line=11 host-received=0 injected=0 handled=0"))["b"])
        self.assertFalse(self.verdict(self.good.replace("BOX-IRQ-DEV:", "BOX-IRQ-DEX:"))["b"])
        self.assertFalse(self.verdict(self.good + "BOX-IRQ-DEV: line=11 host-received=1 injected=1 handled=1\n")["b"])

    def test_plant_c_the_stop_window_an_undeclared_access_and_another_stop(self):
        self.assertIn("BOX: guest stopped (HLT)", self.good)
        self.assertFalse(self.verdict(self.good.replace("BOX: guest stopped (HLT)", "BOX: guest stopped (no guest exit for 20 s)"))["c"])
        self.assertFalse(self.verdict(self.good.replace("BOX: guest stopped (HLT)", "BOX: guest stopped (EPT violation)"))["c"])
        row = "BOX-ROW: seq=0x00000900 reason=0x0000001e addr=0x0000000000000070 dir=OUT size=1 value=0x0000000000000000 verdict=REFUSED sig=0 chain=0\n"
        port = re.search(r"^BOX-ROW: seq=0x[0-9a-f]+ reason=0x0000001e addr=0x([0-9a-f]+) .*$", self.good, re.M)
        self.assertIsNotNone(port)
        undecl = row.replace("addr=0x0000000000000070", "addr=0x000000000000c150")
        self.assertFalse(self.verdict(self.good.replace("BOX-CLASS:", undecl + "BOX-CLASS:", 1))["c"])
        self.assertFalse(self.verdict(self.good + "BOX: FAIL (a plant)\n")["c"])

    def test_plant_d_module_twos_conditions(self):
        self.assertFalse(self.verdict(self.good.replace("INIT-LINE: hello from /init (pid 1) in the box", "INIT-LINE: hello"))["d"])
        self.assertFalse(self.verdict(self.good.replace("reboot: System halted", "reboot: Power down"))["d"])
        self.assertFalse(self.verdict(self.good + "BOX: guest stopped (HLT)\n")["d"])

    def test_plant_e_the_ceiling(self):
        self.assertTrue(self.verdict(self.good, 199.9)["e"])
        self.assertFalse(self.verdict(self.good, 200.0)["e"])
        self.assertEqual(REFEREE_CEILING_S, 200)
        self.assertIn("elapsed=120.3 s", _read(self.A1).split("\n", 1)[0])
        self.assertIn("ceiling 200 s", _read(self.A1).split("\n", 1)[0])

    # THE RATING'S RECORD, written by hand from the filed serial (rule 16): the referee was booted ONCE (23:02:00 to 23:03:37) and read (a) FAIL, (b) FAIL,
    # (c) PASS, (d) PASS, (e) PASS at 89.9 s. The gap (IP6 F4) is named from the serial: the referee's shape (the C9-P3k A1 shape) boots a stock kernel with a
    # 1,181-byte initramfs whose /init prints the init's line and halts; the kernel finds the controller (`pci 0000:00:04.0: ... class 0x0c0330`, BAR 0) and
    # its PCI fixup halts the firmware's running controller, but NO xhci driver is ever loaded (xhci_pci is a module of the lab kernel, and the held A5 serial's
    # composite initramfs, 70,544 bytes, is what loads it: `H3-LOAD /m/xhci-pci-renesas.ko finit_module rc=0`), so nothing unmasks line 11, nothing enables the
    # controller's interrupts, no `usb 2-1` and no `[sda]` line is printed, and the host's line 11 never rises: the module was wired and open
    # (`BOX-IRQ-WIRE`, `BOX-IRQ-DEV: line=11 host-received=0 injected=0 handled=0`) and had nothing to carry.
    RECORDED = {"a": False, "b": False, "c": True, "d": True, "e": True}

    def test_the_filed_referee_serial_reads_as_the_rating_recorded_it_and_the_gap_is_in_the_serial(self):
        f = os.path.join(EVID, "referee-serial.txt")
        if not os.path.isfile(f):
            self.skipTest("the referee has not been booted yet (A4 comes after A3 by the plan's order)")
        text = _read(f)
        head = text.split("\n", 1)[0]
        m = re.match(r"^# boot \S+: ended=(\S+) elapsed=([0-9.]+) s", head)
        self.assertIsNotNone(m, head)
        text = "\n".join(ln for ln in text.split("\n") if not is_harness_line(ln))     # the boot's lines only, from here on (C9-MAINT-20)
        res = referee_verdict(text, float(m.group(2)))
        sys.stderr.write("\nREFEREE %s\n" % "; ".join("(%s) %s" % (l, "PASS" if ok else "FAIL") for l, ok, _t in res))
        self.assertEqual({l: ok for l, ok, _t in res}, self.RECORDED, res)
        self.assertEqual(m.group(1), "marker")
        # the gap, in the serial's own lines
        self.assertIn("BOX-IRQ-WIRE: line=11 ", text)                                              # the module wired and opened the line
        self.assertEqual(REPORT_RE.findall(text), [("11", "0", "0", "0")])                         # and the report line is there, with nothing to count
        self.assertRegex(text, r"(?m)^GCON: \[\s*[0-9.]+\] pci 0000:00:04\.0: \[1b36:000d\] type 00 class 0x0c0330")   # the kernel found the controller
        self.assertIn("quirk_usb_early_handoff", text)                                             # and its fixup touched it
        self.assertNotIn("xhci_hcd", text)                                                         # but no driver ever bound
        self.assertNotIn("usb 2-1", text)
        self.assertRegex(text, r"initrd=0x[0-9a-f]+\+0x000000000000049d ")                         # the referee's initramfs: 0x49d bytes, no module loads
        held = "\n".join(ln for ln in _read(os.path.join(P3J, "raw-c-a5-q6-serial.txt")).split("\n") if not is_harness_line(ln))
        self.assertRegex(held, r"initrd=0x[0-9a-f]+\+0x0000000000011390 ")                         # the held A5 composite's: 0x11390 bytes
        self.assertIn("H3-LOAD /m/xhci-pci-renesas.ko finit_module rc=0 OK", held)                 # which loads the driver the referee's never does
        self.assertRegex(text, r"BOX-PCI-REGS: when=before-guest .* USBCMD=0x0000000000000001 USBSTS=0x0000000000000008")
        self.assertRegex(text, r"BOX-PCI-REGS: when=after-guest .* USBCMD=0x0000000000000000 USBSTS=0x0000000000000009")   # the fixup halted it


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
        f = os.path.join(EVID, "ORDER.txt")
        if not os.path.isfile(f):
            self.skipTest("ORDER.txt is filed with the close")
        evs = self.events(_read(f))
        if not any(k == "REFEREE" for _t, k, _x in evs):
            self.skipTest("the referee has not been booted yet")
        self.assertEqual(self.verdict(evs), (True, "ok"))
        self.assertEqual([k for _t, k, _x in evs][:2], ["ROWS", "PLAYER"])
        self.assertEqual(sum(1 for _t, k, _x in evs if k == "REFEREE" and "ended" not in _x), 1, "the referee is booted once")

    def test_plants_each_breach_of_the_order_is_caught(self):
        lawful = [("2026-10-10 22:50:00", "ROWS", "the five rows"),
                  ("2026-10-10 23:00:00", "PLAYER", "a2-control-landed: RED RED GREEN"),
                  ("2026-10-10 23:20:00", "MODULE", "the module applied"),
                  ("2026-10-10 23:25:00", "PLAYER", "a3-player-1: GREEN GREEN GREEN"),
                  ("2026-10-10 23:30:00", "REFEREE", "the stock kernel: referee"),
                  ("2026-10-10 23:34:00", "REFEREE", "referee ended")]
        self.assertEqual(self.verdict(lawful), (True, "ok"))
        swapped = list(lawful)
        swapped[2], swapped[4] = ("2026-10-10 23:30:00", "MODULE", "the module applied"), ("2026-10-10 23:20:00", "REFEREE", "the stock kernel: referee")
        self.assertFalse(self.verdict(swapped)[0])                                   # the module dated after the referee began
        self.assertFalse(self.verdict(list(reversed(lawful)))[0])                    # time running backwards
        self.assertFalse(self.verdict([e for e in lawful if e[1] != "MODULE"])[0])
        early = list(lawful)
        early.insert(4, ("2026-10-10 23:26:00", "BOOT", "a stock kernel boot of the interrupt family"))
        self.assertFalse(self.verdict(early)[0])                                     # a stock-kernel boot before the referee: not blind
        no_green = [e if e[1] != "PLAYER" or e[0] < "2026-10-10 23:20:00" else (e[0], e[1], e[2].replace("GREEN", "RED")) for e in lawful]
        self.assertFalse(self.verdict(no_green)[0])


# ═══════════════════════════════════════════════════════ GUEST-GATED: one live interrupt-player boot under the module ═══════════════════════════════════════════════════════
def _guest_ready():
    if os.environ.get("AWIGOS_GUEST_BLOCKED") == "1":
        return False
    try:
        P.require_guest()
    except (SystemExit, OSError, subprocess.SubprocessError):
        return False
    return True


class TestTheInterruptPlayerLiveUnderTheModule(unittest.TestCase):
    """A live boot of the interrupt player under a product clone of THIS tree (the box with the module): P-a, P-b, P-c green. It boots the player
    only, never the stock kernel (the referee is one boot taken and filed by the unit). Takes the guest-wide lock inside P.boot; the caller
    holds the host's locks. Its guest scratch folder is <HOME>/ip6b-w and is removed at the end."""

    @classmethod
    def setUpClass(cls):
        if not _module_filed():
            raise unittest.SkipTest(_WAIT)
        if not _guest_ready():
            raise unittest.SkipTest("the pinned guest is not reachable (or AWIGOS_GUEST_BLOCKED=1)")
        cls.keep_wd = P.WD
        P.WD = "<HOME>/ip6b-w"
        cls.tmp = tempfile.mkdtemp(prefix="ip6b-live-")
        clone = os.path.join(cls.tmp, "clone")
        for cmd in (["git", "clone", "-q", "--shared", "--no-checkout", REPO, clone], ["git", "-C", clone, "checkout", "-q", "HEAD"]):
            subprocess.run(cmd, check=True, capture_output=True)
        for rel in ("vmx.c", "idt.c"):
            shutil.copy2(os.path.join(REPO, "src", "awigos", "body", rel), os.path.join(clone, "src", "awigos", "body", rel))       # the tree's files, committed or not
        subprocess.run(["git", "-C", clone, "-c", "user.name=ip6b", "-c", "user.email=ip6b@scratch", "commit", "-q", "-am", "tree vmx.c idt.c"], capture_output=True)
        out = P.build_body(clone)
        P.ssh("mkdir -p %s" % P.WD, timeout=40)
        bdir = os.path.join(cls.tmp, "mod")
        local = P.build_irq_module(P.irq_acts(STORE), bdir)
        mod = "%s/mod-live.img" % P.WD
        P.push(local, mod)
        cls.boot = P.boot(out, mod, "live", 60, P.IRQ_EXTRA)
        cls.serial = cls.boot["serial"]

    @classmethod
    def tearDownClass(cls):
        if getattr(cls, "tmp", None):
            P.ssh("rm -rf %s" % P.WD, timeout=60)
            P.WD = cls.keep_wd
            shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_the_three_conditions_hold_and_the_pool_comes_back(self):
        res = T.irq_verdict(self.serial, P.irq_acts(STORE))
        self.assertEqual([ok for _l, ok, _t in res], [True, True, True], res)
        m = re.search(r"^BOX-POOL: free frames before=0x([0-9a-f]{8}) after=0x([0-9a-f]{8})$", self.serial, re.M)
        self.assertIsNotNone(m)
        self.assertEqual(m.group(1), m.group(2))
        self.assertLess(self.boot["elapsed"], 60)


if __name__ == "__main__":
    unittest.main()
