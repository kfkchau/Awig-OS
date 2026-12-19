# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a host-side test-gate tool that takes the
# sweep lock and the body-boot lock once, runs a list of test modules back to back inside that one hold, reads the free-memory floor before each, and
# prints the seconds every wait and setup took). HOST ONLY: scratch trees of tiny modules, scratch locks, a scratch meminfo file, a stub probe and a stub
# hygiene script; no guest, no ssh, no boot. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""C9-MAINT-51 - THE GATE HOLDS ITS PLACE: tools/test/gate.py, one hold of both locks for the whole module list, every wait and setup timed.
(planning/exec/C9-MAINT-51-THE-GATE-HOLDS-ITS-PLACE-ONE-HOLD-OF-BOTH-LOCKS-FOR-THE-WHOLE-MODULE-LIST-AND-EVERY-WAIT-AND-SETUP-IS-TIMED.md, plan sha256
0de8b40ffeea95517145e7dbcac16f5109265ff205f86c0b40fb423787470df0.) The binding read for tests/suite_classes.py is the tool's path: tools/test/gate.py.

The tool is driven as a PROCESS on a scratch root of crafted modules with scratch lock files and a scratch meminfo file; the real locks are never named,
and no check here can reach the lab guest (the probe is a stub shell command). Every expected value is written by hand (rule 16). Every plant is the
LIVE tool's own source with ONE term changed (the term is asserted to occur exactly once, so a plant cannot silently be a no-op), run beside copies of
run.py and sweep.py in a scratch folder, and each is run once on the real check before it is believed (planning/evidence/C9-MAINT-51-*/A2-plants.txt).

  T0  static: the header, the executable bit, run.py and sweep.py imported by path and never copied, no real lock path, no booting literal in the tool.
  T1  ONE HOLD: a contender for the sweep lock started inside the hold gets it only after the last module; one WAITED line for the whole gate.   PLANT 1
  T2  THE ORDER: sweep lock first, then body-boot; a holder of each in turn shows the gate waiting on exactly that one, holding the sweep lock first.
  T3  THE FLOOR: under it the gate waits, prints the seconds, and after the limit stops with a named reason and runs nothing; one MiB under stops, at
      the floor runs; room restored mid-wait runs.                                                                                       PLANT 2
  T4  THE TABLE equals a hand reading on crafted modules (a pass, a fail, a skip, a slow one) and each verdict line is run.py's own.
  T5  --stop-at-first-red ends at the first red and names the modules not run; without it every module runs.                              PLANT 4
  T6  THE HYGIENE CALL comes after both locks are released and carries the waited total; --no-hygiene calls nothing.                      PLANT 3
  T7  refusals before any lock; an interrupt releases both locks, prints the table and still calls hygiene.
"""
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GATE = os.path.join(REPO, "tools", "test", "gate.py")
RUN_PY = os.path.join(REPO, "tools", "test", "run.py")
SWEEP_PY = os.path.join(REPO, "tools", "test", "sweep.py")

GIB_KB = 1048576
FLOOR_GIB = 1.5
ROOMY = "8.0"
PROBE = "sleep 0.2; echo guest-ok"             # stands in for the ssh probe: 0.2 s each, so a measured setup has a floor to be read against

# the real lock paths and the booting literal are ASSEMBLED, never written whole: this module is read by whole-tree scans
REAL_SWEEP_LOCK = "/tmp/awigos-" + "sweep.lock"
REAL_BOOT_LOCK = "/tmp/awigos-" + "body-boot.lock"
BOOTING = "qemu-system-" + "x86_64"

HOLDER = ("import fcntl, os, sys, time\n"
          "fd = os.open(sys.argv[1], os.O_RDWR | os.O_CREAT, 0o666)\n"
          "fcntl.flock(fd, fcntl.LOCK_EX)\n"
          "open(sys.argv[2], 'w').write(repr(time.time()))\n"
          "time.sleep(float(sys.argv[3]))\n")

STUB_HYGIENE = ("#!/bin/bash\n"
                "S=$(flock -n \"$GATE_STUB_SWEEP\" true && echo free || echo HELD)\n"
                "B=$(flock -n \"$GATE_STUB_BOOT\" true && echo free || echo HELD)\n"
                "echo \"args=$* sweep=$S boot=$B\" >> \"$GATE_STUB_RECORD\"\n")

MODULE = ("import os, time, unittest\n"
          "time.sleep(%(imp)r)\n"
          "def setUpModule():\n    open(os.path.join(%(marks)r, '%(name)s.start'), 'w').write(repr(time.time()))\n"
          "def tearDownModule():\n    open(os.path.join(%(marks)r, '%(name)s.end'), 'w').write(repr(time.time()))\n"
          "class T(unittest.TestCase):\n%(body)s")

BODIES = {
    # name: (import seconds, body)
    "test_m_pass": (0.4, "    def test_a(self):\n        self.assertTrue(True)\n    def test_b(self):\n        self.assertEqual(1, 1)\n"
                         "    def test_c(self):\n        time.sleep(0.3)\n"),
    "test_m_fail": (0.0, "    def test_a(self):\n        self.assertTrue(True)\n    def test_b(self):\n        self.assertEqual(1, 2)\n"),
    "test_m_skip": (0.0, "    def test_a(self):\n        self.assertTrue(True)\n    def test_b(self):\n        self.skipTest('crafted')\n"),
    "test_m_slow": (0.0, "    def test_a(self):\n        time.sleep(1.0)\n"),
    "test_m_one": (0.0, "    def test_a(self):\n        time.sleep(0.6)\n"),
    "test_m_two": (0.0, "    def test_a(self):\n        time.sleep(0.6)\n"),
    "test_m_three": (0.0, "    def test_a(self):\n        time.sleep(0.6)\n"),
    "test_m_gitslow": (0.0, "    def test_a(self):\n        time.sleep(3.0)\n"),
    "test_m_after": (0.0, "    def test_a(self):\n        self.assertTrue(True)\n"),
}


def build_scratch(tmp):
    """The scratch root of crafted modules, a marks folder and a locks folder, all inside `tmp`. Returns (root, marks)."""
    root, marks = os.path.join(tmp, "root"), os.path.join(tmp, "marks")
    os.makedirs(os.path.join(root, "tests"))
    os.makedirs(marks)
    for name, (imp, body) in BODIES.items():
        with open(os.path.join(root, "tests", name + ".py"), "w", encoding="utf-8") as fh:
            fh.write(MODULE % {"imp": imp, "marks": marks, "name": name, "body": body})
    return root, marks


def write_meminfo(path, gib):
    tmp = path + ".new"
    with open(tmp, "w", encoding="ascii") as fh:
        fh.write("MemTotal:       8000000 kB\nMemAvailable:   %d kB\n" % int(gib * GIB_KB))
    os.replace(tmp, path)


def parse_table(text):
    """{module: {column: value}} from the printed table, and the WAITED total line's three numbers."""
    lines = text.splitlines()
    i = next(k for k, ln in enumerate(lines) if ln.startswith("GATE TABLE"))
    head = lines[i + 1].split()
    rows = {}
    j = i + 2
    while not lines[j].startswith("WAITED total"):
        f = lines[j].split()
        rows[f[0]] = dict(zip(head, f))
        j += 1
    nums = re.findall(r"[\d.]+", lines[j])
    return rows, [float(n) for n in nums]


class Live:
    """A gate process whose output is collected as it is printed, so a test can act on a line the moment it appears."""

    def __init__(self, gate_py, argv, env, wrapper=False):
        if wrapper:                  # a child of a backgrounded shell may inherit SIGINT ignored; this puts the default handler back
            code = ("import signal, sys, runpy\nsignal.signal(signal.SIGINT, signal.default_int_handler)\n"
                    "sys.argv = ['gate.py'] + sys.argv[1:]\nrunpy.run_path(%r, run_name='__main__')\n" % gate_py)
            cmd = [sys.executable, "-c", code] + argv
        else:
            cmd = [sys.executable, gate_py] + argv
        self.p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, text=True, env=env)
        self.lines = []
        self.cv = threading.Condition()
        self.t = threading.Thread(target=self._pump, daemon=True)
        self.t.start()

    def _pump(self):
        for ln in self.p.stdout:
            with self.cv:
                self.lines.append(ln.rstrip("\n"))
                self.cv.notify_all()

    def wait_for(self, needle, timeout=30):
        end = time.monotonic() + timeout
        with self.cv:
            while not any(needle in ln for ln in self.lines):
                left = end - time.monotonic()
                if left <= 0:
                    return False
                self.cv.wait(left)
        return True

    def finish(self, timeout=90):
        try:
            rc = self.p.wait(timeout)
        except subprocess.TimeoutExpired:
            self.p.kill()
            rc = self.p.wait()
            self.lines.append("TEST HARNESS: gate killed after %s s" % timeout)
        self.t.join(5)
        return rc

    @property
    def text(self):
        with self.cv:
            return "\n".join(self.lines)


class Rig:
    """One scratch world: root, marks, locks, a meminfo file, the stub hygiene script, and every process started (killed at the end)."""

    def __init__(self):
        self.tmp = tempfile.mkdtemp(prefix="awigos-m51-test-")
        self.root, self.marks = build_scratch(self.tmp)
        self.sl, self.bl = os.path.join(self.tmp, "sweep.lock"), os.path.join(self.tmp, "boot.lock")
        self.mem = os.path.join(self.tmp, "meminfo")
        write_meminfo(self.mem, float(ROOMY))
        self.stub = os.path.join(self.tmp, "stub-hygiene.sh")
        with open(self.stub, "w", encoding="utf-8") as fh:
            fh.write(STUB_HYGIENE)
        self.record = os.path.join(self.tmp, "hygiene-record.txt")
        self.n = 0
        self.procs = []
        self.env = dict(os.environ, GATE_STUB_SWEEP=self.sl, GATE_STUB_BOOT=self.bl, GATE_STUB_RECORD=self.record)
        self.env.pop("AWIGOS_GUEST_BLOCKED", None)
        # a run of this module through tools/test/run.py has the ssh shim first on PATH; the gate (like the guest gate it stands for) is run without one
        self.env["PATH"] = os.pathsep.join(d for d in self.env.get("PATH", "").split(os.pathsep) if "awigos-nossh-" not in d)

    def close(self):
        for p in self.procs:
            if p.poll() is None:
                p.kill()
            p.wait()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def fresh(self):
        """A new numbered log path and cleared marks and hygiene record, so one scenario cannot read another's."""
        self.n += 1
        for f in os.listdir(self.marks):
            os.remove(os.path.join(self.marks, f))
        if os.path.exists(self.record):
            os.remove(self.record)
        return os.path.join(self.tmp, "gate-%d.log" % self.n)

    def args(self, mods, log, extra=(), hygiene=True, probe=PROBE):
        a = list(mods) + ["--root", self.root, "--sweep-lock", self.sl, "--boot-lock", self.bl, "--meminfo", self.mem,
                          "--log", log, "--probe", probe, "--floor-poll", "0.2"]
        a += ["--hygiene-script", self.stub] if hygiene else ["--no-hygiene"]
        return a + list(extra)

    def gate(self, gate_py, mods, log, extra=(), hygiene=True, probe=PROBE, wrapper=False):
        g = Live(gate_py, self.args(mods, log, extra, hygiene, probe), self.env, wrapper)
        self.procs.append(g.p)
        return g

    def holder(self, lock, seconds):
        """Holds `lock` for `seconds`; returns once it is held, and the process."""
        mark = os.path.join(self.tmp, "held-%d" % len(self.procs))
        p = subprocess.Popen([sys.executable, "-c", HOLDER, lock, mark, str(seconds)])
        self.procs.append(p)
        self.wait_file(mark)
        return p

    def contender(self, lock, hold=0.3):
        """Asks for `lock` (blocking); the time it GOT it is written to the returned file."""
        mark = os.path.join(self.tmp, "got-%d" % len(self.procs))
        p = subprocess.Popen([sys.executable, "-c", HOLDER, lock, mark, str(hold)])
        self.procs.append(p)
        return p, mark

    @staticmethod
    def wait_file(path, timeout=15):
        end = time.monotonic() + timeout
        while True:
            if os.path.exists(path):
                with open(path) as fh:
                    if fh.read():
                        return
            if time.monotonic() > end:
                raise AssertionError("never appeared: " + path)
            time.sleep(0.02)

    def mark(self, name):
        p = os.path.join(self.marks, name)
        return float(open(p).read()) if os.path.exists(p) else None

    def lock_free(self, lock):
        import fcntl
        fd = os.open(lock, os.O_RDWR | os.O_CREAT, 0o666)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return True
        except BlockingIOError:
            return False
        finally:
            os.close(fd)


# ------------------------------------------------------------------------------------------------------------------ plants
# each plant: (term in the live tool, exactly once, replacement). The plant tool is the live source with only that term changed.
PLANTS = {
    1: ("                row = run_one(ctx, m)\n",
        "                release(fds)\n                time.sleep(0.4)\n"
        "                fds.append(drv.take_lock(sweep_lock, 'sweep lock'))\n                fds.append(drv.take_lock(boot_lock, 'body-boot lock'))\n"
        "                row = run_one(ctx, m)\n"),
    2: ("    waited, why = wait_for_floor(ctx, module)           # THE FLOOR READ\n",
        "    waited, why = 0.0, None\n"),
    3: ("            release(fds)\n            if held0 is not None:\n",
        "            call_hygiene(ctx)\n            release(fds)\n            if held0 is not None:\n"),
    5: ('with open(self.path, "a", encoding="utf-8") as fh:\n                fh.write(s)\n',
        'if getattr(self, "held", None) is None:\n                self.held = open(self.path, "a", encoding="utf-8")\n'
        '            self.held.write(s)\n            self.held.flush()\n'),
    4: ('                if a.stop_at_first_red and row["verdict"] != "PASS":\n',
        "                if False:\n"),
}


def make_plant(tmp, n):
    """A scratch copy of the three tools with plant `n` cut into gate.py; returns the plant's gate.py path."""
    src = open(GATE, encoding="utf-8").read()
    term, new = PLANTS[n]
    assert src.count(term) == 1, "plant %d term occurs %d times in the live tool" % (n, src.count(term))
    d = os.path.join(tmp, "plant%d" % n, "tools", "test")
    os.makedirs(d)
    shutil.copy(RUN_PY, os.path.join(d, "run.py"))
    shutil.copy(SWEEP_PY, os.path.join(d, "sweep.py"))
    with open(os.path.join(d, "gate.py"), "w", encoding="utf-8") as fh:
        fh.write(src.replace(term, new))
    return os.path.join(d, "gate.py")


# ------------------------------------------------------------------------------------------------------------------ the checks
# Each check drives a gate.py (the live one, or a plant) in a fresh scenario and returns a list of failure sentences; [] = it holds.

def check_one_hold(rig, gate_py):
    bad = []
    log = rig.fresh()
    queue = rig.holder(rig.sl, 1.0)                       # another seat's batch holds the sweep lock when the gate starts: it queues, once
    g = rig.gate(gate_py, ["test_m_one", "test_m_two", "test_m_three"], log)
    if not g.wait_for("LOCKS TAKEN", 30):
        return ["the gate never took its locks"]
    contender, got = rig.contender(rig.sl)                # another seat asks for the sweep lock INSIDE the hold
    rc = g.finish()
    contender.wait(30)
    text = open(log, encoding="utf-8").read()
    if rc != 0:
        bad.append("gate exit %d" % rc)
    waited_lines = re.findall(r"^WAITED [\d.]+ s for the ", text, re.M)
    if len(waited_lines) != 1:
        bad.append("the log has %d WAITED lines, want exactly one for the whole gate" % len(waited_lines))
    end3, start3 = rig.mark("test_m_three.end"), rig.mark("test_m_three.start")
    if end3 is None or not os.path.exists(got):
        return bad + ["the third module or the contender never ran"]
    got_t = float(open(got).read())
    if got_t <= end3:
        bad.append("the contender got the sweep lock %.2f s BEFORE the last module ended (between modules)" % (end3 - got_t))
    queue.wait(10)
    return bad


def check_order(rig, gate_py):
    bad = []
    # (a) the sweep lock held by another: the gate waits on it and on nothing else
    log = rig.fresh()
    rig.holder(rig.sl, 1.2)
    g = rig.gate(gate_py, ["test_m_after"], log)
    rc = g.finish()
    t = g.text
    if rc != 0 or "WAITING for the sweep lock" not in t or not re.search(r"^WAITED [\d.]+ s for the sweep lock", t, re.M):
        bad.append("sweep held: exit %d, output lacks the sweep WAITING/WAITED lines" % rc)
    if "WAITING for the body-boot lock" in t:
        bad.append("sweep held: the gate waited on the body-boot lock too")
    # (b) the body-boot lock held by another: the gate waits on it WHILE holding the sweep lock (sweep first)
    log = rig.fresh()
    rig.holder(rig.bl, 1.5)
    g = rig.gate(gate_py, ["test_m_after"], log)
    if not g.wait_for("WAITING for the body-boot lock", 30):
        bad.append("boot held: the gate never printed WAITING for the body-boot lock")
    elif rig.lock_free(rig.sl):
        bad.append("boot held: the sweep lock was FREE while the gate waited for the body-boot lock (the order is not sweep first)")
    rc = g.finish()
    if rc != 0 or "WAITING for the sweep lock" in g.text:
        bad.append("boot held: exit %d or it also waited on the sweep lock" % rc)
    return bad


def check_floor(rig, gate_py):
    bad = []
    # (a) under the floor for good: waits, prints the seconds, stops with a named reason, runs nothing
    log = rig.fresh()
    write_meminfo(rig.mem, 0.5)
    g = rig.gate(gate_py, ["test_m_after"], log, extra=["--floor-wait", "1.0"])
    rc = g.finish()
    t = g.text
    if rc != 2:
        bad.append("under the floor: exit %d, want 2" % rc)
    if "GATE STOPPED before [test_m_after]" not in t or "under the 1.5 GiB floor after waiting" not in t:
        bad.append("under the floor: no named stop reason")
    if rig.mark("test_m_after.start") is not None:
        bad.append("under the floor: the module RAN")
    m = re.search(r"after waiting ([\d.]+) s", t)
    if not m or float(m.group(1)) < 1.0:
        bad.append("under the floor: the seconds waited are not printed or are under the limit")
    # (b) one MiB under the floor stops; exactly at the floor runs
    log = rig.fresh()
    kb = int(FLOOR_GIB * GIB_KB)
    with open(rig.mem, "w", encoding="ascii") as fh:
        fh.write("MemAvailable:   %d kB\n" % (kb - 1024))
    g = rig.gate(gate_py, ["test_m_after"], log, extra=["--floor-wait", "0.4"])
    if g.finish() != 2 or rig.mark("test_m_after.start") is not None:
        bad.append("one MiB under the floor did not stop the gate")
    log = rig.fresh()
    with open(rig.mem, "w", encoding="ascii") as fh:
        fh.write("MemAvailable:   %d kB\n" % kb)
    g = rig.gate(gate_py, ["test_m_after"], log, extra=["--floor-wait", "0.4"])
    if g.finish() != 0 or rig.mark("test_m_after.start") is None:
        bad.append("exactly at the floor did not run")
    # (c) room restored mid-wait: waits, prints the seconds, then runs
    log = rig.fresh()
    write_meminfo(rig.mem, 0.5)
    timer = threading.Timer(1.0, write_meminfo, (rig.mem, 2.0))
    timer.start()
    g = rig.gate(gate_py, ["test_m_after"], log, extra=["--floor-wait", "20"])
    rc = g.finish()
    timer.cancel()
    timer.join()
    t = g.text
    rows = parse_table(t)[0] if "GATE TABLE" in t else {}
    w = float(rows.get("test_m_after", {}).get("waited_s", "-1"))
    if rc != 0 or "FLOOR waiting" not in t or not (0.8 <= w < 6.0) or rig.mark("test_m_after.start") is None:
        bad.append("room restored mid-wait: exit %d waited %s, or it did not wait/run" % (rc, w))
    write_meminfo(rig.mem, float(ROOMY))
    return bad


def check_hygiene(rig, gate_py):
    bad = []
    log = rig.fresh()
    rig.holder(rig.sl, 1.0)                               # a queue of 1 s so the waited total is a known figure
    g = rig.gate(gate_py, ["test_m_after"], log)
    rc = g.finish()
    rec = open(rig.record).read().splitlines() if os.path.exists(rig.record) else []
    if rc != 0:
        bad.append("gate exit %d" % rc)
    if len(rec) != 1:
        held = [r for r in rec if "HELD" in r]
        return bad + ["the hygiene stub was called %d times, want exactly 1" % len(rec)] + (["a hygiene call came while a lock was HELD: %s" % held[0]] if held else [])
    if "sweep=free boot=free" not in rec[0]:
        bad.append("the hygiene call came while a lock was HELD: %s" % rec[0])
    m = re.match(r"args=--after-gate --waited ([\d.]+) ", rec[0])
    if not m:
        bad.append("the hygiene args are wrong: %s" % rec[0])
    else:
        total = parse_table(g.text)[1][0]
        if float(m.group(1)) != total or float(m.group(1)) < 0.9:
            bad.append("--waited %s does not carry the table's waited total %s" % (m.group(1), total))
    return bad


def git(cwd, *args, check=True):
    env = dict(os.environ, GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null", GIT_TERMINAL_PROMPT="0")
    p = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t.invalid", "-C", cwd] + list(args), capture_output=True, text=True, env=env, timeout=60)
    if check and p.returncode != 0:
        raise AssertionError("git %s failed in %s: %s" % (" ".join(args), cwd, p.stderr))
    return p


def check_log_by_path(rig, gate_py):
    """The log sits inside a scratch git repo, tracked and dirty; an autosync-shaped cycle (commit, then pull --rebase --autostash against a newer upstream)
    runs while a slow module is running; every line the gate printed must be in the log, and the cycle must really have given the path a new inode."""
    bad = []
    d = os.path.join(rig.tmp, "gitrepo-%d" % rig.n)
    origin, work, other = (os.path.join(d, x) for x in ("origin.git", "work", "other"))
    os.makedirs(d)
    git(d, "init", "--bare", "-b", "main", origin)
    git(d, "clone", origin, work)
    open(os.path.join(work, "gate.log"), "w").write("log header\n")
    open(os.path.join(work, "side.txt"), "w").write("side 0\n")
    git(work, "add", "-A")
    git(work, "commit", "-m", "first")
    git(work, "push", "origin", "HEAD:main")
    git(d, "clone", origin, other)
    open(os.path.join(other, "upstream.txt"), "w").write("a newer upstream commit\n")
    git(other, "add", "-A")
    git(other, "commit", "-m", "upstream")
    git(other, "push", "origin", "HEAD:main")
    log = os.path.join(work, "gate.log")
    rig.fresh()
    g = rig.gate(gate_py, ["test_m_gitslow", "test_m_after"], log)
    if not g.wait_for("PROBE-BEFORE [test_m_gitslow]", 30):
        return ["the gate never reached the slow module"]
    time.sleep(0.5)
    probe_fd = os.open(log, os.O_RDONLY)                   # a descriptor of the test's own, on the file as it is now: it keeps the OLD inode alive
    open(os.path.join(work, "side.txt"), "a").write("side 1\n")
    git(work, "add", "side.txt")                           # the autosync commits (here the side file; the log stays dirty and tracked) ...
    git(work, "commit", "-m", "auto-sync")
    p = git(work, "pull", "--rebase", "--autostash", "origin", "main")        # ... then pulls with autostash
    replaced = not os.path.samestat(os.fstat(probe_fd), os.stat(log))
    os.close(probe_fd)
    rc = g.finish()
    if "Applied autostash" not in (p.stdout + p.stderr):
        bad.append("the cycle did not stash and re-apply the log (the check could not fail): " + (p.stdout + p.stderr)[-200:])
    if not replaced:
        bad.append("the cycle did not give the log a new inode (the check could not fail)")
    if rc != 0:
        bad.append("gate exit %d" % rc)
    kept = open(log, encoding="utf-8").read().splitlines()
    want = g.text.splitlines()
    lost = [ln for ln in want if ln not in kept]
    if lost:
        bad.append("%d printed line(s) are not in the log after the cycle, first: %s" % (len(lost), lost[0][:80]))
    if not any(ln.startswith("GATE EXIT") for ln in kept):
        bad.append("the log lacks the last line (GATE EXIT)")
    return bad


def check_stop_at_first_red(rig, gate_py):
    bad = []
    log = rig.fresh()
    g = rig.gate(gate_py, ["test_m_pass", "test_m_fail", "test_m_after"], log, extra=["--stop-at-first-red"])
    rc = g.finish()
    t = g.text
    if rc != 1:
        bad.append("stop-at-first-red: exit %d, want 1" % rc)
    if "NOT RUN: test_m_after" not in t:
        bad.append("stop-at-first-red: the modules not run are not named")
    if rig.mark("test_m_after.start") is not None:
        bad.append("stop-at-first-red: the module after the red RAN")
    return bad


# ------------------------------------------------------------------------------------------------------------------ the tests
class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rig = Rig()

    @classmethod
    def tearDownClass(cls):
        cls.rig.close()


class TestT0Static(unittest.TestCase):
    def setUp(self):
        self.src = open(GATE, encoding="utf-8").read()

    def test_the_header_and_the_executable_bit(self):
        first = self.src.splitlines()
        self.assertEqual(first[0], "#!/usr/bin/env python3")
        self.assertTrue(first[1].startswith("# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling"))
        self.assertIn("NON-GOAL: no offensive capability", "\n".join(first[:6]))
        self.assertTrue(os.access(GATE, os.X_OK), "tools/test/gate.py is not executable")

    def test_run_py_and_sweep_py_are_imported_by_path_never_copied(self):
        self.assertIn('RUN_PATH = os.path.join(HERE, "run.py")', self.src)
        self.assertIn("spec_from_file_location", self.src)
        for copied in ("def parse_unittest", "def skipped_of", "def estate_env", "def take_lock", "def mem_available_gib", "def make_shim"):
            self.assertNotIn(copied, self.src, copied + " was copied into the tool")
        for used in ("take_lock(", "rn.parse_unittest", "rn.skipped_of", "rn.estate_env", "rn.sweep_driver"):
            self.assertIn(used, self.src)

    def test_no_real_lock_path_and_no_booting_literal_in_the_tool(self):
        for real in (REAL_SWEEP_LOCK, REAL_BOOT_LOCK, BOOTING):
            self.assertNotIn(real, self.src)
        self.assertNotIn("DEFAULT_SWEEP_LOCK =", self.src, "the default lock paths are the driver's, read from it")

    def test_this_module_spells_no_real_lock_and_no_booting_literal(self):
        mine = open(__file__, encoding="utf-8").read()
        # the three literals are assembled from pieces above; a whole spelling anywhere in this file would be found by the whole-tree scans
        for real in (REAL_SWEEP_LOCK, REAL_BOOT_LOCK, BOOTING):
            self.assertEqual(mine.count(real), 0, "the literal is spelled whole in this module")

    def test_the_plant_terms_each_occur_once_in_the_live_tool(self):
        for n, (term, new) in PLANTS.items():
            self.assertEqual(self.src.count(term), 1, "plant %d" % n)
            self.assertNotEqual(term, new)


class TestT1OneHold(Base):
    def test_a_contender_inside_the_hold_gets_the_lock_only_after_the_last_module(self):
        self.assertEqual(check_one_hold(self.rig, GATE), [])

    def test_plant_1_taking_the_locks_per_module_lets_the_contender_in(self):
        bad = check_one_hold(self.rig, make_plant(self.rig.tmp, 1))
        self.assertTrue(any("BEFORE the last module ended" in b or "WAITED lines" in b for b in bad), bad)


class TestT2Order(Base):
    def test_sweep_first_then_body_boot_and_each_wait_is_named(self):
        self.assertEqual(check_order(self.rig, GATE), [])


class TestT3Floor(Base):
    def test_the_floor_waits_prints_stops_and_runs(self):
        self.assertEqual(check_floor(self.rig, GATE), [])

    def test_plant_2_skipping_the_floor_read_runs_a_module_under_the_floor(self):
        bad = check_floor(self.rig, make_plant(self.rig.tmp, 2))
        self.assertTrue(any(b.startswith("under the floor") or b.startswith("one MiB") for b in bad), bad)


class TestT4Table(Base):
    MODS = ["test_m_pass", "test_m_fail", "test_m_skip", "test_m_slow"]

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        log = cls.rig.fresh()
        cls.g = cls.rig.gate(GATE, cls.MODS, log)
        cls.rc = cls.g.finish()
        cls.text = cls.g.text
        cls.rows, cls.waits = parse_table(cls.text)
        cls.logtext = open(log, encoding="utf-8").read()

    def test_exit_is_one_for_a_red_and_every_module_has_a_row_in_order(self):
        self.assertEqual(self.rc, 1)
        self.assertEqual(list(self.rows), self.MODS)

    def test_verdicts_by_hand(self):
        self.assertEqual({m: r["verdict"] for m, r in self.rows.items()},
                         {"test_m_pass": "PASS", "test_m_fail": "FAIL", "test_m_skip": "PASS", "test_m_slow": "PASS"})

    def test_unittest_seconds_by_hand(self):
        u = {m: float(r["unittest_s"]) for m, r in self.rows.items()}
        self.assertTrue(0.3 <= u["test_m_pass"] < 1.0, u)       # one test sleeps 0.3
        self.assertTrue(u["test_m_fail"] < 0.5 and u["test_m_skip"] < 0.5, u)
        self.assertTrue(1.0 <= u["test_m_slow"] < 1.6, u)       # one test sleeps 1.0

    def test_setup_seconds_by_hand(self):
        s = {m: float(r["setup_s"]) for m, r in self.rows.items()}
        self.assertGreaterEqual(s["test_m_pass"], 0.75)         # 0.4 import + two 0.2 probes, less printing rounding
        for m in ("test_m_fail", "test_m_skip", "test_m_slow"):
            self.assertGreaterEqual(s[m], 0.35, m)              # the two probes

    def test_setup_is_clock_minus_unittest_and_waited_is_zero(self):
        for m, r in self.rows.items():
            self.assertAlmostEqual(float(r["clock_s"]), float(r["unittest_s"]) + float(r["setup_s"]), delta=0.16, msg=m)
            self.assertEqual(float(r["waited_s"]), 0.0)
        self.assertAlmostEqual(self.waits[0], self.waits[1] + self.waits[2], delta=0.11)

    def test_start_and_end_are_clock_times_and_in_order(self):
        for r in self.rows.values():
            self.assertRegex(r["start"], r"^\d\d:\d\d:\d\dZ$")
            self.assertRegex(r["end"], r"^\d\d:\d\d:\d\dZ$")

    def test_each_verdict_line_is_run_pys_own(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("awigos_m51_run", RUN_PY)
        runner = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(runner)
        norm = lambda s: re.sub(r"\d+\.\d\ds", "Ns", s)
        got = [norm(ln) for ln in self.text.splitlines()]
        saved = os.environ.get("TMPDIR")
        os.environ["TMPDIR"] = tempfile.mkdtemp(prefix="awigos-m51-state-")
        try:
            for m in self.MODS:
                code, said, _ = runner.run(m, self.rig.root, guest=True, sweep_lock=os.path.join(self.rig.tmp, "r-sweep.lock"),
                                           boot_lock=os.path.join(self.rig.tmp, "r-boot.lock"), min_mem_gib=0.001)
                want = [norm(ln) for ln in said.splitlines()]
                i = got.index(want[0])
                self.assertEqual(got[i:i + len(want)], want, m)
        finally:
            shutil.rmtree(os.environ["TMPDIR"], ignore_errors=True)
            if saved is None:
                os.environ.pop("TMPDIR", None)
            else:
                os.environ["TMPDIR"] = saved

    def test_the_log_holds_everything_printed_and_the_locks_were_taken_once(self):
        self.assertIn("GATE TABLE", self.logtext)
        self.assertEqual(self.logtext.count("GATE HOLD START"), 1)
        self.assertEqual(self.logtext.count("LOCKS TAKEN"), 1)
        self.assertEqual(self.logtext.count("GATE HOLD END"), 1)
        self.assertEqual(self.logtext.count("PROBE-BEFORE"), 4)
        self.assertEqual(self.logtext.count("PROBE-AFTER"), 4)
        self.assertEqual(parse_table(self.logtext)[0].keys(), self.rows.keys())

    def test_the_module_ran_without_the_guest_block(self):
        # the run law: AWIGOS_GUEST_BLOCKED removed and no shim; a crafted probe module reports what its environment held
        r = self.rig
        with open(os.path.join(r.root, "tests", "test_m_env.py"), "w", encoding="utf-8") as fh:
            fh.write("import os, shutil, unittest\nclass T(unittest.TestCase):\n    def test_env(self):\n"
                     "        self.assertNotIn('AWIGOS_GUEST_BLOCKED', os.environ)\n"
                     "        self.assertEqual(os.environ['PYTHONPATH'], 'src:tests')\n"
                     "        self.assertNotIn('awigos-nossh-', os.environ['PATH'])\n"
                     "        self.assertEqual(os.path.basename(os.getcwd()), 'root')\n")
        env = dict(r.env, AWIGOS_GUEST_BLOCKED="1")
        log = r.fresh()
        g = Live(GATE, r.args(["test_m_env"], log), env)
        r.procs.append(g.p)
        self.assertEqual(g.finish(), 0, g.text)


class TestT8LogByPath(Base):
    def test_a_log_in_a_synced_tree_keeps_every_line_across_an_autostash_cycle(self):
        self.assertEqual(check_log_by_path(self.rig, GATE), [])

    def test_plant_5_a_descriptor_held_on_the_log_loses_the_late_lines(self):
        bad = check_log_by_path(self.rig, make_plant(self.rig.tmp, 5))
        self.assertTrue(any("not in the log after the cycle" in b for b in bad), bad)

    def test_the_tool_holds_no_descriptor_on_the_log(self):
        src = open(GATE, encoding="utf-8").read()
        self.assertNotIn("self.fh", src)
        self.assertEqual(src.count('open(self.path, "a", encoding="utf-8")'), 1)


class TestT5StopAtFirstRed(Base):
    def test_ends_at_the_first_red_and_names_what_was_not_run(self):
        self.assertEqual(check_stop_at_first_red(self.rig, GATE), [])

    def test_without_the_flag_every_module_runs(self):
        log = self.rig.fresh()
        g = self.rig.gate(GATE, ["test_m_pass", "test_m_fail", "test_m_after"], log)
        self.assertEqual(g.finish(), 1)
        self.assertIsNotNone(self.rig.mark("test_m_after.start"))
        self.assertNotIn("NOT RUN", g.text)

    def test_plant_4_dropping_the_stop_runs_the_module_after_the_red(self):
        bad = check_stop_at_first_red(self.rig, make_plant(self.rig.tmp, 4))
        self.assertTrue(any("RAN" in b or "not run are not named" in b for b in bad), bad)


class TestT6Hygiene(Base):
    def test_hygiene_is_called_after_both_locks_are_free_and_carries_the_waited_total(self):
        self.assertEqual(check_hygiene(self.rig, GATE), [])

    def test_plant_3_calling_hygiene_before_the_release_is_caught(self):
        bad = check_hygiene(self.rig, make_plant(self.rig.tmp, 3))
        self.assertTrue(any("HELD" in b or "called 2 times" in b for b in bad), bad)

    def test_no_hygiene_calls_nothing(self):
        log = self.rig.fresh()
        g = self.rig.gate(GATE, ["test_m_after"], log, hygiene=False)
        self.assertEqual(g.finish(), 0)
        self.assertFalse(os.path.exists(self.rig.record))
        self.assertIn("HYGIENE skipped (--no-hygiene)", g.text)

    def test_the_default_hygiene_script_is_the_repo_one_and_is_not_run_here(self):
        src = open(GATE, encoding="utf-8").read()
        self.assertIn('os.path.join(HERE_ROOT, "tools", "maint", "memory-hygiene.sh")', src)
        self.assertTrue(os.path.isfile(os.path.join(REPO, "tools", "maint", "memory-hygiene.sh")))


class TestT7RefusalsAndInterrupt(Base):
    def test_a_missing_or_repeated_module_is_refused_before_any_lock(self):
        held = self.rig.holder(self.rig.sl, 4.0)             # a held lock would block a gate that tried to take it
        for mods, word in ((["test_no_such_module"], "NO SUCH TEST MODULE"), (["test_m_after", "tests.test_m_after"], "named twice"), ([], "at least one")):
            log = self.rig.fresh()
            t0 = time.monotonic()
            p = subprocess.run([sys.executable, GATE] + self.rig.args(mods, log), capture_output=True, text=True, env=self.rig.env, timeout=30)
            self.assertEqual(p.returncode, 3, p.stdout + p.stderr)
            self.assertIn(word, p.stderr)
            self.assertLess(time.monotonic() - t0, 3.5, "the gate waited for a lock before refusing")
        held.kill()
        held.wait()

    def test_an_interrupt_releases_both_locks_prints_the_table_and_still_calls_hygiene(self):
        log = self.rig.fresh()
        g = self.rig.gate(GATE, ["test_m_slow", "test_m_after"], log, wrapper=True)
        self.assertTrue(g.wait_for("PROBE-BEFORE [test_m_slow]", 30))
        time.sleep(0.4)
        g.p.send_signal(signal.SIGINT)
        rc = g.finish()
        t = g.text
        self.assertEqual(rc, 130, t)
        self.assertIn("INTERRUPTED", t)
        self.assertIn("GATE HOLD END", t)
        rows = parse_table(t)[0]
        self.assertEqual({m: r["verdict"] for m, r in rows.items()}, {"test_m_slow": "NOT-RUN", "test_m_after": "NOT-RUN"})
        self.assertTrue(self.rig.lock_free(self.rig.sl) and self.rig.lock_free(self.rig.bl))
        rec = open(self.rig.record).read()
        self.assertIn("sweep=free boot=free", rec)


if __name__ == "__main__":
    unittest.main()
