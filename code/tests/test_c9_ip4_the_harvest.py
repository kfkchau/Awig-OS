# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (read-only scripts that check graded expectation rows of the contract store against a filed copy of the public
# kernel source, count the register-touching lines of that source, and write a lab kernel's module tables as measured rows).
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""C9-IP4 — THE HARVEST FILLS THE STORE FOR THE MINIMAL SET'S FAMILIES, AND THE CHEAP HEAD'S ROWS ARE REVIEWED
(planning/exec/C9-IP4-THE-HARVEST-FILLS-THE-STORE-FOR-THE-MINIMAL-SETS-FAMILIES-IN-LARGE-BATCHES-AND-THE-CHEAP-ROWS-ARE-REVIEWED.md).

HOST ONLY. No boot, no src, no qemu, no write to the real store. Every expected value is written BY HAND from the filed
source copy (rule 16: a check that reads its own answer cannot fail); each plant is run on a scratch copy and each red names its rule.

  A1  srccheck.py: a green control, the four plants of the plan (a line past the file's end, a quoted token absent from the cited
      lines, a tag with no filed copy, a file not in the batch), the strict and the lenient `lines`, the seed drift counts (a
      seed row is flagged `pin-drift`, never failed), and the whole real store has no RED.
  A2b tipcensus.py: the counter equals an independently typed `grep -nE` count on two named files and an independently typed awk
      wrapper finder on a wrapper file, then five plants on scratch copies (a site deleted, a primitive only in a comment or a
      string, a wrapper added with two callers, a row's range moved off a site, a pin-drift seed row that explains nothing).
  A3  modtables.py: the rows derive byte for byte from the filed raw and equal the filed events; xhci_hcd is a BUILT-IN row;
      a module name in neither modules.dep nor modules.builtin reds naming it; the guest command is read-only.
  A5  the three tools read and never write (an AST test), and the real store holds no srccheck RED.
"""
import ast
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
from contract import modtables as M  # noqa: E402
from contract import srccheck as C  # noqa: E402
from contract import store as S  # noqa: E402
from contract import tipcensus as T  # noqa: E402

CONTRACTS_DIR = "planning/contracts"
UNIT = ("C9-IP4-THE-HARVEST-FILLS-THE-STORE-FOR-THE-MINIMAL-SETS-FAMILIES-IN-LARGE-BATCHES-AND-THE-CHEAP-ROWS-ARE-REVIEWED")
EVD = os.path.join(REPO, "planning", "evidence", UNIT)
SRC = os.path.join(EVD, "source-v6.8.12")
TOOLS = os.path.join(REPO, "tools", "contract")
FILED = os.path.join(EVD, "events-batch-C.jsonl")
RAW = os.path.join(EVD, "raw-module-tables.txt")

# BY HAND, from reading the filed copy (arch/x86/pci/direct.c): line 231 is `outb(0x01, 0xCFB);` in pci_check_type1, line 229 is
# `local_irq_save(flags);` two lines above it, line 232 is `tmp = inl(0xCF8);`.
DIRECT = "arch/x86/pci/direct.c"


def _store_with(tmp, rows, name="linux-scratch.jsonl"):
    """A scratch store folder holding a PIN for LX68-SCR and the given ROW dicts."""
    pin = {"ev": "PIN", "family": "LX68-SCR", "day": "2026-10-10", "read_tree": "linux-v6.8.12-upstream", "read_detail": "d",
           "run_tree": "ubuntu-6.8.0-134-lab", "run_detail": "d", "hole": "h"}
    with open(os.path.join(tmp, name), "w") as fh:
        for e in [pin] + rows:
            fh.write(json.dumps(e) + "\n")
    return tmp


def _row(rid, file, lines, act, tree="linux-v6.8.12-upstream", path="pci_check_type1"):
    return {"ev": "ROW", "id": rid, "family": "LX68-SCR",
            "source": {"kind": "KERNEL", "tree": tree, "file": file, "lines": lines}, "path": path, "act": act,
            "condition": "c", "prediction": "p", "check": None, "provenance": {"class": "HAND"}, "nondeterministic": False, "note": ""}


def _run_one(rows, src=C.DEFAULT_SRC):
    tmp = tempfile.mkdtemp(prefix="ip4-srccheck-")
    try:
        _store_with(tmp, rows)
        res = C.check_store(S.load(tmp), src)
        return {r["id"]: r for r in res}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


class TestA1SourceCitesResolve(unittest.TestCase):
    def test_green_control_a_row_whose_cite_and_token_hold(self):
        r = _run_one([_row("LX68-SCR-R1", DIRECT, "231", "Writes `outb(0x01, 0xCFB)` to arm the type-1 probe.")])["LX68-SCR-R1"]
        self.assertEqual((r["status"], r["rule"]), ("OK", None), r)

    def test_plant_a_line_beyond_the_files_end_is_red_and_names_its_rule(self):
        n = len(S.read_lines(os.path.join(SRC, DIRECT)))
        r = _run_one([_row("LX68-SCR-R1", DIRECT, "%d" % (n + 1), "Writes `outb`.")])["LX68-SCR-R1"]
        self.assertEqual((r["status"], r["rule"]), ("RED", "LINE-PAST-END"), r)

    def test_plant_a_quoted_token_absent_from_the_cited_lines_is_red(self):
        r = _run_one([_row("LX68-SCR-R1", DIRECT, "231", "Writes `outl(0x80000000, 0xCF8)`.")])["LX68-SCR-R1"]
        self.assertEqual((r["status"], r["rule"]), ("RED", "TOKEN-ABSENT"), r)
        self.assertEqual(r["missing"], ["outl(0x80000000, 0xCF8)"])

    def test_plant_a_tag_with_no_filed_copy_is_red(self):
        r = _run_one([_row("LX68-SCR-R1", DIRECT, "231", "Writes `outb`.", tree="linux-v6.9-upstream")])["LX68-SCR-R1"]
        self.assertEqual((r["status"], r["rule"]), ("RED", "NO-FILED-COPY"), r)
        r = _run_one([_row("LX68-SCR-R1", DIRECT, "231", "Writes `outb`.", tree="somewhere-else")])["LX68-SCR-R1"]
        self.assertEqual((r["status"], r["rule"]), ("RED", "NO-FILED-COPY"), r)

    def test_plant_a_file_not_in_the_batch_is_red(self):
        r = _run_one([_row("LX68-SCR-R1", "arch/x86/kernel/cpu/common.c", "10", "Writes `x`.")])["LX68-SCR-R1"]
        self.assertEqual((r["status"], r["rule"]), ("RED", "FILE-NOT-FILED"), r)

    def test_a_new_row_must_quote_something_and_reads_its_lines_strictly(self):
        r = _run_one([_row("LX68-SCR-R1", DIRECT, "231", "Writes the arm byte, quoting nothing.")])["LX68-SCR-R1"]
        self.assertEqual((r["status"], r["rule"]), ("RED", "NO-QUOTED-TOKEN"), r)
        for bad in ("231 and 232", "231-", "232-231", "0", "231;232", "line 231"):
            r = _run_one([_row("LX68-SCR-R1", DIRECT, bad, "Writes `outb`.")])["LX68-SCR-R1"]
            self.assertEqual(r["status"], "RED", (bad, r))
            self.assertIn(r["rule"], ("LINES-FORMAT",), (bad, r))
        r = _run_one([_row("LX68-SCR-R1", DIRECT, "229, 231-232", "Writes `outb`.")])["LX68-SCR-R1"]
        self.assertEqual(r["status"], "OK", r)

    def test_the_cite_is_the_whole_check_a_token_one_line_off_is_red(self):
        # the same row, token `outb` on line 231, cited at 229: the cite is bent off the token
        r = _run_one([_row("LX68-SCR-R1", DIRECT, "229", "Writes `outb`.")])["LX68-SCR-R1"]
        self.assertEqual((r["status"], r["rule"]), ("RED", "TOKEN-ABSENT"), r)

    def test_a_seed_row_is_read_leniently_flagged_pin_drift_and_never_failed(self):
        rows = [_row("LX68-SCR-R1", DIRECT, "231 and the probe at 283-314", "x", tree="linux-v6.8-upstream",
                     path="pci_direct_init and pci_check_type2"),
                _row("LX68-SCR-R2", DIRECT, "whole function", "x", tree="linux-v6.8-upstream", path="pci_check_type1")]
        res = _run_one(rows)
        r1 = res["LX68-SCR-R1"]
        self.assertEqual(r1["status"], "PIN-DRIFT", r1)           # neither pci_direct_init nor pci_check_type2 is on 231 or 283-314, nor encloses them
        self.assertTrue(any("nearest at" in n for n in r1["notes"]), r1)
        self.assertEqual(res["LX68-SCR-R2"]["status"], "OK")
        self.assertTrue(any("leniency" in n for n in res["LX68-SCR-R2"]["notes"]))
        self.assertEqual(res["LX68-SCR-R1"]["ranges"][0][:3], (DIRECT, 231, 231))

    def test_a_seed_row_citing_a_ec_h_segment_reads_the_ext_caps_header(self):
        r = _run_one([_row("LX68-SCR-R1", "drivers/usb/host/pci-quirks.c", "1169; ec.h:132-138", "x", tree="linux-v6.8-upstream",
                           path="nothing")])["LX68-SCR-R1"]
        self.assertEqual(r["status"], "OK", r)
        self.assertIn(("drivers/usb/host/xhci-ext-caps.h", 132, 138), r["ranges"])

    def test_the_seed_drift_counts_are_pinned_by_hand_and_none_is_red(self):
        res = C.check_store(S.load(S.DEFAULT_STORE), C.DEFAULT_SRC)
        seed = {e["id"] for _f, _l, e in S.load(S.DEFAULT_STORE).events
                if e.get("ev") == "ROW" and e.get("source", {}).get("tree") == C.SEED_TREE}
        self.assertEqual(len(seed), 78)
        c = C.summary([r for r in res if r["id"] in seed])
        self.assertEqual(c, {"OK": 51, "PIN-DRIFT": 27, "RED": 0})
        self.assertIn("LX68-USB-R7", {r["id"] for r in res if r["status"] == "PIN-DRIFT"})   # xhci_find_next_ext_cap is 1029 lines away

    def test_the_real_store_has_no_srccheck_red_and_the_cli_exits_zero(self):
        r = subprocess.run([sys.executable, os.path.join(TOOLS, "srccheck.py"), "--quiet"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout[-2000:])
        self.assertIn(" 0 RED", r.stdout)

    def test_the_cli_exits_one_on_a_red_row(self):
        tmp = tempfile.mkdtemp(prefix="ip4-srccheck-")
        try:
            _store_with(tmp, [_row("LX68-SCR-R1", DIRECT, "231", "Writes `nonesuch`.")])
            r = subprocess.run([sys.executable, os.path.join(TOOLS, "srccheck.py"), "--store", tmp], capture_output=True, text=True)
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("TOKEN-ABSENT", r.stdout)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_every_filed_file_matches_its_sha256sums(self):
        import hashlib
        with open(os.path.join(SRC, "SHA256SUMS")) as fh:
            lines = [ln.split(None, 1) for ln in fh.read().splitlines() if ln.strip()]
        self.assertGreaterEqual(len(lines), 27)
        for digest, rel in lines:
            with open(os.path.join(SRC, rel.strip()), "rb") as fh:
                self.assertEqual(hashlib.sha256(fh.read()).hexdigest(), digest, rel)

    def test_the_filed_functions_extent_reader_finds_a_multi_line_signature(self):
        fn = {n: (a, b) for n, a, b in C.functions(S.read_lines(os.path.join(SRC, DIRECT)))}
        self.assertIn("pci_conf1_read", fn)                       # its signature spans two lines
        self.assertEqual(fn["pci_check_type1"], (223, 241))


def _read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def _grep_lines(path, pattern):
    r = subprocess.run(["grep", "-nE", pattern, path], capture_output=True, text=True)
    return [ln for ln in r.stdout.splitlines()]


# TYPED SEPARATELY from tools/contract/tipcensus.py's PRIMITIVES: a second statement of the same list
GREP_PRIM = (r"(^|[^A-Za-z0-9_])(inb|outb|inw|outw|inl|outl|inb_p|outb_p|inw_p|outw_p|inl_p|outl_p|insb|insw|insl|outsb|outsw|outsl"
             r"|readb|readw|readl|readq|writeb|writew|writel|writeq|readb_relaxed|readw_relaxed|readl_relaxed|readq_relaxed"
             r"|writeb_relaxed|writew_relaxed|writel_relaxed|writeq_relaxed|ioread(8|16|32|64)|iowrite(8|16|32|64)"
             r"|xhci_readl|xhci_writel|xhci_read_64|xhci_write_64|pci_(bus_)?(read|write)_config_(byte|word|dword)"
             r"|raw_pci_(read|write)|rdmsr|wrmsr)[[:space:]]*\(")
AWK_WRAPPERS = ('/^[A-Za-z_].*[(]/ && !/;/ {sig=$0} /^[{]/ {infn=1; name=sig; sub(/[(].*/, "", name); sub(/.*[ *]/, "", name); next} '
                '/^[}]/ {infn=0} infn && /(^|[^A-Za-z0-9_])(readl|writel|readq|writeq|xhci_readl|xhci_writel|xhci_read_64|xhci_write_64|'
                'pci_read_config_byte|pci_read_config_word|pci_read_config_dword|pci_write_config_byte|pci_write_config_word|pci_write_config_dword|'
                'pci_bus_read_config_byte|pci_bus_read_config_word|pci_bus_read_config_dword|pci_bus_write_config_byte|pci_bus_write_config_word|'
                'pci_bus_write_config_dword|raw_pci_read|raw_pci_write|rdmsr|wrmsr|inb|outb|inw|outw|inl|outl)[ ]*[(]/ '
                '{print name}')


class TestA2bTheTipCensus(unittest.TestCase):
    def _prim_only(self, f):
        sites, _w = T.census(SRC, [f])
        return [s["line"] for s in sites if not s["wrapper"]]

    def test_the_counter_equals_an_independent_grep_on_two_named_files(self):
        for f, n in (("arch/x86/kernel/i8259.c", 35), ("arch/x86/pci/direct.c", 29)):
            want = [int(x.split(":")[0]) for x in _grep_lines(os.path.join(SRC, f), GREP_PRIM)]
            got = self._prim_only(f)
            self.assertEqual(got, want, f)
            self.assertEqual(len(got), n, f)                 # the count typed by hand from the read lines

    def test_the_wrapper_file_found_wrappers_and_their_callers_equal_an_independent_awk_and_grep(self):
        f = "drivers/usb/host/xhci-pci.c"
        path = os.path.join(SRC, f)
        r = subprocess.run(["awk", AWK_WRAPPERS, path], capture_output=True, text=True)
        want_w = sorted(set(r.stdout.split()))
        sites, wrappers = T.census(SRC, [f])
        self.assertEqual(sorted(wrappers), want_w)
        self.assertGreaterEqual(len(want_w), 5)
        # callers: lines naming a wrapper followed by `(`, not starting at column 0 (a definition or a prototype does)
        want_calls = set()
        for w in want_w:
            for ln in _grep_lines(path, r"(^|[^A-Za-z0-9_])%s[[:space:]]*\(" % w):
                num, text = ln.split(":", 1)
                if not re.match(r"^[A-Za-z_]", text):
                    want_calls.add(int(num))
        got_calls = {s["line"] for s in sites if s["wrapper"]}
        self.assertEqual(got_calls, want_calls)

    def test_plant_a_site_line_deleted_its_count_falls_by_one(self):
        tmp = tempfile.mkdtemp(prefix="ip4-tip-")
        try:
            self._copy(tmp, DIRECT)
            before = len(self._prim_only_at(tmp, DIRECT))
            lines = S.read_lines(os.path.join(tmp, DIRECT))
            self.assertIn("outb(0x01, 0xCFB)", lines[230])
            del lines[230]
            with open(os.path.join(tmp, DIRECT), "w") as fh:
                fh.write("\n".join(lines) + "\n")
            self.assertEqual(len(self._prim_only_at(tmp, DIRECT)), before - 1)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_plant_a_primitive_only_in_a_comment_or_a_string_does_not_move_the_count(self):
        tmp = tempfile.mkdtemp(prefix="ip4-tip-")
        try:
            self._copy(tmp, DIRECT)
            before = len(self._prim_only_at(tmp, DIRECT))
            lines = S.read_lines(os.path.join(tmp, DIRECT))
            lines[227:227] = ["\t/* outb(0x20, 0x21) and inl(0xCF8) are named here only */",
                              "\t// outw(1, 2);",
                              "\tpr_info(\"calls inb(0x61) and writel(1, p)\");",
                              "\t/* a block comment",
                              "\t   spanning lines: readl(x) */"]
            with open(os.path.join(tmp, DIRECT), "w") as fh:
                fh.write("\n".join(lines) + "\n")
            self.assertEqual(len(self._prim_only_at(tmp, DIRECT)), before)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_plant_a_wrapper_added_with_two_callers_the_callers_join_the_count(self):
        tmp = tempfile.mkdtemp(prefix="ip4-tip-")
        try:
            self._copy(tmp, DIRECT)
            base_sites, base_w = T.census(tmp, [DIRECT])
            with open(os.path.join(tmp, DIRECT), "a") as fh:
                fh.write("\nstatic u8 scratch_poke(void)\n{\n\treturn inb(0x61);\n}\n\n"
                         "static void scratch_user_one(void)\n{\n\tscratch_poke();\n}\n\n"
                         "static void scratch_user_two(void)\n{\n\tint x = scratch_poke();\n\t(void)x;\n}\n")
            sites, w = T.census(tmp, [DIRECT])
            self.assertIn("scratch_poke", w)
            self.assertNotIn("scratch_poke", base_w)
            self.assertEqual(len(sites) - len(base_sites), 3)          # its own body line (inb) plus the two callers
            self.assertEqual(sum(1 for s in sites if s["wrapper"] and "scratch_poke" in s["primitive"]), 2)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def _copy(self, tmp, rel):
        os.makedirs(os.path.join(tmp, os.path.dirname(rel)), exist_ok=True)
        shutil.copy(os.path.join(SRC, rel), os.path.join(tmp, rel))
        with open(os.path.join(tmp, "SHA256SUMS"), "a") as fh:
            fh.write("x  %s\n" % rel)

    def _prim_only_at(self, d, f):
        sites, _w = T.census(d, [f])
        return [s["line"] for s in sites if not s["wrapper"]]

    # ---- coverage: a scratch store, a scratch srccheck root holding source-v6.8.12 (copy of the one file)
    def _coverage(self, rows):
        root = tempfile.mkdtemp(prefix="ip4-cov-")
        st = tempfile.mkdtemp(prefix="ip4-covst-")
        try:
            os.makedirs(os.path.join(root, "source-v6.8.12", os.path.dirname(DIRECT)))
            shutil.copy(os.path.join(SRC, DIRECT), os.path.join(root, "source-v6.8.12", DIRECT))
            with open(os.path.join(root, "source-v6.8.12", "SHA256SUMS"), "w") as fh:
                fh.write("x  %s\n" % DIRECT)
            _store_with(st, rows)
            C_old = C.DEFAULT_SRC
            sites, _w = T.census(os.path.join(root, "source-v6.8.12"), [DIRECT])
            site231 = [i for i, s in enumerate(sites) if s["line"] == 231][0]
            exp, res = T.explained(sites, S.load(st), root)
            return sites, exp, res, site231
        finally:
            shutil.rmtree(root, ignore_errors=True)
            shutil.rmtree(st, ignore_errors=True)

    def test_plant_a_rows_range_moved_off_a_site_explained_falls_by_one_and_the_site_is_listed(self):
        on = _row("LX68-SCR-R1", DIRECT, "231", "Writes `outb(0x01, 0xCFB)`.")
        off = _row("LX68-SCR-R1", DIRECT, "229", "Calls `local_irq_save`.")
        sites, exp_on, _r, i = self._coverage([on])
        _s, exp_off, _r2, _i2 = self._coverage([off])
        self.assertTrue(exp_on[i][0])
        self.assertFalse(exp_off[i][0])
        self.assertEqual(sum(1 for e in exp_on if e[0]) - sum(1 for e in exp_off if e[0]), 1)
        cov = T.coverage_by_family(sites, exp_off, {"LX68-SCR": [DIRECT]})
        self.assertEqual(cov[0][1:4], (len(sites), 0, 0))
        self.assertIn(231, [u["line"] for u in cov[0][4]])
        cov_on = T.coverage_by_family(sites, exp_on, {"LX68-SCR": [DIRECT]})
        self.assertEqual(cov_on[0][2], 1)
        self.assertNotIn(231, [u["line"] for u in cov_on[0][4]])

    def test_a_pin_drift_seed_row_explains_nothing_though_its_range_holds_a_site(self):
        # a seed-tree row whose range holds line 231 but whose path names an identifier far away: flagged, so it explains nothing
        seed_drift = _row("LX68-SCR-R1", DIRECT, "231", "x", tree="linux-v6.8-upstream", path="pci_direct_init and pci_check_type2")
        sites, exp, res, i = self._coverage([seed_drift])
        self.assertEqual(res["LX68-SCR-R1"]["status"], "PIN-DRIFT")
        self.assertFalse(exp[i][0])
        seed_ok = _row("LX68-SCR-R1", DIRECT, "231", "x", tree="linux-v6.8-upstream", path="pci_check_type1")   # the enclosing function
        sites, exp, res, i = self._coverage([seed_ok])
        self.assertEqual(res["LX68-SCR-R1"]["status"], "OK")
        self.assertTrue(exp[i][0])

    def test_the_cli_coverage_report_counts_one_explained_site_for_one_row_on_a_scratch_store(self):
        # the end-to-end path the close prints (main -> report -> explained -> srccheck), not only the pieces
        tmp = tempfile.mkdtemp(prefix="ip4-cli-")
        try:
            _store_with(tmp, [_row("LX68-SCR-R1", DIRECT, "231", "Writes `outb(0x01, 0xCFB)`.")])
            r = subprocess.run([sys.executable, os.path.join(TOOLS, "tipcensus.py"), "--group", "seed", "--coverage", "--store", tmp],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            lines = {ln.split()[0]: ln.split()[1:] for ln in r.stdout.splitlines() if ln.startswith("  LX68-")}
            self.assertEqual(lines["LX68-PCI"], ["31", "1", "0"])          # 31 sites in direct.c (29 + 2 wrapper calls), 1 explained, 0 confirmed
            for fam in ("LX68-CLK", "LX68-PIC", "LX68-USB"):
                self.assertEqual(lines[fam][1], "0", fam)
            self.assertIn("arch/x86/pci/direct.c:233", r.stdout)           # an unexplained neighbour is listed
            self.assertNotIn("arch/x86/pci/direct.c:231  ", r.stdout.split("UNEXPLAINED SITES of LX68-PCI")[1].split("UNEXPLAINED SITES of")[0])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_the_primitive_list_and_the_not_counted_line_are_printed(self):
        out = "\n".join(T.report("B", SRC))
        for name in ("outb_p", "xhci_readl", "xhci_write_64", "pci_bus_read_config_dword", "raw_pci_write", "wrmsr"):
            self.assertIn(name, out)
        self.assertIn("NOT COUNTED", out)
        self.assertIn("WRAPPERS FOUND", out)

    def test_the_filed_tip_census_tables_equal_a_fresh_run(self):
        for g in ("seed", "A", "B"):
            with open(os.path.join(EVD, "tip-census", "tip-census-group-%s.txt" % g)) as fh:
                filed = fh.read().splitlines()
            self.assertEqual(filed, T.report(g, SRC), g)


class TestA3ModuleTables(unittest.TestCase):
    def _raw(self):
        with open(RAW, encoding="utf-8") as fh:
            return fh.read()

    def test_the_rows_derive_byte_for_byte_from_the_filed_raw_and_equal_the_filed_events(self):
        a = M.dumps(M.events(M.parse_raw(self._raw())))
        b = M.dumps(M.events(M.parse_raw(self._raw())))
        self.assertEqual(a, b)
        with open(FILED, encoding="utf-8") as fh:
            self.assertEqual(a, fh.read())

    def test_xhci_hcd_is_a_builtin_row_and_the_other_eleven_are_modules(self):
        t = M.parse_raw(self._raw())
        self.assertEqual(t["xhci_hcd"]["kind"], "BUILTIN")
        self.assertEqual(sorted(k for k, v in t.items() if v["kind"] == "MODULE"),
                         sorted(m for m in M.MODULES if m != "xhci_hcd"))
        ev = M.events(t)
        rows = [e["event"] for e in ev if e["event"]["ev"] == "ROW"]
        for r in rows:                                         # the id shape the premises reader recognises: LX6812-MOD-M<n>
            self.assertRegex(r["id"], r"^LX6812-MOD-M[0-9]+$")
        self.assertEqual([r["id"] for r in rows], ["LX6812-MOD-M%d" % i for i in range(1, len(rows) + 1)])
        builtin = [r for r in rows if "BUILT INTO" in r["act"]]
        self.assertEqual(len(builtin), 1)
        self.assertIn("xhci_hcd", builtin[0]["act"])
        self.assertFalse([r for r in rows if r["act"].startswith("modules.dep: xhci_hcd")])
        self.assertEqual(t["xhci-pci"]["chain"], ["xhci-pci-renesas"])         # by hand from the raw's modules.dep line
        self.assertEqual(t["uas"]["chain"], ["usb-storage"])
        self.assertEqual(t["hid-generic"]["chain"], ["hid"])
        self.assertEqual(t["ahci"]["chain"], ["libahci"])

    def test_every_row_cites_a_raw_line_that_holds_its_own_text(self):
        raw = self._raw().split("\n")
        for e in M.events(M.parse_raw(self._raw())):
            ev = e["event"]
            if ev["ev"] != "ROW":
                continue
            line = raw[ev["source"]["line"] - 1]
            name = ev["path"].split(":")[1].split()[0].strip()            # `module table: <name> ...`
            if "BUILT INTO" in ev["act"]:
                self.assertIn("xhci-hcd.ko", line)
            elif "modules.dep" in ev["act"]:
                self.assertIn(".ko", line, ev["id"])
                self.assertEqual(line.split(":")[0].split("/")[-1].split(".ko")[0].replace("_", "-"), name.replace("_", "-"), ev["id"])
            else:
                self.assertTrue(line.startswith("alias "), ev["id"])
                self.assertTrue(line.endswith(" " + name.replace("-", "_")), ev["id"])

    def test_plant_a_module_in_neither_table_reds_with_its_name(self):
        with self.assertRaises(M.ModError) as cm:
            M.parse_raw(self._raw(), M.MODULES + ("no-such-module",))
        self.assertIn("no-such-module", str(cm.exception))
        tmp = tempfile.mkdtemp(prefix="ip4-mod-")
        try:
            r = subprocess.run([sys.executable, os.path.join(TOOLS, "modtables.py"), "--from-raw", RAW, "--events", os.path.join(tmp, "e.jsonl"),
                                "--modules", "xhci-pci,no-such-module"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)
            self.assertIn("no-such-module", r.stdout)
            self.assertFalse(os.path.exists(os.path.join(tmp, "e.jsonl")))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_the_green_control_beside_the_plant(self):
        tmp = tempfile.mkdtemp(prefix="ip4-mod-")
        try:
            r = subprocess.run([sys.executable, os.path.join(TOOLS, "modtables.py"), "--from-raw", RAW, "--events", os.path.join(tmp, "e.jsonl")],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout)
            with open(os.path.join(tmp, "e.jsonl")) as a, open(FILED) as b:
                self.assertEqual(a.read(), b.read())
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_the_guest_command_is_read_only(self):
        allowed = {"K=6.8.0-134-generic", "cd", "for", "modinfo", "echo", "grep"}
        parts = [p.strip() for p in re.split(r";", M.REMOTE) if p.strip()]
        for p in parts:
            first = p.split()[0]
            if first in ("do", "done"):
                first = (p.split()[1] if first == "do" and len(p.split()) > 1 else "done")
            self.assertIn(first, allowed | {"done"}, p)
        for bad in (">", "rm ", "tee", "insmod", "modprobe", "mv ", "cp ", "dd ", "sed -i", "kill", "depmod", "mkdir", "chmod", "sudo"):
            self.assertNotIn(bad, M.REMOTE.replace("2>&1", ""))
        self.assertEqual(M.SSH[-1], "<GUEST>")

    def test_a_live_rerun_on_the_same_guest_gives_the_same_bytes(self):
        if os.environ.get("AWIGOS_GUEST_BLOCKED") == "1":
            self.skipTest("SKIP: the guest is blocked for this run (AWIGOS_GUEST_BLOCKED=1); the offline derivation test above holds the bytes")
        try:
            a = M.read_live()
            b = M.read_live()
        except Exception as e:  # noqa: BLE001
            self.skipTest("SKIP: the pinned guest is not reachable over <SSH-INVOCATION> (%s)" % str(e)[:80])
        self.assertEqual(a, b)
        self.assertEqual(a, self._raw())


class TestStagedEventFiles(unittest.TestCase):
    """The events files staged in the unit's folder (the batch writer's input): every ROW id has the shape the premises reader
    (tools/contract/premises.py ID_RX) recognises, so every row the unit adds can be cited by a plan."""

    def test_every_staged_row_id_is_citable_by_the_premises_reader(self):
        import glob
        rx = re.compile(r"^LX\d+-[A-Z0-9]+-[A-Z]+[0-9]+[A-Z]?$")
        files = sorted(glob.glob(os.path.join(EVD, "events-*.jsonl")))
        self.assertTrue(files)
        n = 0
        for f in files:
            with open(f, encoding="utf-8") as fh:
                for ln in fh:
                    ev = json.loads(ln)["event"]
                    if ev["ev"] == "ROW":
                        n += 1
                        self.assertRegex(ev["id"], rx, f)
        self.assertGreaterEqual(n, 30)


class TestA5ReadOnly(unittest.TestCase):
    WRITE_MODES = set("wax+")

    def _opens(self, path):
        tree = ast.parse(_read(path))
        out = []
        for n in ast.walk(tree):
            if isinstance(n, ast.Call) and getattr(n.func, "id", getattr(n.func, "attr", "")) == "open":
                mode = None
                if len(n.args) > 1 and isinstance(n.args[1], ast.Constant):
                    mode = n.args[1].value
                for kw in n.keywords:
                    if kw.arg == "mode" and isinstance(kw.value, ast.Constant):
                        mode = kw.value.value
                out.append((n.lineno, mode))
        return out

    def test_srccheck_and_tipcensus_open_nothing_for_writing(self):
        for fn in ("srccheck.py", "tipcensus.py"):
            for ln, mode in self._opens(os.path.join(TOOLS, fn)):
                self.assertFalse(isinstance(mode, str) and self.WRITE_MODES & set(mode), "%s:%d opens for writing (%r)" % (fn, ln, mode))

    def test_modtables_writes_only_the_two_paths_the_caller_names(self):
        writes = [(ln, m) for ln, m in self._opens(os.path.join(TOOLS, "modtables.py")) if isinstance(m, str) and self.WRITE_MODES & set(m)]
        self.assertEqual(len(writes), 2, writes)         # the --raw file and the --events file, both in main()
        src = _read(os.path.join(TOOLS, "modtables.py"))
        self.assertEqual(len(re.findall(r"subprocess\.run", src)), 1)   # the one ssh call, `runner(SSH + [REMOTE])`

    def test_the_three_tools_import_no_writer_of_the_store(self):
        for fn in ("srccheck.py", "tipcensus.py", "modtables.py"):
            src = _read(os.path.join(TOOLS, fn))
            self.assertNotIn("append_event", src)
            self.assertNotIn("append_events", src)


if __name__ == "__main__":
    unittest.main()
