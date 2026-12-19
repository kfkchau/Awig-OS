# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a host-side maintenance script that reads the
# memory state of the machine that runs the lab guest, ends the leaked helper processes of one named service, and logs what it saw). HOST ONLY: crafted
# listings, a crafted /proc tree, TEMP lock files, and children this module starts and owns; no guest, no boot, no ssh.
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""C9-MAINT-47: tools/maint/memory-hygiene.sh (plan planning/exec/C9-MAINT-47-THE-MEMORY-HYGIENE-TIMER-A-SCRIPT-ON-A-TIMER-AND-AT-EVERY-GATE-LOGS-THE-MEMORY-ENDS-THE-LEAKED-HELPERS-AND-WARNS.md,
plan sha256 9acb10397b24f6bd548ddac64d9e382b37723ed33a65555b526feac75e668919).

HOST ONLY. THE HARD RULES THIS MODULE KEEPS: it holds TEMP lock files only (never /tmp/awigos-sweep.lock or /tmp/awigos-body-boot.lock); it signals NO real
process of the machine: the selector is a function fed a crafted listing, the whole flow runs on a crafted /proc tree with the signal replaced by a recorder,
and the one real signal in this module goes to a `sleep infinity` this module started itself (its cgroup read replaced by a test function). Every expected
value is written by hand (rule 16); every plant was run once on the real function before it was written down.

  T1  the script: `bash -n`, executable, provenance header, ONE signal site (plain TERM to one pid), no pkill / killall / sudo / negative pid / kill -9.
  T2  the selector over a crafted listing: picks exactly the old helpers; ignores a `sleep 30`, a `sleep infinity` under another service, a qemu, a claude,
      a bash, a near-miss cgroup, a two-argument sleep, a path-named sleep; keeps the newest (start time first, then pid; a pid-wrap case); none / one helper.
  T3  PLANTS on the selector: widen the match, drop the service test, drop the keep-newest rule, drop the pid tiebreak, decide by pid first. Each reds T2's case.
  T4  the end step against children this module owns: the listed leaked one is ended; the newest and four recycled-pid stand-ins are kept and logged as skipped.
      PLANT: drop the re-check and all four stand-ins are ended (the case reds).
  T5  the whole flow on a crafted /proc: every log field equals the hand reading; --dry-run ends nothing; either lock held (each in turn, TEMP locks) ends
      nothing and logs which; no leaked helper ends nothing; --waited lands in the line; a bad argument exits 2.
      PLANTS: drop the lock guard, drop the dry-run guard.
  T6  the warning: boundary cases by hand; PLANT: drop the boot-lock exemption.
  T7  the real machine, read only: --dry-run on the live /proc prints a well-formed line and ends nothing.
  T8  the census entry (tests/suite_classes.py) and the law file.
"""
import fcntl
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
SCRIPT = os.path.join(REPO, "tools", "maint", "memory-hygiene.sh")
LAW = os.path.join(REPO, "planning", "method", "MEMORY-HYGIENE-LAW.md")
sys.path.insert(0, HERE)

# the process-name fixtures are built from pieces: tests/test_c7_maint_body_boot_guard.py reads every test file's TEXT and takes the booting literal as a
# nested qemu start; this module boots nothing, so it never spells that literal whole (T8 pins it).
QEMU_COMM = "qemu-system-" + "x86"
QEMU_ARGS = QEMU_COMM + "_" + "64 -m 4096"

SVC = "/user.slice/user-1000.slice/user@1000.service/app.slice/claude-keepawake.service"
OTHER = "/user.slice/user-1000.slice/user@1000.service/app.slice/other.service"
TOKEN = "RESTART-THE-LAB-GUEST-AT-THE-NEXT-GAP"
FIELDS = ["mode", "waited_s", "mem_avail_mib", "mem_total_mib", "swap_used_mib", "zram_data_mib", "zram_compr_mib", "zram_total_mib",
          "qemu", "qemu_swap_mib", "top5", "helpers", "kept", "would_end", "ended", "skipped", "leaked_after", "locks", "warn"]


def bash(code, env=None, stdin=None, timeout=60):
    e = dict(os.environ)
    e.update(env or {})
    return subprocess.run(["bash", "-c", code], capture_output=True, text=True, env=e, input=stdin, timeout=timeout)


def mutate(text, old, new):
    """A plant: the script text with ONE term replaced. The term must occur exactly once, so a plant cannot silently be a no-op."""
    assert text.count(old) == 1, "the plant term is not in the script exactly once: %r (%d)" % (old, text.count(old))
    return text.replace(old, new)


def script_text():
    with open(SCRIPT, encoding="utf-8") as fh:
        return fh.read()


def write_variant(tmp, name, text):
    p = os.path.join(tmp, name)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(text)
    return p


def parse_line(line):
    parts = line.split(" ")
    d = {"ts": parts[0]}
    for kv in parts[1:]:
        k, _, v = kv.partition("=")
        d[k] = v
    return d


def start_ticks(pid):
    with open("/proc/%d/stat" % pid) as fh:
        s = fh.read()
    return int(s[s.rindex(")") + 2:].split()[19])


# ------------------------------------------------------------------------------------------------------------------------------ the selector case
LISTING_ROWS = [
    (100, 5000, "sleep", SVC, "sleep infinity"),            # leaked, oldest
    (101, 6000, "sleep", SVC, "sleep infinity"),            # leaked
    (102, 7000, "sleep", SVC, "sleep infinity"),            # the newest: kept
    (103, 5500, "sleep", SVC, "sleep 30"),                   # the service's own loop sleep: not a helper
    (104, 5600, "sleep", OTHER, "sleep infinity"),           # a different service
    (105, 5700, QEMU_COMM, SVC, QEMU_ARGS),
    (106, 5800, "claude", "/user.slice/app.slice/claude.service", "claude"),
    (107, 5900, "bash", SVC, "bash <HOME>/.local/bin/claude-keepawake"),
    (108, 5950, "sleep", SVC + ".d", "sleep infinity"),      # a near-miss cgroup name
    (109, 5960, "sleep", SVC, "sleep infinity extra"),       # more than the single argument
    (110, 5970, "sleep", SVC, "/usr/bin/sleep infinity"),    # not named exactly `sleep`
]
LISTING = "".join("%d\t%d\t%s\t%s\t%s\n" % r for r in LISTING_ROWS)
LISTING_EXPECT = "END\t100\t5000\nEND\t101\t6000\nKEEP\t102\t7000\n"

TIE = "".join("%d\t%d\tsleep\t%s\tsleep infinity\n" % (p, s, SVC) for p, s in ((200, 9000), (300, 9000), (250, 8000)))
TIE_EXPECT = "END\t200\t9000\nKEEP\t300\t9000\nEND\t250\t8000\n"       # listing order; same start: the highest pid is kept; the older start is ended
WRAP = "".join("%d\t%d\tsleep\t%s\tsleep infinity\n" % (p, s, SVC) for p, s in ((4192134, 42228566), (390704, 52625424)))
WRAP_EXPECT = "END\t4192134\t42228566\nKEEP\t390704\t52625424\n"       # the live machine's own pair: the HIGHER pid is the OLDER helper (pid wrap)
ONE = "7\t10\tsleep\t%s\tsleep infinity\n" % SVC
ONE_EXPECT = "KEEP\t7\t10\n"
NONE_LISTING = "".join("%d\t%d\t%s\t%s\t%s\n" % r for r in LISTING_ROWS[3:])
SELECTOR_CASES = ((LISTING, LISTING_EXPECT), (TIE, TIE_EXPECT), (WRAP, WRAP_EXPECT), (ONE, ONE_EXPECT), (NONE_LISTING, ""), ("", ""))


def selector_ok(script_path):
    """True when select_leaked, from the given script, gives the hand answer on every case; else the first difference."""
    for listing, expect in SELECTOR_CASES:
        r = bash('source "$S"; select_leaked', env={"S": script_path}, stdin=listing)
        if r.returncode != 0 or r.stdout != expect:
            return False, "listing %r: got %r want %r (rc %d %s)" % (listing[:30], r.stdout, expect, r.returncode, r.stderr[:100])
    return True, ""


# ------------------------------------------------------------------------------------------------------------------------------ a crafted /proc
def build_proc(root, procs, meminfo, mmstat=None):
    """procs: (pid, comm, args, cgroup, start, rss_kb, swap_kb). Writes comm, cmdline (NUL separated), cgroup, stat, status per pid, plus meminfo."""
    os.makedirs(root, exist_ok=True)
    for pid, comm, args, cg, start, rss, swap in procs:
        d = os.path.join(root, str(pid))
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "comm"), "w") as fh:
            fh.write(comm + "\n")
        with open(os.path.join(d, "cmdline"), "wb") as fh:
            fh.write(("\0".join(args.split(" ")) + "\0").encode())
        with open(os.path.join(d, "cgroup"), "w") as fh:
            fh.write("0::" + cg + "\n")
        with open(os.path.join(d, "stat"), "w") as fh:
            fh.write("%d (%s) S %s\n" % (pid, comm, " ".join(["1"] * 18 + [str(start)] + ["0"] * 20)))
        with open(os.path.join(d, "status"), "w") as fh:
            fh.write("Name:\t%s\nVmRSS:\t%d kB\nVmSwap:\t%d kB\n" % (comm, rss, swap))
    with open(os.path.join(root, "meminfo"), "w") as fh:
        fh.write(meminfo)
    if mmstat is not None:
        with open(os.path.join(os.path.dirname(root), "mm_stat"), "w") as fh:
            fh.write(mmstat)


MEMINFO = "MemTotal:        8000000 kB\nMemFree:          100000 kB\nMemAvailable:    1400000 kB\nSwapTotal:      20000000 kB\nSwapFree:       10000000 kB\n"
MMSTAT = "8589934592 2147483648 2684354560 0 3000000000 1 2 3 4\n"


def procs_for(qemu_swap_kb=4194304):
    sl = lambda p, s: (p, "sleep", "sleep infinity", SVC, s, 1000, 0)
    return [
        sl(1000, 100), sl(1001, 200), sl(1002, 300),
        (1003, "sleep", "sleep 30", SVC, 150, 900, 0),
        (1004, QEMU_COMM, QEMU_ARGS, "/machine.slice/vm.scope", 50, 51200, qemu_swap_kb),
        (1005, "claude-desktop", "claude-desktop", "/a", 60, 614400, 0),
        (1006, "claude", "claude", "/a", 61, 307200, 0),
        (1007, "bash", "bash", "/a", 62, 10240, 0),
        (1009, "hubpoll", "hubpoll", "/a", 63, 204800, 0),
        (1010, "gnome-shell", "gnome-shell", "/a", 64, 153600, 0),
        (1011, "Xorg", "Xorg", "/a", 65, 102400, 0),
    ]


class Flow:
    """One run of the whole script's main() on a crafted /proc, the signal replaced by a recorder. Temp locks, temp log, temp everything."""

    def __init__(self, tc, script=SCRIPT, procs=None, meminfo=MEMINFO):
        self.tmp = tempfile.mkdtemp(prefix="m47t")
        tc.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.root = os.path.join(self.tmp, "proc")
        build_proc(self.root, procs if procs is not None else procs_for(), meminfo, MMSTAT)
        self.sweep = os.path.join(self.tmp, "sweep.lock")
        self.boot = os.path.join(self.tmp, "boot.lock")
        self.log = os.path.join(self.tmp, "log")
        self.rec = os.path.join(self.tmp, "rec")
        self.script = script

    def run(self, *args):
        env = {"AWIGOS_MEMHYG_PROC": self.root, "AWIGOS_MEMHYG_ZRAM_MMSTAT": os.path.join(self.tmp, "mm_stat"), "AWIGOS_MEMHYG_LOG": self.log,
               "AWIGOS_MEMHYG_SWEEP_LOCK": self.sweep, "AWIGOS_MEMHYG_BOOT_LOCK": self.boot, "S": self.script, "REC": self.rec}
        r2 = subprocess.run(["bash", "-c", 'source "$S"; signal_helper() { echo "$1" >> "$REC"; return 0; }; main "$@"', "x"] + list(args),
                            capture_output=True, text=True, env=dict(os.environ, **env))
        self.out, self.rc = r2.stdout, r2.returncode
        self.err = r2.stderr
        return self

    def line(self):
        lines = [l for l in self.out.splitlines() if re.match(r"^\d{4}-\d\d-\d\dT", l)]
        return parse_line(lines[-1]) if lines else None

    def recorded(self):
        if not os.path.exists(self.rec):
            return []
        with open(self.rec) as fh:
            return fh.read().split()

    def logged(self):
        if not os.path.exists(self.log):
            return []
        with open(self.log) as fh:
            return fh.read().splitlines()


class HeldLock:
    def __init__(self, path):
        self.fh = open(path, "a")
        fcntl.flock(self.fh, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def release(self):
        fcntl.flock(self.fh, fcntl.LOCK_UN)
        self.fh.close()


# ------------------------------------------------------------------------------------------------------------------------------ T1
class TestT1TheScript(unittest.TestCase):
    def test_syntax_and_mode(self):
        r = subprocess.run(["bash", "-n", SCRIPT], capture_output=True, text=True)
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        self.assertTrue(os.access(SCRIPT, os.X_OK))
        with open(SCRIPT, encoding="utf-8") as fh:
            head = fh.read(400)
        self.assertTrue(head.startswith("#!/usr/bin/env bash\n# Awig OS provenance"))

    def test_one_signal_site_and_only_a_plain_term_to_one_pid(self):
        code = [l for l in script_text().splitlines() if not l.lstrip().startswith("#")]
        kills = [l.strip() for l in code if re.search(r"\bkill\b", l)]
        self.assertEqual(kills, ['kill -TERM -- "$1" 2>/dev/null'])
        joined = "\n".join(code)
        for banned in ("pkill", "killall", "sudo", "kill -9", "kill -KILL", "kill -- -", "kill -TERM -- -", "systemctl", "xargs kill", "fuser -k"):
            self.assertNotIn(banned, joined, banned)
        # the only function that holds the call is signal_helper, and it refuses anything but the real /proc
        m = re.search(r"signal_helper\(\) \{\n(.*?)\n\}", script_text(), re.S)
        self.assertIn('[ "$PROC" = "/proc" ] || return 1', m.group(1))

    def test_the_grep_can_fail(self):
        # control: the same reading over a text that DOES widen the signal finds it
        wide = script_text().replace('kill -TERM -- "$1"', 'pkill -f sleep')
        code = [l for l in wide.splitlines() if not l.lstrip().startswith("#")]
        self.assertTrue(any("pkill" in l for l in code))


# ------------------------------------------------------------------------------------------------------------------------------ T2 / T3
class TestT2TheSelector(unittest.TestCase):
    def test_hand_answers(self):
        ok, why = selector_ok(SCRIPT)
        self.assertTrue(ok, why)

    def test_each_case_by_name(self):
        r = bash('source "$S"; select_leaked', env={"S": SCRIPT}, stdin=LISTING)
        self.assertEqual(r.stdout, LISTING_EXPECT)          # none of 103..110 is picked
        for pid in ("103", "104", "105", "106", "107", "108", "109", "110"):
            self.assertNotIn("\t" + pid + "\t", r.stdout)


class TestT3SelectorPlants(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="m47t")
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.text = script_text()

    def red(self, name, old, new):
        self.assertTrue(selector_ok(SCRIPT)[0], "the live selector must be green before a plant can mean anything")
        p = write_variant(self.tmp, name + ".sh", mutate(self.text, old, new))
        ok, why = selector_ok(p)
        self.assertFalse(ok, "the plant %s did not red the selector case" % name)
        return why

    def test_plant_widen_to_any_sleep(self):
        why = self.red("widen", '$5 == "sleep infinity" && ', "")
        self.assertIn("103", why + LISTING)                  # the `sleep 30` is what it picks; the reading below proves it
        p = write_variant(self.tmp, "w.sh", mutate(self.text, '$5 == "sleep infinity" && ', ""))
        r = bash('source "$S"; select_leaked', env={"S": p}, stdin=LISTING)
        self.assertIn("END\t103\t5500", r.stdout)

    def test_plant_drop_the_service_test(self):
        self.red("noservice", 'base($4) == svc && ', "")

    def test_plant_drop_keep_the_newest(self):
        self.red("keepnone", "if (i == newest)", "if (0)")

    def test_plant_drop_the_pid_tiebreak(self):
        self.red("notie", "(st[i] + 0 == st[newest] + 0 && pid[i] + 0 > pid[newest] + 0)", "0")

    def test_plant_decide_by_pid_first(self):
        self.red("pidfirst", "st[i] + 0 > st[newest] + 0 || (st[i] + 0 == st[newest] + 0 && pid[i] + 0 > pid[newest] + 0)", "pid[i] + 0 > pid[newest] + 0")


# ------------------------------------------------------------------------------------------------------------------------------ T4
class TestT4TheEndStepOnOwnedChildren(unittest.TestCase):
    """The one real signal in this module. Every process signalled is a child this module started; the cgroup read is replaced by a test function
    (the children are not in any service cgroup), and each row of the listing is crafted around the children's real pids."""

    def case(self, script_path):
        kids = {}

        def spawn(name, argv):
            p = subprocess.Popen(argv, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            kids[name] = p
            time.sleep(0.06)                  # distinct start ticks (10 ms each)
            return p

        try:
            a = spawn("A", ["sleep", "infinity"])          # leaked, listed correctly: must be ended
            r3 = spawn("R3", ["sleep", "infinity"])        # recycled: right name, args, cgroup, but its START differs from the listing
            r2 = spawn("R2", ["sleep", "infinity"])        # recycled: right name and args, but its CGROUP is another service
            r1 = spawn("R1", ["sleep", "30"])              # recycled: named `sleep`, other arguments
            r4 = spawn("R4", [sys.executable, "-c", "import time; time.sleep(120)"])   # recycled: another program
            b = spawn("B", ["sleep", "infinity"])          # the newest: kept
            rows = [
                (a.pid, start_ticks(a.pid), "sleep", SVC, "sleep infinity"),
                (r3.pid, start_ticks(r3.pid) - 5, "sleep", SVC, "sleep infinity"),
                (r2.pid, start_ticks(r2.pid), "sleep", SVC, "sleep infinity"),
                (r1.pid, 1, "sleep", SVC, "sleep infinity"),
                (r4.pid, 2, "sleep", SVC, "sleep infinity"),
                (b.pid, start_ticks(b.pid), "sleep", SVC, "sleep infinity"),
            ]
            listing = "".join("%d\t%d\t%s\t%s\t%s\n" % r for r in rows)
            svc_pids = "|".join(str(p.pid) for p in (a, r3, r1, r4, b))
            code = ('source "$S"; cgroup_of() { case "$1" in %s) echo "%s";; %d) echo "%s";; *) echo /unrelated;; esac; }; '
                    'select_leaked | { end_selected 0 0; echo "ENDED=$ENDED"; echo "SKIPPED=$SKIPPED"; }' % (svc_pids, SVC, r2.pid, OTHER))
            r = bash(code, env={"S": script_path}, stdin=listing)
            time.sleep(0.3)
            alive = {n: p.poll() is None for n, p in kids.items()}
            return r, alive, kids
        finally:
            for p in kids.values():
                if p.poll() is None:
                    p.kill()
                p.wait()

    def test_the_listed_leaked_one_is_ended_and_nothing_else(self):
        r, alive, kids = self.case(SCRIPT)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(alive, {"A": False, "R3": True, "R2": True, "R1": True, "R4": True, "B": True})
        ended = [l for l in r.stdout.splitlines() if l.startswith("ENDED=")][0]
        skipped = [l for l in r.stdout.splitlines() if l.startswith("SKIPPED=")][0]
        self.assertEqual(ended, "ENDED=%d" % kids["A"].pid)
        for n in ("R3", "R2", "R1", "R4"):
            self.assertIn("%d:identity-changed" % kids[n].pid, skipped)
        self.assertNotIn(str(kids["B"].pid), skipped)

    def test_plant_drop_the_recheck_ends_the_recycled_stand_ins(self):
        tmp = tempfile.mkdtemp(prefix="m47t")
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        p = write_variant(tmp, "norecheck.sh", mutate(script_text(), 'if still_same "$pid" "$start"; then', "if true; then"))
        r, alive, kids = self.case(p)
        self.assertEqual(alive, {"A": False, "R3": False, "R2": False, "R1": False, "R4": False, "B": True},
                         "with the re-check dropped the four recycled stand-ins are ended: the T4 case above can fail")


# ------------------------------------------------------------------------------------------------------------------------------ T5 / T6
class TestT5TheWholeFlow(unittest.TestCase):
    def test_the_log_line_equals_the_hand_reading(self):
        f = Flow(self).run("--waited", "7")
        self.assertEqual(f.rc, 0, f.err)
        d = f.line()
        self.assertEqual(list(d)[1:], FIELDS)
        want = {"mode": "run", "waited_s": "7", "mem_avail_mib": "1367", "mem_total_mib": "7812", "swap_used_mib": "9765",
                "zram_data_mib": "8192", "zram_compr_mib": "2048", "zram_total_mib": "2560",
                "qemu": "1004:50/4096", "qemu_swap_mib": "4096",
                "top5": "claude-desktop:1005:600,claude:1006:300,hubpoll:1009:200,gnome-shell:1010:150,Xorg:1011:100",
                "helpers": "3", "kept": "1002", "would_end": "1000,1001", "ended": "1000,1001", "skipped": "-", "leaked_after": "2",
                "locks": "free", "warn": TOKEN}
        for k, v in want.items():
            self.assertEqual(d[k], v, k)
        self.assertEqual(f.recorded(), ["1000", "1001"])          # the two old helpers, no other pid
        self.assertEqual(len(f.logged()), 1)                      # one log append per run
        self.assertEqual(f.logged()[0], [l for l in f.out.splitlines() if l.startswith("20")][-1])

    def test_dry_run_lists_and_ends_nothing(self):
        f = Flow(self).run("--dry-run")
        self.assertEqual(f.recorded(), [])
        self.assertIn("WOULD-END pid=1000 start_ticks=100", f.out)
        self.assertIn("WOULD-END pid=1001 start_ticks=200", f.out)
        d = f.line()
        self.assertEqual((d["mode"], d["would_end"], d["ended"]), ("dry-run", "1000,1001", "-"))

    def test_after_gate_is_the_same_act(self):
        f = Flow(self).run("--after-gate")
        self.assertEqual(f.recorded(), ["1000", "1001"])
        self.assertEqual(f.line()["mode"], "after-gate")
        g = Flow(self).run("--dry-run", "--after-gate")
        self.assertEqual((g.recorded(), g.line()["mode"]), ([], "dry-run+after-gate"))

    def test_either_lock_held_ends_nothing_and_logs_which(self):
        for which, want in (("sweep", "held:sweep"), ("boot", "held:boot"), ("both", "held:sweep")):
            f = Flow(self)
            held = []
            try:
                if which in ("sweep", "both"):
                    held.append(HeldLock(f.sweep))
                if which in ("boot", "both"):
                    held.append(HeldLock(f.boot))
                f.run()
            finally:
                for h in held:
                    h.release()
            d = f.line()
            self.assertEqual(f.recorded(), [], which)
            self.assertEqual((d["locks"], d["ended"], d["would_end"]), (want, "-", "1000,1001"), which)

    def test_the_temp_locks_are_the_only_ones_taken(self):
        f = Flow(self).run()
        self.assertTrue(os.path.exists(f.sweep) and os.path.exists(f.boot))
        self.assertNotIn("/tmp/awigos-", " ".join(f.out.split()))

    def test_no_leaked_helper_ends_nothing(self):
        f = Flow(self, procs=[p for p in procs_for() if p[0] not in (1000, 1001)]).run()
        d = f.line()
        self.assertEqual((f.recorded(), d["ended"], d["would_end"], d["helpers"], d["kept"], d["leaked_after"]), ([], "-", "-", "1", "1002", "0"))

    def test_no_helper_at_all(self):
        f = Flow(self, procs=[p for p in procs_for() if p[0] not in (1000, 1001, 1002)]).run()
        d = f.line()
        self.assertEqual((f.recorded(), d["helpers"], d["kept"], d["ended"]), ([], "0", "-", "-"))

    def test_bad_arguments_exit_two_and_log_nothing(self):
        for args in (["--waited"], ["--waited", "abc"], ["--nonsense"]):
            f = Flow(self).run(*args)
            self.assertEqual(f.rc, 2, args)
            self.assertEqual(f.logged(), [])

    def test_unreadable_status_is_not_logged_as_none(self):
        f = Flow(self)
        for d in os.listdir(f.root):
            if d.isdigit():
                os.remove(os.path.join(f.root, d, "status"))
        f.run("--dry-run")
        d = f.line()
        self.assertEqual((d["qemu"], d["top5"]), ("unreadable", "unreadable"))

    def test_a_fake_proc_never_reaches_the_real_signal(self):
        # the real signal_helper (not the recorder) refuses when PROC is not /proc: run main with it left in place
        f = Flow(self)
        env = {"AWIGOS_MEMHYG_PROC": f.root, "AWIGOS_MEMHYG_ZRAM_MMSTAT": os.path.join(f.tmp, "mm_stat"), "AWIGOS_MEMHYG_LOG": f.log,
               "AWIGOS_MEMHYG_SWEEP_LOCK": f.sweep, "AWIGOS_MEMHYG_BOOT_LOCK": f.boot}
        r = bash('bash "%s"' % SCRIPT, env=env)
        d = parse_line([l for l in r.stdout.splitlines() if l.startswith("20")][-1])
        self.assertEqual((d["ended"], d["skipped"]), ("-", "1000:signal-refused,1001:signal-refused"))

    def test_plant_drop_the_lock_guard(self):
        p = write_variant(tempfile.mkdtemp(prefix="m47t"), "nolock.sh", mutate(script_text(), 'if [ "$locks_ok" -ne 0 ]; then continue; fi', ":"))
        self.addCleanup(shutil.rmtree, os.path.dirname(p), ignore_errors=True)
        f = Flow(self, script=p)
        h = HeldLock(f.sweep)
        try:
            f.run()
        finally:
            h.release()
        self.assertEqual(f.recorded(), ["1000", "1001"], "with the guard dropped a held lock no longer stops the act: the lock case above can fail")

    def test_plant_drop_the_dry_run_guard(self):
        p = write_variant(tempfile.mkdtemp(prefix="m47t"), "nodry.sh", mutate(script_text(), 'if [ "$dry" -eq 1 ]; then\n      echo "WOULD-END', 'if false; then\n      echo "WOULD-END'))
        self.addCleanup(shutil.rmtree, os.path.dirname(p), ignore_errors=True)
        f = Flow(self, script=p).run("--dry-run")
        self.assertEqual(f.recorded(), ["1000", "1001"], "with the dry-run guard dropped --dry-run ends them: the dry-run case above can fail")


class TestT6TheWarning(unittest.TestCase):
    def warn(self, swap, avail, held, script=SCRIPT):
        r = bash('source "$S"; warn_for %d %d %d' % (swap, avail, held), env={"S": script})
        return r.stdout

    def test_boundaries_by_hand(self):
        self.assertEqual(self.warn(2049, 9999, 0), TOKEN)         # swapped above 2 GiB
        self.assertEqual(self.warn(2048, 9999, 0), "")            # at 2 GiB: not above
        self.assertEqual(self.warn(0, 1535, 0), TOKEN)            # under 1.5 GiB, no boot lock
        self.assertEqual(self.warn(0, 1536, 0), "")               # at 1.5 GiB: not under
        self.assertEqual(self.warn(0, 1535, 1), "")               # under 1.5 GiB but a boot is under way
        self.assertEqual(self.warn(4096, 1535, 1), TOKEN)         # swap rule does not look at the lock

    def test_plant_drop_the_boot_lock_exemption(self):
        tmp = tempfile.mkdtemp(prefix="m47t")
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        p = write_variant(tmp, "w.sh", mutate(script_text(), ' && [ "$bootheld" -ne 1 ]', ""))
        self.assertEqual(self.warn(0, 1535, 1, p), TOKEN)         # the plant warns during a boot: the case above reds on it

    def test_the_flow_warns_on_the_lab_vms_swap(self):
        f = Flow(self, procs=procs_for(qemu_swap_kb=2097152 + 1024), meminfo=MEMINFO.replace("1400000", "4000000")).run("--dry-run")
        self.assertEqual(f.line()["warn"], TOKEN)
        g = Flow(self, procs=procs_for(qemu_swap_kb=1024), meminfo=MEMINFO.replace("1400000", "4000000")).run("--dry-run")
        self.assertEqual(g.line()["warn"], "none")


# ------------------------------------------------------------------------------------------------------------------------------ T7 / T8
class TestT7TheRealMachineReadOnly(unittest.TestCase):
    def test_dry_run_on_the_live_proc(self):
        tmp = tempfile.mkdtemp(prefix="m47t")
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        env = {"AWIGOS_MEMHYG_LOG": os.path.join(tmp, "log"), "AWIGOS_MEMHYG_SWEEP_LOCK": os.path.join(tmp, "s"), "AWIGOS_MEMHYG_BOOT_LOCK": os.path.join(tmp, "b")}
        r = subprocess.run(["nice", "-n", "19", "bash", SCRIPT, "--dry-run"], capture_output=True, text=True, env=dict(os.environ, **env), timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        d = parse_line([l for l in r.stdout.splitlines() if l.startswith("20")][-1])
        self.assertEqual(list(d)[1:], FIELDS)
        self.assertEqual((d["mode"], d["ended"]), ("dry-run", "-"))
        self.assertGreater(int(d["mem_total_mib"]), 0)
        with open("/proc/meminfo") as fh:
            mt = [int(l.split()[1]) for l in fh if l.startswith("MemTotal:")][0] // 1024
        self.assertEqual(int(d["mem_total_mib"]), mt)
        self.assertTrue(set(d["would_end"].split(",")) <= set(re.findall(r"WOULD-END pid=(\d+)", r.stdout)) | {"-"})
        with open(env["AWIGOS_MEMHYG_LOG"]) as fh:
            self.assertEqual(len(fh.read().splitlines()), 1)


class TestT8TheCensusEntryAndTheLaw(unittest.TestCase):
    def test_the_suite_classes_entry(self):
        from suite_classes import SUITE_CLASSES, TREE_BOUND
        mod = os.path.splitext(os.path.basename(__file__))[0]
        self.assertEqual(SUITE_CLASSES.get(mod), (TREE_BOUND, "tools/maint/memory-hygiene.sh"))
        with open(__file__, encoding="utf-8") as fh:
            self.assertIn("tools/maint/memory-hygiene.sh", fh.read())

    def test_the_module_never_spells_the_booting_literal_and_starts_no_qemu(self):
        # the guard test reads every test file's text; assembled here from pieces so this test cannot be the file it forbids
        booting = "qemu-system-" + "x86" + "_" + "64"
        with open(__file__, encoding="utf-8") as fh:
            text = fh.read()
        self.assertNotIn(booting, text)
        self.assertNotIn("-pid" + "file", text)
        # control: the check can fail
        self.assertIn(booting, "x " + booting + " -m 4096")
        # no subprocess in this module is a qemu: the argv lists it passes start with bash, sleep, nice, python or the script
        for m in re.finditer(r"subprocess\.(?:run|Popen)\(\[([^\]]*)\]", text):
            self.assertNotIn("qemu", m.group(1).split(",")[0].lower())

    def test_the_law_file(self):
        with open(LAW, encoding="utf-8") as fh:
            text = fh.read()
        # the law file is a kept document under planning/: it keeps the old name in its banner, lock paths and variable
        self.assertTrue(text.startswith("<!-- gov-" "os provenance"))
        for needle in (TOKEN, "/tmp/gov" "os-sweep.lock", "/tmp/gov" "os-body-boot.lock", "claude-keepawake.service", "MEMORY-HYGIENE.log", "GOV" "OS_MEMHYG_LOG",
                       "0 */4 * * *", "--after-gate", "--waited", "--dry-run"):
            self.assertIn(needle, text, needle)


if __name__ == "__main__":
    unittest.main()
