# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (read-only scripts that list, for a plan, the graded expectation rows it cites about the hosted Linux and how firmly
# each is graded, and, for a named machine, the rows no boot has yet settled). NON-GOAL: no offensive capability.
# Full declaration: SCOPE-STATEMENT.md.
"""C9-IP3 — A PLAN CITES ITS COUNTERPART PREMISES AS GRADED ROWS, AND THE UNTESTED ROWS BECOME THE NEXT MACHINE'S PROBE LIST
(planning/exec/C9-IP3-A-PLAN-CITES-ITS-COUNTERPART-PREMISES-AS-GRADED-ROWS-AND-THE-UNTESTED-ROWS-BECOME-THE-NEXT-MACHINES-PROBE-LIST.md;
design/74 v0.4 section 4).

HOST ONLY. No boot, no src, no qemu, no network. Every expected value below is written BY HAND or derived by a SECOND, test-local
reader of the store's raw lines (rule 16: a check that reads its own answer cannot fail). Every store this module writes to is a
scratch COPY of planning/contracts; the real store and the real profile are only read.

  A0  the census: the store is sound, the profile folder is no store file, the id forms the standing plans use.
  A1  tools/contract/premises.py: the cite grammar, the verdict table, the three real plans, --cited-by.
  A2  tools/contract/probelist.py: the check sentence kind by kind, the owner's laptop list, a small scratch profile, the refusals.
  A3  THE READERS CAN FAIL: each plant beside its green control (SETTLED/GUESS flip with the fold, a REFUTED grade, an unknown id, a
      profile naming a family with no rows, a profile omitting lab_can_produce, a CONFIRMED row dropping out of the list, a read-only
      AST check red on a clone with a write added).
  A4  nothing else moves: the store files are byte-equal after every reader ran; the census entry and no boot-guard line.
"""
import ast
import glob
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "tools"))
sys.path.insert(0, HERE)
from contract import join as J  # noqa: E402
from contract import premises as P  # noqa: E402
from contract import probelist as PL  # noqa: E402
from contract import store as S  # noqa: E402

PREMISES_PY = os.path.join(REPO, "tools", "contract", "premises.py")
PROBELIST_PY = os.path.join(REPO, "tools", "contract", "probelist.py")
JOIN_PY = os.path.join(REPO, "tools", "contract", "join.py")
STORE = os.path.join(REPO, "planning/contracts")
MACHINES = os.path.join(REPO, "planning/contract-machines")     # RE-MINT 1: a SIBLING of the store folder, never inside it
MODULE = "test_c9_ip3_premises_and_probelist"

CLOCK, USB = "linux-6.8-clock.jsonl", "linux-6.8-usb-handover.jsonl"
# a record that resolves under the repo root and never moves: line 1 of the store tool is its shebang
RECORD = {"path": "tools/contract/store.py", "line": 1, "quote": "#!/usr/bin/env python3"}

_SCRATCH_ROOT = None


def setUpModule():
    global _SCRATCH_ROOT
    _SCRATCH_ROOT = tempfile.mkdtemp(prefix="ip3-test-")


def tearDownModule():
    shutil.rmtree(_SCRATCH_ROOT, ignore_errors=True)


def _sha_file(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def _store_shas(store_dir=STORE):
    return {fn: _sha_file(os.path.join(store_dir, fn)) for fn in sorted(os.listdir(store_dir)) if fn.endswith(".jsonl")}


def _scratch(name):
    d = os.path.join(_SCRATCH_ROOT, name)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    return d


def _store_copy(name):
    """A scratch copy of the real store (the .jsonl files only): its own folder, with a machines folder beside the store files."""
    d = _scratch(name)
    for fn in os.listdir(STORE):
        if fn.endswith(".jsonl"):
            shutil.copy2(os.path.join(STORE, fn), os.path.join(d, fn))
    os.makedirs(os.path.join(d, "machines"))
    return d


def _append(store_dir, fn, ev):
    bad = S.append_event(os.path.join(store_dir, fn), ev, store_dir, REPO)
    assert not bad, [str(v) for v in bad]


def _cli(script, *args):
    return subprocess.run([sys.executable, script] + list(args), capture_output=True, text=True, cwd=REPO)


def _prem(*args, store=None):
    extra = ["--store", store, "--root", REPO, "--no-git"] if store else []
    return _cli(PREMISES_PY, *(list(args) + extra))


def _probe(machine, store, mdir=None):
    # a scratch store keeps its profiles in its own machines folder; the real store's default is exercised by the laptop tests
    args = ["--machine", machine, "--store", store, "--root", REPO, "--no-git", "--machines-dir", mdir or os.path.join(store, "machines")]
    return _cli(PROBELIST_PY, *args)


def _grade(row, against, grade, graded_by, record=RECORD, strength=None, unreviewed=None):
    unrev = (graded_by == "MODEL") if unreviewed is None else unreviewed
    return {"ev": "GRADE", "row": row, "against": against, "grade": grade, "record": None if grade == "UNTESTED" else dict(record),
            "also": [], "day": "2026-10-10", "graded_by": graded_by, "head": "scratch" if graded_by == "MODEL" else None,
            "unreviewed": unrev, "strength": strength, "note": "scratch"}


# ---------------------------------------------------------------------------- a second, test-local reader of the raw lines


def _raw_events(store_dir):
    out = []
    for fn in sorted(os.listdir(store_dir)):
        if fn.endswith(".jsonl"):
            with open(os.path.join(store_dir, fn), "rb") as fh:
                for ln in fh.read().decode("utf-8").split("\n"):
                    if ln.strip():
                        out.append(json.loads(ln))
    return out


def _raw_fold(store_dir=STORE):
    """{row id: (grade, strength, unreviewed, family)} and the row ids in file order: re-derived here from the raw JSON lines."""
    rows, order, per = {}, [], {}
    for ev in _raw_events(store_dir):
        if ev["ev"] == "ROW" and ev["id"] not in rows:
            rows[ev["id"]] = ev
            order.append(ev["id"])
            per[ev["id"]] = {}
        elif ev["ev"] == "GRADE":
            per[ev["row"]][ev["against"]] = ev
    out = {}
    for rid in order:
        gs = list(per[rid].values())
        kinds = [g["grade"] for g in gs]
        cur = "REFUTED" if "REFUTED" in kinds else "CONFIRMED" if "CONFIRMED" in kinds else "UNTESTED"
        top = [g for g in gs if g["grade"] == cur]
        strength = None
        if cur == "CONFIRMED" and top:
            ss = [g["strength"] for g in top]
            strength = None if None in ss else ("INDIRECT" if "INDIRECT" in ss else "WEAK")
        out[rid] = (cur, strength, any(g["unreviewed"] for g in gs), rows[rid]["family"])
    return out, order


def _verdict_by_hand(grade, strength, unreviewed):
    if grade == "REFUTED":
        return "REFUTED"
    if grade == "UNTESTED" or strength is not None or unreviewed:
        return "GUESS"
    return "SETTLED"


def _heads(text):
    """The row ids of a probe list's numbered rows, in the order printed (a row line starts with `N.`)."""
    out = []
    for ln in text.splitlines():
        parts = ln.split()
        if len(parts) > 2 and parts[0].endswith(".") and parts[0][:-1].isdigit() and parts[2] == "UNTESTED":
            out.append(parts[1])
    return out


def _file_of(store_dir, rid):
    for fn in sorted(os.listdir(store_dir)):
        if fn.endswith(".jsonl"):
            with open(os.path.join(store_dir, fn), "rb") as fh:
                for ln in fh.read().decode("utf-8").split("\n"):
                    if ln.strip() and json.loads(ln).get("id") == rid and json.loads(ln).get("ev") == "ROW":
                        return fn
    raise AssertionError("no ROW %s in %s" % (rid, store_dir))


def _against_of(store_dir, rid):
    """The record-set names of a row's grade events, in file order (empty for a row no grade event names)."""
    return [ev["against"] for ev in _raw_events(store_dir) if ev["ev"] == "GRADE" and ev["row"] == rid]


def _pick(store_dir):
    """(a CONFIRMED row with exactly one grade event, an UNTESTED row with at most one): the rows a flip plant moves, chosen from
    the raw lines of the store as it stands, so the plants stay valid as the store grows."""
    raw, order = _raw_fold(store_dir)
    conf = [r for r in order if raw[r][0] == "CONFIRMED" and len(_against_of(store_dir, r)) == 1]
    unt = [r for r in order if raw[r][0] == "UNTESTED" and len(_against_of(store_dir, r)) <= 1 and raw[r][3] != "LX68-CLK"]
    assert conf and unt
    return conf[0], unt[0]


def _plan_file(prefix):
    hits = sorted(glob.glob(os.path.join(REPO, "planning", "exec", prefix + "-*.md")))
    return hits[0] if hits else None


# ---------------------------------------------------------------------------- A0


class TestA0Census(unittest.TestCase):
    def test_a0_i_the_store_is_sound_and_the_join_selftest_is_green(self):
        self.assertEqual([str(v) for v in S.validate(S.load(), git=True)], [])
        r = _cli(JOIN_PY, "--selftest")
        self.assertEqual(r.returncode, 0, r.stdout[-400:])
        self.assertIn("SELFTEST GREEN", r.stdout)

    def test_a0_iv_the_profile_lives_beside_the_store_never_inside_it(self):
        """Rule 17 (3) and RE-MINT 1: the IP1 and IP5 modules hash every entry of planning/contracts as a FILE, so no subfolder may sit there."""
        entries = os.listdir(STORE)
        self.assertTrue(entries and all(os.path.isfile(os.path.join(STORE, e)) for e in entries), entries)
        self.assertFalse(os.path.exists(os.path.join(STORE, "machines")))
        self.assertEqual(os.path.dirname(MACHINES), os.path.dirname(STORE))
        self.assertEqual(PL.MACHINES_DIR, MACHINES)
        self.assertEqual(PL.default_machines_dir(STORE), MACHINES)
        self.assertTrue(os.path.isfile(os.path.join(MACHINES, "awig-laptop.json")))
        files = S.Store(STORE, REPO).load().files
        self.assertTrue(files and all(f.endswith(".jsonl") for f in files), files)
        r = _cli(os.path.join(REPO, "tools", "contract", "store.py"), "--check")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_a0_ii_the_three_id_forms_that_occur_in_the_standing_plans(self):
        """FULL (LX68-CLK-R14), SHORT (USB-R13) and BARE (R14) occur; only the full one is a cite."""
        text = ["a premise leans on LX68-CLK-R14 and LX68-USB-R9.", "the short form USB-R13 and the bare R14, R3 and E1 are not cites"]
        folds = S.fold(S.load())
        self.assertEqual(P.scan_cites(text), {"LX68-CLK-R14": [1], "LX68-USB-R9": [1]})
        self.assertEqual(P.scan_not_graded(text, folds), {"USB-R13": 1, "R14": 1, "R3": 1, "E1": 1})
        ip2 = _plan_file("C9-IP2")
        self.assertIsNotNone(ip2, "the C9-IP2 plan is not under planning/exec")
        lines = S.read_lines(ip2)
        self.assertEqual(P.scan_cites(lines), {}, "C9-IP2's plan names its rows by the seed's scenario-local numbers, never family-prefixed")
        self.assertGreater(P.scan_not_graded(lines, folds).get("R14", 0), 0)


# ---------------------------------------------------------------------------- A1


class TestA1Premises(unittest.TestCase):
    def test_a1_the_grammar_is_closed(self):
        lines = [
            "x LX68-CLK-R14, LX68-USB-R9; `LX68-CLK-R4B` and LX68-CLK-R4 are two ids",            # 1
            "glued: aLX68-CLK-R1 LX68-CLK-R14s LX68-CLK-R1_ x-LX68-CLK-R2 LX68-CLK-R140",           # 2
            "(LX68-PCI-E7) LX68-PIC-R20.",                                                          # 3
        ]
        got = P.scan_cites(lines)
        self.assertEqual(got, {"LX68-CLK-R14": [1], "LX68-USB-R9": [1], "LX68-CLK-R4B": [1], "LX68-CLK-R4": [1],
                               "LX68-CLK-R140": [2], "LX68-PCI-E7": [3], "LX68-PIC-R20": [3]})
        self.assertNotIn("LX68-CLK-R1", got)       # glued before / after by a letter, digit-less underscore or hyphen
        self.assertNotIn("LX68-CLK-R2", got)

    def test_a1_the_verdict_table_by_hand(self):
        def f(grade, strength=None, unreviewed=False):
            return {"grade": grade, "strength": strength, "unreviewed": unreviewed}
        table = [
            (f("CONFIRMED"), "SETTLED"),
            (f("CONFIRMED", "WEAK"), "GUESS"),
            (f("CONFIRMED", "INDIRECT"), "GUESS"),
            (f("CONFIRMED", None, True), "GUESS"),
            (f("UNTESTED"), "GUESS"),
            (f("UNTESTED", None, True), "GUESS"),
            (f("REFUTED"), "REFUTED"),
        ]
        for fold, want in table:
            self.assertEqual(P.verdict(fold)[0], want, fold)

    def test_a1_every_verdict_on_the_real_store_equals_a_second_readers_fold(self):
        raw, order = _raw_fold()
        text = "\n".join("premise %d leans on %s" % (i, rid) for i, rid in enumerate(order, 1))
        p = _scratch("realplan")
        path = os.path.join(p, "plan.md")
        with open(path, "w") as fh:
            fh.write(text + "\n")
        r = _prem(path)
        self.assertEqual(r.returncode, 0, r.stdout)
        got = {}
        for ln in r.stdout.splitlines():
            parts = ln.split()
            if parts and parts[0] in raw:
                got[parts[0]] = parts[1]
        self.assertEqual(sorted(got), sorted(order))
        for rid in order:
            g, st, un, _fam = raw[rid]
            self.assertEqual(got[rid], _verdict_by_hand(g, st, un), rid)
        self.assertIn("PREMISES: %d id(s) cited, %d row(s)" % (len(order), len(order)), r.stdout)

    def test_a1_three_real_plans(self):
        several, none = _plan_file("C9-IP4"), _plan_file("C9-IP2")
        self.assertTrue(several and none)
        r = _prem(several)
        self.assertEqual(r.returncode, 0, r.stdout)
        cited = [ln.split()[0] for ln in r.stdout.splitlines() if ln.startswith("LX68-")]
        self.assertGreaterEqual(len(cited), 3, r.stdout)
        self.assertIn("PREMISES:", r.stdout)
        r = _prem(none)
        self.assertEqual(r.returncode, 0)
        self.assertIn("no row cited", r.stdout)
        self.assertIn("NOT GRADED", r.stdout)
        # a COPY of a plan with one id changed to an id the store lacks: exit 1, the id named
        d = _scratch("unknown")
        cp = os.path.join(d, "copy.md")
        with open(several) as fh:
            text = fh.read()
        self.assertIn("LX68-USB-R13", text)
        with open(cp, "w") as fh:
            fh.write(text.replace("LX68-USB-R13", "LX68-USB-R913", 1))
        r = _prem(cp)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertRegex(r.stdout, r"LX68-USB-R913\s+UNKNOWN ID")

    def test_a1_cited_by_reaches_the_plans_of_a_row(self):
        plans = _scratch("plans")
        for fn, body in (("a.md", "leans on LX68-CLK-R14 here\nand again LX68-CLK-R14\n"), ("b.md", "only LX68-CLK-R1\n"),
                         ("c.md", "R14 bare, LX68-CLK-R140 unknown id, LX68-CLK-R4B\n"), ("d.txt", "LX68-CLK-R14 but not markdown\n")):
            with open(os.path.join(plans, fn), "w") as fh:
                fh.write(body)
        r = _cli(PREMISES_PY, "--cited-by", "LX68-CLK-R14", "--plans", plans)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("CITED BY 1 plan(s)", r.stdout)
        self.assertIn("a.md   lines 1,2", r.stdout)
        self.assertNotIn("b.md", r.stdout)
        self.assertNotIn("c.md", r.stdout)       # R140 and a bare R14 are not R14
        self.assertNotIn("d.txt", r.stdout)
        r = _cli(PREMISES_PY, "--cited-by", "LX68-PIC-R5", "--plans", plans)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("none:", r.stdout)
        r = _cli(PREMISES_PY, "--cited-by", "LX68-XYZ-R5", "--plans", plans)
        self.assertEqual(r.returncode, 1)
        self.assertIn("UNKNOWN ID LX68-XYZ-R5", r.stdout)

    def test_a1_cited_by_on_the_real_plans_names_this_units_plan(self):
        r = _cli(PREMISES_PY, "--cited-by", "LX68-CLK-R14")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("C9-IP3-A-PLAN-CITES", r.stdout)

    def test_a1_a_play_id_is_not_a_row_and_is_not_unknown(self):
        plays = [ev["id"] for ev in _raw_events(STORE) if ev["ev"] == "PLAY"]
        if not plays:
            self.skipTest("the store holds no PLAY event")
        d = _scratch("playplan")
        path = os.path.join(d, "p.md")
        with open(path, "w") as fh:
            fh.write("the play %s runs the rows\n" % plays[0])
        r = _prem(path)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertRegex(r.stdout, plays[0] + r"\s+NOT A ROW")

    def test_a1_bare_and_short_forms_are_listed_not_graded(self):
        d = _scratch("bare")
        path = os.path.join(d, "p.md")
        with open(path, "w") as fh:
            fh.write("a bare R14 and a short USB-R13 and R14 again\n")
        r = _prem(path)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("no row cited", r.stdout)
        self.assertIn("R14 x2", r.stdout)
        self.assertIn("USB-R13 x1", r.stdout)


# ---------------------------------------------------------------------------- A2


class TestA2Probelist(unittest.TestCase):
    def test_a2_the_check_sentence_kind_by_kind(self):
        cs = PL.check_sentence
        self.assertEqual(cs({"kind": "line_present", "regex": "ab+c"})[0], "a line matching /ab+c/ is printed")
        self.assertEqual(cs({"kind": "line_absent", "regex": "bad"})[0], "no line matching /bad/ is printed")
        self.assertEqual(cs({"kind": "order", "regex_a": "A", "regex_b": "B"})[0],
                         "the first line matching /A/ is printed before the first line matching /B/")
        self.assertEqual(cs({"kind": "count_between", "class": "PIT-OUT", "lo": 14, "hi": 20})[0],
                         "the BOX-CLASS line of class PIT-OUT reports an exits= count between 14 and 20")
        self.assertEqual(cs({"kind": "count_between", "class": "PIT-OUT", "lo": 14, "hi": None})[0],
                         "the BOX-CLASS line of class PIT-OUT reports an exits= count of at least 14")
        self.assertEqual(cs({"kind": "first_adjacent", "class_a": "X", "class_b": "Y"})[0],
                         "the BOX-CLASS lines of X and Y report first= values one apart (the second is the first plus one)")
        self.assertEqual(cs({"kind": "stamp_min", "regex": "tsc", "seconds": 0.001})[0],
                         "the first stamped console line matching /tsc/ carries a printk stamp of at least 0.001 seconds")
        self.assertEqual(cs({"kind": "stamp_max", "regex": "tsc", "seconds": 2})[0],
                         "the first stamped console line matching /tsc/ carries a printk stamp of at most 2 seconds")
        s = cs({"kind": "line_present", "regex": "r", "when": {"serial_has": "xhci", "irq_delivered_min": 3}})[0]
        self.assertEqual(s, "a line matching /r/ is printed (judged only where a line matching /xhci/ is in the serial and "
                            "BOX-IRQ reports delivered= at least 3)")

    def test_a2_a_malformed_check_is_needs_a_check_with_its_reason(self):
        for bad in ({"kind": "nope"}, {"kind": "line_present"}, {"kind": "line_present", "regex": "x", "extra": 1}, "str"):
            sent, why = PL.check_sentence(bad)
            self.assertIsNone(sent)
            self.assertTrue(why, bad)

    def test_a2_the_owners_laptop_list(self):
        raw, order = _raw_fold()
        r = _cli(PROBELIST_PY, "--machine", "awig-laptop")
        self.assertEqual(r.returncode, 0, r.stdout)
        heads = _heads(r.stdout)
        # C9-MAINT-18 (a pin on a LOCATION re-pointed): the expected list is the UNTESTED rows of the families the PROFILE names,
        # read from the profile file, and the eight families the laptop must cover are named here so a profile that drops one
        # still reds (the first assertion alone would pass on any profile). A later unit that widens the laptop edits this list.
        with open(os.path.join(MACHINES, "awig-laptop.json"), encoding="utf-8") as fh:
            profile_families = json.load(fh)["families"]
        named_eight = {"LX68-USB", "LX68-CLK", "LX68-PCI", "LX6812-XHCI", "LX6812-USBC", "LX6812-UST", "LX6812-SD", "LX6812-HID"}
        self.assertEqual(sorted(named_eight - set(profile_families)), [])
        want_set = {rid for rid, v in raw.items() if v[3] in profile_families and v[0] == "UNTESTED"}
        self.assertEqual(set(heads), want_set)
        self.assertEqual(len(heads), len(set(heads)))
        # no CONFIRMED or REFUTED row is listed
        self.assertFalse([h for h in heads if raw[h][0] != "UNTESTED"])
        # the owner's order: R9, R10, R11, R19, R20 first (those of them still UNTESTED, in that order, before every other row)
        first5 = ["LX68-USB-R%d" % i for i in (9, 10, 11, 19, 20)]
        still = [x for x in first5 if x in want_set]
        self.assertEqual(heads[:len(still)], still)
        # each listed row names whether the lab can produce it
        self.assertEqual(r.stdout.count("lab can produce:"), len(heads))
        for x in still:
            self.assertEqual(raw[x][3], "LX68-USB")
        # the sentence a boot must print, or NEEDS A CHECK where the row has none
        self.assertEqual(r.stdout.count("boot must print:"), len(heads))
        self.assertIn("NOT A ROW", r.stdout)
        self.assertIn("high BAR", r.stdout)

    def test_a2_the_laptop_profile_is_valid_against_the_real_store(self):
        folds = S.fold(S.load())
        prof, bad = PL.load_profile(os.path.join(MACHINES, "awig-laptop.json"), "awig-laptop", folds)
        self.assertEqual(bad, [])
        self.assertEqual(prof["order"][:5], ["LX68-USB-R%d" % i for i in (9, 10, 11, 19, 20)])
        for rid in prof["order"]:
            self.assertIn(rid, prof["lab_can_produce"])
        for ent in prof["lab_can_produce"].values():
            self.assertIn(ent["value"], ("yes", "no", "unknown"))
            self.assertTrue(ent["reason"].strip())

    def _small(self, name):
        """A scratch store copy and a SMALL profile: two families, three rows in `order` (the first UNTESTED rows read from the raw lines)."""
        d = _store_copy(name)
        raw, order = _raw_fold(d)
        pci = [rid for rid in order if raw[rid][3] == "LX68-PCI" and raw[rid][0] == "UNTESTED"]
        usb = [rid for rid in order if raw[rid][3] == "LX68-USB" and raw[rid][0] == "UNTESTED"]
        self.assertGreaterEqual(len(pci), 2)
        self.assertGreaterEqual(len(usb), 2)
        listed = [usb[1], pci[0], usb[0]]
        prof = {"machine": "small", "families": ["LX68-PCI", "LX68-USB"], "order": listed,
                "lab_can_produce": {rid: {"value": "unknown", "reason": "scratch"} for rid in listed}}
        return d, raw, order, prof, listed

    def _write_profile(self, d, prof, name="small"):
        with open(os.path.join(d, "machines", name + ".json"), "w") as fh:
            json.dump(prof, fh)

    def test_a2_a_small_profile_shows_the_order_and_the_family_sweep(self):
        d, raw, order, prof, listed = self._small("small1")
        self._write_profile(d, prof)
        r = _probe("small", d)
        self.assertEqual(r.returncode, 0, r.stdout)
        heads = _heads(r.stdout)
        rest_pci = [x for x in order if raw[x][3] == "LX68-PCI" and raw[x][0] == "UNTESTED" and x not in listed]
        rest_usb = [x for x in order if raw[x][3] == "LX68-USB" and raw[x][0] == "UNTESTED" and x not in listed]
        self.assertEqual(heads, listed + rest_pci + rest_usb)
        # every row listed by `order` has its entry; the swept rows print UNSET, never a guess
        self.assertEqual(r.stdout.count("UNSET"), len(rest_pci) + len(rest_usb))
        # reversing the families moves the sweep, not the order
        prof2 = dict(prof, families=["LX68-USB", "LX68-PCI"])
        self._write_profile(d, prof2)
        r2 = _probe("small", d)
        heads2 = _heads(r2.stdout)
        self.assertEqual(heads2, listed + rest_usb + rest_pci)

    def test_a2_a_check_bearing_untested_row_prints_its_sentence(self):
        d, raw, order, prof, listed = self._small("small2")
        template = [ev for ev in _raw_events(d) if ev["ev"] == "ROW" and ev["id"] == "LX68-USB-R9"][0]
        row = dict(template, id="LX68-USB-R99", provenance={"class": "HAND"},
                   check={"kind": "line_present", "regex": "xhci_hcd handoff done", "when": {"serial_has": "xhci"}})
        _append(d, USB, row)
        prof["order"] = ["LX68-USB-R99"]
        prof["lab_can_produce"] = {"LX68-USB-R99": {"value": "yes", "reason": "scratch"}}
        self._write_profile(d, prof)
        r = _probe("small", d)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("boot must print: a line matching /xhci_hcd handoff done/ is printed (judged only where a line matching "
                      "/xhci/ is in the serial)", r.stdout)
        self.assertIn("lab can produce: yes (scratch)", r.stdout)
        self.assertEqual(_heads(r.stdout)[0], "LX68-USB-R99")

    def test_a2_the_other_refusals_and_the_cannot_run_cases(self):
        d, raw, order, prof, listed = self._small("small3")

        def refused(p, want, name="small"):
            self._write_profile(d, p, name)
            r = _probe(name, d)
            self.assertEqual(r.returncode, 1, (want, r.stdout))
            self.assertIn("PROFILE REFUSED", r.stdout)
            self.assertIn(want, r.stdout)

        refused(dict(prof, order=listed + [listed[0]]), "lists a row twice")
        refused(dict(prof, order=["LX68-USB-R9999"], lab_can_produce={"LX68-USB-R9999": {"value": "no", "reason": "x"}}),
                "is not a row of the store")
        refused(dict(prof, families=["LX68-USB"]), "a row of the family LX68-PCI, which the profile does not list")
        refused(dict(prof, extra=1), "the unknown key 'extra'")
        refused({k: v for k, v in prof.items() if k != "families"}, "the profile has no key 'families'")
        refused(dict(prof, machine="other"), "names the machine 'other'")
        bad_ent = {k: dict(v) for k, v in prof["lab_can_produce"].items()}
        bad_ent[listed[0]] = {"value": "maybe", "reason": "x"}
        refused(dict(prof, lab_can_produce=bad_ent), "is not yes, no or unknown")
        bad_ent[listed[0]] = {"value": "no", "reason": "  "}
        refused(dict(prof, lab_can_produce=bad_ent), "carries no reason")
        refused(dict(prof, named_caps=[{"name": "n", "source": "s", "row": "LX68-NOPE-R1"}]), "which the store lacks")
        with open(os.path.join(d, "machines", "broken.json"), "w") as fh:
            fh.write("{not json")
        r = _probe("broken", d)
        self.assertEqual(r.returncode, 1)
        self.assertIn("is not JSON", r.stdout)
        r = _probe("../small", d)
        self.assertEqual(r.returncode, 1)
        self.assertIn("is not a plain name", r.stdout)
        r = _probe("absent", d)
        self.assertEqual(r.returncode, 1)
        self.assertIn("cannot be read", r.stdout)
        # the machines folder missing, and a store that fails the store's own validator: the emitter cannot run (exit 2)
        r = _probe("small", d, mdir=os.path.join(d, "no-such-folder"))
        self.assertEqual(r.returncode, 2)
        with open(os.path.join(d, CLOCK), "ab") as fh:
            fh.write(b"\n")
        r = _probe("small", d)
        self.assertEqual(r.returncode, 2)
        self.assertIn("CANNOT RUN", r.stdout)


# ---------------------------------------------------------------------------- A3


class TestA3ThePlantsBesideTheirControls(unittest.TestCase):
    def _plan(self, name, *ids):
        d = _scratch(name)
        path = os.path.join(d, "plan.md")
        with open(path, "w") as fh:
            fh.write("the premise leans on %s.\n" % " and on ".join(ids))
        return path

    def _v(self, path, store=None):
        r = _prem(path, store=store)
        self.assertEqual(r.returncode, 0, r.stdout)
        out = {}
        for ln in r.stdout.splitlines():
            parts = ln.split()
            if parts and parts[0].startswith("LX68-"):
                out[parts[0]] = parts[1]
        return out

    def test_a3_the_real_store_control_each_cite_is_graded_as_a_second_reader_grades_it(self):
        raw, _o = _raw_fold()
        conf, unt = _pick(STORE)
        got = self._v(self._plan("real", conf, unt))
        for rid in (conf, unt):
            self.assertEqual(got[rid], _verdict_by_hand(*raw[rid][:3]), rid)

    def test_a3_the_verdict_follows_the_fold_settled_guess_refuted(self):
        a = _store_copy("flipA")
        conf, unt = _pick(a)
        plan = self._plan("flip", conf, unt)
        conf_set, conf_file = _against_of(a, conf)[0], _file_of(a, conf)
        unt_sets = _against_of(a, unt)
        unt_set, unt_file = (unt_sets[0] if unt_sets else "C9-IP3-scratch"), _file_of(a, unt)
        # A: a reviewed (HAND) CONFIRMED grade against the SAME record set replaces the model's own: SETTLED. An UNTESTED row that a
        # hand confirms becomes SETTLED too
        _append(a, conf_file, _grade(conf, conf_set, "CONFIRMED", "HAND"))
        _append(a, unt_file, _grade(unt, unt_set, "CONFIRMED", "HAND"))
        self.assertEqual(self._v(plan, a), {conf: "SETTLED", unt: "SETTLED"})
        # B: an UNTESTED grade event of a model's own, against ANOTHER record set, flips the row back to GUESS (the fold, not a cache)
        b = _store_copy("flipB")
        for fn in (conf_file, unt_file):
            shutil.copy2(os.path.join(a, fn), os.path.join(b, fn))
        _append(b, conf_file, _grade(conf, "C9-IP3-scratch", "UNTESTED", "MODEL"))
        self.assertEqual(self._v(plan, b), {conf: "GUESS", unt: "SETTLED"})
        # C: a reviewed REFUTED grade: the row prints REFUTED, exit 0 (the reader never gates)
        c = _store_copy("flipC")
        for fn in (conf_file, unt_file):
            shutil.copy2(os.path.join(a, fn), os.path.join(c, fn))
        _append(c, conf_file, _grade(conf, conf_set, "REFUTED", "HAND"))
        self.assertEqual(self._v(plan, c), {conf: "REFUTED", unt: "SETTLED"})
        # D: a weak hand confirmation is a GUESS
        w = _store_copy("flipW")
        _append(w, unt_file, _grade(unt, unt_set, "CONFIRMED", "HAND", strength="WEAK"))
        self.assertEqual(self._v(plan, w)[unt], "GUESS")

    def test_a3_the_store_itself_refuses_the_loosening_so_the_plant_uses_another_record_set(self):
        base = _store_copy("loosen")
        conf, _u = _pick(base)
        fn, against = _file_of(base, conf), _against_of(base, conf)[0]
        _append(base, fn, _grade(conf, against, "CONFIRMED", "HAND"))
        bad = S.append_event(os.path.join(base, fn), _grade(conf, against, "UNTESTED", "MODEL"), base, REPO)
        self.assertTrue([v for v in bad if v.rule == "NEVER-LOOSENS"], [str(v) for v in bad])

    def test_a3_an_unknown_id_exits_1_and_a_broken_store_cannot_run(self):
        conf, _u = _pick(STORE)
        d = _scratch("unk")
        path = os.path.join(d, "plan.md")
        with open(path, "w") as fh:
            fh.write("leans on %s and LX68-CLK-R914\n" % conf)
        r = _prem(path)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertRegex(r.stdout, r"LX68-CLK-R914\s+UNKNOWN ID")
        self.assertRegex(r.stdout, conf + r"\s+(GUESS|SETTLED)")
        broken = _store_copy("brokenstore")
        with open(os.path.join(broken, CLOCK), "ab") as fh:
            fh.write(b"\n")
        r = _prem(path, store=broken)
        self.assertEqual(r.returncode, 2, r.stdout)
        self.assertIn("CANNOT RUN", r.stdout)
        r = _prem(os.path.join(d, "nope.md"))
        self.assertEqual(r.returncode, 2)
        self.assertIn("unreadable", r.stdout)

    def test_a3_a_profile_naming_a_family_with_no_rows_exits_1_naming_it(self):
        d = _store_copy("nofamily")
        good = {"machine": "m", "families": ["LX68-USB"], "order": [], "lab_can_produce": {}}
        with open(os.path.join(d, "machines", "m.json"), "w") as fh:
            json.dump(good, fh)
        r = _probe("m", d)
        self.assertEqual(r.returncode, 0, r.stdout)       # the control: the same profile with a real family lists
        with open(os.path.join(d, "machines", "m.json"), "w") as fh:
            json.dump(dict(good, families=["LX68-USB", "LX68-GHOST"]), fh)
        r = _probe("m", d)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("the family LX68-GHOST, which has no row in the store", r.stdout)

    def _two_untested(self, d, fam="LX68-USB"):
        raw, order = _raw_fold(d)
        ids = [rid for rid in order if raw[rid][3] == fam and raw[rid][0] == "UNTESTED"]
        self.assertGreaterEqual(len(ids), 2)
        return ids[0], ids[1]

    def test_a3_a_profile_omitting_lab_can_produce_for_a_listed_row_is_refused(self):
        d = _store_copy("omit")
        r9, _r10 = self._two_untested(d)
        prof = {"machine": "m", "families": ["LX68-USB"], "order": [r9], "lab_can_produce": {r9: {"value": "no", "reason": "scratch"}}}
        with open(os.path.join(d, "machines", "m.json"), "w") as fh:
            json.dump(prof, fh)
        self.assertEqual(_probe("m", d).returncode, 0)    # control
        prof["lab_can_produce"] = {}
        with open(os.path.join(d, "machines", "m.json"), "w") as fh:
            json.dump(prof, fh)
        r = _probe("m", d)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("omits lab_can_produce for the row it lists, %s" % r9, r.stdout)

    def test_a3_a_row_confirmed_in_a_scratch_store_drops_out_of_the_probe_list(self):
        d = _store_copy("dropout")
        a, b = self._two_untested(d)
        prof = {"machine": "m", "families": ["LX68-USB"], "order": [a, b],
                "lab_can_produce": {a: {"value": "no", "reason": "s"}, b: {"value": "no", "reason": "s"}}}
        with open(os.path.join(d, "machines", "m.json"), "w") as fh:
            json.dump(prof, fh)
        before = _heads(_probe("m", d).stdout)
        self.assertEqual(before[:2], [a, b])
        sets = _against_of(d, a) or ["C9-IP3-scratch"]
        _append(d, _file_of(d, a), _grade(a, sets[0], "CONFIRMED", "HAND"))
        out = _probe("m", d).stdout
        after = _heads(out)
        self.assertNotIn(a, after)
        self.assertEqual(after[0], b)
        self.assertIn("1 of them named first", out)
        # a REFUTED row is known too, and drops out
        sets = _against_of(d, b) or ["C9-IP3-scratch"]
        _append(d, _file_of(d, b), _grade(b, sets[0], "REFUTED", "HAND"))
        self.assertNotIn(b, _heads(_probe("m", d).stdout))

    def test_a3_cited_by_on_an_id_no_plan_cites_prints_none_and_exits_0(self):
        plans = _scratch("noplans")
        with open(os.path.join(plans, "x.md"), "w") as fh:
            fh.write("nothing here cites a row\n")
        r = _cli(PREMISES_PY, "--cited-by", "LX68-CLK-R14", "--plans", plans)
        self.assertEqual(r.returncode, 0)
        self.assertIn("none:", r.stdout)
        self.assertNotIn("CITED BY", r.stdout)

    # ---- the read-only check is an AST test, and it is red on a clone with a write added
    WRITE_ATTRS = {"write", "writelines", "truncate"}
    OS_WRITES = {"remove", "unlink", "rmdir", "rename", "replace", "makedirs", "mkdir", "removedirs", "system", "popen"}
    BAD_IMPORTS = {"subprocess", "shutil", "socket", "tempfile", "urllib", "http", "ftplib", "ctypes"}

    def _offences(self, source):
        out = []
        for node in ast.walk(ast.parse(source)):
            if isinstance(node, ast.Import):
                out += ["import %s" % a.name for a in node.names if a.name.split(".")[0] in self.BAD_IMPORTS]
            elif isinstance(node, ast.ImportFrom) and (node.module or "").split(".")[0] in self.BAD_IMPORTS:
                out.append("from %s" % node.module)
            elif isinstance(node, ast.Call):
                fn = node.func
                if isinstance(fn, ast.Name) and fn.id == "open":
                    mode = node.args[1] if len(node.args) > 1 else next((k.value for k in node.keywords if k.arg == "mode"), None)
                    if isinstance(mode, ast.Constant) and isinstance(mode.value, str) and set(mode.value) & set("wax+"):
                        out.append("open for write")
                    elif mode is not None and not isinstance(mode, ast.Constant):
                        out.append("open with a computed mode")
                elif isinstance(fn, ast.Attribute):
                    if fn.attr in self.WRITE_ATTRS:
                        out.append(".%s" % fn.attr)
                    elif isinstance(fn.value, ast.Name) and fn.value.id == "os" and fn.attr in self.OS_WRITES:
                        out.append("os.%s" % fn.attr)
        return out

    def test_a3_the_readers_write_nothing_and_the_check_can_fail(self):
        for path in (PREMISES_PY, PROBELIST_PY):
            with open(path) as fh:
                src = fh.read()
            self.assertEqual(self._offences(src), [], path)
            self.assertTrue(self._offences(src + "\nopen('x', 'w').write('1')\n"), "the check must be red on an open-for-write")
            self.assertTrue(self._offences(src + "\nimport shutil\n"))
            self.assertTrue(self._offences(src + "\nimport os\nos.remove('x')\n"))
            self.assertTrue(self._offences(src + "\nfh.write('x')\n"))


# ---------------------------------------------------------------------------- A4


class TestA4NothingElseMoves(unittest.TestCase):
    def test_a4_the_store_files_are_byte_equal_after_every_reader_ran(self):
        before = _store_shas()
        self.assertTrue(before)
        plans = sorted(glob.glob(os.path.join(REPO, "planning", "exec", "C9-IP*.md")))
        for p in plans:
            _prem(p)
        _cli(PREMISES_PY, "--cited-by", "LX68-CLK-R14")
        _cli(PROBELIST_PY, "--machine", "awig-laptop")
        self.assertEqual(_store_shas(), before)

    def test_a4_the_profile_is_data_with_no_store_event_in_it(self):
        with open(os.path.join(MACHINES, "awig-laptop.json"), "rb") as fh:
            raw = fh.read()
        prof = json.loads(raw.decode())
        self.assertNotIn("ev", prof)
        self.assertIn("awig-laptop.json", os.listdir(MACHINES))

    def test_a4_the_census_entry_names_this_module_and_the_module_holds_its_binding_read(self):
        import suite_classes as SC
        cls, read = SC.SUITE_CLASSES[MODULE]
        self.assertEqual(cls, SC.TREE_BOUND)
        with open(os.path.join(HERE, MODULE + ".py")) as fh:
            self.assertIn(read, fh.read())
        # a host-only module: it starts no guest, so it owes no boot-guard CALLS line
        with open(os.path.join(HERE, "test_c7_maint_body_boot_guard.py")) as fh:
            self.assertNotIn(MODULE, fh.read())


if __name__ == "__main__":
    unittest.main()
