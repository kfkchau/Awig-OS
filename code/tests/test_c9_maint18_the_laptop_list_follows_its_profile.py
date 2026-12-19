# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (a machine profile naming the store families a first boot exercises, and the read-only emitter that lists the
# rows of those families no boot has settled). NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""C9-MAINT-18 — THE LAPTOP'S LIST FOLLOWS ITS PROFILE, AND THE PROFILE COVERS THE ROAD FAMILIES
(planning/exec/C9-MAINT-18-THE-LAPTOP-LIST-COVERS-THE-ROAD-FAMILIES-AND-THE-README-NAMES-EVERY-STORE-FILE.md).

HOST ONLY. No boot, no ssh, no guest. It reads planning/contract-machines/awig-laptop.json and the store AS FOUND and runs the
read-only emitter tools/contract/probelist.py on scratch copies of the profile. SIZE-INDEPENDENT: it copies no store total and no
row count; the expected list is computed from the raw store lines by a reader of this module's own (it shares no code with the tool).

  T1  the landed profile: the emitter accepts it; the rows printed are exactly the UNTESTED rows of the families the PROFILE
      names (read from the profile file, not written here); every `order` id is printed unless the store has since settled it;
      each printed row carries a `lab can produce:` and a `boot must print:` line; none is UNSET.
  T2  the laptop must cover eight families (the three seed families and the five road families, NAMED_EIGHT below): a profile
      that drops one is ACCEPTED by the emitter (it is a lawful profile) and the named-eight check names the dropped family.
  T3  the profile's schema refusals the road rows rely on, each on a scratch copy beside the green control: a road id in `order`
      with no `lab_can_produce` entry, an empty reason, a blank reason, a family with no row, an `order` id the store lacks:
      each REFUSED (exit 1) naming its cause.
  T4  the landed content: the five USB ids first, then the sixteen road ids in the plan's order, each with the value mtr set
      (F3) and a reason; the 26 older entries of lab_can_produce and named_caps are the bytes they were (a digest).
  T5  the census entry: the module is declared tree-bound with its binding read, and owes no boot-guard CALLS line.

A later unit that widens the laptop's families edits NAMED_EIGHT on purpose, which is the point of naming it.
"""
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
sys.path.insert(0, HERE)

STORE = os.path.join(REPO, "planning/contracts")
MACHINES = os.path.join(REPO, "planning/contract-machines")     # the profiles folder, a SIBLING of the store folder
PROBELIST_PY = os.path.join(REPO, "tools", "contract", "probelist.py")
MODULE = "test_c9_maint18_the_laptop_list_follows_its_profile"

# the eight families the owner's laptop must cover: the three seed families and the five road families
NAMED_EIGHT = ("LX68-USB", "LX68-CLK", "LX68-PCI", "LX6812-XHCI", "LX6812-USBC", "LX6812-UST", "LX6812-SD", "LX6812-HID")

USB_FIRST_FIVE = ["LX68-USB-R%d" % i for i in (9, 10, 11, 19, 20)]
# plan F3 (mtr): the sixteen road ids in the order the profile lists them, and the value each carries
ROAD_YES = ["LX6812-XHCI-R13", "LX6812-XHCI-R24", "LX6812-XHCI-R33", "LX6812-XHCI-R34", "LX6812-XHCI-R36", "LX6812-XHCI-R38",
            "LX6812-XHCI-R42", "LX6812-USBC-R7", "LX6812-UST-R14", "LX6812-UST-R15",
            "LX6812-HID-R7", "LX6812-HID-R8", "LX6812-HID-R9", "LX6812-HID-R10"]
ROAD_UNKNOWN = ["LX6812-UST-R16", "LX6812-SD-R15"]
# sha256 of json.dumps(<the 26 entries the profile carried before this unit, sort_keys, compact>) and of named_caps, as they were
OLD_LAB_DIGEST = "12661a504925c012cc5431502d5668bbdbfee2e1ce0561ceeea2e90b1f230721"
NAMED_CAPS_DIGEST = "b3b4d2c7961b7e04869ba6f6e49301eb93437ae1ad96d3c4d82dfb316ab17dae"

_SCRATCH = None


def setUpModule():
    global _SCRATCH
    _SCRATCH = tempfile.mkdtemp(prefix="maint18-test-")


def tearDownModule():
    shutil.rmtree(_SCRATCH, ignore_errors=True)


def _digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def _profile(machines_dir=MACHINES):
    with open(os.path.join(machines_dir, "awig-laptop.json"), encoding="utf-8") as fh:
        return json.load(fh)


def _scratch_profile(name, prof):
    d = os.path.join(_SCRATCH, name)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "awig-laptop.json"), "w", encoding="utf-8") as fh:
        json.dump(prof, fh, indent=1)
        fh.write("\n")
    return d


def _emit(machines_dir):
    return subprocess.run([sys.executable, PROBELIST_PY, "--machine", "awig-laptop", "--machines-dir", machines_dir],
                          capture_output=True, text=True, cwd=REPO)


def _raw_fold():
    """{row id: (current grade, family)} and the ids in file order, read from the raw JSON lines of the real store. The current
    grade is the store's rule: the newest grade per record set; REFUTED beats CONFIRMED beats UNTESTED."""
    rows, order, per = {}, [], {}
    for fn in sorted(os.listdir(STORE)):
        if not fn.endswith(".jsonl"):
            continue
        with open(os.path.join(STORE, fn), "rb") as fh:
            for ln in fh.read().decode("utf-8").split("\n"):
                if not ln.strip():
                    continue
                ev = json.loads(ln)
                if ev["ev"] == "ROW" and ev["id"] not in rows:
                    rows[ev["id"]] = ev
                    order.append(ev["id"])
                    per[ev["id"]] = {}
                elif ev["ev"] == "GRADE":
                    per[ev["row"]][ev["against"]] = ev
    out = {}
    for rid in order:
        kinds = [g["grade"] for g in per[rid].values()]
        cur = "REFUTED" if "REFUTED" in kinds else "CONFIRMED" if "CONFIRMED" in kinds else "UNTESTED"
        out[rid] = (cur, rows[rid]["family"])
    return out, order


def _heads(text):
    """The row ids of the numbered rows of a probe list, in the order printed."""
    out = []
    for ln in text.splitlines():
        parts = ln.split()
        if len(parts) > 2 and parts[0].endswith(".") and parts[0][:-1].isdigit() and parts[2] == "UNTESTED":
            out.append(parts[1])
    return out


def laptop_list_problems(machines_dir):
    """Every way the list the emitter prints for the profile in `machines_dir` fails the standing expectations; [] is green.
    The expected set is the UNTESTED rows of the families the PROFILE names, computed from the raw store lines."""
    prof = _profile(machines_dir)
    r = _emit(machines_dir)
    if r.returncode != 0:
        return ["emitter exit %d: %s" % (r.returncode, r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr.strip()[-200:])]
    problems = []
    dropped = [f for f in NAMED_EIGHT if f not in prof["families"]]
    if dropped:
        problems.append("the profile drops a family the laptop must cover: %s" % ", ".join(dropped))
    fold, order = _raw_fold()
    heads = _heads(r.stdout)
    want = [rid for rid in order if fold[rid][1] in prof["families"] and fold[rid][0] == "UNTESTED"]
    if set(heads) != set(want):
        problems.append("printed rows differ from the UNTESTED rows of the profile's families: missing %s, extra %s"
                        % (sorted(set(want) - set(heads)), sorted(set(heads) - set(want))))
    if len(heads) != len(set(heads)):
        problems.append("a row is printed twice")
    if r.stdout.count("lab can produce:") != len(heads):
        problems.append("lab can produce: lines %d, rows %d" % (r.stdout.count("lab can produce:"), len(heads)))
    if r.stdout.count("boot must print:") != len(heads):
        problems.append("boot must print: lines %d, rows %d" % (r.stdout.count("boot must print:"), len(heads)))
    if "UNSET" in r.stdout:
        problems.append("a printed row is UNSET")
    still = [x for x in prof["order"] if x in set(want)]
    if heads[:len(still)] != still:
        problems.append("the profile's order is not honoured at the head of the list")
    return problems


class TestT1TheLandedProfile(unittest.TestCase):
    def test_t1_the_landed_profile_gives_a_list_with_no_problem(self):
        self.assertEqual(laptop_list_problems(MACHINES), [])

    def test_t1_the_expected_list_is_read_from_the_profiles_own_families(self):
        prof = _profile()
        fold, order = _raw_fold()
        heads = _heads(_emit(MACHINES).stdout)
        self.assertTrue(heads)
        for h in heads:
            self.assertIn(fold[h][1], prof["families"], h)
        # the emitter's own count line equals the rows printed
        first = [ln for ln in _emit(MACHINES).stdout.splitlines() if "row(s) UNTESTED in those families" in ln]
        self.assertEqual(len(first), 1)
        self.assertTrue(first[0].startswith("%d row(s) UNTESTED" % len(heads)), first[0])

    def test_t1_every_order_id_is_printed_unless_the_store_has_settled_it(self):
        prof = _profile()
        fold, _ = _raw_fold()
        heads = set(_heads(_emit(MACHINES).stdout))
        for rid in prof["order"]:
            if fold[rid][0] == "UNTESTED":
                self.assertIn(rid, heads, rid)
            else:
                self.assertNotIn(rid, heads, rid)


class TestT2TheNamedEight(unittest.TestCase):
    def test_t2_the_landed_profile_names_all_eight_families(self):
        self.assertEqual([f for f in NAMED_EIGHT if f not in _profile()["families"]], [])

    def test_t2_a_dropped_family_is_a_lawful_profile_the_named_eight_check_catches(self):
        """The control and the plant, one family at a time: the emitter ACCEPTS the profile without the family (so the emitter alone
        would pass it, the check that cannot fail) and the problems list names that family."""
        for fam in NAMED_EIGHT:
            prof = _profile()
            prof["families"] = [f for f in prof["families"] if f != fam]
            prof["order"] = [i for i in prof["order"] if not i.startswith(fam + "-")]
            prof["lab_can_produce"] = {k: v for k, v in prof["lab_can_produce"].items() if not k.startswith(fam + "-")}
            d = _scratch_profile("drop-" + fam, prof)
            self.assertEqual(_emit(d).returncode, 0, fam)
            problems = laptop_list_problems(d)
            self.assertTrue(any(fam in p and "drops a family" in p for p in problems), (fam, problems))

    def test_t2_a_ninth_family_is_lawful_and_its_rows_with_no_lab_entry_print_unset(self):
        """Widening the laptop is not a problem for the named-eight check; the emitter prints UNSET, never a guess, for a swept row
        that has no lab_can_produce entry, and the problems list reports exactly that and nothing about the named eight."""
        prof = _profile()
        fold, order = _raw_fold()
        # a family of the store the profile does not name; prefer one that still has an UNTESTED row (its rows would print UNSET)
        others = [f for f in dict.fromkeys(fold[r][1] for r in order) if f not in prof["families"]]
        with_open = [f for f in others if any(fold[r][1] == f and fold[r][0] == "UNTESTED" for r in order)]
        self.assertTrue(others)
        ninth = (with_open or others)[0]
        prof["families"] = prof["families"] + [ninth]
        d = _scratch_profile("ninth", prof)
        r = _emit(d)
        self.assertEqual(r.returncode, 0, r.stdout[-300:])
        problems = laptop_list_problems(d)
        self.assertEqual([p for p in problems if "drops a family" in p], [])
        self.assertEqual(problems, ["a printed row is UNSET"] if with_open else [])


class TestT3TheSchemaRefusals(unittest.TestCase):
    def _refused(self, name, mutate, needle):
        prof = _profile()
        mutate(prof)
        d = _scratch_profile(name, prof)
        r = _emit(d)
        self.assertEqual(r.returncode, 1, name + ": " + r.stdout[-300:])
        self.assertIn("PROFILE REFUSED", r.stdout)
        self.assertIn(needle, r.stdout)
        # the green control beside it: the landed profile is accepted by the same command
        self.assertEqual(_emit(MACHINES).returncode, 0)

    def test_t3_a_road_id_in_order_with_no_lab_entry_is_refused(self):
        def m(p):
            del p["lab_can_produce"][ROAD_YES[0]]
        self._refused("no-lab-entry", m, "omits lab_can_produce for the row it lists, " + ROAD_YES[0])

    def test_t3_an_empty_reason_is_refused(self):
        def m(p):
            p["lab_can_produce"][ROAD_YES[-1]]["reason"] = ""
        self._refused("empty-reason", m, "lab_can_produce[%s] carries no reason" % ROAD_YES[-1])

    def test_t3_a_blank_reason_is_refused(self):
        def m(p):
            p["lab_can_produce"][ROAD_UNKNOWN[0]]["reason"] = "   "
        self._refused("blank-reason", m, "lab_can_produce[%s] carries no reason" % ROAD_UNKNOWN[0])

    def test_t3_a_family_with_no_row_is_refused(self):
        def m(p):
            p["families"].append("LX6812-NOSUCH")
        self._refused("no-row-family", m, "the family LX6812-NOSUCH, which has no row in the store")

    def test_t3_an_order_id_the_store_lacks_is_refused(self):
        def m(p):
            p["order"].append("LX6812-NOSUCH-R1")
            p["lab_can_produce"]["LX6812-NOSUCH-R1"] = {"value": "yes", "reason": "x"}
        self._refused("order-id-not-in-store", m, "order names LX6812-NOSUCH-R1, which is not a row of the store")


class TestT4TheLandedContent(unittest.TestCase):
    def test_t4_the_order_is_the_five_usb_ids_then_the_sixteen_road_ids(self):
        order = _profile()["order"]
        self.assertEqual(order[:5], USB_FIRST_FIVE)
        self.assertEqual(order[5:21], ROAD_YES + ROAD_UNKNOWN)
        self.assertEqual(len(order), len(set(order)))

    def test_t4_each_road_id_carries_the_value_mtr_set_and_a_reason(self):
        lab = _profile()["lab_can_produce"]
        for rid in ROAD_YES:
            self.assertEqual(lab[rid]["value"], "yes", rid)
            self.assertTrue(lab[rid]["reason"].strip(), rid)
        for rid in ROAD_UNKNOWN:
            self.assertEqual(lab[rid]["value"], "unknown", rid)
            self.assertTrue(lab[rid]["reason"].strip(), rid)

    def test_t4_the_older_entries_and_the_named_cap_are_the_bytes_they_were(self):
        prof = _profile()
        road = set(ROAD_YES + ROAD_UNKNOWN)
        old = {k: v for k, v in prof["lab_can_produce"].items() if k not in road}
        self.assertEqual(len(old), 26)
        self.assertEqual(_digest(old), OLD_LAB_DIGEST)
        self.assertEqual(_digest(prof["named_caps"]), NAMED_CAPS_DIGEST)

    def test_t4_the_profile_keys_are_the_closed_schema(self):
        self.assertEqual(sorted(_profile()), ["about", "families", "lab_can_produce", "machine", "named_caps", "order"])


class TestT5TheCensusEntry(unittest.TestCase):
    def test_t5_the_census_entry_names_this_module_and_the_module_holds_its_binding_read(self):
        import suite_classes as SC
        cls, read = SC.SUITE_CLASSES[MODULE]
        self.assertEqual(cls, SC.TREE_BOUND)
        with open(os.path.join(HERE, MODULE + ".py"), encoding="utf-8") as fh:
            self.assertIn(read, fh.read())
        # a host-only module: it starts no guest, so it owes no boot-guard CALLS line
        with open(os.path.join(HERE, "test_c7_maint_body_boot_guard.py"), encoding="utf-8") as fh:
            self.assertNotIn(MODULE, fh.read())


if __name__ == "__main__":
    unittest.main()
