#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture
# vocabulary (a runner that executes one regression module in its own process under the estate's run
# laws and prints one line on a pass and the failing test id, assertion and line to open on a red).
# NON-GOAL: no offensive capability. Validated by running its module. Full declaration: SCOPE-STATEMENT.md.
"""run.py - the one-line test runner (C9-MAINT-23).

    python3 tools/test/run.py TARGET [--root DIR] [--guest [LOCK/FLOOR FLAGS]]   TARGET: a module name (test_x or tests.test_x) or a tests/ file path
    python3 tools/test/run.py --again [--root DIR] [--guest [LOCK/FLOOR FLAGS]]  re-run only the tests that failed in the last run on this root
    LOCK/FLOOR FLAGS (meaningful only with --guest; refused without it):  --sweep-lock PATH  --boot-lock PATH  --min-mem-gib G

  pass   ONE line:  PASS 21 tests 0.23s [test_x]            (with --guest the line ends  GUEST; when tests skipped, ` skipped=N` follows the label: PASS 21 tests 0.23s [test_x] skipped=14 GUEST)
  red    FAIL 1 of 21 [test_x]   then one line per failing test: its id, the file:line to open, the assertion   (with --guest the first line ends  GUEST; the same ` skipped=N` suffix when N is above zero)
  EXIT   0 pass   1 a failure   2 could not run / nothing to re-run / refused under the memory floor   3 bad arguments   4 the verdict line could not be printed, stdout is closed   130 interrupted at a lock

The run is made FROM THE ROOT as `python3 -m unittest tests.<module>` with PYTHONPATH=src:tests and, BY DEFAULT, THE GUEST BLOCKED THE WAY THE SWEEP
DRIVER BLOCKS IT: an ssh-and-scp shim folder (both exit 255, built by tools/test/sweep.py's make_shim, imported from it, never copied) is FIRST ON PATH for
the run and removed after it, and AWIGOS_GUEST_BLOCKED=1 is set unless the caller set it, so the output is the same from the repo root, from tests/ and from /tmp.

  THE VARIABLE ALONE IS NOT A BLOCK (C9-MAINT-29; board :7165). Of 76 test modules that probe the lab guest by an ssh call, 21 name AWIGOS_GUEST_BLOCKED and
  the other 55 decide the guest is there when one ssh call answers; the shim is what stops them. Run a module by hand the same way (shim first on PATH).
  --guest is the one way to reach the guest: NO shim, AWIGOS_GUEST_BLOCKED removed from the module's environment (several modules read it by truthiness, so
  even a value of 0 would block them), and before the module starts the runner takes the sweep lock THEN the body-boot lock (the sweep driver's order and
  its WAITING line), then refuses, running nothing, when MemAvailable is under the floor (default 1.5 GiB) - the boot law, carried by the tool.

MARK - THIS FILE IS A COPY, WITH NAMED CHANGES
  COPIED FROM    <HOME>/Documents/Cursor/tools/coding-auto/cx/testkit.py (read-only; the outside tree was never edited or run)
  SOURCE SHA256  ae29cae56178f2fcfd42f6033c66bacece7a3232ee129baeed43aa5fef9bc41d   (taken by C9-MAINT-23 A0 on 2026-10-15)
  COPIED DATE    2026-10-15
  KEPT           parse_unittest (verbatim), run (body kept, three changes below), again (kept)
  NOT COPIED     sweep, run_cmd, must_fail and the cx command line (the estate's sweep is tools/test/sweep.py)
  CHANGES, NAMED
   (a) THE STATE FILE IS NOT WRITTEN INTO THE CWD. The source writes <cwd>/.cx/last-fail.json (that leaked into this tree on
       2026-10-15 and autosync committed it). Here it is $TMPDIR (default /tmp) / awigos-test-last-fail-<hash of the root's
       absolute path>.json; if $TMPDIR itself lies inside the root it falls back to /tmp, so no state file is ever made in the repo.
   (b) THE ESTATE'S ENVIRONMENT IS WIRED IN: cwd is the repo root (this file's own, or --root), AWIGOS_GUEST_BLOCKED=1 unless the
       caller sets it, PYTHONPATH=src:tests, and the target is a module name or a tests/ path resolved to `tests.<module>`.
   (c) `-W error` IS NOT PASSED (the estate's recipes never pass it).
   (d) C9-MAINT-29: THE GUEST IS BLOCKED BY THE SHIM, NOT BY THE VARIABLE ALONE. A shim folder first on PATH for the run (sweep.py's make_shim, imported
       by a path from this file's own location, never copied) and removed after it; the flag --guest runs without the shim and takes the two locks and the
       floor first; this docstring and the usage line say it.
   (e) C9-MAINT-33: THE LINE SAYS HOW MANY TESTS SKIPPED. skipped_of reads unittest's own closing line and the pass line and the first line of a red gain
       ` skipped=N` after the label and before ` GUEST` when N is above zero; with none skipped both lines are byte-equal to the pre-edit lines.
       parse_unittest is NOT touched (test_c9_maint23 pins it verbatim against the outside copy), so the reader is a separate function.
   (f) C9-MAINT-37: skipped_of reads only the text after unittest's last `Ran N tests in Ts` line, so an earlier OK (...) or FAILED (...) line in the captured output can no longer invent a count under a bare OK.
   (g) C9-MAINT-42 CURE B: with stdout CLOSED at launch (`>&-`) Python sets sys.stdout to None, print does nothing and the runner used to end 0 with no line. main() now writes the
       verdict text to stderr and returns 4 (the new EXIT code above); with stdout open every line and every code 0 to 3 and 130 is byte-for-byte what it was.
"""
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import time

HERE_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # tools/test/run.py -> the repo root
SWEEP_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sweep.py")          # the driver that owns the ONE shim, lock and floor
USAGE = ("usage: run.py TARGET [--root DIR] [--guest [--sweep-lock P] [--boot-lock P] [--min-mem-gib G]] | "
         "run.py --again [--root DIR] [--guest [--sweep-lock P] [--boot-lock P] [--min-mem-gib G]]")


def sweep_driver():
    """C9-MAINT-29: tools/test/sweep.py loaded by a path from this file's own location, so there is ONE shim, ONE lock routine and ONE floor
    (never a copy). sweep.py holds only definitions until main() runs, so loading it runs nothing; no bytecode file is written beside it."""
    saved = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec = importlib.util.spec_from_file_location("awigos_sweep_driver", SWEEP_PATH)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = saved
    return mod


def state_path(root):
    """CHANGE (a): the remembered failing ids live under $TMPDIR (default /tmp), keyed by the root's absolute path, never in the repo."""
    root = os.path.realpath(root)
    base = os.path.realpath(os.environ.get("TMPDIR") or "/tmp")
    if base == root or base.startswith(root + os.sep):
        base = "/tmp"
    key = hashlib.sha256(root.encode("utf-8")).hexdigest()[:16]
    return os.path.join(base, "awigos-test-last-fail-%s.json" % key)


def estate_env(shim=None, guest=False):
    """CHANGE (b): the estate's run environment. CHANGE (d): with a shim folder it leads PATH; with guest=True the variable is removed (the caller asked
    for the guest) and no shim is wanted."""
    env = dict(os.environ)
    if guest:
        env.pop("AWIGOS_GUEST_BLOCKED", None)
    else:
        env.setdefault("AWIGOS_GUEST_BLOCKED", "1")
    if shim:
        env["PATH"] = shim + os.pathsep + env.get("PATH", "")
    env["PYTHONPATH"] = "src:tests"
    return env


def module_of(target, root):
    """CHANGE (b): `test_x`, `tests.test_x`, `test_x.py`, `tests/test_x.py` or an absolute path to a file under <root>/tests -> `test_x`,
    or None when no such module file exists under <root>/tests."""
    name = target.strip()
    if name.startswith("tests.") and "/" not in name:
        name = name[len("tests."):]
    name = os.path.basename(name)
    if name.endswith(".py"):
        name = name[:-3]
    if not re.fullmatch(r"\w+", name) or not os.path.isfile(os.path.join(root, "tests", name + ".py")):
        return None
    return name


def parse_unittest(stderr, cwd="."):
    """[(id, where, assertion)] from unittest's text, and (ran, seconds)."""
    fails, ran, secs = [], 0, 0.0
    m = re.search(r"Ran (\d+) tests? in ([\d.]+)s", stderr)
    if m:
        ran, secs = int(m.group(1)), float(m.group(2))
    blocks = re.split(r"\n={20,}\n", stderr)
    for b in blocks[1:]:
        head, _, rest = b.partition("\n")
        mh = re.match(r"(FAIL|ERROR): (\S+) \((.+)\)", head)
        if not mh:
            continue
        tb = [l for l in rest.split("\n") if l.strip() and not l.startswith("---")]
        frames = [l.strip() for l in tb if l.strip().startswith('File "')]
        where = ""
        for f in frames:
            mf = re.match(r'File "(.+)", line (\d+)', f)
            if mf and "unittest" not in mf.group(1):
                where = "%s:%s" % (os.path.relpath(mf.group(1), cwd) if os.path.isabs(mf.group(1)) else mf.group(1), mf.group(2))
                break
        last = next((l.strip() for l in reversed(tb) if re.match(r"\w*(Error|Exception|Failure)\b", l.strip()) or l.strip().startswith("AssertionError")), tb[-1].strip() if tb else "")
        fails.append((mh.group(3).split(" ")[0] if "." in mh.group(3) else mh.group(3), where, last[:160], mh.group(1)))
    return fails, ran, secs


def skipped_of(stderr):
    """C9-MAINT-33: N from unittest's own closing line (`OK (skipped=N)`, `FAILED (failures=F, skipped=N)`, `FAILED (errors=E, skipped=N)`, fields in any
    order), the LAST such line; 0 when there is none or it names no skips. A separate function so parse_unittest stays verbatim (test_c9_maint23 pins it).
    C9-MAINT-37: the line is looked for only in the text AFTER the last `Ran N test(s) in Ts` line (unittest writes Ran, a blank line, then the verdict), so an
    earlier parenthesised line a test printed cannot invent a count when the verdict is a bare `OK`; with no `Ran ... in` line the answer is 0."""
    ran = list(re.finditer(r"^Ran \d+ tests? in [0-9.]+s", stderr, re.M))
    tail = stderr[ran[-1].end():] if ran else ""
    last = re.findall(r"^(?:OK|FAILED) \((.*)\)[ \t]*$", tail, re.M)
    m = re.search(r"(?:^|, )skipped=(\d+)(?:,|$)", last[-1]) if last else None
    return int(m.group(1)) if m else 0


def run(target, root=HERE_ROOT, only_ids=None, guest=False, sweep_lock=None, boot_lock=None, min_mem_gib=None):
    """Returns (exit code, text, fails). CHANGE (a) state path, (b) cwd/environment/target, (c) no -W error, (d) the shim by default, or with
    guest=True the two locks (sweep first, then body-boot) and the memory floor, and no shim."""
    root = os.path.abspath(root)
    mod = module_of(target, root)
    if mod is None and not only_ids:
        return 3, "NO SUCH TEST MODULE [%s]: give a module name or a tests/ file path under %s" % (target, root), []
    label = mod or target
    tag = " GUEST" if guest else ""
    args = [sys.executable, "-m", "unittest"] + (only_ids if only_ids else ["tests." + mod])
    fds, shim = [], None
    try:
        drv = sweep_driver()
        if guest:
            try:
                fds.append(drv.take_lock(sweep_lock or drv.DEFAULT_SWEEP_LOCK, "sweep lock"))
                fds.append(drv.take_lock(boot_lock or drv.DEFAULT_BOOT_LOCK, "body-boot lock"))
            except KeyboardInterrupt:
                return 130, "INTERRUPTED while waiting for a lock; nothing was run", []
            floor = drv.DEFAULT_FLOOR_GIB if min_mem_gib is None else min_mem_gib
            try:
                mem = drv.mem_available_gib()
            except drv.Refused as e:
                return 2, "REFUSED %s; nothing was run" % e, []
            if mem < floor:
                return 2, "REFUSED MemAvailable %.2f GiB is under the %g GiB floor; nothing was run" % (mem, floor), []
        else:
            shim = drv.make_shim()
        t0 = time.time()
        r = subprocess.run(args, cwd=root, env=estate_env(shim, guest), stdin=subprocess.DEVNULL, capture_output=True, text=True)
    finally:
        if shim:
            shutil.rmtree(shim, ignore_errors=True)
        for fd in fds:
            os.close(fd)
    fails, ran, secs = parse_unittest(r.stderr, root)
    if r.returncode != 0 and not fails and not ran:
        return 2, "COULD NOT RUN %s: %s" % (label, (r.stderr.strip().split("\n") or [""])[-1][:200]), []
    if only_ids and any("_FailedTest" in f[0] for f in fails):
        return 2, "REMEMBERED TESTS NO LONGER EXIST (renamed or removed); run the module again", []
    sk = skipped_of(r.stderr)
    if sk:
        tag = " skipped=%d%s" % (sk, tag)          # C9-MAINT-33: label, skipped, then GUEST; byte-equal to the old line when nothing skipped
    ids = [f[0] for f in fails]
    with open(state_path(root), "w", encoding="utf-8") as fh:
        json.dump({"target": label, "ids": ids}, fh)
    if r.returncode == 0:
        return 0, "PASS %d tests %.2fs [%s]%s" % (ran, secs or time.time() - t0, label, tag), []
    lines = ["FAIL %d of %d [%s]%s" % (len(fails), ran, label, tag)]
    for fid, where, what, kind in fails[:8]:
        lines.append("  %s  %s  %s" % (fid, where, what))
    if len(fails) > 8:
        lines.append("  ... %d more" % (len(fails) - 8))
    return 1, "\n".join(lines), fails


def again(root=HERE_ROOT, **guest_opts):
    root = os.path.abspath(root)
    try:
        with open(state_path(root), encoding="utf-8") as fh:
            st = json.load(fh)
    except (OSError, ValueError):
        return 2, "NOTHING TO RE-RUN: no failures remembered", []
    if not st["ids"]:
        return 0, "NOTHING TO RE-RUN: the last run had no failures", []
    return run(st["target"], root, only_ids=st["ids"], **guest_opts)


def main(argv):
    root = HERE_ROOT
    rest = []
    it = iter(argv)
    do_again = False
    guest = False
    opts = {}
    for a in it:
        if a in ("--root", "--sweep-lock", "--boot-lock", "--min-mem-gib"):
            try:
                v = next(it)
            except StopIteration:
                print(USAGE)
                return 3
            if a == "--root":
                root = v
            elif a == "--min-mem-gib":
                try:
                    opts["min_mem_gib"] = float(v)
                except ValueError:
                    print(USAGE)
                    return 3
            else:
                opts[a[2:].replace("-", "_")] = v
        elif a == "--again":
            do_again = True
        elif a == "--guest":
            guest = True
        elif a.startswith("-"):
            print(USAGE)
            return 3
        else:
            rest.append(a)
    if do_again == bool(rest) or len(rest) > 1 or (opts and not guest):
        print(USAGE)
        return 3
    code, text, _ = again(root, guest=guest, **opts) if do_again else run(rest[0], root, guest=guest, **opts)
    if sys.stdout is None:                       # C9-MAINT-42 CURE B: stdout closed at launch (`>&-`): print would do nothing and the exit would be 0 with no line
        if sys.stderr is not None:
            sys.stderr.write(text + "\n")
        return 4
    print(text)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
