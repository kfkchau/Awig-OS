# Awig OS provenance · FRAME: test-tooling · CORPUS-CLASS: test · the shared guard every body-boot test uses
# on the guest: one nested body boot at a time (a guest-side lock), and a cleanup that stops only the boot
# the caller started (by its own pid). NON-GOAL: no offensive capability; test isolation. Full declaration:
# SCOPE-STATEMENT.md.
"""ONE BODY BOOT AT A TIME, AND EACH TEST STOPS ONLY ITS OWN [C7-MAINT-BODY-BOOT-SCOPED-CLEANUP].

This is not a test file (the suite's discovery pattern is `test_*.py`); it is a library the body-boot test
modules import, in the shape `tests/era_pin.py` established.

WHAT IT REPLACES. The body test modules used to clean up by matching a NAME PATTERN on the guest (every
process whose command line named a body image). That stops EVERY nested body boot on the guest, including
one another session started, so two sessions testing at once stopped each other's boots mid-run.

WHAT IT DOES, two parts:

  THE LOCK. Every nested body boot starts under `flock` on one guest file, GUEST_LOCK. A second boot WAITS
  for the lock instead of running beside the first. The lock is held by the file descriptor, which the qemu
  process inherits, so it stays held exactly as long as that qemu is alive and is released the moment it
  exits or is stopped. This is the standing one-nested-boot-at-a-time rule held by the guest, not by a seat.

  THE OWN-PID CLEANUP. Every boot starts qemu with `-pidfile <its own path>`, and cleanup stops THAT pid and
  nothing else. The pid is checked against the process's own command line (it must name the same pidfile)
  before it is signalled, so a pid the kernel has since reused for another process is never touched.

Every command that holds the lock is time-bounded by its caller (`timeout` on the qemu), so a boot can hold
the lock no longer than its own ceiling; the lock wait itself is bounded by LOCK_WAIT_S.
"""

import subprocess
import time

GUEST_LOCK = "/tmp/awigos-body-boot.lock"   # guest path; one lock for every nested body boot on the guest
LOCK_WAIT_S = 3600                          # the longest a boot waits for the lock before it gives up

# COMMAND FORM: prefix a boot command with this. The lock is taken before the command starts and held by
# the command and every child it starts (qemu included) until the last of them exits.
LOCKED = "flock -w %d %s " % (LOCK_WAIT_S, GUEST_LOCK)

# SHELL FORM: take the lock on fd 9 for the rest of the current shell. Use where one shell starts qemu in
# the background and then talks to it (the lock must be held before the start and after it). A long-lived
# helper started from that shell that is NOT the boot should be started with `9>&-` so it does not hold it.
LOCK_SHELL = ("exec 9>>%s; flock -w %d 9 || { echo BODY-BOOT-LOCK-TIMEOUT; exit 97; }; "
              % (GUEST_LOCK, LOCK_WAIT_S))


def kill_own(pidfile):
    """Shell fragment: stop ONLY the qemu whose pid `pidfile` names, and only if that process's command
    line names the same pidfile (so a reused pid is never signalled); then remove the pidfile. `pidfile` is
    a shell word (a path, or a quoted variable such as '"$_pf"'). Always exits 0, and is safe under `set -e`."""
    return ('_p=$(cat %s 2>/dev/null || true); if [ -n "$_p" ] && grep -qaF -- %s /proc/$_p/cmdline 2>/dev/null; '
            'then kill -9 $_p 2>/dev/null || true; fi; rm -f %s; true' % (pidfile, pidfile, pidfile))


def kill_own_under(workdir, name="qemu*.pid"):
    """Shell fragment for a module's teardown: stop every qemu this module started, found by its pidfiles
    (`name`, default `qemu*.pid`) under its OWN work dir, each checked as in kill_own. Touches no other boot."""
    return ('for _pf in $(find %s -name "%s" 2>/dev/null); do %s; done; true'
            % (workdir, name, kill_own('"$_pf"')))


def remove_own(workdir, privileged=False):
    """Shell fragment for a module's teardown [C7-MAINT-BODY-TEST-REMOVES-ITS-SCRATCH]: remove this module's
    OWN guest scratch folder, by its one exact path, after first stopping every boot this module started under
    it (kill_own_under), so a folder is never removed while its own boot is live. `workdir` must be one literal
    folder directly under /tmp (no pattern, no shell metacharacter, no nesting): another test's folder can
    never be named by accident, and anything else is refused here before a command is built. Always exits 0.

    `privileged=True` [C7-MAINT-EP29-REMOVES-ITS-GUEST-SCRATCH] runs the removal as `sudo -n rm -rf -- <path>`,
    for a module whose own `sudo -n` half wrote root-owned files into its folder. The validation above is the
    same single check for both forms and runs first, so a refused path is refused before any command is built,
    privileged or not; the kill_own_under step is unchanged."""
    name = workdir[len("/tmp/"):] if workdir.startswith("/tmp/") else ""
    if (not name or name in (".", "..") or "/" in name
            or any(c in name for c in "*?[]{}~$`'\"\\ \t\n;&|<>()!#")):
        raise ValueError("remove_own: not one exact /tmp/<name> folder: %r" % (workdir,))
    return "%s; %srm -rf -- %s; true" % (kill_own_under(workdir), "sudo -n " if privileged else "", workdir)


def launch_locked(run, outer_timeout_s, pidfile):
    """Shell fragment for the detached (poll-style) boots: start the run script `run` under the lock and an
    outer `timeout --signal=TERM`, in its own session, and record the launcher's pid next to the pidfile
    (for await_start). The script should `exec` its qemu so the timeout reaches qemu itself."""
    return ("rm -f %s %s.lnch; setsid %stimeout --signal=TERM %d %s >/dev/null 2>&1 & echo $! > %s.lnch; "
            "sleep 1; echo launched" % (pidfile, pidfile, LOCKED, outer_timeout_s, run, pidfile))


def await_start(ssh, pidfile, budget_s=LOCK_WAIT_S, step_s=3):
    """For the detached boots: return once this caller's OWN boot has started (its qemu wrote `pidfile`)
    or its launcher is gone (it never got to start). The caller's poll ceiling starts after this, so time
    spent waiting for the lock is not charged against the boot's own ceiling."""
    end = time.time() + budget_s
    probe = ('[ -s %s ] && echo STARTED; kill -0 $(cat %s.lnch 2>/dev/null) 2>/dev/null || echo GONE'
             % (pidfile, pidfile))
    while time.time() < end:
        try:
            r = subprocess.run(ssh + [probe], capture_output=True, timeout=25)
        except subprocess.TimeoutExpired:
            continue
        if b"STARTED" in r.stdout or b"GONE" in r.stdout:
            return
        time.sleep(step_s)


# ── THE LOCKED WINDOW: checks that must see the guest while THIS module holds the lock ────────────────
# A module that asserts "no other nested qemu" before and after its boot must take both counts INSIDE the
# lock's exclusive window, or a locked boot of another session reds it. The window script below runs, all
# under the one lock: count BEFORE -> (only if 0) the boot -> wait for the caller's release -> stop its own
# qemu -> count AFTER. A qemu counted while the lock is held is a boot OUTSIDE the lock, and still reds.
COUNT_NESTED = "ps -eo comm | grep -c '^qemu-system' || true"   # comm field: never matches a shell's own cmdline


def window_script(boot_line, pidfile, before, after, release, qemu_ceiling_s):
    """bash text for a run script launched with launch_locked: `boot_line` is the qemu command WITHOUT a
    leading exec (it must carry `-pidfile <pidfile>`); `before`/`after` receive the nested-qemu counts taken
    inside the window; the script holds the window until `release` exists (the caller's read is done) or its
    outer timeout, and stops only its own qemu on either path."""
    return ("#!/bin/bash\n"
            "count() { %(c)s; }\n"
            "stop() { %(s)s; }\n"
            "rm -f %(a)s %(r)s\n"
            "N0=$(count); echo \"$N0\" > %(b)s.tmp; mv %(b)s.tmp %(b)s\n"
            "[ \"$N0\" = 0 ] || exit 3\n"
            "trap 'stop; N1=$(count); echo \"$N1\" > %(a)s; exit 4' TERM\n"
            "timeout --signal=KILL %(q)d %(boot)s &\n"
            "while [ ! -f %(r)s ]; do sleep 1; done\n"
            "stop\n"
            "wait 2>/dev/null\n"
            "N1=$(count); echo \"$N1\" > %(a)s.tmp; mv %(a)s.tmp %(a)s\n"
            % {"b": before, "a": after, "r": release, "c": COUNT_NESTED, "s": kill_own(pidfile),
               "q": qemu_ceiling_s, "boot": boot_line})


def await_file(ssh, path, pidfile, budget_s=LOCK_WAIT_S, step_s=3):
    """Return the contents of guest file `path` once it exists, or None if the launcher recorded beside
    `pidfile` (launch_locked) is gone first or `budget_s` passes. The budget is counted in polls of `step_s`
    (at least `budget_s` of real time, since each poll also spends its ssh), not read off the wall clock, so
    a caller that stubs the process runner and time.sleep (the guard test's renderer) returns at once."""
    probe = ('[ -f %s ] && { echo "FILE:$(cat %s)"; exit 0; }; kill -0 $(cat %s.lnch 2>/dev/null) 2>/dev/null '
             '|| { [ -f %s ] && echo "FILE:$(cat %s)" || echo GONE; }' % (path, path, pidfile, path, path))
    for _ in range(max(1, int(budget_s // step_s))):
        try:
            r = subprocess.run(ssh + [probe], capture_output=True, timeout=25)
        except subprocess.TimeoutExpired:
            continue
        out = r.stdout.decode(errors="replace")
        if "FILE:" in out:
            return out.split("FILE:", 1)[1].strip()
        if "GONE" in out:
            return None
        time.sleep(step_s)
    return None
