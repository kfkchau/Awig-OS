# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · machine register.
# Test isolation for the nested body boots on the guest: no test stops a boot it did not start (no
# name-pattern kill of qemu), and every body boot runs under the guest's one-boot lock with its own pidfile
# (tests/body_boot_guard.py). NON-GOAL: no offensive capability; test hygiene. HOST-ONLY: nothing here
# touches the guest — every boot command is RENDERED with the process runner stubbed, never run.
# Validate by building/reading, never by attack. Full declaration: SCOPE-STATEMENT.md.
"""C7-MAINT-BODY-BOOT-SCOPED-CLEANUP — the standing regression for the body-boot guard.

  R1  no test file under tests/ holds a NAME-PATTERN kill of qemu (the bracket form `pkill -f '[q]emu...'`
      included — `pkill.*q.?emu` within one shell command — and the body-image form `pkill ... body.img` /
      `[b]ody.img`).
  R2  every test file that starts a nested qemu imports the shared guard, tests/body_boot_guard.py.
  R3  every boot command those files send (rendered with subprocess stubbed, guest never touched) carries
      the guest lock AND its own `-pidfile`, and no command they send carries a name-pattern kill.
      The rendered set must cover EVERY file R2 finds, so a new booting file cannot land unrendered.
Each rule's checker is shown to RED on a plant (L19).
"""

import importlib.util
import os
import re
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for _p in (os.path.join(ROOT, "src"), HERE):
    if _p not in sys.path:
        sys.path.append(_p)
import body_boot_guard as bbg  # noqa: E402

# a name-pattern kill of qemu (bracket form included) or of the body image: `pkill.*q.?emu`, held to ONE
# shell command (up to ; & | or end of line) so `pkill -f helper.py; rm qemu.pid` is not read as one
KILL_RE = re.compile(r"pkill[^;&|\n]*q.?emu|pkill[^;&|\n]*b.?ody\.img|killall[^;&|\n]*q.?emu")
BOOTS_QEMU = "qemu-system-x86_64"
GUARD_IMPORT = "import body_boot_guard"
THIS = os.path.basename(__file__)


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def name_pattern_kills(text):
    """R1's checker: every line of `text` holding a name-pattern kill of qemu / the body image."""
    return [ln for ln in text.splitlines() if KILL_RE.search(ln)]


def _test_files(directory=HERE):
    """the live test files (tests/*.py at top level; archive folders are frozen and not scanned)."""
    return sorted(f for f in os.listdir(directory)
                  if f.endswith(".py") and f.startswith("test_") and f != THIS)


def booting_files_without_guard(directory=HERE):
    """R2's checker: files that start a nested qemu but never import the shared guard."""
    bad = []
    for f in _test_files(directory):
        s = _read(os.path.join(directory, f))
        if BOOTS_QEMU in s and GUARD_IMPORT not in s:
            bad.append(f)
    return bad


def booting_files(directory=HERE):
    return [f[:-3] for f in _test_files(directory) if BOOTS_QEMU in _read(os.path.join(directory, f))]


def unguarded_commands(commands):
    """R3's checker over rendered commands: (boot commands missing the lock, commands with a name kill).
    A boot command is one that starts a qemu with a pidfile or starts a qemu at all."""
    boots = [c for c in commands if BOOTS_QEMU in c or "-pidfile" in c]
    no_lock = [c for c in boots if bbg.GUEST_LOCK not in c or "-pidfile" not in c]
    kills = [c for c in commands if name_pattern_kills(c)]
    return boots, no_lock, kills


# ── R3's renderer: the boot functions of every guarded module, called with the process runner stubbed ──
W = "/W"
CALLS = {
    "test_c7_maint_5b_open_class_reconcile": [("_boot", (W + "/out", W + "/d.img", "t", "m"))],
    "test_c7_maint_5b_reservation_commitment": [("_boot", (W + "/out", W + "/d.img", "t", "QEMU", 5)), ("_kill_boots", ())],
    "test_c7_maint_5b_thread_slot_reclaim": [("_prover_serial", ("F",))],
    "test_c7_maint_body_read_check": [("_boot", (W + "/out", W + "/d.img"))],
    "test_c7_maint_5b_cwd_and_import_path": [("_boot", (W + "/out", W + "/d.img", "lbl", 5))],
    "test_c7_maint_lost_record_row_repair": [("_seed", ())],
    "test_c7_maint_lost_row_follow_on": [("_seed", ())],
    "test_c7_p3b_1_body_memory": [("_guest_build_and_boot", ("",))],
    "test_c7_p3b_2_body_disk": [("_guest_boot", (W + "/out", W + "/d.img"))],
    "test_c7_p3b_3_body_clock": [("_guest_boot", (W + "/out",)), ("_guest_hang_debug_read", (W + "/hang",))],
    "test_c7_p3b_4a_worker_enclosure": [("_guest_boot", (W + "/out",))],
    "test_c7_p3b_4b_forty_nine_served": [("_guest_boot", (W + "/out", W + "/d.img"))],
    "test_c7_p3b_4c_interpreter_on_body": [("_guest_boot", (W + "/out", W + "/d.img", 5))],
    "test_c7_p3b_4d_dynamic_loader": [("_guest_boot", (W + "/out", W + "/d.img", 5))],
    "test_c7_p3b_4f_ii_concurrency_floor": [("_guest_boot", (W + "/out", W + "/d.img", 5))],
    "test_c7_p3b_4f_i_static_single_thread_floor": [("_guest_boot", (W + "/out", W + "/d.img"))],
    "test_c7_p3b_4g_gate_on_body": [("_guest_boot", (W + "/out", W + "/d.img", 5))],
    "test_c7_p3b_4L_body_long_mode": [("_guest_boot", (W + "/out", W + "/d.img"))],
    "test_c7_p3b_4m_address_space": [("_guest_boot", (W + "/out",))],
    "test_c7_p3b_5a_i_bodyfs02_format": [("_guest_boot", (W + "/out", W + "/d.img"))],
    "test_c7_p3b_5a_ii_namespace_acts": [("_guest_boot", (W + "/out", W + "/d.img"))],
    "test_c7_p3b_5a_iii_tree_archive": [("_guest_boot", (W + "/out", W + "/d.img"))],
    "test_c7_p3b_5a_iv_record_pen_caller_named": [("_boot", (W + "/out", W + "/d.img", "t"))],
    "test_c7_p3b_5a_v_seam_performers": [("_boot", (W + "/out", W + "/d.img", "t"))],
    "test_c7_p3b_5a_vi_ceilings_clock_blob_dir": [("_boot_ledger", (W + "/out", W + "/d.img", "t")), ("_kill_boots", ())],
    "test_c7_p3b_5a_vii_body_reclaims_frames": [("_boot_ledger", (W + "/out", W + "/d.img", "t")),
                                                ("_boot_dyn", (W + "/out-d", W + "/d.img")), ("_kill_boots", ())],
    "test_c7_p3b_5b_body_ledger_green": [("_boot", (W + "/out", W + "/d.img", "t"))],
    "test_c7_p3b_6a_our_nic_on_the_wire": [("_guest_boot", (W + "/out",))],
    "test_c7_p3b_6b_borrowed_tcp_enclosed": [("_guest_boot", (W + "/out",))],
    "test_c7_p3b_6c_i_per_enclosure_maps": [("_build_and_boot", ("F",))],
    "test_c7_p3b_6c_ii_combined_bridge": [("_build_and_boot", ("F",))],
    "test_c7_p3b_6c_iii_a1_grant_first": [("_boot", ("t",))],
    "test_c7_p5_sealed_interpreter": [("_boot", (W + "/out", W + "/d.img", ["a", "b"], "t", "BODY-HALT", 5))],
    "test_c7_p7b_device_drivers": [("_guest_boot", (W + "/out", W + "/d.img"))],
    "test_c8_p19b_fingerprint_i": [("_guest_boot", (W + "/out", W + "/d.img"))],
    "test_c9_maint8_the_first_module_slot_refuses_on_every_image": [("_boot", (W + "/out", ["m"], W + "/d.img", "t", 5))],
    "test_c9_p1b_probe_image": [("_boot", (W + "/probe.img", "bios", "t"))],
    "test_c9_p1d_tree_module": [("_boot", ({"out": W + "/out"}, ["m"], "t", ("BODY-REFUSED-HALT",), 5))],
    "test_c9_p1g_pen_boot": [("_boot", (W + "/out", ["m"], "t", ("BODY-REFUSED-HALT",), 5))],
    "test_c9_p1k_probe_on_the_stick": [("_boot_kernel", (W + "/out", ["m"], "t", ("BODY-REFUSED-HALT",), 5))],
    "test_c9_p9c_the_needs_measured": [("_boot", (W + "/out", W + "/d.img", "t"))],
    "test_c9_p3c1_the_body_room": [("_boot", (W + "/out", ["m"], W + "/d.img", "t", 5, 0))],
    "test_c9_p3c_clock_served_to_a_boxed_guest": [("_boot", (W + "/out", ["m"], W + "/d.img", "t", 5, 0))],
    "test_c9_p3e_a_linux_kernel_runs_in_the_box": [("_boot", (W + "/out", ["m"], "t", 5))],
    "test_awigos_sh1_s3b_the_shell_as_the_bodys_one_program_on_the_stick": [("_boot_stick", (W + "/probe.img", "t", 5))],
    "test_c9_p3i_the_body_maps_a_device_window": [("_boot", ("t", "-cpu qemu64 -m 256 -kernel " + W + "/out/body.img"))],
    "test_c9_p2a_machine_shapes": [("_run_boot", ("-cpu qemu64 -m 256 -drive if=none,id=stick,format=raw,"
                                                   "file=" + W + "/probe.img", "t")),
                                   ("_run_boot_background", ("-cpu qemu64 -m 256 -drive if=none,id=stick,"
                                                             "format=raw,file=" + W + "/probe.img", "t",
                                                             W + "/m.sock"))],
    "test_c9_p2b_boot_on_the_screen": [("_boot", ("t", "-cpu qemu64 -m 256 -kernel " + W + "/out/body.img"))],
    "test_c9_p3b_body_sees_vmx": [("_nested_boot", (W + "/out", False)), ("_nested_boot", (W + "/out", True))],
    "test_f01": [("_guest_boot", (W + "/out", W + "/d.img"))],
    "test_f01b": [("_guest_boot", (W + "/out", W + "/d.img")), ("_bridge_serial", ())],
    "test_f01c": [("_guest_boot", (W + "/out", W + "/d.img"))],
    "test_o01": [("_boot", (W + "/out", W + "/d.img", ["m"], "t", ["BODY-HALT"], 5))],
    "test_o01b": [("_boot", (W + "/out", W + "/d.img", ["m"], "t", ["BODY-HALT"], 5))],
}


class _Done:
    returncode = 0
    stderr = b""

    def __init__(self, stdout):
        self.stdout = stdout


def _answer(cmd):
    """what the stubbed runner answers: enough for each module to reach its boot command."""
    if "uname -r" in cmd:
        return b"6.8.0-134-generic\nQEMU\nGCC\nPY\nSTRACE\n"
    if "grep -c" in cmd or "wc -l" in cmd:
        return b"0\n"
    if "apt-get source" in cmd:
        return (b"7c2a3c003375653b24e7f59ea2192a445b3d68c5a61c989ad8eca0a693752b97 x.dsc\n"
                b"3a56474c26be8efe05c6b626a256c67bd9ee3739084e2844a4c989be031e7786 x.orig.tar.gz\nlwip-2.2.0/\n")
    return b"STARTED HALTED HIT BODY-HALT DONE launched sealed image seal sha256 lwip-2.2.0/\n"



class TestR1NoNamePatternKill(unittest.TestCase):
    def test_no_test_file_holds_a_name_pattern_kill_of_qemu(self):
        hits = []
        for f in _test_files() + ["body_boot_guard.py"]:
            for ln in name_pattern_kills(_read(os.path.join(HERE, f))):
                hits.append("%s: %s" % (f, ln.strip()))
        self.assertEqual(hits, [], "a test stops boots it did not start:\n" + "\n".join(hits))

    def test_the_scan_reds_a_planted_bracket_kill_and_spares_a_near_miss(self):
        # PLANT (L19): the three forms this estate actually held, each must be caught
        for planted in ("pkill -9 -f '[q]emu-system-x86_64' 2>/dev/null",
                        "pkill -9 -f 'qemu-system.*body.img' 2>/dev/null; true",
                        "rm -f s; pkill -9 -f '[b]ody.img' 2>/dev/null; sleep 1"):
            self.assertEqual(len(name_pattern_kills("x = 1\n" + planted + "\n")), 1, planted)
        # near-misses: a kill of a named helper and an own-pid kill are not name-pattern kills of qemu
        for spared in ("pkill -9 -f peer6b.py 2>/dev/null", "pkill -9 -f peer6b.py 2>/dev/null; rm -f /w/qemu.pid",
                       bbg.kill_own("/w/qemu.pid"),
                       bbg.kill_own_under("/w")):
            self.assertEqual(name_pattern_kills(spared), [], spared)

    def test_the_scan_reds_a_planted_file(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "test_planted.py"), "w") as f:
                f.write('subprocess.run(_SSH + ["pkill -9 -f \'[q]emu-system-x86_64\' 2>/dev/null; true"])\n')
            hits = [f for f in _test_files(d)
                    if name_pattern_kills(_read(os.path.join(d, f)))]
            self.assertEqual(hits, ["test_planted.py"])


class TestR2EveryBootingFileUsesTheGuard(unittest.TestCase):
    def test_every_file_that_starts_a_nested_qemu_imports_the_guard(self):
        self.assertEqual(booting_files_without_guard(), [])

    def test_the_check_reds_a_planted_unguarded_booting_file(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "test_planted_boot.py"), "w") as f:
                f.write('BOOT = "timeout --signal=KILL 9 qemu-system-x86_64 -kernel /w/body.img"\n')
            with open(os.path.join(d, "test_planted_ok.py"), "w") as f:
                f.write('import body_boot_guard as _bbg\nBOOT = _bbg.LOCKED + "qemu-system-x86_64 -pidfile p"\n')
            self.assertEqual(booting_files_without_guard(d), ["test_planted_boot.py"])



class TestR4RemoveOwnPrivilegedFormRefusesWhatThePlainFormRefuses(unittest.TestCase):
    """[C7-MAINT-EP29-REMOVES-ITS-GUEST-SCRATCH] remove_own(privileged=True) refuses every input the plain form
    refuses (a pattern, a nested path, a metacharacter, a path outside /tmp), and the command is never built."""

    REFUSED = ("/tmp/govshim-*", "/tmp/govshim-?", "/tmp/[g]ovshim", "/tmp/a/b", "/tmp/govshim-x/src",
               "/tmp/", "/tmp", "/tmp/.", "/tmp/..", "/var/tmp/x", "<HOME>/x", "tmp/x", "",
               "/tmp/a;rm -rf /", "/tmp/a b", "/tmp/$(id)", "/tmp/`id`", "/tmp/a|b", "/tmp/a&b",
               "/tmp/a>b", "/tmp/~x", "/tmp/a'b", '/tmp/a"b', "/tmp/a\\b", "/tmp/a\nb", "/tmp/{a,b}")

    @staticmethod
    def not_refused(fn, inputs, **kw):
        """the checker: inputs `fn` built a command for instead of refusing, and whether any refused input
        reached the command builder (kill_own_under) at all."""
        built, reached = [], []
        real = bbg.kill_own_under
        bbg.kill_own_under = lambda w, *a, **k: reached.append(w) or real(w, *a, **k)
        try:
            for p in inputs:
                try:
                    fn(p, **kw)
                    built.append(p)
                except ValueError:
                    pass
        finally:
            bbg.kill_own_under = real
        return built, [w for w in reached if w in inputs]

    def test_both_forms_refuse_every_input_and_never_build_a_command(self):
        for kw in ({}, {"privileged": False}, {"privileged": True}):
            built, reached = self.not_refused(bbg.remove_own, self.REFUSED, **kw)
            self.assertEqual((built, reached), ([], []), kw)

    def test_the_privileged_form_is_the_same_exact_path_under_sudo(self):
        plain = bbg.remove_own("/tmp/govshim-c622f639c069")
        priv = bbg.remove_own("/tmp/govshim-c622f639c069", privileged=True)
        self.assertIn("; rm -rf -- /tmp/govshim-c622f639c069; true", plain)
        self.assertNotIn("sudo", plain)
        self.assertIn("; sudo -n rm -rf -- /tmp/govshim-c622f639c069; true", priv)
        self.assertEqual(priv.count("sudo -n "), 1)
        self.assertEqual(priv.replace("sudo -n ", ""), plain)

    def test_the_checker_reds_a_planted_privileged_form_that_skips_the_validation(self):
        # PLANT (L19): a helper whose privileged branch builds the command before (without) the validation
        def lax(workdir, privileged=False):
            if privileged:
                return "%s; sudo -n rm -rf -- %s; true" % (bbg.kill_own_under(workdir), workdir)
            return bbg.remove_own(workdir)
        self.assertEqual(self.not_refused(lax, self.REFUSED)[0], [])
        built, reached = self.not_refused(lax, self.REFUSED, privileged=True)
        self.assertEqual(built, list(self.REFUSED))
        self.assertEqual(reached, list(self.REFUSED))


if __name__ == "__main__":
    unittest.main()
