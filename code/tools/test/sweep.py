#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture
# vocabulary (a driver that runs each regression module in its own process under the estate's standing run
# laws, records one row per module and ends with a summary line). NON-GOAL: no offensive capability.
# Validated by running its module on a scratch tree. Full declaration: SCOPE-STATEMENT.md.
"""sweep.py - the sweep driver that carries the estate's laws (C9-MAINT-23).

    python3 tools/test/sweep.py --root R --out DIR [--prev TSV] [--ceiling S] [--timeout S] [--dry-run]
                                [--standing FILE] [--sweep-lock P] [--boot-lock P] [--toll-commit C] [--toll-path P]
                                [--min-mem-gib G] [--real-root DIR]

WHAT A RUN DOES (the recipe of planning/method/MGR-PRE-COMPACT-BRIEF.md, in the order it is carried out)
  1. refuses when the standing file has an unreadable line or no ROOT line (naming file and line), when R has no tests/test_*.py,
     or when there is no ceiling (none derivable from the previous tsv and none given);
  2. takes /tmp/awigos-sweep.lock and THEN /tmp/awigos-body-boot.lock by flock, in that order, printing `WAITING` and the lock's
     path if it has to wait; refuses (and says so) when MemAvailable is then under the floor (1.5 GiB);
  3. runs every R/tests/test_*.py in its OWN process, cwd R, as `nice -n 10 timeout 900 python3 -m unittest tests.<module>`, stdin
     closed, with a shim folder first on PATH (ssh AND scp, both exit 255), AWIGOS_GUEST_BLOCKED=1, PYTHONPATH=src:tests;
  4. CONSOLE: exactly one `DRIVER START modules=N ceiling=Cs MemAvailable=X GiB root=<path> clone=yes|no | ceiling derived from <file> ...`
     (clone=yes when the real path of --root differs from the ROOT line of the standing file; the tail after the bar says where the
     ceiling came from), one `NONZERO module rc seconds class` per red
     module, one `DRIVER END modules_run=N nonzero=K new=J total_seconds=T`, and NOTHING per passing module. The extra lines a run can
     print are conditions: WAITING, a clone note, ceiling-hit, the TOLL line. The tsv (DIR/sweep.tsv: module, rc, seconds, class,
     rerun) and DIR/logs/<module>.log (non-zero modules only) stay files;
  5. CLASSES (tools/test/standing.txt, the manager's ruling): a red on a STANDING line prints `standing`; a red on a FLAKE line is
     re-run alone ONCE and both results print on its row (`rc1=` `rc2=`), never replaced, class `flake` when the re-run is green
     (a flake-listed module that is red on the re-run too prints `new`: it is not a flake); a red on a CLONE-ONLY line prints
     `clone-only` when clone=yes (the run's root differs from the ROOT line of the standing file) and `new` when clone=no; any other red prints `new`;
  6. THE CEILING: twice the TOTAL of the previous tsv (--prev, else DIR/sweep.tsv, else DIR/sweep.prev.tsv), printed `derived
     from <file>`; at the ceiling it stops, prints `ceiling-hit` and DRIVER END. A previous tsv that itself stopped (ceiling-hit or
     interrupted) is not a usable base;
  7. in a `finally`, so after a ceiling or an interrupt too: restores the toll file (git checkout <toll-commit> -- <toll-path>;
     git restore --staged <toll-path>) and prints the file's sha256. THE ONE WRITE THIS DRIVER MAKES INTO THE REPO (the sweep itself
     rewrites that file); the commit and the path are parameters so a plant can use a scratch repo. The shim folder is removed too.
  --dry-run prints the plan and runs nothing, takes no lock, writes nothing.

EXIT  0 clean (new=0)   1 new > 0   2 refused / bad arguments   3 ceiling-hit   4 the toll restore failed   130 interrupted
DECISIONS BEYOND THE PLAN'S TEXT, named so a reader can overrule them: (1) the memory floor is checked AFTER the locks are held
(the holder of the boot lock is what the floor is waiting for) and in a dry run it is reported, not enforced, because a dry run runs
nothing; (2) the floor, the two lock paths and --real-root are parameters, with the law as the default, so a plant can run on a loaded
host with scratch locks; (3) the toll restore retries three times, a second apart, because autosync can hold the index lock.
"""
import argparse
import datetime
import fcntl
import glob
import hashlib
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time

DEFAULT_STANDING = os.path.join(os.path.dirname(os.path.abspath(__file__)), "standing.txt")
DEFAULT_SWEEP_LOCK = "/tmp/awigos-sweep.lock"
DEFAULT_BOOT_LOCK = "/tmp/awigos-body-boot.lock"
DEFAULT_TOLL_COMMIT = "b07603b3"
DEFAULT_TOLL_PATH = "planning/evidence/C8-EVERY-ACT-CARRIES-ITS-RULE-SET-DIGEST/A4-TOLL.txt"
DEFAULT_TIMEOUT_S = 900
DEFAULT_FLOOR_GIB = 1.5
CLASSES = ("STANDING", "FLAKE", "CLONE-ONLY")


class Refused(Exception):
    """A condition the driver refuses on, printed as `REFUSED ...` with exit 2."""


# ----------------------------------------------------------------------------------------------------- the data file
def parse_standing(path):
    """(root, {module: (CLASS, reason, source, line_no)}). `root` is the file's one `ROOT <path>` line (the real repository root).
    Every line that is not blank, not a `#` comment, not the ROOT line and not `CLASS module | reason | source` is REFUSED naming
    the file and the line (A4); so is a file with no ROOT line or with two."""
    entries = {}
    root = None
    try:
        with open(path, encoding="utf-8") as fh:
            lines = fh.read().split("\n")
    except OSError as e:
        raise Refused("standing file %s cannot be read: %s" % (path, e))
    for n, raw in enumerate(lines, 1):
        text = raw.strip()
        if not text or text.startswith("#"):
            continue
        where = "%s:%d" % (path, n)
        if text.startswith("ROOT ") and " | " not in text:
            if root is not None:
                raise Refused("standing file line unreadable at %s: a second ROOT line (the first is on line %d)" % (where, root[1]))
            if not os.path.isabs(text[5:].strip()):
                raise Refused("standing file line unreadable at %s: ROOT wants an absolute path, got %r" % (where, text[5:].strip()[:80]))
            root = (text[5:].strip(), n)
            continue
        parts = [p.strip() for p in text.split(" | ")]
        if len(parts) != 3 or not all(parts):
            raise Refused("standing file line unreadable at %s: want `CLASS module | reason | source`, got %r" % (where, text[:80]))
        head = parts[0].split()
        if len(head) != 2 or head[0] not in CLASSES:
            raise Refused("standing file line unreadable at %s: class must be one of %s followed by one module name, got %r"
                          % (where, "/".join(CLASSES), parts[0][:60]))
        if not re.fullmatch(r"test_\w+", head[1]):
            raise Refused("standing file line unreadable at %s: %r is not a test module name" % (where, head[1]))
        if head[1] in entries:
            raise Refused("standing file line unreadable at %s: module %s is already on line %d" % (where, head[1], entries[head[1]][3]))
        entries[head[1]] = (head[0], parts[1], parts[2], n)
    if root is None:
        raise Refused("standing file %s has no ROOT line (`ROOT <the real repo root>`); the clone test needs it" % path)
    return root[0], entries


# --------------------------------------------------------------------------------------------------- numbers and files
def mem_available_gib():
    with open("/proc/meminfo", encoding="ascii") as fh:
        for ln in fh:
            if ln.startswith("MemAvailable"):
                return int(ln.split()[1]) / 1048576.0
    raise Refused("MemAvailable is not in /proc/meminfo")


def fmt_s(v):
    return "%d" % v if float(v) == int(v) else "%.1f" % v


def utc_now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def read_total(path):
    """(total_seconds or None, why-not). Reads the driver's own `TOTAL\\t<s>` line or the older `# end ... total_seconds=<s>` line;
    a tsv that stopped at a ceiling or was interrupted is not a base for a ceiling."""
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            lines = fh.read().split("\n")
    except OSError as e:
        return None, "%s cannot be read (%s)" % (path, e)
    total, stopped = None, False
    for ln in lines:
        m = re.match(r"TOTAL\t([0-9.]+)", ln) or re.match(r"# end .*total_seconds=([0-9.]+)", ln)
        if m:
            total = float(m.group(1))
            stopped = stopped or ("ceiling-hit" in ln or "interrupted" in ln or "STOPPED" in ln)
    if total is None:
        return None, "%s has no TOTAL line" % path
    if stopped:
        return None, "%s stopped before the end (ceiling-hit or interrupted): its total is not a full sweep" % path
    if total <= 0:
        return None, "%s has a TOTAL of %s" % (path, total)
    return total, ""


def derive_ceiling(ceiling_arg, prev_arg, out_dir):
    """(ceiling seconds or None, label)."""
    if ceiling_arg is not None:
        return float(ceiling_arg), "given by --ceiling"
    if prev_arg:
        cands = [prev_arg]
    else:
        cands = [os.path.join(out_dir, "sweep.tsv"), os.path.join(out_dir, "sweep.prev.tsv")]
    whys = []
    for c in cands:
        if not os.path.isfile(c):
            whys.append("%s does not exist" % c)
            continue
        total, why = read_total(c)
        if total:
            return 2 * total, "derived from %s: TOTAL %s s x 2" % (c, fmt_s(total))
        whys.append(why)
    return None, "no ceiling: " + "; ".join(whys)


def list_modules(root):
    return sorted(os.path.basename(p)[:-3] for p in glob.glob(os.path.join(root, "tests", "test_*.py")))


def git_head(root):
    try:
        r = subprocess.run(["git", "-C", root, "rev-parse", "HEAD"], capture_output=True, text=True, timeout=30)
        return r.stdout.strip() if r.returncode == 0 else "-"
    except (OSError, subprocess.SubprocessError):
        return "-"


# ------------------------------------------------------------------------------------------------- locks, shim, toll
def take_lock(path, label):
    """flock LOCK_EX on `path`; prints WAITING and the path when it has to wait. Returns the open fd."""
    fd = os.open(path, os.O_RDWR | os.O_CREAT, 0o666)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("WAITING for the %s: %s is held by another process" % (label, path), flush=True)
        t = time.monotonic()
        fcntl.flock(fd, fcntl.LOCK_EX)
        print("WAITED %s s for the %s: %s" % (fmt_s(round(time.monotonic() - t, 1)), label, path), flush=True)
    return fd


def make_shim():
    """A temp folder holding `ssh` and `scp`, both exiting 255, to be first on PATH. Returns its path."""
    d = tempfile.mkdtemp(prefix="awigos-nossh-")
    for name in ("ssh", "scp"):
        p = os.path.join(d, name)
        with open(p, "w", encoding="ascii") as fh:
            fh.write("#!/bin/sh\nexit 255\n")
        os.chmod(p, 0o755)
    return d


def restore_toll(root, commit, path):
    """git checkout <commit> -- <path>; git restore --staged <path>; returns (ok, one printed line)."""
    last = ""
    for attempt in range(3):
        a = subprocess.run(["git", "-C", root, "checkout", commit, "--", path], capture_output=True, text=True)
        if a.returncode == 0:
            b = subprocess.run(["git", "-C", root, "restore", "--staged", path], capture_output=True, text=True)
            if b.returncode == 0:
                full = os.path.join(root, path)
                return True, "TOLL restored %s from %s and unstaged it; sha256 %s" % (path, commit, sha256_file(full))
            last = "restore --staged: " + (b.stderr.strip().split("\n") or [""])[-1]
        else:
            last = "checkout: " + (a.stderr.strip().split("\n") or [""])[-1]
        if attempt < 2:
            time.sleep(1)
    return False, "TOLL restore FAILED for %s from %s (%s)" % (path, commit, last[:160])


# ---------------------------------------------------------------------------------------------------------- one module
def run_module(module, root, env, timeout_s):
    """(rc, output bytes, seconds). rc 124 = the timeout command's timeout; 255 = the process could not be started."""
    cmd = ["nice", "-n", "10", "timeout", str(timeout_s), "python3", "-m", "unittest", "tests." + module]
    t = time.monotonic()
    try:
        p = subprocess.Popen(cmd, cwd=root, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             start_new_session=True)
    except OSError as e:
        return 255, repr(e).encode(), time.monotonic() - t
    try:
        out, _ = p.communicate()
    except BaseException:
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except OSError:
            pass
        p.wait()
        raise
    return p.returncode, out, time.monotonic() - t


def classify(module, standing, on_clone):
    e = standing.get(module)
    if not e:
        return "new"
    if e[0] == "STANDING":
        return "standing"
    if e[0] == "CLONE-ONLY":
        return "clone-only" if on_clone else "new"
    return "flake?"     # FLAKE: decided by the re-run


# ---------------------------------------------------------------------------------------------------------- the plan
def print_plan(a, root, mods, standing, ceiling, label, on_clone, real_root, real_src):
    counts = {c: sum(1 for e in standing.values() if e[0] == c) for c in CLASSES}
    print("DRY-RUN nothing is run, no lock is taken, nothing is written")
    print("  root        %s  (clone=%s; the real root is %s, from %s)" % (root, "yes" if on_clone else "no", real_root, real_src))
    print("  modules     %d  (%s/tests/test_*.py, each in its own process)" % (len(mods), root))
    print("  ceiling     %s  (%s)" % (("%ss" % fmt_s(ceiling)) if ceiling is not None else "NONE", label))
    print("  locks       1 %s  then  2 %s   (flock, in this order, not taken)" % (a.sweep_lock, a.boot_lock))
    print("  shim        built per run under %s/awigos-nossh-XXXXXX (ssh and scp exit 255), first on PATH, removed after the run"
          % tempfile.gettempdir())
    print("  command     nice -n 10 timeout %s python3 -m unittest tests.<module>   cwd %s   stdin closed" % (fmt_s(a.timeout), root))
    print("  environment AWIGOS_GUEST_BLOCKED=1  PYTHONPATH=src:tests")
    print("  toll        git checkout %s -- %s; git restore --staged (after the run, also after a ceiling or an interrupt)"
          % (a.toll_commit, a.toll_path))
    print("  standing    %s: %d standing, %d flake, %d clone-only" % (a.standing, counts["STANDING"], counts["FLAKE"], counts["CLONE-ONLY"]))
    print("  out         %s" % a.out)
    mem = mem_available_gib()
    print("  floor       MemAvailable %.2f GiB against the %s GiB floor: %s"
          % (mem, ("%g" % a.min_mem_gib), "ok" if mem >= a.min_mem_gib else "a run started now would be REFUSED"))


def parser():
    p = argparse.ArgumentParser(prog="sweep.py", description="The sweep driver that carries the estate's laws (C9-MAINT-23).")
    p.add_argument("--root", required=True, help="the repository whose tests/test_*.py are run")
    p.add_argument("--out", required=True, help="DIR for sweep.tsv and logs/")
    p.add_argument("--prev", help="the previous tsv the ceiling is derived from (default: DIR/sweep.tsv, then DIR/sweep.prev.tsv)")
    p.add_argument("--ceiling", type=float, help="seconds; otherwise twice the previous tsv's TOTAL")
    p.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT_S, help="per-module timeout, seconds (default %d)" % DEFAULT_TIMEOUT_S)
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--standing", default=DEFAULT_STANDING)
    p.add_argument("--sweep-lock", default=DEFAULT_SWEEP_LOCK)
    p.add_argument("--boot-lock", default=DEFAULT_BOOT_LOCK)
    p.add_argument("--toll-commit", default=DEFAULT_TOLL_COMMIT)
    p.add_argument("--toll-path", default=DEFAULT_TOLL_PATH)
    p.add_argument("--min-mem-gib", type=float, default=DEFAULT_FLOOR_GIB)
    p.add_argument("--real-root", help="PLANTS ONLY: the root that counts as the real tree, overriding the ROOT line of the standing file")
    return p


# ------------------------------------------------------------------------------------------------------------ the run
def say(text):
    """One console line, flushed. A reader that closed the pipe (| head) must not stop the toll restore or the tsv, so the error is dropped."""
    try:
        print(text, flush=True)
    except OSError:
        pass


def tsv_append(path, text):
    """C9-MAINT-24: one row goes to the tsv BY PATH (open for append, write, close), so a file the sync cycle replaced during the run
    is appended to from the replacement on. The rows are also kept in memory: the final write below is the authority, this is the
    record a killed run leaves. An error here is dropped for the same reason (the rows are not lost)."""
    try:
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(text)
    except OSError:
        pass


def tsv_final(path, head, rows, tail):
    """C9-MAINT-24: write the COMPLETE tsv (head, every row, tail) to a temp file in the same folder and os.replace it over the path.
    Returns "" or the reason it could not."""
    tmp = "%s.tmp-%d" % (path, os.getpid())
    try:
        with open(tmp, "w", encoding="utf-8") as fh:
            fh.write("".join(head) + "".join(rows) + "".join(tail))
        os.replace(tmp, path)
        return ""
    except OSError as e:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        return "final write failed: %s" % (e.strerror or e)


def tsv_check(path, run_n, why_not=""):
    """C9-MAINT-24: re-read the path; `TSV-OK rows=N` when it holds exactly one row per module run and a TOTAL line, else
    `TSV-INCOMPLETE rows=X modules_run=Y | <reason>`."""
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            lines = fh.read().split("\n")
    except OSError as e:
        lines, why_not = [], why_not or "cannot be re-read: %s" % (e.strerror or e)
    n = sum(1 for ln in lines if ln.startswith("test_") and ln.count("\t") == 4)
    has_total = any(ln.startswith("TOTAL\t") for ln in lines)
    if n == run_n and has_total:
        return "TSV-OK rows=%d" % n
    why = why_not or ("no TOTAL line" if n == run_n else "the row count differs from modules_run")
    return "TSV-INCOMPLETE rows=%d modules_run=%d | %s" % (n, run_n, why)


def sweep(a, root, mods, standing, ceiling, label, on_clone):
    out_dir = os.path.abspath(a.out)
    tsv_path = os.path.join(out_dir, "sweep.tsv")

    # 2. the two locks, in order
    fds = []
    try:
        fds.append(take_lock(a.sweep_lock, "sweep lock"))
        fds.append(take_lock(a.boot_lock, "body-boot lock"))
    except KeyboardInterrupt:
        say("INTERRUPTED while waiting for a lock; nothing was run")
        return 130
    mem = mem_available_gib()
    if mem < a.min_mem_gib:
        say("REFUSED MemAvailable %.2f GiB is under the %g GiB floor; nothing was run" % (mem, a.min_mem_gib))
        return 2

    os.makedirs(os.path.join(out_dir, "logs"), exist_ok=True)
    if os.path.isfile(tsv_path):                     # the old tsv is kept, never overwritten (an interrupted one keeps its own name)
        total, _why = read_total(tsv_path)
        keep = "sweep.prev.tsv" if total else "sweep.interrupted-%s.tsv" % utc_now().replace(":", "")
        os.replace(tsv_path, os.path.join(out_dir, keep))
    shim = make_shim()
    env = dict(os.environ)
    env["PATH"] = shim + os.pathsep + env.get("PATH", "")
    env["AWIGOS_GUEST_BLOCKED"] = "1"
    env["PYTHONPATH"] = "src:tests"
    rows, nonzero, new, run_n, hit, interrupted, toll_ok = [], 0, 0, 0, None, False, True
    head, tsv_rows = [], []
    t0 = time.monotonic()
    try:
        say("DRIVER START modules=%d ceiling=%ss MemAvailable=%.2f GiB root=%s clone=%s | ceiling %s"
            % (len(mods), fmt_s(ceiling), mem, root, "yes" if on_clone else "no", label))
        head.append("# sweep root=%s HEAD=%s start=%s modules=%d ceiling=%ss (%s) timeout=%ss on_clone=%s\n"
                    % (root, git_head(root), utc_now(), len(mods), fmt_s(ceiling), label, fmt_s(a.timeout), "yes" if on_clone else "no"))
        head.append("module\trc\tseconds\tclass\trerun\n")
        try:
            with open(tsv_path, "w", encoding="utf-8") as fh:
                fh.write("".join(head))
        except OSError:
            pass                                          # the final write is the authority and names the reason if it fails too
        for i, m in enumerate(mods):
            if time.monotonic() - t0 > ceiling:
                hit = (m, len(mods) - i)
                say("ceiling-hit: stopped before %s at %ss of a ceiling of %ss; %d modules were not run"
                      % (m, fmt_s(round(time.monotonic() - t0, 1)), fmt_s(ceiling), hit[1]))
                break
            rc, output, secs = run_module(m, root, env, a.timeout)
            run_n += 1
            cls, rerun, extra = "pass", "-", ""
            if rc != 0:
                nonzero += 1
                with open(os.path.join(out_dir, "logs", m + ".log"), "wb") as fh:
                    fh.write(output)
                cls = classify(m, standing, on_clone)
                if cls == "flake?":
                    rc2, out2, secs2 = run_module(m, root, env, a.timeout)
                    with open(os.path.join(out_dir, "logs", m + ".rerun.log"), "wb") as fh:
                        fh.write(out2)
                    rerun = "%d/%.1f" % (rc2, secs2)
                    extra = " rc1=%d rc2=%d" % (rc, rc2)
                    if rc2 == 0:
                        cls = "flake"
                    else:
                        cls = "new"
                        extra += " flake-listed-and-red-on-the-re-run-too"
                if cls == "new":
                    new += 1
                say("NONZERO %s %d %.1f %s%s" % (m, rc, secs, cls, extra))
            tsv_rows.append("%s\t%d\t%.1f\t%s\t%s\n" % (m, rc, secs, cls, rerun))
            tsv_append(tsv_path, tsv_rows[-1])
    except KeyboardInterrupt:
        interrupted = True
    finally:
        total = time.monotonic() - t0
        shutil.rmtree(shim, ignore_errors=True)
        toll_ok, toll_line = restore_toll(root, a.toll_commit, a.toll_path)
        say(toll_line)
        tail = " ceiling-hit" if hit else (" interrupted" if interrupted else "")
        tsv_tail = ["TOTAL\t%.1f\tmodules_run=%d nonzero=%d new=%d%s\n" % (total, run_n, nonzero, new, tail),
                    "# end modules_run=%d nonzero=%d new=%d total_seconds=%.1f%s\n" % (run_n, nonzero, new, total, tail)]
        say(tsv_check(tsv_path, run_n, tsv_final(tsv_path, head, tsv_rows, tsv_tail)))
        for fd in fds:
            os.close(fd)
    say("DRIVER END modules_run=%d nonzero=%d new=%d total_seconds=%.1f%s" % (run_n, nonzero, new, total, tail))
    if interrupted:
        return 130
    if hit:
        return 3
    if not toll_ok:
        return 4
    return 1 if new else 0


def main(argv):
    a = parser().parse_args(argv)
    signal.signal(signal.SIGTERM, lambda *_: (_ for _ in ()).throw(KeyboardInterrupt()))
    try:
        root = os.path.realpath(a.root)
        if not os.path.isdir(os.path.join(root, "tests")):
            raise Refused("%s has no tests/ folder" % root)
        mods = list_modules(root)
        if not mods:
            raise Refused("%s/tests has no test_*.py module" % root)
        real_line, standing = parse_standing(a.standing)
        out_dir = os.path.abspath(a.out)
        ceiling, label = derive_ceiling(a.ceiling, a.prev, out_dir)
        real_root = os.path.realpath(a.real_root or real_line)
        real_src = "--real-root" if a.real_root else "the ROOT line of %s" % a.standing
        on_clone = root != real_root
        if ceiling is None:
            raise Refused(label + " (give --ceiling or a previous tsv with --prev)")
        if a.dry_run:
            print_plan(a, root, mods, standing, ceiling, label, on_clone, real_root, real_src)
            return 0
        return sweep(a, root, mods, standing, ceiling, label, on_clone)
    except Refused as e:
        print("REFUSED %s" % e)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
