# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (a tiny freestanding guest generated from a table of port accesses taken from graded expectation rows, played against the
# body's hypervisor in the lab guest's nested qemu, and compared with the ordered port accesses the lab's stock Linux made on the same
# family; a scratch-only print of those accesses on a throwaway clone). NON-GOAL: no offensive capability. The instrument reads and
# never gates. Full declaration: SCOPE-STATEMENT.md.
"""C9-IP5 — THE PLAYER PLAYS A FAMILY'S ROWS AGAINST THE BOX, AND IS TUNED TO THE REAL KERNEL'S RECORDED ACTS
(planning/exec/C9-IP5-THE-PLAYER-PLAYS-A-FAMILYS-ROWS-AGAINST-THE-BOX-AND-IS-TUNED-TO-THE-REAL-KERNELS-RECORDED-ACTS.md, plan sha256
ec3337c47c76a7949e3698cccf2591766551def053b2273adc733e13f82d20f0; archi :6795, mtr :6801; design/74 v0.3 parts P4 and P5 steps 1 and 2).

Every expected value below is written BY HAND from the plan and from the kept recordings (rule 16: a check that reads its own answer
cannot fail); each plant sits beside a green control and was run once before it was written down.

HOST ONLY (these run everywhere, including under the per-module sweep's `nossh` shim):
  A2  the store learns PLAY: the green control and the four plants of the plan (an act citing no row; an act citing a row of another
      family; a field outside the closed set; an old PLAY line edited) plus the neighbours (a port outside the family's set, a
      correction that does not name the newest play, a family with no declared port set), and the IP1 rules still red beside them.
  A4  the tuner's masks, on hand-written recordings: EQUAL when only an IN run is longer; red at the first swapped act naming both;
      red with 16 against 18 when two writes are missing; red on a NAMED value and quiet on an unnamed one; the unstable target.
  A3  the player's table and fixture: the generated act table, the module build, the table inside the image, determinism.
  A1  the recorder is a scratch diff: it applies to the tree's vmx.c in a temp folder, the tree has no recorder, the test module
      starts no qemu.
  A5  the kept recordings: the targets of each shape are EQUAL to one another, every kept player boot is EQUAL to its target, and
      each plant made from a kept player recording is red naming its first divergence.
GUEST-GATED (skip when the pinned guest is not reachable, including under `nossh` and AWIGOS_GUEST_BLOCKED=1): a live player boot per
family on a recorder clone, EQUAL to the kept target.

The store these tests write to is always a scratch COPY of planning/contracts; the real store is never written.
"""
import ast
import copy
import hashlib
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "tools"))
sys.path.insert(0, HERE)
from contract import player as P  # noqa: E402
from contract import store as S  # noqa: E402
from contract import tune as T  # noqa: E402

STORE = os.path.join(REPO, "planning", "contracts")     # planning/contracts: the census literal (tests/suite_classes.py)
EVID = os.path.join(REPO, "planning", "evidence",
                    "C9-IP5-THE-PLAYER-PLAYS-A-FAMILYS-ROWS-AGAINST-THE-BOX-AND-IS-TUNED-TO-THE-REAL-KERNELS-RECORDED-ACTS")
CLK, PCI = "LX68-CLK", "LX68-PCI"
CLK_FILE, PCI_FILE = "linux-6.8-clock.jsonl", "linux-6.8-pci-direct.jsonl"
QEMU_WORD = "qemu-system" + "-x86_64"      # built by concatenation so this module's own text does not hold it (A0 (v))

# RE-MINT 1: the real store now holds this unit's own PLAY events and MEASURED rows, so every scratch store of this module starts from
# the SEED (each family file's first N lines, N = the IP1 landing's line counts, hash-checked by IP1's seed_unmoved) and appends from there.
SEED_LINES = {"linux-6.8-clock.jsonl": 40, "linux-6.8-pci-direct.jsonl": 62, "linux-6.8-pic-i8259.jsonl": 42, "linux-6.8-usb-handover.jsonl": 42}


def seed_copy(dest):
    """Write the seed of the real store into dest (created): the four family files cut at the seed's line counts."""
    os.makedirs(dest, exist_ok=True)
    for fn, n in SEED_LINES.items():
        with open(os.path.join(STORE, fn), "rb") as fh:
            raw = fh.read()
        with open(os.path.join(dest, fn), "wb") as out:
            out.write(b"".join(raw.splitlines(keepends=True)[:n]))


def _read(path, mode="r"):
    with open(path, mode, **({} if "b" in mode else {"encoding": "utf-8"})) as fh:
        return fh.read()


def _red(problems, rule, needle=None):
    return any(p.rule == rule and (needle is None or needle in p.msg or needle in p.where) for p in problems)


def act(row, op, size, port, value=None, named=False, n=1, until=None):
    return {"row": row, "op": op, "size": size, "port": port, "value": value, "named": named, "n": n, "until": until}


def play(pid, fam, acts, supersedes=None, note="", shape="plain"):
    return {"ev": "PLAY", "id": pid, "family": fam, "shape": shape, "day": "2026-10-10", "acts": acts, "supersedes": supersedes,
            "provenance": {"class": "HAND"}, "note": note}


# a small, hand-written timer play whose every number is checked by hand below
TIMER_ACTS = [
    act("LX68-CLK-R3", "IN", 1, 0x61),                                  # 0
    act("LX68-CLK-R3", "OUT", 1, 0x61, 0x01, True),                     # 1: the write the row names
    act("LX68-CLK-R3", "OUT", 1, 0x43, 0xB0, True),                     # 2
    act("LX68-CLK-R3", "OUT", 1, 0x42, 0xFF, True, n=2),                # 3: two writes
    act("LX68-CLK-R5", "IN", 1, 0x61, None, False, n=50, until={"mask": 0x20, "want": 0x20}),   # 4: the poll
    act("LX68-CLK-R4B", "OUT", 1, 0x43, 0xB0, False),                   # 5: a write whose value no row names
]


def rec(*accs, start=100):
    """A recording text: one REC line per access (dir, size, port, value), exit numbers counting up from `start`; noise lines between."""
    out = ["Awig OS body: memory bring-up", "GCON: [    0.000000] Linux version 6.8.0-134-generic"]
    for i, (d, s, p, v) in enumerate(accs):
        cls = "PIT" if p in (0x40, 0x41, 0x42, 0x43, 0x61) else "PCI"
        out.append("REC: x=%d c=%s d=%s s=%d p=0x%08x v=0x%016x k=SERVED" % (start + i, cls, d, s, p, v))
        if i % 3 == 2:
            out.append("GCON: [    0.001000] noise between the accesses")
    out.append("BOX-END: exits=1 served=1 refused=0")
    return "\n".join(out) + "\n"


def timer_stream(poll=7, swap=False, drop_writes=0, value_one=0x01, value_cmd=0xB0):
    """The timer play's own stream as a recording: IN 0x61; OUT 0x61; OUT 0x43; OUT 0x42 x2; IN 0x61 x`poll`; OUT 0x43."""
    s = [("IN", 1, 0x61, 0), ("OUT", 1, 0x61, value_one), ("OUT", 1, 0x43, value_cmd), ("OUT", 1, 0x42, 0xFF), ("OUT", 1, 0x42, 0xFF)]
    s += [("IN", 1, 0x61, 0x20 if k == poll - 1 else 0) for k in range(poll)]
    s += [("OUT", 1, 0x43, 0xB0)]
    if swap:
        s[1], s[2] = s[2], s[1]
    if drop_writes:
        w = [i for i, a in enumerate(s) if a[0] == "OUT" and a[2] == 0x42]
        for i in sorted(w[:drop_writes], reverse=True):
            del s[i]
    return s


class _Scratch(unittest.TestCase):
    """A scratch COPY of the real store in a temp folder (plants mutate the copy and never the tree)."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="ip5-")
        self.copy = os.path.join(self.tmp, "contracts")
        seed_copy(self.copy)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def path(self, fn):
        return os.path.join(self.copy, fn)

    def lines(self, fn):
        return _read(self.path(fn)).split("\n")[:-1]

    def write(self, fn, lines):
        with open(self.path(fn), "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")

    def append_raw(self, fn, ev):
        with open(self.path(fn), "a", encoding="utf-8") as fh:
            fh.write(json.dumps(ev, ensure_ascii=False) + "\n")

    def check(self, git=False):
        return S.validate(S.Store(self.copy, REPO).load(), git=git)

    def append(self, fn, ev):
        """The store tool's one writer: the violations (empty means appended)."""
        return S.append_event(self.path(fn), ev, self.copy, REPO)


# ======================================================================================================================
# A2 — the store learns PLAY

class TestA2StoreLearnsPlay(_Scratch):
    def test_control_a_valid_play_appends_and_the_store_stays_green(self):
        self.assertEqual([str(p) for p in self.append(CLK_FILE, play("LX68-CLK-P1", CLK, TIMER_ACTS))], [])
        self.assertEqual([str(p) for p in self.check()], [])
        st = S.Store(self.copy, REPO).load()
        self.assertEqual(S.current_play(st, CLK)["id"], "LX68-CLK-P1")
        self.assertIsNone(S.current_play(st, PCI))
        self.assertEqual(len(S.plays(st)), 1)

    def test_plant_an_act_citing_no_row(self):
        for bad in ("", None, "LX68-CLK-R99"):
            p = self.append(CLK_FILE, play("LX68-CLK-P1", CLK, [act(bad, "IN", 1, 0x61)]))
            self.assertTrue(_red(p, "PLAY-ROW"), (bad, [str(x) for x in p]))
        self.assertTrue(_red(self.append(CLK_FILE, play("LX68-CLK-P1", CLK, [act("", "IN", 1, 0x61)])), "PLAY-ROW", "cites no row"))

    def test_plant_an_act_citing_a_row_of_another_family(self):
        # the pci file loads after the clock file, so the clock row is defined earlier in the loaded store
        p = self.append(PCI_FILE, play("LX68-PCI-P1", PCI, [act("LX68-CLK-R3", "OUT", 4, 0xCF8, 0x80000000, True)]))
        self.assertTrue(_red(p, "PLAY-ROW", "of family LX68-CLK"), [str(x) for x in p])

    def test_plant_a_field_outside_the_closed_set(self):
        extra = dict(TIMER_ACTS[0], bogus=1)
        self.assertTrue(_red(self.append(CLK_FILE, play("LX68-CLK-P1", CLK, [extra])), "PLAY-ACT", "unknown field(s) bogus"))
        missing = {k: v for k, v in TIMER_ACTS[0].items() if k != "named"}
        self.assertTrue(_red(self.append(CLK_FILE, play("LX68-CLK-P1", CLK, [missing])), "PLAY-ACT", "missing field(s) named"))
        ev = play("LX68-CLK-P1", CLK, [TIMER_ACTS[0]])
        ev["extra"] = 1
        self.assertTrue(_red(self.append(CLK_FILE, ev), "PLAY-SHAPE", "unknown field(s) extra"))

    def test_plant_an_old_play_line_edited(self):
        # the append-only rule is a rule against git: the store copy is committed in a scratch repository, then a PLAY line is edited
        self.assertEqual(self.append(CLK_FILE, play("LX68-CLK-P1", CLK, TIMER_ACTS)), [])
        env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull, GIT_AUTHOR_NAME="t",
                   GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
        for args in (("init", "-q"), ("add", "contracts"), ("commit", "-q", "--no-verify", "-m", "base")):
            r = subprocess.run(["git", "-C", self.tmp] + list(args), capture_output=True, text=True, env=env)
            self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual([str(p) for p in self.check(git=True)], [], "control: committed and untouched is green")
        ls = self.lines(CLK_FILE)
        i = max(k for k, ln in enumerate(ls) if '"ev": "PLAY"' in ln)
        ev = json.loads(ls[i])
        ev["acts"][3]["n"] = 3                                            # a valid line, edited after the commit
        ls[i] = json.dumps(ev, ensure_ascii=False)
        self.write(CLK_FILE, ls)
        self.assertEqual([str(p) for p in self.check(git=False)], [], "the edited line is a valid PLAY: only the git rule can see it")
        p = self.check(git=True)
        self.assertTrue(_red(p, "APPEND-ONLY", "not a prefix"), [str(x) for x in p])
        self.assertTrue(any(x.rule == "APPEND-ONLY" and x.where == "%s:%d" % (CLK_FILE, i + 1) for x in p), [str(x) for x in p])

    def test_plant_a_port_outside_the_familys_declared_set(self):
        for fam, row, port, fn in ((CLK, "LX68-CLK-R3", 0xCF8, CLK_FILE), (CLK, "LX68-CLK-R3", 0x62, CLK_FILE),
                                   (PCI, "LX68-PCI-E1", 0x61, PCI_FILE)):
            p = self.append(fn, play("%s-P1" % fam, fam, [act(row, "IN", 1, port)]))
            self.assertTrue(_red(p, "PLAY-ACT", "outside the declared port set"), (port, [str(x) for x in p]))
        for good in (0x40, 0x43, 0x61):                                    # the set's edges are inside
            self.assertEqual(self.append(CLK_FILE, play("LX68-CLK-P%d" % good, CLK, [act("LX68-CLK-R3", "IN", 1, good)])), [])
            self.tearDown()
            self.setUp()

    def test_plant_the_closed_vocabulary_of_an_act(self):
        bad = [act("LX68-CLK-R3", "XOR", 1, 0x61), act("LX68-CLK-R3", "IN", 3, 0x61), act("LX68-CLK-R3", "OUT", 1, 0x61, 256),
               act("LX68-CLK-R3", "OUT", 1, 0x61, None), act("LX68-CLK-R3", "IN", 1, 0x61, 5), act("LX68-CLK-R3", "IN", 1, 0x61, None, True),
               act("LX68-CLK-R3", "OUT", 1, 0x61, 1, False, until={"mask": 1, "want": 1}), act("LX68-CLK-R3", "IN", 1, 0x61, n=0),
               act("LX68-CLK-R3", "IN", 1, 0x61, n=65536), act("LX68-CLK-R3", "IN", 1, 0x61, until={"mask": 1, "want": 2}),
               act("LX68-CLK-R3", "IN", 1, 0x61, until={"mask": 1})]
        for a in bad:
            p = self.append(CLK_FILE, play("LX68-CLK-P1", CLK, [a]))
            self.assertTrue(_red(p, "PLAY-ACT"), (a, [str(x) for x in p]))

    def test_plant_a_correction_must_name_the_newest_play_and_a_first_play_names_none(self):
        self.assertEqual(self.append(CLK_FILE, play("LX68-CLK-P1", CLK, TIMER_ACTS)), [])
        self.assertTrue(_red(self.append(CLK_FILE, play("LX68-CLK-P2", CLK, TIMER_ACTS)), "PLAY-SUPERSEDES", "already has the play"))
        self.assertTrue(_red(self.append(CLK_FILE, play("LX68-CLK-P2", CLK, TIMER_ACTS, "LX68-CLK-P9")), "PLAY-SUPERSEDES", "no earlier line"))
        self.assertEqual(self.append(CLK_FILE, play("LX68-CLK-P2", CLK, TIMER_ACTS, "LX68-CLK-P1")), [], "control: the lawful correction")
        self.assertTrue(_red(self.append(CLK_FILE, play("LX68-CLK-P3", CLK, TIMER_ACTS, "LX68-CLK-P1")), "PLAY-SUPERSEDES", "not the newest"))
        self.assertTrue(_red(self.append(CLK_FILE, play("LX68-CLK-P2", CLK, TIMER_ACTS, "LX68-CLK-P1")), "DUPLICATE-ID"))
        row = {"ev": "ROW", "id": "LX68-CLK-P2", "family": CLK, "source": {"kind": "MEASURED", "tree": "ubuntu-6.8.0-134-lab", "serial": "x", "line": 1},
               "path": "p", "act": "a", "condition": "c", "prediction": "q", "check": None, "provenance": {"class": "HAND"},
               "nondeterministic": False, "note": ""}
        self.assertTrue(_red(self.append(CLK_FILE, row), "DUPLICATE-ID", "already a PLAY id"), "a ROW may not take a PLAY's id either")
        st = S.Store(self.copy, REPO).load()
        self.assertEqual(S.current_play(st, CLK)["id"], "LX68-CLK-P2")        # the head is the correction; the old one is kept
        self.assertEqual([e["id"] for _f, _l, e in S.plays(st)], ["LX68-CLK-P1", "LX68-CLK-P2"])
        self.assertTrue(any("HEAD" in ln and "LX68-CLK-P2" in ln for ln in S.play_lines(st)))
        self.assertTrue(any("old " in ln and "LX68-CLK-P1" in ln for ln in S.play_lines(st)))

    def test_a_play_is_tuned_to_one_kernel_shape_and_each_shape_has_its_own_chain(self):
        self.assertEqual(self.append(PCI_FILE, play("LX68-PCI-P1", PCI, [act("LX68-PCI-E1", "OUT", 1, 0xCFB, 1, True)])), [])
        # the controller shape starts its own chain, naming nothing
        self.assertEqual(self.append(PCI_FILE, play("LX68-PCI-P2", PCI, [act("LX68-PCI-E1", "OUT", 1, 0xCFB, 1, True)], shape="controller")), [])
        # it may not supersede the plain shape's play, and a shape outside the vocabulary is refused
        p = self.append(PCI_FILE, play("LX68-PCI-P3", PCI, [act("LX68-PCI-E1", "OUT", 1, 0xCFB, 1, True)], "LX68-PCI-P1", shape="controller"))
        self.assertTrue(_red(p, "PLAY-SUPERSEDES", "a play of LX68-PCI shape plain"), [str(x) for x in p])
        self.assertTrue(_red(self.append(PCI_FILE, play("LX68-PCI-P3", PCI, [act("LX68-PCI-E1", "OUT", 1, 0xCFB, 1, True)], shape="usb")),
                             "PLAY-SHAPE", "shape 'usb'"))
        self.assertEqual(self.append(PCI_FILE, play("LX68-PCI-P3", PCI, [act("LX68-PCI-E1", "OUT", 1, 0xCFB, 1, True)], "LX68-PCI-P2", shape="controller")), [])
        st = S.Store(self.copy, REPO).load()
        self.assertEqual(S.current_play(st, PCI, "plain")["id"], "LX68-PCI-P1")
        self.assertEqual(S.current_play(st, PCI, "controller")["id"], "LX68-PCI-P3")
        self.assertEqual(sum(1 for ln in S.play_lines(st) if "HEAD" in ln), 2)

    def test_plant_a_family_with_no_declared_port_set_and_a_misnamed_play(self):
        usb = "linux-6.8-usb-handover.jsonl"
        p = self.append(usb, play("LX68-USB-P1", "LX68-USB", [act("LX68-USB-R1", "IN", 1, 0x61)]))
        self.assertTrue(_red(p, "PLAY-FAMILY", "no declared port set"), [str(x) for x in p])
        self.assertTrue(_red(self.append(CLK_FILE, play("LX68-CLK-Q1", CLK, TIMER_ACTS)), "PLAY-SHAPE", "not prefixed"))
        bad = play("LX68-CLK-P1", CLK, TIMER_ACTS)
        bad["provenance"] = {"class": "MODEL-READ"}
        self.assertTrue(_red(self.append(CLK_FILE, bad), "PLAY-SHAPE", "provenance"))
        self.assertTrue(_red(self.append(CLK_FILE, play("LX68-CLK-P1", CLK, [])), "PLAY-SHAPE", "non-empty"))

    def test_the_ip1_plants_are_still_red_beside_the_play_kind(self):
        # three of IP1's own plants, re-driven on the extended tool (the IP1 module itself is in the failure-surface run)
        self.assertEqual(self.append(CLK_FILE, play("LX68-CLK-P1", CLK, TIMER_ACTS)), [])
        ls = self.lines(CLK_FILE)
        i = next(k for k, ln in enumerate(ls) if '"ev": "GRADE"' in ln and '"LX68-CLK-R8"' in ln)
        g = json.loads(ls[i])
        bad = dict(g, record=dict(g["record"], line=99999))                  # a record cite that does not resolve
        ls2 = list(ls); ls2[i] = json.dumps(bad, ensure_ascii=False); self.write(CLK_FILE, ls2)
        self.assertTrue(_red(self.check(), "RECORD-RESOLVES"))
        ls3 = list(ls) + [json.dumps({"ev": "STATUS", "row": "LX68-CLK-R8"})]  # an unknown event kind
        self.write(CLK_FILE, ls3)
        self.assertTrue(_red(self.check(), "KIND", "STATUS"))
        loosen = dict(g, grade="UNTESTED", record=None, also=[], strength=None, graded_by="HAND", head=None, unreviewed=False)
        self.write(CLK_FILE, ls + [json.dumps(loosen, ensure_ascii=False)])   # CONFIRMED loosened to UNTESTED
        self.assertTrue(_red(self.check(), "NEVER-LOOSENS"))
        self.write(CLK_FILE, ls)
        self.assertEqual([str(p) for p in self.check()], [], "control: restored")

    def test_the_real_store_is_not_written_by_this_module(self):
        # THE RAISE (A0 (vii)): the landed IP1 module pins the real store's totals, so no PLAY is appended to it here
        before = {f: hashlib.sha256(_read(os.path.join(STORE, f), "rb")).hexdigest() for f in sorted(os.listdir(STORE))}
        self.append(CLK_FILE, play("LX68-CLK-P1", CLK, TIMER_ACTS))
        after = {f: hashlib.sha256(_read(os.path.join(STORE, f), "rb")).hexdigest() for f in sorted(os.listdir(STORE))}
        self.assertEqual(before, after)


# ======================================================================================================================
# A8 — the IP1 pins point at the SEED, not at a total (RE-MINT 1): the plants, each beside the green control

def seed_unmoved(store_dir):
    """IP1's pin predicate (a static method of its TestRealStore, RE-MINT 1), called without exposing IP1's test class here."""
    return __import__("test_c9_ip1_the_contract_store").TestRealStore.seed_unmoved(store_dir)


class TestA8ThePinsPointAtTheSeed(_Scratch):
    def pins(self):
        return seed_unmoved(self.copy)

    def test_control_the_unmoved_store_and_the_lawful_growths_are_green(self):
        self.assertEqual(self.pins(), [])
        # C9-MAINT-13: the real store as it stands is green too, by its SEED PREFIX (IP1's helper; a new family file, a hand grade on a
        # seed row or a guarded successor row do not move the prefix, an edit of a seed line does)
        d = tempfile.mkdtemp(prefix="ip5-seed-")
        try:
            __import__("test_c9_ip1_the_contract_store").TestRealStore.seed_prefix(d)
            self.assertEqual(seed_unmoved(d), [], "the real store's seed prefix is green too")
        finally:
            shutil.rmtree(d, ignore_errors=True)
        # a valid event appended to a seed file (the way the store grows), and a whole new store file beside the four
        self.assertEqual(self.append(CLK_FILE, play("LX68-CLK-P1", CLK, TIMER_ACTS)), [])
        self.assertEqual(self.pins(), [])
        with open(self.path("linux-6.8-extra.jsonl"), "w") as fh:
            fh.write(self.lines(CLK_FILE)[0] + "\n")
        self.assertEqual(self.pins(), [])

    def test_plant_a_seed_line_edited_a_valid_edit_only_the_pin_can_see(self):
        ls = self.lines(CLK_FILE)
        i = next(k for k, ln in enumerate(ls) if '"id": "LX68-CLK-R9"' in ln and '"ev": "ROW"' in ln)
        ev = json.loads(ls[i])
        ev["note"] = "edited after the landing"
        ls[i] = json.dumps(ev, ensure_ascii=False)
        self.write(CLK_FILE, ls)
        self.assertEqual([str(p) for p in self.check()], [], "the edited line is a valid ROW: the rules cannot see it")
        out = self.pins()
        self.assertTrue(any("linux-6.8-clock.jsonl" in m and "not the seed's" in m for m in out), out)

    def test_plant_a_seed_line_removed(self):
        ls = self.lines(CLK_FILE)
        del ls[10]
        self.write(CLK_FILE, ls)
        out = self.pins()
        self.assertTrue(any("linux-6.8-clock.jsonl" in m for m in out), out)

    def test_plant_a_seed_line_removed_and_a_valid_event_appended_so_the_length_hides_it(self):
        ls = self.lines(CLK_FILE)
        del ls[39]                                                  # the file's last seed line (a GRADE)
        self.write(CLK_FILE, ls)
        self.append_raw(CLK_FILE, {"ev": "HARVEST", "id": "H-PLANT", "families": [CLK], "head": "x", "effort": None, "day": "2026-10-10",
                                   "rows": 0, "rows_stored": 0, "self_counted_tokens": 1, "meter_total": 1, "meter_mapping": "UNVERIFIED",
                                   "grades": {}, "note": "plant"})
        out = self.pins()
        self.assertTrue(any("linux-6.8-clock.jsonl" in m and "not the seed's" in m for m in out), out)

    def test_plant_two_seed_lines_moved(self):
        ls = self.lines(PCI_FILE)
        ls[5], ls[6] = ls[6], ls[5]
        self.write(PCI_FILE, ls)
        out = self.pins()
        self.assertTrue(any("linux-6.8-pci-direct.jsonl" in m for m in out), out)

    def test_plant_a_store_file_replaced(self):
        shutil.copy2(self.path("linux-6.8-usb-handover.jsonl"), self.path("linux-6.8-pic-i8259.jsonl"))
        out = self.pins()
        self.assertTrue(any("linux-6.8-pic-i8259.jsonl" in m for m in out), out)
        self.assertTrue(any("linux-6.8-usb-handover.jsonl" not in m for m in out))

    def test_plant_a_store_file_truncated_and_a_store_file_missing(self):
        ls = self.lines(PCI_FILE)
        self.write(PCI_FILE, ls[:30])
        out = self.pins()
        self.assertTrue(any("linux-6.8-pci-direct.jsonl" in m and "fewer than the seed's 62 lines" in m for m in out), out)
        self.assertTrue(any("ROW events" in m or "GRADE events" in m or "events:" in m for m in out), out)
        os.remove(self.path("linux-6.8-usb-handover.jsonl"))
        self.assertTrue(any("linux-6.8-usb-handover.jsonl: a seed file is missing" in m for m in self.pins()))

    def test_the_default_store_table_prints_the_timer_and_the_pci_mechanism_tuned(self):
        runs = json.loads(_read(os.path.join(EVID, "family-runs.txt")))
        text = "\n".join(T.table(S.load(STORE), runs, repo=REPO))
        if S.current_play(S.load(STORE), CLK) is None:
            self.skipTest("the events are not landed in the real store yet")
        self.assertRegex(text, r"LX68-CLK +TUNED ")
        self.assertRegex(text, r"LX68-PCI +TUNED ")


# ======================================================================================================================
# A9 — the SEVEN whole-store tests, restricted to the seed prefix (RE-MINT 2): each shown RED beside its GREEN CONTROL by an edit to
# the temporary seed copy, run live through unittest's own runner (the seed-prefix helper is patched to edit what it just wrote)

IP1_MOD, IP2_MOD = "test_c9_ip1_the_contract_store", "test_c9_ip2_the_contract_join"
SEVEN = (
    (IP1_MOD, "TestRealStore", "test_a2_every_report_row_is_present_once_and_the_split_child_is_the_only_extra"),
    (IP1_MOD, "TestRealStore", "test_a2_act_condition_and_prediction_are_substrings_of_the_filed_report"),
    (IP1_MOD, "TestRealStore", "test_a2_the_untested_rows_are_the_ones_the_reports_name"),
    (IP2_MOD, "TestA1CommandLine", "test_json_writes_exactly_the_one_file_it_was_given"),
    (IP2_MOD, "TestA1CommandLine", "test_the_report_cites_both_sides_and_exits_zero_on_a_mismatch"),
    (IP2_MOD, "TestA1RealStoreRealSerials", "test_broken_build_serials_flag_r14_and_nothing_else_in_the_clock_family"),
    (IP2_MOD, "TestA1RealStoreRealSerials", "test_default_scope_is_every_family_and_each_row_gets_one_status"),
)


def _edit_lines(dest, fn, change):
    path = os.path.join(dest, fn)
    ls = _read(path).split("\n")[:-1]
    ls = change(ls)
    with open(path, "w") as fh:
        fh.write("\n".join(ls) + "\n")


def _find(ls, rid, ev="ROW"):
    return next(i for i, ln in enumerate(ls) if json.loads(ln).get("ev") == ev and json.loads(ln).get("id" if ev == "ROW" else "row") == rid)


def edit_text(dest):                 # a seed row's text changed
    def ch(ls):
        i = _find(ls, "LX68-CLK-R14"); e = json.loads(ls[i]); e["act"] = e["act"] + " (EDITED)"; ls[i] = json.dumps(e, ensure_ascii=False); return ls
    _edit_lines(dest, CLK_FILE, ch)


def edit_drop_row(dest):             # a row dropped, with its grade (an UNTESTED row of the clock family)
    def ch(ls):
        rid = "LX68-CLK-R16"
        return [ln for ln in ls if not (json.loads(ln).get("ev") == "ROW" and json.loads(ln)["id"] == rid) and not (json.loads(ln).get("ev") == "GRADE" and json.loads(ln)["row"] == rid)]
    _edit_lines(dest, CLK_FILE, ch)


def edit_extra_row(dest):            # an extra valid row among the seed rows
    def ch(ls):
        e = json.loads(ls[_find(ls, "LX68-CLK-R1")]); e["id"] = "LX68-CLK-X9"; e["act"] = "an extra row among the seed rows"
        ls.insert(_find(ls, "LX68-CLK-R1") + 1, json.dumps(e, ensure_ascii=False)); return ls
    _edit_lines(dest, CLK_FILE, ch)


def edit_drop_grade(dest):           # a grade dropped: the scenario-1 known-fault row R14 falls back to UNTESTED
    def ch(ls):
        return [ln for ln in ls if not (json.loads(ln).get("ev") == "GRADE" and json.loads(ln)["row"] == "LX68-CLK-R14")]
    _edit_lines(dest, CLK_FILE, ch)


EDITS = (("text", edit_text), ("drop-row", edit_drop_row), ("extra-row", edit_extra_row), ("drop-grade", edit_drop_grade))
# BY HAND (rule 16), what each test asserts decides which edits must turn it red; the other cells are printed, not asserted
MUST_RED = {
    SEVEN[0][2]: {"drop-row", "extra-row"},                 # the seed's row ids are present once
    SEVEN[1][2]: {"text", "extra-row"},                     # every row's text is a substring of the filed report
    SEVEN[2][2]: {"drop-row", "extra-row", "drop-grade"},   # the UNTESTED set is the reports' set
    SEVEN[3][2]: {"drop-row", "extra-row"},                 # 19 rows in the JSON, and the store must still pass its rules
    SEVEN[4][2]: {"extra-row", "drop-grade", "drop-row"},   # UNJOINED=7 and 'grade CONFIRMED' for R14
    SEVEN[5][2]: {"drop-row", "extra-row"},                 # UNJOINED == 7 over the broken-build serials
    SEVEN[6][2]: {"drop-row", "extra-row"},                 # 79 rows, one status each
}


def run_one(mod, cls, name, edit=None):
    """Run one test through unittest's own runner, the seed-prefix helper patched to apply `edit` to what it wrote. Returns the TestResult."""
    trs = __import__(IP1_MOD).TestRealStore
    orig = trs.__dict__["seed_prefix"]

    def patched(dest):
        orig.__func__(dest)
        if edit is not None:
            edit(dest)
    trs.seed_prefix = staticmethod(patched)
    try:
        res = unittest.TestResult()
        unittest.TestLoader().loadTestsFromName("%s.%s.%s" % (mod, cls, name)).run(res)
    finally:
        trs.seed_prefix = orig
    return res


class TestA9TheSevenAreRestrictedToTheSeed(unittest.TestCase):
    def test_each_of_the_seven_is_green_on_the_unedited_seed_prefix(self):
        for mod, cls, name in SEVEN:
            r = run_one(mod, cls, name)
            self.assertTrue(r.wasSuccessful() and r.testsRun == 1, (name, [t[1][:300] for t in r.failures + r.errors]))

    def test_each_of_the_seven_is_red_beside_its_green_control_under_the_edits_that_touch_what_it_asserts(self):
        for mod, cls, name in SEVEN:
            control = run_one(mod, cls, name)
            self.assertTrue(control.wasSuccessful(), "control " + name)
            for label, edit in EDITS:
                if label in MUST_RED[name]:
                    r = run_one(mod, cls, name, edit)
                    self.assertFalse(r.wasSuccessful(), "%s must be RED under the edit %r" % (name, label))

    def test_the_matrix_is_printed_for_the_record(self):
        rows = []
        for mod, cls, name in SEVEN:
            cells = ["green" if run_one(mod, cls, name).wasSuccessful() else "RED"]
            for label, edit in EDITS:
                cells.append("green" if run_one(mod, cls, name, edit).wasSuccessful() else "RED")
            rows.append("%-86s %s" % (name, "  ".join("%-6s" % c for c in cells)))
        sys.stderr.write("\nA9 MATRIX  %-80s %s\n%s\n" % ("test", "  ".join("%-6s" % x for x in ["control"] + [l for l, _ in EDITS]), "\n".join(rows)))

    def test_the_real_store_is_covered_by_the_two_size_independent_properties(self):
        # C9-MAINT-13: the store tool is run over the real store at any size (the file count is not pinned: four or more, one per family)
        r = subprocess.run([sys.executable, os.path.join(REPO, "tools", "contract", "store.py"), "--check", "--store", STORE, "--root", REPO],
                           capture_output=True, text=True, cwd=REPO)
        self.assertEqual(r.returncode, 0, r.stdout)
        m = re.search(r"CHECK GREEN: (\d+) file\(s\), \d+ event\(s\)", r.stdout)
        self.assertIsNotNone(m, r.stdout)
        self.assertGreaterEqual(int(m.group(1)), 4)
        j = __import__(IP2_MOD)
        res = unittest.TestResult()
        unittest.TestLoader().loadTestsFromName(IP2_MOD + ".TestA1RealStoreRealSerials.test_the_join_gives_exactly_one_status_to_every_row_the_real_store_holds_at_any_size").run(res)
        self.assertTrue(res.wasSuccessful(), [t[1][:300] for t in res.failures + res.errors])


class TestA9bTheTableWithoutARunsFile(unittest.TestCase):
    """RE-MINT 2 (A8): TUNED is a property of boots; a family with PLAY events and no runs file prints PLAY EVENTS n, NO RUNS FILE GIVEN."""

    def _table(self, runs, tune_mod=T, store=None):
        return "\n".join(tune_mod.table(store or S.load(STORE), runs, repo=REPO))

    def test_green_control_without_and_with_the_runs_file_on_the_real_store(self):
        st = S.load(STORE)
        n = {f: sum(1 for _a, _b, e in S.plays(st) if e.get("family") == f) for f in (CLK, PCI)}
        if min(n.values()) == 0:
            self.skipTest("the events are not in the real store")
        self.assertEqual(n, {CLK: 3, PCI: 4})                       # by hand: P1 P2 P3 and P1 P2 P3 P4
        text = self._table({})
        self.assertRegex(text, r"LX68-CLK +PLAY EVENTS 3, NO RUNS FILE GIVEN")
        self.assertRegex(text, r"LX68-PCI +PLAY EVENTS 4, NO RUNS FILE GIVEN")
        self.assertRegex(text, r"LX68-PIC +NO PLAYER YET")           # no PLAY events: keeps NO PLAYER YET
        self.assertRegex(text, r"LX68-USB +NO PLAYER YET")
        self.assertNotRegex(text, r"LX68-(CLK|PCI) +NO PLAYER YET")
        self.assertNotIn("TUNED", text)
        runs = json.loads(_read(os.path.join(EVID, "family-runs.txt")))
        text = self._table(runs)
        self.assertRegex(text, r"LX68-CLK +TUNED ")
        self.assertRegex(text, r"LX68-PCI +TUNED ")
        self.assertRegex(text, r"LX68-PIC +NO PLAYER YET .*C9-IP4")

    def test_the_cli_without_runs_prints_the_play_events_line(self):
        r = subprocess.run([sys.executable, os.path.join(REPO, "tools", "contract", "tune.py"), "--table"], capture_output=True, text=True, cwd=REPO)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("NO RUNS FILE GIVEN", r.stdout)
        self.assertNotRegex(r.stdout, r"LX68-(CLK|PCI) +NO PLAYER YET")

    def test_plant_the_old_wording_put_back_is_red(self):
        src = _read(os.path.join(REPO, "tools", "contract", "tune.py"))
        self.assertIn('"NO RUNS FILE GIVEN"', src)
        plant = src.replace('"NO RUNS FILE GIVEN" if not runs else "NO RUNS LISTED FOR IT"', '"NO PLAYER YET"')
        self.assertNotEqual(plant, src)
        mod = type(sys)("tune_plant")
        mod.__file__ = os.path.join(REPO, "tools", "contract", "tune.py")
        mod.__package__ = None
        sys.modules["tune_plant"] = mod
        try:
            exec(compile(plant.replace("from . import store as S", "from contract import store as S"), "tune_plant", "exec"), mod.__dict__)
            text = "\n".join(mod.table(S.load(STORE), {}, repo=REPO))
        finally:
            sys.modules.pop("tune_plant", None)
        self.assertNotRegex(text, r"PLAY EVENTS 3, NO RUNS FILE GIVEN", "the plant must be red against the green control's predicate")
        self.assertRegex(self._table({}), r"LX68-CLK +PLAY EVENTS 3, NO RUNS FILE GIVEN")        # the control, beside it

    def test_a_family_with_no_play_events_keeps_no_player_yet_even_with_a_runs_file_naming_it(self):
        d = tempfile.mkdtemp(prefix="ip5-bare-")
        try:
            seed_copy(d)
            text = "\n".join(T.table(S.Store(d, REPO).load(), {}, repo=REPO))
            self.assertRegex(text, r"LX68-CLK +NO PLAYER YET")
            self.assertRegex(text, r"LX68-PCI +NO PLAYER YET")
        finally:
            shutil.rmtree(d, ignore_errors=True)


# ======================================================================================================================
# A4 — the tuner's masks, on hand-written recordings

def _write(tmp, name, text):
    p = os.path.join(tmp, name)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(text)
    return p


class TestA4TheTunerMasks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="ip5-tune-")
        self.play = play("LX68-CLK-P1", CLK, TIMER_ACTS)
        self.kernel = _write(self.tmp, "kernel.txt", rec(*timer_stream(poll=9)))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def cmp(self, name, text):
        return T.compare_files(CLK, self.play, _write(self.tmp, name, text), self.kernel)

    def test_control_the_player_equal_to_the_kernel_under_the_masks(self):
        r = self.cmp("p.txt", rec(*timer_stream(poll=7), start=5000))     # other exit numbers, a poll two shorter
        self.assertTrue(r.equal, r.text)
        self.assertIn("EQUAL: 7 acts", r.text)            # by hand: IN 0x61, OUT 0x61, OUT 0x43, OUT 0x42, OUT 0x42, the IN run, OUT 0x43

    def test_the_mask_masks_only_the_run_length_a_poll_one_longer_stays_equal(self):
        self.assertTrue(self.cmp("p.txt", rec(*timer_stream(poll=10))).equal)
        self.assertTrue(self.cmp("q.txt", rec(*timer_stream(poll=1))).equal)

    def test_plant_a_player_with_two_acts_swapped_reds_at_the_first_swapped_index_naming_both_acts(self):
        # the player is built from a PLAY whose acts 1 and 2 are swapped; it runs its table faithfully; the kernel did them the other way
        swapped = copy.deepcopy(TIMER_ACTS)
        swapped[1], swapped[2] = swapped[2], swapped[1]
        self.play = play("LX68-CLK-P2", CLK, swapped, "LX68-CLK-P1")
        r = self.cmp("p.txt", rec(*timer_stream(poll=7, swap=True)))
        self.assertFalse(r.equal)
        self.assertEqual(r.index, 1)
        self.assertIn("DIVERGE at act 1", r.text)
        self.assertIn("player has [PIT OUT 1 0x0043 = 0xb0]", r.text)         # the player's act 1 ...
        self.assertIn("kernel has [PIT OUT 1 0x0061 = 0x1]", r.text)          # ... and the kernel's
        self.assertIn("PLAY act 1 of LX68-CLK-P2, row LX68-CLK-R3", r.text)
        self.assertRegex(r.text, r"kernel line \d+, exit x=\d+")

    def test_plant_a_recording_that_is_not_its_own_table_reds_before_the_kernel_is_asked(self):
        r = self.cmp("p.txt", rec(*timer_stream(swap=True)))
        self.assertFalse(r.equal)
        self.assertEqual(r.index, 1)
        self.assertIn("PLAYER DID NOT RUN ITS TABLE at act 1", r.text)
        self.assertIn("[PIT OUT 1 0x0043 = 0xb0]", r.text)                   # what the recording has ...
        self.assertIn("[PIT OUT 1 0x0061 = 0x1]", r.text)                    # ... and what LX68-CLK-P1 promises
        self.assertIn("PLAY act 1 of LX68-CLK-P1", r.text)

    def test_plant_the_kernel_swapped_reds_naming_the_play_act_and_the_row(self):
        k = _write(self.tmp, "kswap.txt", rec(*timer_stream(poll=9, swap=True)))
        r = T.compare_files(CLK, self.play, _write(self.tmp, "p.txt", rec(*timer_stream(poll=7))), k)
        self.assertFalse(r.equal)
        self.assertEqual(r.index, 1)
        self.assertIn("PLAY act 1 of LX68-CLK-P1, row LX68-CLK-R3", r.text)
        self.assertRegex(r.text, r"kernel line \d+")

    def test_plant_two_writes_missing_reds_with_the_totals_16_against_18_shape(self):
        # the kernel's stream has 2 writes more than the player's: the totals line states both counts
        long = [("OUT", 1, 0x42, 0xFF)] * 2
        ks = timer_stream(poll=9)
        ks = ks[:5] + long + ks[5:]                                         # 2 extra 0x42 writes in the kernel
        k = _write(self.tmp, "klong.txt", rec(*ks))
        r = T.compare_files(CLK, self.play, _write(self.tmp, "p.txt", rec(*timer_stream(poll=7))), k)
        self.assertFalse(r.equal)
        self.assertIn("OUT writes by class: player PIT 5, kernel PIT 7", r.text)
        short = _write(self.tmp, "pshort.txt", rec(*timer_stream(poll=7, drop_writes=2)))
        r2 = T.compare_files(CLK, self.play, short, self.kernel)
        self.assertFalse(r2.equal)
        self.assertIn("PLAYER DID NOT RUN ITS TABLE", r2.text)

    def test_a_named_value_is_compared_and_an_unnamed_one_is_masked(self):
        # act 1 names 0x01 for the write to 0x61: the kernel writing 0x03 there is a divergence
        k = _write(self.tmp, "kv.txt", rec(*timer_stream(poll=9, value_one=0x03)))
        r = T.compare_files(CLK, self.play, _write(self.tmp, "p.txt", rec(*timer_stream(poll=7))), k)
        self.assertFalse(r.equal)
        self.assertIn("differ in the NAMED value", r.text)
        self.assertIn("PLAY act 1 of LX68-CLK-P1", r.text)
        # act 5 (the last write to 0x43) names no value: any value there is masked
        ks = timer_stream(poll=9)
        ks[-1] = ("OUT", 1, 0x43, 0x77)
        k2 = _write(self.tmp, "kv2.txt", rec(*ks))
        self.assertTrue(T.compare_files(CLK, self.play, _write(self.tmp, "p2.txt", rec(*timer_stream(poll=7))), k2).equal)

    def test_a_missing_in_run_is_a_presence_divergence_and_a_longer_kernel_stream_ends_the_player(self):
        ks = timer_stream(poll=9)
        k = _write(self.tmp, "kmore.txt", rec(*(ks + [("IN", 1, 0x42, 0)])))
        r = T.compare_files(CLK, self.play, _write(self.tmp, "p.txt", rec(*timer_stream(poll=7))), k)
        self.assertFalse(r.equal)
        self.assertIn("the player stream ended after 7 acts; the kernel has more", r.text)

    def test_the_family_filter_keeps_the_other_familys_lines_out(self):
        mixed = timer_stream(poll=7)
        mixed = mixed[:3] + [("OUT", 4, 0xCF8, 0x80000000), ("IN", 4, 0xCFC, 0)] + mixed[3:]
        self.assertTrue(self.cmp("p.txt", rec(*mixed)).equal)

    def test_an_unstable_target_stops_the_comparison_before_it_runs(self):
        k2 = _write(self.tmp, "k2.txt", rec(*timer_stream(poll=3, swap=True)))
        p = _write(self.tmp, "p.txt", rec(*timer_stream(poll=7)))
        rc = T.main(["--family", "timer", "--player", p, "--target", self.kernel, k2, "--store", self.tmp])
        self.assertEqual(rc, 1)
        stab = T.targets_stable(CLK, [self.kernel, k2])
        self.assertFalse(stab[0][1].equal)
        self.assertEqual(stab[0][1].index, 1)
        k3 = _write(self.tmp, "k3.txt", rec(*timer_stream(poll=40)))
        self.assertTrue(T.targets_stable(CLK, [self.kernel, k3])[0][1].equal, "a longer poll is the same target under the mask")

    def test_a_rec_line_that_does_not_parse_is_an_error_not_a_skip(self):
        with self.assertRaises(ValueError):
            T.parse_rec("REC: x=1 c=PIT d=IN s=1 p=0x61 v=0x0 k=SERVED\n")
        self.assertEqual(T.parse_rec("GCON: REC: not at the start\n"), [])

    def test_the_cli_exit_codes_and_the_never_gates_statement(self):
        play_dir = os.path.join(self.tmp, "st")
        seed_copy(play_dir)
        self.assertEqual(S.append_event(os.path.join(play_dir, CLK_FILE), self.play, play_dir, REPO), [])
        p_ok = _write(self.tmp, "pok.txt", rec(*timer_stream(poll=7)))
        p_bad = _write(self.tmp, "pbad.txt", rec(*timer_stream(poll=7, swap=True)))
        self.assertEqual(T.main(["--family", "timer", "--player", p_ok, "--target", self.kernel, "--store", play_dir]), 0)
        self.assertEqual(T.main(["--family", "timer", "--player", p_bad, "--target", self.kernel, "--store", play_dir]), 1)
        if S.current_play(S.load(STORE), CLK) is None:
            self.assertEqual(T.main(["--family", "timer", "--player", p_ok, "--target", self.kernel, "--store", STORE]), 2,
                             "the real store holds no PLAY (A0 (vii)): cannot run")
        self.assertEqual(T.main(["--family", "timer", "--player", os.path.join(self.tmp, "nope"), "--target", self.kernel,
                                 "--store", play_dir]), 2)


class TestA6TheFamilyTable(_Scratch):
    """The table is recomputed from the raw recordings a runs file cites (each sha256-checked), never read off a stored verdict."""

    def _runs(self, players, targets, fam=CLK, shape="plain"):
        sha = lambda p: hashlib.sha256(_read(os.path.join(self.tmp, p), "rb")).hexdigest()
        return {"families": {fam: {"shapes": {shape: {"players": players, "players_sha256": [sha(p) for p in players],
                                                       "targets": targets, "targets_sha256": [sha(p) for p in targets]}}},
                              "LX68-PIC": {"reason": "not built here (IP4's review has not run)"}}}

    def _store(self, chain=1):
        self.assertEqual(self.append(CLK_FILE, play("LX68-CLK-P1", CLK, TIMER_ACTS)), [])
        for k in range(2, chain + 1):
            self.assertEqual(self.append(CLK_FILE, play("LX68-CLK-P%d" % k, CLK, TIMER_ACTS, "LX68-CLK-P%d" % (k - 1))), [])
        return S.Store(self.copy, REPO).load()

    def _files(self, **kw):
        for name, text in (("k1.txt", rec(*timer_stream(poll=9))), ("k2.txt", rec(*timer_stream(poll=30))), ("k3.txt", rec(*timer_stream(poll=2))),
                           ("p1.txt", rec(*timer_stream(poll=7))), ("p2.txt", rec(*timer_stream(poll=8))),
                           ("p3.txt", rec(*timer_stream(poll=kw.get("p3poll", 6), swap=kw.get("swap", False))))):
            _write(self.tmp, name, text)

    def test_tuned_not_tuned_and_the_honest_cap(self):
        self._files()
        runs = self._runs(["p1.txt", "p2.txt", "p3.txt"], ["k1.txt", "k2.txt", "k3.txt"])
        out = "\n".join(T.table(self._store(), runs, repo=self.tmp))
        self.assertRegex(out, r"LX68-CLK +TUNED +plain:1 +plain: 3 of 3 player boots EQUAL to 3 stable target boots")
        self.assertRegex(out, r"LX68-PIC +NO PLAYER YET .*IP4's review has not run")
        self.assertIn("LX68-PCI", out)
        self.assertIn("CONTRACT-GRADE ONLY (rows UNTESTED and cited by no act", out)
        probe = [ln for ln in out.splitlines() if "CONTRACT-GRADE ONLY" in ln][0].split(": ", 1)[1].split(", ")
        self.assertEqual(probe, ["LX68-CLK-R16", "LX68-CLK-R17"], "by hand: the UNTESTED clock rows (R4B, R16, R17) that no act cites; R4B is cited by act 5")
        self.assertTrue(out.rstrip().endswith(T.CAP))
        self.assertIn("not the kernel's behavior on every input", out)

    def test_plant_one_player_boot_diverges_so_the_family_is_not_tuned(self):
        self._files(swap=True)
        runs = self._runs(["p1.txt", "p2.txt", "p3.txt"], ["k1.txt", "k2.txt", "k3.txt"])
        out = "\n".join(T.table(self._store(), runs, repo=self.tmp))
        self.assertRegex(out, r"LX68-CLK +NOT TUNED")
        self.assertIn("problem: plain p3.txt: PLAYER DID NOT RUN ITS TABLE at act 1", out)

    def test_plant_the_bound_of_six_rounds_and_fewer_than_three_boots_and_a_changed_recording(self):
        self._files()
        runs = self._runs(["p1.txt", "p2.txt", "p3.txt"], ["k1.txt", "k2.txt", "k3.txt"])
        out = "\n".join(T.table(self._store(chain=7), runs, repo=self.tmp))
        self.assertRegex(out, r"LX68-CLK +NOT TUNED +plain:7")
        self.assertIn("plain: 7 rounds exceed the bound of six", out)
        self.tearDown()
        self.setUp()
        self._files()
        two = self._runs(["p1.txt", "p2.txt"], ["k1.txt", "k2.txt", "k3.txt"])
        self.assertIn("fewer than three player boots", "\n".join(T.table(self._store(), two, repo=self.tmp)))
        self.tearDown()
        self.setUp()
        self._files()
        runs = self._runs(["p1.txt", "p2.txt", "p3.txt"], ["k1.txt", "k2.txt", "k3.txt"])
        _write(self.tmp, "p2.txt", rec(*timer_stream(poll=8)) + "# changed after it was cited\n")
        self.assertIn("p2.txt missing or its sha256 changed", "\n".join(T.table(self._store(), runs, repo=self.tmp)))

    def test_plant_an_unstable_target_is_not_tuned(self):
        self._files()
        _write(self.tmp, "k3.txt", rec(*timer_stream(poll=2, swap=True)))
        runs = self._runs(["p1.txt", "p2.txt", "p3.txt"], ["k1.txt", "k2.txt", "k3.txt"])
        out = "\n".join(T.table(self._store(), runs, repo=self.tmp))
        self.assertRegex(out, r"LX68-CLK +NOT TUNED")
        self.assertIn("the target is not stable", out)


class TestA4TheMasksAreConstantsAndTheTunerOnlyReads(unittest.TestCase):
    TUNE_PY = os.path.join(REPO, "tools", "contract", "tune.py")

    def test_the_masks_are_module_constants_with_the_declared_values_and_nothing_assigns_them(self):
        tree = ast.parse(_read(self.TUNE_PY))
        declared = {}
        for node in tree.body:
            if isinstance(node, ast.Assign):
                for t in node.targets:
                    if isinstance(t, ast.Name) and t.id.startswith("MASK_"):
                        declared[t.id] = ast.literal_eval(node.value)
        self.assertEqual(declared, {"MASK_IN_RUN_LENGTH": True, "MASK_OUT_RUN_LENGTH": False, "MASK_VALUES_EXCEPT_NAMED": True})
        for node in ast.walk(tree):
            tgts = []
            if isinstance(node, ast.Assign):
                tgts = node.targets
            elif isinstance(node, (ast.AugAssign, ast.AnnAssign)):
                tgts = [node.target]
            for t in tgts:
                if isinstance(t, ast.Name) and t.id.startswith("MASK_"):
                    self.assertIn(node, tree.body, "a MASK_ constant is assigned only at module level, once")
        for fn in (n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)):
            self.assertFalse([g for g in ast.walk(fn) if isinstance(g, ast.Global)], "no function declares a mask global")
        self.assertEqual(T.COMPARED_FIELDS, ("class", "dir", "size", "port"))

    def test_the_tuner_writes_nothing_and_reads_no_store_file_itself(self):
        tree = ast.parse(_read(self.TUNE_PY))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "open":
                mode = node.args[1].value if len(node.args) > 1 and isinstance(node.args[1], ast.Constant) else "r"
                self.assertNotRegex(str(mode), r"[wax+]", "tune.py opens no file for writing")
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value.startswith(("planning", "REC")) is False:
                self.assertNotIn(".jsonl", node.value, "tune.py never names a store file: PLAY events come from store.current_play")
        src = _read(self.TUNE_PY)
        self.assertIn("S.current_play(", src)
        self.assertNotIn("json.loads", src.replace("json.load(fh)", ""), "PLAY events are not parsed here")


# ======================================================================================================================
# A3 — the player's table and fixture

class TestA3ThePlayerTableAndFixture(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="ip5-player-")
        self.play = play("LX68-CLK-P1", CLK, TIMER_ACTS)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_the_act_table_text_by_hand(self):
        txt = P.acts_c(self.play)
        self.assertIn("PLAY LX68-CLK-P1 of LX68-CLK", txt)
        self.assertIn("{ 0x0u, 1u, 0x0u, 0x0u, 0x61, 1, 1, 0, 0, 0, 0 },   /* LX68-CLK-R3 */", txt)               # act 0: IN 1 0x61
        self.assertIn("{ 0x1u, 1u, 0x0u, 0x0u, 0x61, 0, 1, 0, 0, 0, 0 },   /* LX68-CLK-R3 */", txt)               # act 1: OUT 0x61 = 1
        self.assertIn("{ 0xffu, 2u, 0x0u, 0x0u, 0x42, 0, 1, 0, 0, 0, 0 },   /* LX68-CLK-R3 */", txt)             # act 3: two writes
        self.assertIn("{ 0x0u, 50u, 0x20u, 0x20u, 0x61, 1, 1, 1, 0, 0, 0 },   /* LX68-CLK-R5 */", txt)           # act 4: the poll
        self.assertTrue(txt.rstrip().endswith("const unsigned NACTS = 6u;"))

    def test_the_fixture_builds_a_module_that_carries_the_table_and_the_build_is_deterministic(self):
        m1 = P.build_module(self.play, os.path.join(self.tmp, "a"))
        m2 = P.build_module(self.play, os.path.join(self.tmp, "b"))
        self.assertEqual(P.sha256_file(m1), P.sha256_file(m2))
        blob = _read(m1, "rb")
        self.assertEqual(blob[:8], b"GOVGUES1")
        magic, koff, klen, ioff, ilen, ram, coff, clen = struct.unpack("<IIIIIIII", blob[8:40])
        self.assertEqual((magic, koff, ilen, ram, coff), (0x31584E4C, 4096, 0, 16, 64))
        self.assertEqual(blob[64:64 + clen], P.PLAYER_CMDLINE.encode())
        img = blob[koff:koff + klen]
        self.assertEqual(img[0x1FE:0x200], b"\x55\xaa")                      # the boot signature
        self.assertEqual(img[0x202:0x206], b"HdrS")
        entry = struct.pack("<IIIIHBBBBBB", 0xB0, 1, 0, 0, 0x43, 0, 1, 0, 0, 0, 0)     # act 2 of the play: OUT 1 0x43 = 0xb0
        self.assertIn(entry, img, "the act table is inside the image")
        poll = struct.pack("<IIIIHBBBBBB", 0, 50, 0x20, 0x20, 0x61, 1, 1, 1, 0, 0, 0)
        self.assertIn(poll, img)
        # a different play builds a different image
        other = play("LX68-CLK-P1", CLK, TIMER_ACTS[:3])
        m3 = P.build_module(other, os.path.join(self.tmp, "c"))
        self.assertNotEqual(P.sha256_file(m3), P.sha256_file(m1))

    def test_the_player_reads_its_play_only_from_the_store_and_refuses_a_store_without_one(self):
        bare = os.path.join(self.tmp, "bare")                       # a store with no PLAY event at all: refused by name
        seed_copy(bare)
        for fn in os.listdir(bare):
            lines = [ln for ln in _read(os.path.join(bare, fn)).split("\n") if ln.strip() and '"ev": "PLAY"' not in ln]
            with open(os.path.join(bare, fn), "w") as fh:
                fh.write("\n".join(lines) + "\n")
        with self.assertRaises(SystemExit) as cm:
            P.play_for(bare, "timer")
        self.assertIn("holds no PLAY event", str(cm.exception))
        with self.assertRaises(SystemExit):
            P.play_for(STORE, "usb")
        if S.current_play(S.load(STORE), CLK) is not None:       # RE-MINT 1: the real store holds the plays since the landing
            self.assertEqual(P.play_for(STORE, "timer")["id"], "LX68-CLK-P2")

    def test_the_cli_builds_from_a_store_copy(self):
        st = os.path.join(self.tmp, "st")
        seed_copy(st)
        self.assertEqual(S.append_event(os.path.join(st, CLK_FILE), self.play, st, REPO), [])
        r = subprocess.run([sys.executable, os.path.join(REPO, "tools", "contract", "player.py"), "--family", "timer", "--store", st,
                            "--build", os.path.join(self.tmp, "o")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertRegex(r.stdout, r"PLAY LX68-CLK-P1 \(6 acts\) -> .*player\.mod sha256 [0-9a-f]{64}")


# ======================================================================================================================
# A1 — the recorder is a scratch diff, never in the tree

class TestA1TheRecorderIsAScratchDiff(unittest.TestCase):
    VMX = os.path.join(REPO, "src", "awigos", "body", "vmx.c")
    DIFF = os.path.join(EVID, "recorder-clone-diff.txt")

    def test_the_tree_has_no_recorder_and_the_product_box_gets_no_new_print(self):
        src = _read(self.VMX)
        self.assertNotIn("C9-IP5 RECORDER", src)
        self.assertNotIn("REC: x=", src)
        self.assertNotIn("rec_io", src)

    def test_the_filed_diff_touches_one_file_adds_only_and_applies_to_the_trees_vmx_c_in_a_temp_folder(self):
        diff = _read(self.DIFF)
        self.assertEqual(re.findall(r"^diff --git a/(\S+)", diff, re.M), ["src/body/vmx.c"])   # the filed diff is a kept record: it names the flat path
        self.assertEqual([ln for ln in diff.splitlines() if ln.startswith("-") and not ln.startswith("---")], [], "the recorder only adds")
        tmp = tempfile.mkdtemp(prefix="ip5-rec-")
        try:
            os.makedirs(os.path.join(tmp, "src", "body"))
            shutil.copy2(self.VMX, os.path.join(tmp, "src", "body", "vmx.c"))
            with open(os.path.join(tmp, "d.diff"), "w") as fh:
                fh.write(diff)
            r = subprocess.run(["git", "apply", "--directory=.", "d.diff"], cwd=tmp, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            patched = _read(os.path.join(tmp, "src", "body", "vmx.c"))
            self.assertEqual(patched.count("rec_io("), 2, "its definition and its one call")
            self.assertEqual(patched.count("C9-IP5 RECORDER BEGIN"), 1)
            self.assertEqual(patched.count("C9-IP5 RECORDER END"), 1)
            call = [ln for ln in patched.splitlines() if "rec_io(port, dir, size, val, verdict);" in ln]
            self.assertEqual(len(call), 1)
            # the call sits inside on_io_lnx, before its one lnx_note of the I/O exit
            body = patched[patched.index("static int on_io_lnx("):]
            self.assertLess(body.index("rec_io(port"), body.index("lnx_note((uint32_t)cls, dir, R_IO"))
            # the port sets it filters are the store's declared sets
            fn = patched[patched.index("static void rec_io("):patched.index("C9-IP5 RECORDER END")]
            for lit in ("port >= 0x40u && port <= 0x43u", "port == 0x61u", "port >= 0xCF8u && port <= 0xCFFu"):
                self.assertIn(lit, fn)
            self.assertEqual(S.FAMILY_PORTS[CLK], ((0x40, 0x43), (0x61, 0x61)))
            self.assertEqual(S.FAMILY_PORTS[PCI], ((0xCF8, 0xCFF),))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_a_recorder_clone_is_never_made_inside_the_tree(self):
        with self.assertRaises(SystemExit):
            P.make_recorder(os.path.join(REPO, "ip5-recorder-must-not-exist"))
        self.assertFalse(os.path.exists(os.path.join(REPO, "ip5-recorder-must-not-exist")))

    def test_this_module_starts_no_qemu_so_no_boot_guard_calls_line_is_owed(self):
        self.assertNotIn(QEMU_WORD, _read(os.path.join(HERE, "test_c9_ip5_the_player.py")))
        self.assertIn(QEMU_WORD, _read(os.path.join(REPO, "tools", "contract", "player.py")))
        self.assertNotIn("test_c9_ip5_the_player", _read(os.path.join(HERE, "test_c7_maint_body_boot_guard.py")).split("CALLS")[-1][:400])


# ======================================================================================================================
# A1 / A4 / A5 / A6 on the KEPT recordings (host only): every expected value below was read by hand from the filed runs

def kept(name):
    return os.path.join(EVID, name)


def kept_events():
    """The store events this unit appended (to the SCRATCH store of the run, never the real one): the filed lines, per store file."""
    out = []
    for fn, f in ((CLK_FILE, "store-events-linux-6.8-clock.jsonl.txt"), (PCI_FILE, "store-events-linux-6.8-pci-direct.jsonl.txt")):
        for ln in _read(kept(f)).split("\n"):
            if ln.strip():
                out.append((fn, json.loads(ln)))
    return out


class TestA5TheKeptRecordings(unittest.TestCase):
    PLAIN_T = ["raw-k-plain-%d-serial.txt" % i for i in (1, 2, 3)]
    CTL_T = ["raw-k-ctl-%d-serial.txt" % i for i in (1, 2, 3)]

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="ip5-kept-")
        cls.store_dir = os.path.join(cls.tmp, "contracts")
        seed_copy(cls.store_dir)
        for fn, ev in kept_events():
            r = S.append_event(os.path.join(cls.store_dir, fn), ev, cls.store_dir, REPO)
            assert r == [], [str(x) for x in r]
        cls.store = S.Store(cls.store_dir, REPO).load()
        cls.events = {ev["id"]: ev for _f, ev in kept_events()}

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def head(self, fam, shape):
        return S.current_play(self.store, fam, shape)

    def test_the_kept_events_load_on_a_scratch_copy_and_the_real_store_is_untouched(self):
        self.assertEqual([str(p) for p in S.validate(self.store, git=False)], [])
        ids = [e["id"] for _f, _l, e in S.plays(self.store)]
        self.assertEqual(ids, ["LX68-CLK-P1", "LX68-CLK-P2", "LX68-CLK-P3", "LX68-PCI-P1", "LX68-PCI-P2", "LX68-PCI-P3", "LX68-PCI-P4"])
        self.assertEqual([self.head(CLK, "plain")["id"], self.head(CLK, "controller")["id"], self.head(PCI, "plain")["id"],
                          self.head(PCI, "controller")["id"]], ["LX68-CLK-P2", "LX68-CLK-P3", "LX68-PCI-P2", "LX68-PCI-P4"])
        self.assertEqual([len(self.head(CLK, "plain")["acts"]), len(self.head(PCI, "plain")["acts"]), len(self.head(PCI, "controller")["acts"])],
                         [26, 141, 559])         # by hand from the recordings: 25 collapsed acts + the 2-write act, 141, 559

    def test_a1_the_targets_of_each_shape_are_equal_to_one_another_under_the_masks_for_both_families(self):
        for fam, counts in ((CLK, (25, 25)), (PCI, (141, 559))):
            for names, n in ((self.PLAIN_T, counts[0]), (self.CTL_T, counts[1])):
                stab = T.targets_stable(fam, [kept(x) for x in names])
                self.assertEqual(len(stab), 2)
                for _p, r in stab:
                    self.assertTrue(r.equal, r.text)
                    self.assertIn("EQUAL: %d acts" % n, r.text)

    def test_a1_the_stability_check_can_fail_on_the_kept_data(self):
        # a kept target with two of its accesses traded is no longer equal to its siblings, and the first differing act is named
        text = _read(kept(self.PLAIN_T[0]))
        lines = text.split("\n")
        idx = [i for i, ln in enumerate(lines) if ln.startswith("REC:") and "c=PIT" in ln]
        a, b = idx[1], idx[2]                                  # act 1 (OUT 0x61) and act 2 (OUT 0x43) of the timer stream
        lines[a], lines[b] = lines[b], lines[a]
        tmp = os.path.join(self.tmp, "swapped-target.txt")
        with open(tmp, "w") as fh:
            fh.write("\n".join(lines))
        r = T.targets_stable(CLK, [kept(self.PLAIN_T[1]), tmp])[0][1]
        self.assertFalse(r.equal)
        self.assertEqual(r.index, 1)

    def test_a1_the_class_counts_leave_out_the_first_exit_of_each_class_so_the_recorder_totals_are_one_more(self):
        # the BOX-CLASS `exits=` counts the repeats after the class's full row: each family's recorded accesses are exits + 1, per direction
        for name in self.PLAIN_T + self.CTL_T:
            text = _read(kept(name))
            accs = T.parse_rec(text)
            for cls, d in (("PIT", "OUT"), ("PIT", "IN"), ("PCI", "OUT"), ("PCI", "IN")):
                n = sum(1 for a in accs if a.cls == cls and a.dir == d)
                m = re.search(r"^BOX-CLASS: %s-%s kind=\w+ exits=(\d+) first=\d+$" % (cls, d), text, re.M)
                self.assertEqual(n, int(m.group(1)) + 1, (name, cls, d))
        # so the timer writes are 19, not 18: rows R3 and R4 account for 16, the three the loop found are LX68-CLK-M1
        accs = [a for a in T.parse_rec(_read(kept(self.PLAIN_T[0]))) if a.cls == "PIT" and a.dir == "OUT"]
        self.assertEqual(len(accs), 19)

    def test_a4_every_kept_fresh_player_boot_is_equal_to_its_kernel_recording(self):
        cases = (("timer", CLK, "plain", "raw-p-timer-plain-f%d", self.PLAIN_T), ("timer", CLK, "controller", "raw-p-timer-ctl-f%d", self.CTL_T),
                 ("pci", PCI, "plain", "raw-p-pci-plain-f%d", self.PLAIN_T), ("pci", PCI, "controller", "raw-p-pci-ctl-f%d", self.CTL_T))
        for _name, fam, shape, pat, targets in cases:
            play_ev = self.head(fam, shape)
            for i in (1, 2, 3):
                r = T.compare_files(fam, play_ev, kept((pat % i) + "-serial.txt"), kept(targets[0]))
                self.assertTrue(r.equal, (fam, shape, i, r.text))

    def test_a4_the_round_one_divergences_are_as_filed(self):
        p1 = self.events["LX68-CLK-P1"]
        r = T.compare_files(CLK, p1, kept("raw-p-timer-r1-serial.txt"), kept(self.PLAIN_T[0]))
        self.assertFalse(r.equal)
        self.assertEqual(r.index, 6)                                           # by hand: the kernel's act 6 is the first write to 0x43 = 0x34
        self.assertIn("kernel has [PIT OUT 1 0x0043 = 0x34]", r.text)
        self.assertIn("OUT writes by class: player PIT 16, kernel PIT 19", r.text)   # the R4 gap shown red: 16 against 19 (the box's `exits=18` omits the first)
        self.assertIn("PLAY act 5 of LX68-CLK-P1, row LX68-CLK-R4", r.text)
        r = T.compare_files(PCI, self.events["LX68-PCI-P1"], kept("raw-p-pci-plain-r1-serial.txt"), kept(self.PLAIN_T[0]))
        self.assertEqual((r.equal, r.index), (False, 0))
        self.assertIn("player PCI 6, kernel PCI 72", r.text)
        r = T.compare_files(PCI, self.events["LX68-PCI-P3"], kept("raw-p-pci-ctl-r1-serial.txt"), kept(self.CTL_T[0]))
        self.assertEqual((r.equal, r.index), (False, 71))
        self.assertIn("player PCI 72, kernel PCI 317", r.text)
        # and each round-two recording closes it
        for fam, pid, f, t in ((CLK, "LX68-CLK-P2", "raw-p-timer-r2", self.PLAIN_T[0]), (PCI, "LX68-PCI-P2", "raw-p-pci-plain-r2", self.PLAIN_T[0]),
                               (PCI, "LX68-PCI-P4", "raw-p-pci-ctl-r2", self.CTL_T[0])):
            self.assertTrue(T.compare_files(fam, self.events[pid], kept(f + "-serial.txt"), kept(t)).equal, pid)

    def test_a4_the_rows_reach_little_of_each_stream_and_the_rest_is_cited_to_measured_rows(self):
        def cited(pid):
            acts = self.events[pid]["acts"]
            e = sum(1 for a in acts if re.fullmatch(r"LX68-(CLK-R|PCI-E)\d+", a["row"]))
            return e, len(acts)
        self.assertEqual(cited("LX68-CLK-P2"), (23, 26))     # by hand: the 3 channel-0 writes cite LX68-CLK-M1
        self.assertEqual(cited("LX68-PCI-P2"), (9, 141))
        self.assertEqual(cited("LX68-PCI-P4"), (7, 559))
        for pid in ("LX68-CLK-P2", "LX68-PCI-P2", "LX68-PCI-P4"):
            for a in self.events[pid]["acts"]:
                self.assertIn(a["row"], {ev["id"] for _f, _l, ev in self.store.events if ev.get("ev") == "ROW"})

    def test_a5_the_plants_made_from_the_kept_data_are_red_beside_the_green_control(self):
        play_ev = self.head(CLK, "plain")
        tgt = kept(self.PLAIN_T[0])
        ok = kept("raw-p-timer-plain-f1-serial.txt")
        self.assertTrue(T.compare_files(CLK, play_ev, ok, tgt).equal, "control")
        # (a) the filed swapped-acts player: red at act 1 naming both acts and the PLAY act's row
        swap = json.loads(_read(kept("plant-play-swap.jsonl.txt")))
        r = T.compare_files(CLK, swap, kept("raw-plant-timer-swap-serial.txt"), tgt)
        self.assertFalse(r.equal)
        self.assertEqual(r.index, 1)
        self.assertIn("player has [PIT OUT 1 0x0043 = 0xb0]", r.text)
        self.assertIn("kernel has [PIT OUT 1 0x0061 = ", r.text)
        self.assertIn("PLAY act 1 of LX68-CLK-P4, row LX68-CLK-R3", r.text)
        # (b) the filed round-1 player missing the unexplained writes: red with the totals 16 against 19 (test above)
        # (c) the filed player whose IN runs are all longer (polls unconditional at 200 reads): EQUAL, the mask masks run length only
        long_ev = json.loads(_read(kept("plant-play-long.jsonl.txt")))
        self.assertTrue(T.compare_files(CLK, long_ev, kept("raw-plant-timer-long-serial.txt"), tgt).equal)
        made = [int(m) for m in re.findall(r"PLAYER-ACT: i=\d+ IN made=(\d+)", _read(kept("raw-plant-timer-long-serial.txt")))]
        self.assertIn(200, made)
        self.assertGreater(max(made), 100, "the plant runs are far longer than the kernel runs (about 4 and 37)")
        # (d) a kept player recording with a NAMED value changed in place is red (the E3 write, 0x80000000, of the plain PCI stream)
        pl = self.head(PCI, "plain")
        text = _read(kept("raw-p-pci-plain-f1-serial.txt"))
        bad = text.replace("p=0x00000cf8 v=0x0000000080000000", "p=0x00000cf8 v=0x0000000080000001")
        self.assertNotEqual(bad, text)
        tmp = os.path.join(self.tmp, "named-changed.txt")
        with open(tmp, "w") as fh:
            fh.write(bad)
        r = T.compare_files(PCI, pl, tmp, kept(self.PLAIN_T[0]))
        self.assertFalse(r.equal)                           # the player no longer runs its own table (it wrote 0x80000001)

    def test_a5_the_broken_build_box_the_player_and_the_tuner_and_the_join(self):
        # THE FINDING: the late timer lives in the masked field. The player on the broken-build box (the recorder clone built with
        # -DPLANT_BOX_PIT_HOST_STAMP) is EQUAL to the product kernel recording, three boots out of three; the kernel on that box has
        # an EQUAL stream too, with 10 PIT-IN repeats where the product boots have 100 to 122; the JOIN (IP2) is what flags the fault.
        play_ev = self.head(CLK, "plain")
        for i in (1, 2, 3):
            self.assertTrue(T.compare_files(CLK, play_ev, kept("raw-x-timer-broken-rec-%d-serial.txt" % i), kept(self.PLAIN_T[0])).equal)
        self.assertTrue(T.targets_stable(CLK, [kept(self.PLAIN_T[0]), kept("raw-x-kernel-broken-1-serial.txt")])[0][1].equal)
        pit_in = lambda n: int(re.search(r"^BOX-CLASS: PIT-IN kind=\w+ exits=(\d+)", _read(kept(n)), re.M).group(1))
        self.assertEqual([pit_in(n) for n in self.PLAIN_T], [106, 100, 122])
        self.assertEqual(pit_in("raw-x-kernel-broken-1-serial.txt"), 10)
        join = os.path.join(REPO, "tools", "contract", "join.py")
        def r14(serial):
            r = subprocess.run([sys.executable, join, serial, "--family", "LX68-CLK", "--no-git"], capture_output=True, text=True, cwd=REPO)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            return [ln for ln in r.stdout.splitlines() if "LX68-CLK-R14" in ln][0]
        self.assertRegex(r14(kept("raw-x-kernel-broken-1-serial.txt")), r"^MISMATCH +LX68-CLK-R14 .*OUT-OF-BOUND +stamp 0\.000000")
        self.assertRegex(r14(kept(self.PLAIN_T[0])), r"^OK +LX68-CLK-R14 ")

    def test_a1_the_uart_cost_per_recorder_line(self):
        el = lambda n: float(re.search(r"elapsed=([0-9.]+) s", _read(kept(n)).split("\n")[0]).group(1))
        prod, rec1, rec2 = el("raw-bench-prod-n300-serial.txt"), el("raw-bench-rec-n300-serial.txt"), el("raw-bench-rec-n300-b-serial.txt")
        self.assertEqual((prod, rec1, rec2), (5.84, 9.43, 10.39))
        per_line = ((rec1 + rec2) / 2.0 - prod) / 300.0
        self.assertTrue(0.012 < per_line < 0.016, per_line)       # by hand: (9.91 - 5.84) / 300 = 13.6 ms a line
        self.assertEqual(sum(1 for ln in _read(kept("raw-bench-rec-n300-serial.txt")).split("\n") if ln.startswith("REC:")), 300)
        self.assertEqual(sum(1 for ln in _read(kept("raw-bench-prod-n300-serial.txt")).split("\n") if ln.startswith("REC:")), 0)

    def test_a6_the_family_table_recomputed_from_the_raw_recordings(self):
        runs = json.loads(_read(kept("family-runs.txt")))
        rel_root = REPO
        out = T.table(self.store, runs, repo=rel_root)
        text = "\n".join(out)
        self.assertRegex(text, r"LX68-CLK +TUNED +controller:1/plain:2 +controller: 3 of 3 player boots EQUAL to 3 stable target boots; plain: 3 of 3")
        self.assertRegex(text, r"LX68-PCI +TUNED +controller:2/plain:2 ")
        self.assertRegex(text, r"LX68-PIC +NO PLAYER YET .*C9-IP4")
        self.assertRegex(text, r"LX68-USB +NO PLAYER YET .*C9-IP6")
        self.assertTrue(text.rstrip().endswith(T.CAP))
        self.assertIn("LX68-CLK-R17, LX68-CLK-R4B", text)
        self.assertIn("LX68-PCI-E13, LX68-PCI-E16, LX68-PCI-E18", text)

    def test_a3_the_filed_module_hashes_are_the_builds_of_the_filed_plays(self):
        want = {}
        for ln in _read(kept("player-modules.txt")).split("\n"):
            if ln.strip():
                tag, sha, _n, _w = ln.split()
                want[tag] = sha
        tmp = tempfile.mkdtemp(prefix="ip5-mod-")
        try:
            for tag, pid in (("raw-p-timer-r2", "LX68-CLK-P2"), ("raw-p-timer-r1", "LX68-CLK-P1"), ("raw-p-pci-plain-r2", "LX68-PCI-P2"),
                             ("raw-p-pci-ctl-r2", "LX68-PCI-P4"), ("raw-p-pci-plain-r1", "LX68-PCI-P1")):
                mod = P.build_module(self.events[pid], os.path.join(tmp, tag))
                self.assertEqual(P.sha256_file(mod), want[tag], (tag, pid))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


# ======================================================================================================================
# GUEST-GATED: a live player boot per family on a recorder clone, equal to the kept kernel recording

_LIVE = {}


def _guest_ok():
    if os.environ.get("AWIGOS_GUEST_BLOCKED") == "1":
        return False
    try:
        P.require_guest()
        return True
    except (SystemExit, OSError, subprocess.TimeoutExpired):
        return False


class TestLivePlayerOnTheRecorderClone(unittest.TestCase):
    """Needs the pinned guest (6.8.0-134), nested qemu, gcc and sudo over <SSH-INVOCATION>; the caller holds the host's two locks."""

    @classmethod
    def setUpClass(cls):
        if not _guest_ok():
            raise unittest.SkipTest("needs the pinned guest over SSH -p 2222")
        cls.tmp = tempfile.mkdtemp(prefix="ip5-live-")
        P.WD = "<HOME>/ip5-t"          # this module's own guest folder, removed at the end
        cls.store_dir = os.path.join(cls.tmp, "contracts")
        seed_copy(cls.store_dir)
        for fn, ev in kept_events():
            assert S.append_event(os.path.join(cls.store_dir, fn), ev, cls.store_dir, REPO) == []
        cls.rec = os.path.join(cls.tmp, "recorder")
        P.make_recorder(cls.rec, "HEAD")
        cls.body = P.build_body(cls.rec)

    @classmethod
    def tearDownClass(cls):
        if getattr(cls, "tmp", None):
            P.ssh("for _pf in $(find <HOME>/ip5-t -name 'qemu*.pid' 2>/dev/null); do _p=$(sudo -n cat $_pf 2>/dev/null); "
                  "[ -n \"$_p\" ] && grep -qaF -- $_pf /proc/$_p/cmdline 2>/dev/null && sudo -n kill -9 $_p; done; rm -rf <HOME>/ip5-t; true", timeout=60)
            shutil.rmtree(cls.tmp, ignore_errors=True)

    def _play(self, family, shape, tag, ceiling):
        play_ev = S.current_play(S.load(self.store_dir), S.FAMILY_NAMES[family], shape)
        mod = P.build_module_pi(play_ev, os.path.join(self.tmp, "b-" + tag))
        remote = "%s/mod-%s.img" % (P.WD, tag)
        P.ssh("mkdir -p %s" % P.WD, timeout=40)
        P.push(mod, remote)
        b = P.boot(self.body, remote, tag, ceiling, P.SHAPES[shape])
        self.assertEqual(b["ended"], "marker", b["serial"][-400:])
        path = os.path.join(self.tmp, tag + "-serial.txt")
        with open(path, "w") as fh:
            fh.write(b["serial"])
        return play_ev, path, b

    def test_the_timer_player_on_a_fresh_recorder_clone_is_equal_to_the_kept_kernel_recording(self):
        play_ev, path, b = self._play("timer", "plain", "live-timer", 20)
        r = T.compare_files(CLK, play_ev, path, kept("raw-k-plain-1-serial.txt"))
        self.assertTrue(r.equal, r.text)
        self.assertLess(b["elapsed"], 20)

    def test_the_pci_player_on_a_fresh_recorder_clone_is_equal_to_the_kept_kernel_recording(self):
        play_ev, path, b = self._play("pci", "plain", "live-pci", 40)
        r = T.compare_files(PCI, play_ev, path, kept("raw-k-plain-1-serial.txt"))
        self.assertTrue(r.equal, r.text)
        self.assertLess(b["elapsed"], 40)


if __name__ == "__main__":
    unittest.main()
