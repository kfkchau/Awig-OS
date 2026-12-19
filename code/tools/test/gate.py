#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture
# vocabulary (a host-side test-gate tool that takes the sweep lock and the body-boot lock once, runs a list of test
# modules back to back inside that one hold, reads the free-memory floor before each, and prints the seconds every
# wait and every setup took). NON-GOAL: no offensive capability. Validated by running it on crafted modules with
# scratch locks. Full declaration: SCOPE-STATEMENT.md.
"""gate.py - one guest gate, one hold of both locks for the whole module list (C9-MAINT-51).

    python3 tools/test/gate.py MODULE [MODULE ...] [--root DIR] [--log FILE] [--stop-at-first-red]
        [--sweep-lock P] [--boot-lock P] [--min-mem-gib G] [--floor-wait S] [--floor-poll S]
        [--probe CMD] [--no-hygiene] [--hygiene-script P] [--meminfo FILE] [--full-assertions]

    python3 tools/test/gate.py --full-list FILE --select FILE [--founding] [--dry-run] [--replay-of LOG] [--always-list FILE]
        [the options above, but no MODULE]                                                                       (C9-MAINT-56: SELECTION MODE)

WHAT A GATE DOES, IN THE ORDER IT DOES IT
  1. refuses (exit 3, before any lock is taken) a module that has no tests/<module>.py under the root, a repeated module, or no module;
  2. takes the SWEEP lock and THEN the BODY-BOOT lock, ONCE, with tools/test/sweep.py's own take_lock (its WAITING and WAITED lines are
     the driver's, imported, never copied), and keeps both until the last module has ended (or the gate stops);
  3. for each module, in the order given:
       a. reads MemAvailable; under the floor (default 1.5 GiB) it WAITS, polling every --floor-poll seconds (default 20), up to
          --floor-wait seconds (default 1800); past that it stops the gate and says why, and the module is not run; the seconds waited are printed;
       b. runs the probe (default: the present gate script's ssh command, the guest kernel and the nested-emulator count) before and after;
       c. runs `python3 -m unittest tests.<module>` under run.py's run laws for the guest (cwd the root, PYTHONPATH=src:tests,
          AWIGOS_GUEST_BLOCKED removed, no shim: run.estate_env(None, guest=True), imported) and prints run.py's own one-line verdict
          (run.parse_unittest and run.skipped_of, imported) and, on a red, run.py's lines (the failing id, where, the assertion);
       d. with --stop-at-first-red, a verdict that is not PASS ends the gate there, and the modules not run are named;
  4. RELEASES BOTH LOCKS, and only then calls `tools/maint/memory-hygiene.sh --after-gate --waited <seconds>` (the call order of board :7599;
     --no-hygiene skips it; --hygiene-script names another script, a stub in a test); <seconds> is the lock wait plus every floor wait;
  5. prints a table (module, start, end, clock, unittest, setup, waited, verdict) and writes everything it printed to --log, appended BY PATH on
     every write (never one descriptor held on the log for the whole run: the autosync gives a tracked file a new inode under a held descriptor).

THE COLUMNS (seconds; times are UTC). CLOCK runs from the moment the floor clears to the moment the after-probe returns, so it holds the two probes,
the module's process start and import, and unittest's own run. UNITTEST is the `Ran N tests in Ts` figure. SETUP is CLOCK minus UNITTEST, measured,
never estimated. WAITED is the floor wait before that module; the lock wait is printed once, on its own line, and added to the total sent to the
hygiene log. Nothing a module's tests spend is counted twice and nothing waited is hidden inside a module's clock.

EXIT  0 every module PASS   1 a red   2 stopped (floor not reached in the limit) or refused   3 bad arguments   4 a replay MISS   130 interrupted
DECISIONS BEYOND THE PLAN'S TEXT, named so a reader can overrule them: (1) the test seams --floor-poll, --hygiene-script, --meminfo and --root
exist so the host test can stand in for the guest and for the memory pool (the default of each is the live thing); (2) run.run() is NOT called:
it takes the two locks itself, and a second flock on a second descriptor of one file, even in one process, blocks (planning/evidence/C9-MAINT-51-*/
A0-deadlock-demo-output.txt), so the verdict line is rebuilt from the two imported readers in the same words; (3) the tool writes no state file
(run.py's --again is not fed); (4) a probe that differs before and after is printed, not acted on.

SELECTION MODE (C9-MAINT-56; archi's principles at board :7631, :7644, :7647, :7682). It is entered only by --select; with the old arguments nothing
above changes (output and exit code are byte-equal, apart from the clock and the seconds, to the tool before this mode). The tool CHOOSES NO SKIP: the
selection file is written by a person from a read-map print and a unit's test addendum, and the tool only prints, refuses and compares.
  --full-list FILE   one module per line (blank lines and lines starting # are ignored): the modules of the family gate, in the order to run them.
  --select FILE      one line per module of the full list:   RUN <module>
                                                              SKIP <module> print:<path>:<line> tree:<commit> plants:<module or none>
                     A module of the full list with NO line is RUN, printed as RUN-BY-DEFAULT, never skipped.
  --always-list FILE the modules that may never be skipped, one per line, `module<TAB>reason` (default: gate-always.txt beside this tool, read at use).
  --founding         the unit is a founding unit or a one-way door: it closes full, so ANY SKIP is refused.
  --dry-run          validate, print the end table (nothing ran), exit 0; no lock is taken and nothing is run.
  --replay-of LOG    validate, then read a FULL run's gate log (the table this tool wrote, parsed exactly or refused) and print, for every module the
                     selection SKIPS, its verdict in that full run; a SKIP whose full-run verdict is not exactly PASS prints `MISS <module>`, and the
                     exit is 4. It takes no lock and runs nothing.
THE REFUSALS (exit 3, before any lock, each naming the file and the line): a selection module not in the full list; a SKIP missing its print:, tree:
or plants: token (or one with no value); a SKIP of an always-run module; a SKIP whose plants: names a module that is not RUN in the same selection
(`none` is accepted only when the line says so); any SKIP under --founding; a repeated line; an unknown verb; a selection that runs no module; a
missing, empty or malformed always-run list (the check fails closed). Every fault of the file is printed, not only the first.
THE END TABLE has one row per module of the FULL list: columns module, plan (RUN | RUN-BY-DEFAULT | SKIP), start, end, clock_s, unittest_s, setup_s,
waited_s, guest_skipped (guest-skipped=N from run.py's own skipped count), verdict (last, free text). A skipped row reads `SKIPPED` and the line's
tokens verbatim; a module that passes with a skipped class reads `PASS (guest skipped)`, never plain PASS. The replay reads this table and the old one,
each against its exact header, and refuses a log it cannot read exactly (no table, two tables, an unknown header, a row of the wrong shape).
DECISIONS BEYOND THE PLAN'S TEXT, named so a reader can overrule them: (5) a module with no line is RUN-BY-DEFAULT and is not a refusal (the plan's
sentence reads both ways); (6) tree: must be 7 to 40 hex digits and print: must end in :<digits>, else the token counts as missing; (7) --replay-of
counts `PASS (guest skipped)` as not PASS, so it prints MISS (the full run proved nothing of that module's guest class; a person reads it);
(8) --replay-of, --dry-run, --founding and --always-list without --select, and any MODULE beside --select, are exit 3.

THE FULL ASSERTION (C9-MAINT-57; mgr's raise at board :7756, my ruling at :7757). run.py's parse_unittest keeps, for each failing test, the assertion line cut
to 160 characters, and the figures that explain a long comparison are the ones lost to the cut. run.py is pinned verbatim (test_c9_maint23) and the output with
the old arguments is held byte-equal (test_c9_maint56), so the whole text comes from this tool's own copy of the captured stderr, and only when asked:
  --full-assertions  after run.py's own line for each failing test (the first 8, as run.py lists them) print `FULL-ASSERTION <test id>:` and the failing test's whole
                     exception text taken from the captured stderr: from the exception line (the first line at column 0 after the frames of the block's first Traceback, or of
                     the first one after the last chaining line; with no Traceback in the block, its last non-blank line) to the block's end, trailing blank lines dropped, each line prefixed with two spaces, at most
                     4000 characters of it (newlines counted), and when it is longer the line `(cut at 4000 of N characters)` follows, N the whole text's length: a cut is
                     never silent. An error with no assertion prints its exception line whole under the same header; a module that passes prints nothing extra. The
                     text goes through the same Tee as everything else, so --log carries it. The flag is accepted in selection mode and outside it, and is not a
                     selection-mode argument (it does not make the run a selection). Without it the output and every exit code are byte-equal to the tool before C9-MAINT-57.
"""
import argparse
import datetime
import importlib.util
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
HERE_ROOT = os.path.dirname(os.path.dirname(HERE))                  # tools/test/gate.py -> the repo root
RUN_PATH = os.path.join(HERE, "run.py")                             # the runner that owns the verdict readers and the run laws
DEFAULT_HYGIENE = os.path.join(HERE_ROOT, "tools", "maint", "memory-hygiene.sh")
DEFAULT_FLOOR_WAIT_S = 1800.0
DEFAULT_FLOOR_POLL_S = 20.0
PROBE_TIMEOUT_S = 180
HYGIENE_TIMEOUT_S = 300
GUEST_SSH = ("<SSH-INVOCATION> -o ConnectTimeout=60 -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o LogLevel=ERROR "
             "-i %s <GUEST>" % os.path.join(os.path.expanduser("~"), ".ssh", "id_ed25519"))
DEFAULT_PROBE = GUEST_SSH + ' \'echo "$(uname -r) nested-qemu=$(pgrep -c -x qemu-system-x86)"\''
COLS = ("module", "start", "end", "clock_s", "unittest_s", "setup_s", "waited_s", "verdict")
COLS_SEL = ("module", "plan", "start", "end", "clock_s", "unittest_s", "setup_s", "waited_s", "guest_skipped", "verdict")   # C9-MAINT-56: the selection table
DEFAULT_ALWAYS = os.path.join(HERE, "gate-always.txt")              # C9-MAINT-56: the modules a selection may never skip (a committed file, read at use)
SKIP_KEYS = ("print", "tree", "plants")                             # the three tokens a SKIP line carries
EXIT_MISS = 4                                                       # a replay found a skipped module whose full-run verdict is not PASS
FULL_CAP = 4000                                                     # C9-MAINT-57: characters of one failure's whole text printed under --full-assertions


def load_run():
    """tools/test/run.py loaded by a path from this file's own location, as run.py loads sweep.py (never copied). It holds only definitions until
    its main() runs, so loading it runs nothing; no bytecode file is written beside it."""
    saved = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec = importlib.util.spec_from_file_location("awigos_run_tool", RUN_PATH)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = saved
    return mod


class Tee:
    """What the gate prints, to the console and, appended BY PATH on every write (open, write, close; no descriptor on the log is held between
    writes), to the --log file. Why: the log may sit in the synced tree, and the autosync's `git pull --rebase --autostash` stashes and re-applies
    a dirty tracked file, which gives the path a NEW inode; a descriptor held across a module's minutes then writes to the unlinked old file and the
    late lines are lost without an error (C9-MAINT-42 findings; board :7642). The driver's own WAITING and WAITED lines (printed by sweep.py's
    take_lock) go through it too because main() puts it on sys.stdout."""

    def __init__(self, console, path):
        self.console = console
        self.path = path
        if path:
            open(path, "a", encoding="utf-8").close()           # the log exists from the first line, and a bad path fails here, before any lock

    def write(self, s):
        self.console.write(s)
        if self.path:
            with open(self.path, "a", encoding="utf-8") as fh:
                fh.write(s)
        return len(s)

    def flush(self):
        self.console.flush()

    def close(self):
        pass


class Parser(argparse.ArgumentParser):
    def error(self, message):
        sys.stderr.write("gate.py: %s\n" % message)
        sys.exit(3)


def parser():
    p = Parser(prog="gate.py", description="one guest gate: both locks held once for the whole module list; every wait and setup timed")
    p.add_argument("modules", nargs="*", help="test modules in the order to run (test_x, tests.test_x or a tests/ path)")
    p.add_argument("--root", default=HERE_ROOT)
    p.add_argument("--log", default=None, help="file to append everything printed to")
    p.add_argument("--sweep-lock", default=None)
    p.add_argument("--boot-lock", default=None)
    p.add_argument("--min-mem-gib", type=float, default=None)
    p.add_argument("--floor-wait", type=float, default=DEFAULT_FLOOR_WAIT_S, help="seconds to wait under the floor before stopping the gate")
    p.add_argument("--floor-poll", type=float, default=DEFAULT_FLOOR_POLL_S)
    p.add_argument("--stop-at-first-red", action="store_true")
    p.add_argument("--probe", default=DEFAULT_PROBE, help="shell command run before and after each module; empty = none")
    p.add_argument("--no-hygiene", action="store_true")
    p.add_argument("--hygiene-script", default=DEFAULT_HYGIENE)
    p.add_argument("--meminfo", default=None, help="a meminfo-format file read instead of /proc/meminfo")
    p.add_argument("--full-assertions", action="store_true", help="after run.py's line for each failing test, print its whole exception text from the captured stderr (4000 characters at most, cut with a marker)")
    p.add_argument("--full-list", default=None, help="selection mode: the modules of the family gate, one per line")
    p.add_argument("--select", default=None, help="selection mode: one RUN or SKIP line per module of the full list")
    p.add_argument("--always-list", default=None, help="selection mode: the modules never to be skipped (default: gate-always.txt beside this tool)")
    p.add_argument("--founding", action="store_true", help="selection mode: a founding unit or a one-way door closes full; any SKIP is refused")
    p.add_argument("--dry-run", action="store_true", help="selection mode: print the end table; take no lock, run nothing")
    p.add_argument("--replay-of", default=None, help="selection mode: compare the SKIPs with a full run's gate log; a MISS exits 4")
    return p


def utc_hms():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%H:%M:%SZ")


def f1(v):
    v = round(v, 1)
    return "%.1f" % (0.0 if v == 0 else v)


def mem_gib(drv, meminfo):
    """MemAvailable in GiB: the driver's own reader on the live file, or the same field of a named meminfo-format file."""
    if not meminfo:
        return drv.mem_available_gib()
    with open(meminfo, encoding="ascii") as fh:
        for ln in fh:
            if ln.startswith("MemAvailable"):
                return int(ln.split()[1]) / 1048576.0
    raise drv.Refused("MemAvailable is not in %s" % meminfo)


def release(fds):
    """Both locks, last taken first; the list is emptied."""
    while fds:
        os.close(fds.pop())


def probe(cmd, label, module):
    """The guest check of the present gate script (kernel, nested emulators), run through sh; a failure is printed, never fatal."""
    if not cmd:
        return None
    try:
        p = subprocess.run(["sh", "-c", cmd], stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=PROBE_TIMEOUT_S)
        body = (p.stdout.strip() or p.stderr.strip()).replace("\n", " | ")
        text = "rc=%d %s" % (p.returncode, body[:200])
    except subprocess.TimeoutExpired:
        text = "TIMEOUT after %d s" % PROBE_TIMEOUT_S
    except OSError as e:
        text = "COULD NOT START %r" % (e,)
    print("PROBE-%s [%s] %s" % (label, module, text), flush=True)
    return text


def wait_for_floor(ctx, module):
    """(seconds waited, None) once MemAvailable is at or above the floor; (seconds waited, reason) when the limit passes or the reader refuses."""
    a, drv = ctx["a"], ctx["drv"]
    floor = ctx["floor"]
    t0 = time.monotonic()
    first = True
    while True:
        try:
            mem = mem_gib(drv, a.meminfo)
        except (drv.Refused, OSError) as e:
            return time.monotonic() - t0, "REFUSED %s" % e
        waited = time.monotonic() - t0
        if mem >= floor:
            print("FLOOR ok [%s] MemAvailable %.2f GiB, floor %g GiB, waited %s s" % (module, mem, floor, f1(waited)), flush=True)
            return waited, None
        if waited >= a.floor_wait:
            return waited, "MemAvailable %.2f GiB is under the %g GiB floor after waiting %s s (limit %s s)" % (mem, floor, f1(waited), f1(a.floor_wait))
        if first:
            print("FLOOR waiting [%s] MemAvailable %.2f GiB is under the %g GiB floor; polling every %s s, up to %s s"
                  % (module, mem, floor, f1(a.floor_poll), f1(a.floor_wait)), flush=True)
            first = False
        time.sleep(max(0.0, min(a.floor_poll, a.floor_wait - waited)))


def full_assertion_texts(stderr):
    """[text] for each failing block of unittest's stderr, in the order and by the same head test as run.py's parse_unittest lists them (same split on the
    ======= line, same FAIL/ERROR head), so the i-th text is the i-th failure's. The text is the block's exception line and everything under it to the block's end
    (a line of 20 or more dashes followed by unittest's `Ran N tests` line, or the block's end), trailing blank lines dropped. The exception line is the first line
    at column 0 after the frames (indented) of the block's FIRST Traceback, or, when the block chains exceptions (a line `During handling of the above exception`
    or `The above exception was the direct cause` at column 0), of the first Traceback after the LAST such line: a traceback a test pasted into its own message
    (a subprocess's stderr, say) therefore does not hide the exception that carries it. A block with no Traceback gives its last non-blank line. Read from the
    stderr in hand, never recomputed from the test (C9-MAINT-57)."""
    out = []
    for b in re.split(r"\n={20,}\n", stderr)[1:]:
        head, _, rest = b.partition("\n")
        if not re.match(r"(FAIL|ERROR): (\S+) \((.+)\)", head):
            continue
        body = rest.split("\n")
        body = body[1:] if body and re.fullmatch(r"-{20,}", body[0]) else body              # the underline that closes the head
        end = next((i for i in range(len(body) - 1) if re.fullmatch(r"-{20,}", body[i]) and body[i + 1].startswith("Ran ")), len(body))
        body = body[:end]
        chain = [i for i, ln in enumerate(body) if ln.startswith(("During handling of the above exception", "The above exception was the direct cause"))]
        tb = [i for i, ln in enumerate(body) if ln == "Traceback (most recent call last):" and i > (chain[-1] if chain else -1)]
        at = next((i for i in range(tb[0] + 1, len(body)) if body[i] and not body[i][0].isspace()), None) if tb else None
        if at is None:
            at = max([i for i, ln in enumerate(body) if ln.strip()] or [0])
        out.append("\n".join(body[at:]).rstrip())
    return out


def full_assertion_lines(fid, text):
    """The lines printed for one failure under --full-assertions: the header, the text (at most FULL_CAP characters) with two spaces before every line, and,
    when the text is longer, the marker that says how much there was."""
    lines = ["FULL-ASSERTION %s:" % fid] + ["  " + ln for ln in text[:FULL_CAP].split("\n")]
    if len(text) > FULL_CAP:
        lines.append("  (cut at %d of %d characters)" % (FULL_CAP, len(text)))
    return lines


def verdict_of(rn, label, root, r, elapsed, full=False):
    """(token, run.py's one-line verdict, the red lines). The words of run.run(): the parsing is run.py's own, imported. With `full` (--full-assertions) each
    failing test's own line is followed by its FULL-ASSERTION lines; without it the lines are the ones this function always built."""
    fails, ran, secs = rn.parse_unittest(r.stderr, root)
    if r.returncode != 0 and not fails and not ran:
        return "COULD-NOT-RUN", "COULD NOT RUN %s: %s" % (label, (r.stderr.strip().split("\n") or [""])[-1][:200]), [], 0.0
    sk = rn.skipped_of(r.stderr)
    tag = (" skipped=%d" % sk if sk else "") + " GUEST"
    if r.returncode == 0:
        return "PASS", "PASS %d tests %.2fs [%s]%s" % (ran, secs or elapsed, label, tag), [], secs
    texts = full_assertion_texts(r.stderr) if full else []
    lines = []
    for i, (fid, where, what, kind) in enumerate(fails[:8]):
        lines.append("  %s  %s  %s" % (fid, where, what))
        if full:
            lines.extend(full_assertion_lines(fid, texts[i]) if len(texts) == len(fails) else ["FULL-ASSERTION %s: UNAVAILABLE (the captured stderr gave %d failure blocks, run.py listed %d)" % (fid, len(texts), len(fails))])
    if len(fails) > 8:
        lines.append("  ... %d more" % (len(fails) - 8))
    return "FAIL", "FAIL %d of %d [%s]%s" % (len(fails), ran, label, tag), lines, secs


def run_one(ctx, module):
    """One module inside the hold: floor, probe, the run, probe. Returns its table row (a dict)."""
    a, rn = ctx["a"], ctx["rn"]
    row = {"module": module, "start": "-", "end": "-", "clock": None, "unit": None, "setup": None, "waited": 0.0, "verdict": "NOT-RUN"}
    print("== MODULE %s" % module, flush=True)
    waited, why = wait_for_floor(ctx, module)           # THE FLOOR READ
    row["waited"] = waited
    if why:
        row["verdict"] = "FLOOR-STOP"
        ctx["stop_reason"] = "GATE STOPPED before [%s]: %s; nothing of it was run" % (module, why)
        return row
    row["start"] = utc_hms()
    t0 = time.monotonic()
    before = probe(a.probe, "BEFORE", module)
    r = subprocess.run([sys.executable, "-m", "unittest", "tests." + module], cwd=ctx["root"], env=rn.estate_env(None, True),
                       stdin=subprocess.DEVNULL, capture_output=True, text=True)
    token, line, red, secs = verdict_of(rn, module, ctx["root"], r, time.monotonic() - t0, a.full_assertions)
    row["skipped"] = rn.skipped_of(r.stderr)                    # run.py's own count, for the selection table's guest-skipped column
    print(line, flush=True)
    for ln in red:
        print(ln, flush=True)
    after = probe(a.probe, "AFTER", module)
    if before != after:
        print("PROBE-DIFFERS [%s] before=%s after=%s" % (module, before, after), flush=True)
    clock = time.monotonic() - t0
    row.update(end=utc_hms(), clock=clock, unit=secs, setup=max(0.0, clock - secs), verdict=token)
    print("== END %s clock %s s, unittest %s s, setup %s s, waited %s s" % (module, f1(clock), f1(secs), f1(row["setup"]), f1(waited)), flush=True)
    return row


def total_waited(ctx):
    return ctx["lock_waited"] + sum(r["waited"] for r in ctx["rows"])


def call_hygiene(ctx):
    """memory-hygiene.sh --after-gate --waited <seconds>; the caller releases the locks BEFORE this (board :7599). Printed, never fatal."""
    a = ctx["a"]
    if a.no_hygiene:
        print("HYGIENE skipped (--no-hygiene)", flush=True)
        return
    if not os.path.isfile(a.hygiene_script):
        print("HYGIENE skipped: %s is not a file" % a.hygiene_script, flush=True)
        return
    waited = f1(total_waited(ctx))
    try:
        p = subprocess.run(["bash", a.hygiene_script, "--after-gate", "--waited", waited], stdin=subprocess.DEVNULL, capture_output=True,
                           text=True, timeout=HYGIENE_TIMEOUT_S)
        print("HYGIENE called after the locks were released: --after-gate --waited %s rc=%d %s" % (waited, p.returncode,
              (p.stdout.strip() or p.stderr.strip()).replace("\n", " | ")[:300]), flush=True)
    except (subprocess.TimeoutExpired, OSError) as e:
        print("HYGIENE could not run: %r" % (e,), flush=True)


def table(ctx):
    """The gate's table: one row per module asked for, in order; modules never reached read NOT-RUN."""
    cells = [COLS]
    for r in ctx["rows"]:
        cells.append((r["module"], r["start"], r["end"], "-" if r["clock"] is None else f1(r["clock"]),
                      "-" if r["unit"] is None else f1(r["unit"]), "-" if r["setup"] is None else f1(r["setup"]), f1(r["waited"]), r["verdict"]))
    width = [max(len(c[i]) for c in cells) for i in range(len(COLS))]
    out = ["GATE TABLE (seconds; times UTC; clock = floor clear to after-probe, setup = clock - unittest, waited = the floor wait)"]
    for c in cells:
        out.append("  ".join(v.ljust(width[i]) for i, v in enumerate(c)).rstrip())
    out.append("WAITED total %s s = locks %s s + floors %s s" % (f1(total_waited(ctx)), f1(ctx["lock_waited"]),
                                                                  f1(sum(r["waited"] for r in ctx["rows"]))))
    return out


# ---------------------------------------------------------------------------------------------------------------- C9-MAINT-56: SELECTION MODE
# The tool chooses no skip. These functions read three files a person wrote (the full list, the selection, the always-run list), refuse before any
# lock what the rules refuse, print what the selection ran and skipped and why, and compare the skips with a full run's own table.

def canon(name):
    """The module name of a list entry: `test_x`, `tests.test_x`, `test_x.py` or `tests/test_x.py` -> `test_x` (no file is looked for here)."""
    n = name.strip()
    if n.startswith("tests.") and "/" not in n:
        n = n[len("tests."):]
    n = os.path.basename(n)
    return n[:-3] if n.endswith(".py") else n


def content_lines(path):
    """[(line number, raw line without its newline)] of a file, every line numbered as the file has it; the caller skips blanks and # lines."""
    with open(path, encoding="utf-8") as fh:
        return [(i + 1, ln.rstrip("\r\n")) for i, ln in enumerate(fh)]


def read_full_list(path, rn, root):
    """(modules in file order, faults). A fault is (line, text, why). A module with no tests/<module>.py under the root, or a repeated one, is a fault."""
    mods, faults, seen = [], [], set()
    try:
        lines = content_lines(path)
    except OSError as e:
        return [], [(0, path, "cannot read the full list: %s" % e)]
    for no, ln in lines:
        t = ln.strip()
        if not t or t.startswith("#"):
            continue
        if len(t.split()) != 1:
            faults.append((no, ln, "a full-list line is one module and nothing else"))
            continue
        name = rn.module_of(t, root)
        if name is None:
            faults.append((no, ln, "no tests/<module>.py under %s" % root))
        elif name in seen:
            faults.append((no, ln, "the module is listed twice"))
        else:
            seen.add(name)
            mods.append(name)
    if not mods and not faults:
        faults.append((0, path, "the full list names no module"))
    return mods, faults


def read_always(path):
    """({module: reason}, faults). The file fails CLOSED: unreadable, empty or malformed is a fault, so a check that reads nothing cannot pass a SKIP."""
    out, faults = {}, []
    try:
        lines = content_lines(path)
    except OSError as e:
        return {}, [(0, path, "cannot read the always-run list: %s" % e)]
    for no, ln in lines:
        if not ln.strip() or ln.lstrip().startswith("#"):
            continue
        mod, tab, reason = ln.partition("\t")
        mod, reason = canon(mod), reason.strip()
        if not tab or not re.fullmatch(r"\w+", mod) or not reason:
            faults.append((no, ln, "an always-run line is `module<TAB>reason`"))
        elif mod in out:
            faults.append((no, ln, "the module is listed twice"))
        else:
            out[mod] = reason
    if not out and not faults:
        faults.append((0, path, "the always-run list names no module"))
    return out, faults


def token_fault(key, value):
    """Why a SKIP token is not well-formed (None when it is)."""
    if not value:
        return "%s: has no value" % key
    if key == "print" and not re.fullmatch(r".+:[0-9]+", value):
        return "print: must be <path>:<line>"
    if key == "tree" and not re.fullmatch(r"[0-9a-fA-F]{7,40}", value):
        return "tree: must be a commit (7 to 40 hex digits)"
    return None


def read_selection(path, full, always, founding):
    """({module: entry}, faults) for a selection file against the full list. An entry is {state RUN|SKIP, line, tokens (verbatim), plants}.
    Every fault of the file is returned, not only the first. A module of the full list with no line is added by the caller as RUN-BY-DEFAULT."""
    sel, faults = {}, []
    try:
        lines = content_lines(path)
    except OSError as e:
        return {}, [(0, path, "cannot read the selection: %s" % e)]
    for no, ln in lines:
        t = ln.strip()
        if not t or t.startswith("#"):
            continue
        toks = t.split()
        verb = toks[0]
        if verb not in ("RUN", "SKIP") or len(toks) < 2:
            faults.append((no, ln, "a selection line starts RUN <module> or SKIP <module> ..."))
            continue
        mod = canon(toks[1])
        if mod not in full:
            faults.append((no, ln, "[%s] is not in the full list" % mod))
            continue
        if mod in sel:
            faults.append((no, ln, "[%s] has a second line (the first is line %d)" % (mod, sel[mod]["line"])))
            continue
        if verb == "RUN":
            if len(toks) != 2:
                faults.append((no, ln, "a RUN line is `RUN <module>` and nothing else"))
            sel[mod] = {"state": "RUN", "line": no, "text": ln, "tokens": "", "plants": None}
            continue
        vals = {}
        for tok in toks[2:]:
            key, colon, val = tok.partition(":")
            if not colon or key not in SKIP_KEYS:
                faults.append((no, ln, "[%s] SKIP carries an unknown token `%s`" % (mod, tok)))
            elif key in vals:
                faults.append((no, ln, "[%s] SKIP carries %s: twice" % (mod, key)))
            else:
                vals[key] = val
        for key in SKIP_KEYS:
            why = "%s: is missing" % key if key not in vals else token_fault(key, vals[key])
            if why:
                faults.append((no, ln, "[%s] SKIP is refused, %s (a skip needs its whole row: print:, tree:, plants:)" % (mod, why)))
        if mod in always:
            faults.append((no, ln, "[%s] is on the always-run list (%s) and may never be skipped" % (mod, always[mod])))
        if founding:
            faults.append((no, ln, "[%s] is SKIPPED under --founding: a founding unit or a one-way door closes full" % mod))
        sel[mod] = {"state": "SKIP", "line": no, "text": ln, "tokens": t.split(None, 2)[2] if len(toks) > 2 else "", "plants": vals.get("plants")}
    for mod, e in sel.items():                  # the plants survive: the module a skip names must itself be RUN in this selection (an absent line is RUN)
        p = e["plants"]
        if e["state"] != "SKIP" or p is None or p == "":
            continue
        if p == "none":
            continue
        pm = canon(p)
        if pm not in full:
            faults.append((e["line"], e["text"], "[%s] plants: names [%s], which is not in the full list" % (mod, pm)))
        elif sel.get(pm, {"state": "RUN"})["state"] != "RUN":
            faults.append((e["line"], e["text"], "[%s] plants: names [%s], which is SKIPPED in this selection (the plants survive)" % (mod, pm)))
    return sel, sorted(faults, key=lambda f: f[0])


def selection_front(a, rn, root):
    """(modules to run, plan, exit code or None). The plan is one dict per module of the FULL list, in its order:
    {module, state RUN | RUN-BY-DEFAULT | SKIP, tokens, line}. Everything refusable is refused here, exit 3, before any lock is taken."""
    err = sys.stderr.write
    if a.modules:
        err("gate.py: modules are given beside --select; the modules of a selection come from --full-list; no lock was taken\n")
        return [], None, 3
    if not a.select:
        err("gate.py: --full-list, --founding, --dry-run, --replay-of and --always-list belong to selection mode: give --select; no lock was taken\n")
        return [], None, 3
    if not a.full_list:
        err("gate.py: --select needs --full-list; no lock was taken\n")
        return [], None, 3
    if a.dry_run and a.replay_of:
        err("gate.py: --dry-run and --replay-of are two different acts; give one; no lock was taken\n")
        return [], None, 3
    full, f1_ = read_full_list(a.full_list, rn, root)
    always, f2_ = read_always(a.always_list or DEFAULT_ALWAYS)
    sel, f3_ = read_selection(a.select, set(full), always, a.founding) if not f1_ else ({}, [])
    for label, path, faults in (("FULL LIST", a.full_list, f1_), ("ALWAYS-RUN LIST", a.always_list or DEFAULT_ALWAYS, f2_), ("SELECTION", a.select, f3_)):
        for no, text, why in faults:
            err("gate.py: %s REFUSED %s%s: %s%s\n" % (label, path, " line %d" % no if no else "", why, ": " + text.strip() if no and text.strip() else ""))
    plan = [{"module": m, "state": sel[m]["state"] if m in sel else "RUN-BY-DEFAULT", "tokens": sel[m]["tokens"] if m in sel else "",
             "line": sel[m]["line"] if m in sel else 0} for m in full]
    if not (f1_ or f2_ or f3_) and not any(p["state"] != "SKIP" for p in plan):
        err("gate.py: SELECTION REFUSED %s: the selection runs no module\n" % a.select)
        f3_ = [(0, a.select, "runs no module")]
    if f1_ or f2_ or f3_:
        err("gate.py: %d fault(s); no lock was taken\n" % (len(f1_) + len(f2_) + len(f3_)))
        return [], None, 3
    return [p["module"] for p in plan if p["state"] != "SKIP"], plan, None


def selection_summary(a, plan):
    n_skip = sum(1 for p in plan if p["state"] == "SKIP")
    n_def = sum(1 for p in plan if p["state"] == "RUN-BY-DEFAULT")
    return ("SELECTION full=%d run=%d skipped=%d run-by-default=%d founding=%s select=%s full-list=%s always-list=%s"
            % (len(plan), len(plan) - n_skip, n_skip, n_def, "yes" if a.founding else "no", a.select, a.full_list, a.always_list or DEFAULT_ALWAYS))


def table_sel(ctx, plan, dry):
    """The selection end table: one row per module of the FULL list, in its order. A ran row carries the seconds as the old table does; a skipped
    row reads SKIPPED and the line's tokens verbatim; PASS with a skipped class reads `PASS (guest skipped)`."""
    ran = {r["module"]: r for r in ctx["rows"]}
    cells = [COLS_SEL]
    for p in plan:
        m = p["module"]
        if p["state"] == "SKIP":
            cells.append((m, "SKIP", "-", "-", "-", "-", "-", "-", "-", ("SKIPPED " + p["tokens"]).rstrip()))
        elif dry:
            cells.append((m, p["state"], "-", "-", "-", "-", "-", "-", "-", "WOULD-RUN"))
        else:
            r = ran[m]
            sk = r.get("skipped", 0)
            verdict = "PASS (guest skipped)" if r["verdict"] == "PASS" and sk else r["verdict"]
            ran_it = r["clock"] is not None
            cells.append((m, p["state"], r["start"], r["end"], "-" if r["clock"] is None else f1(r["clock"]),
                          "-" if r["unit"] is None else f1(r["unit"]), "-" if r["setup"] is None else f1(r["setup"]), f1(r["waited"]),
                          "guest-skipped=%d" % sk if ran_it else "-", verdict))
    width = [max(len(c[i]) for c in cells) for i in range(len(COLS_SEL) - 1)]
    out = ["GATE TABLE (selection%s; seconds; times UTC; clock = floor clear to after-probe, setup = clock - unittest, waited = the floor wait)"
           % ("; dry run, nothing ran" if dry else "")]
    for c in cells:
        out.append("  ".join(v.ljust(width[i]) for i, v in enumerate(c[:-1])) + "  " + c[-1])
    if not dry:
        out.append("WAITED total %s s = locks %s s + floors %s s" % (f1(total_waited(ctx)), f1(ctx["lock_waited"]),
                                                                      f1(sum(r["waited"] for r in ctx["rows"]))))
    return out


TIME_RE = re.compile(r"[0-9]{2}:[0-9]{2}:[0-9]{2}Z|-")
NUM_RE = re.compile(r"[0-9]+\.[0-9]|-")


def parse_gate_table(text):
    """{module: verdict cell} from the ONE gate table in a log's text, or ValueError naming why it cannot be read exactly. The header must equal the
    old columns or the selection columns; every row must split into exactly that many cells with the time and number cells in their shapes; the last
    cell is the verdict, free text. A column is never guessed."""
    lines = text.splitlines()
    at = [i for i, ln in enumerate(lines) if ln.startswith("GATE TABLE")]
    if not at:
        raise ValueError("the log holds no GATE TABLE")
    if len(at) > 1:
        raise ValueError("the log holds %d GATE TABLEs; give the log of one full run" % len(at))
    i = at[0]
    head = lines[i + 1].split() if i + 1 < len(lines) else []
    cols = COLS if head == list(COLS) else COLS_SEL if head == list(COLS_SEL) else None
    if cols is None:
        raise ValueError("the line after GATE TABLE is not a known header: %r" % (lines[i + 1] if i + 1 < len(lines) else "",))
    t_at = cols.index("start")
    n_at = [cols.index(c) for c in ("clock_s", "unittest_s", "setup_s", "waited_s")]
    rows, j = {}, i + 2
    while True:
        if j >= len(lines):
            raise ValueError("the table is not closed by a WAITED total line")
        if lines[j].startswith("WAITED total"):
            break
        f = lines[j].split(None, len(cols) - 1)
        if len(f) != len(cols):
            raise ValueError("table line %d has %d cells, the header has %d: %r" % (j + 1, len(f), len(cols), lines[j]))
        if not (TIME_RE.fullmatch(f[t_at]) and TIME_RE.fullmatch(f[t_at + 1]) and all(NUM_RE.fullmatch(f[k]) for k in n_at)):
            raise ValueError("table line %d has a cell out of its shape: %r" % (j + 1, lines[j]))
        if f[0] in rows:
            raise ValueError("module %s has two rows" % f[0])
        rows[f[0]] = f[-1].strip()
        j += 1
    return rows


def replay(a, plan):
    """The replay law, mechanical: for every module the selection SKIPS, print its verdict in the full run; a verdict that is not exactly PASS is a
    MISS. Returns the exit code (0, 4, or 3 when the log cannot be read exactly)."""
    try:
        with open(a.replay_of, encoding="utf-8") as fh:
            full_run = parse_gate_table(fh.read())
    except (OSError, ValueError) as e:
        sys.stderr.write("gate.py: REPLAY REFUSED %s: %s\n" % (a.replay_of, e))
        return 3
    print("REPLAY of %s: the full run's table has %d rows" % (a.replay_of, len(full_run)), flush=True)
    skipped = [p["module"] for p in plan if p["state"] == "SKIP"]
    misses = 0
    for m in skipped:
        v = full_run.get(m)
        print("REPLAY %s full-run verdict: %s" % (m, v if v is not None else "ABSENT from the log"), flush=True)
        if v != "PASS":
            misses += 1
            print("MISS %s" % m, flush=True)
    print("REPLAY RESULT skipped=%d hits=%d misses=%d" % (len(skipped), len(skipped) - misses, misses), flush=True)
    return EXIT_MISS if misses else 0


def offline(a, plan):
    """--dry-run and --replay-of: printed through the same Tee as a run, no lock is taken and nothing is run."""
    console = sys.stdout
    sys.stdout = Tee(console, a.log)
    try:
        print(selection_summary(a, plan), flush=True)
        if a.dry_run:
            for ln in table_sel({"rows": [], "lock_waited": 0.0}, plan, True):
                print(ln, flush=True)
            print("DRY RUN: no lock was taken and nothing was run", flush=True)
            return 0
        return replay(a, plan)
    finally:
        sys.stdout = console


def selection_asked(a):
    """True when any selection-mode argument is given; the old arguments give none of them."""
    return bool(a.select or a.full_list or a.always_list or a.founding or a.dry_run or a.replay_of)


def main(argv):
    a = parser().parse_args(argv)
    sel = selection_asked(a)
    if not a.modules and not sel:
        sys.stderr.write("gate.py: give at least one test module\n")
        return 3
    rn = load_run()
    drv = rn.sweep_driver()
    root = os.path.abspath(a.root)
    mods, plan = [], None
    if sel:
        mods, plan, early = selection_front(a, rn, root)
        if early is not None:
            return early
        if a.dry_run or a.replay_of:
            return offline(a, plan)
    for m in a.modules:
        name = rn.module_of(m, root)
        if name is None:
            sys.stderr.write("gate.py: NO SUCH TEST MODULE [%s] under %s/tests; no lock was taken\n" % (m, root))
            return 3
        if name in mods:
            sys.stderr.write("gate.py: module [%s] is named twice; no lock was taken\n" % name)
            return 3
        mods.append(name)
    ctx = {"a": a, "rn": rn, "drv": drv, "root": root, "rows": [], "lock_waited": 0.0, "stop_reason": None,
           "floor": drv.DEFAULT_FLOOR_GIB if a.min_mem_gib is None else a.min_mem_gib}
    sweep_lock = a.sweep_lock or drv.DEFAULT_SWEEP_LOCK
    boot_lock = a.boot_lock or drv.DEFAULT_BOOT_LOCK
    console = sys.stdout
    sys.stdout = Tee(console, a.log)
    fds, code, held0 = [], 0, None
    try:
        print("GATE HOLD START %s modules=%d floor=%g GiB floor-wait=%s s sweep-lock=%s boot-lock=%s"
              % (drv.utc_now(), len(mods), ctx["floor"], f1(a.floor_wait), sweep_lock, boot_lock), flush=True)
        if plan is not None:
            print(selection_summary(a, plan), flush=True)
        try:
            t = time.monotonic()
            fds.append(drv.take_lock(sweep_lock, "sweep lock"))
            fds.append(drv.take_lock(boot_lock, "body-boot lock"))
            ctx["lock_waited"] = time.monotonic() - t
            held0 = time.monotonic()
            print("LOCKS TAKEN %s both held for the whole list; waited %s s" % (drv.utc_now(), f1(ctx["lock_waited"])), flush=True)
            for m in mods:
                row = run_one(ctx, m)
                ctx["rows"].append(row)
                if ctx["stop_reason"]:
                    break
                if a.stop_at_first_red and row["verdict"] != "PASS":
                    ctx["stop_reason"] = "GATE ENDED at the first red [%s] (--stop-at-first-red)" % m
                    break
        except KeyboardInterrupt:
            code = 130
            print("INTERRUPTED; the locks are released and the table below is what ran", flush=True)
        finally:
            release(fds)
            if held0 is not None:
                print("GATE HOLD END %s both locks released; held %s s" % (drv.utc_now(), f1(time.monotonic() - held0)), flush=True)
        done = {r["module"] for r in ctx["rows"]}
        for m in mods:
            if m not in done:
                ctx["rows"].append({"module": m, "start": "-", "end": "-", "clock": None, "unit": None, "setup": None, "waited": 0.0,
                                    "verdict": "NOT-RUN"})
        if ctx["stop_reason"]:
            print(ctx["stop_reason"], flush=True)
            print("NOT RUN: %s" % (", ".join(r["module"] for r in ctx["rows"] if r["verdict"] in ("NOT-RUN", "FLOOR-STOP")) or "none"), flush=True)
        for ln in (table(ctx) if plan is None else table_sel(ctx, plan, False)):
            print(ln, flush=True)
        call_hygiene(ctx)
        if code == 0:
            if any(r["verdict"] == "FLOOR-STOP" for r in ctx["rows"]):
                code = 2
            elif any(r["verdict"] not in ("PASS", "NOT-RUN") for r in ctx["rows"]):
                code = 1
        print("GATE EXIT %d" % code, flush=True)
    finally:
        tee, sys.stdout = sys.stdout, console
        tee.close()
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
