#!/usr/bin/env python3
"""THE SEAT CHECK: one command for the checks a seat repeats at every poke (owner's word 'go all',
11 Dec 2026, on mtr's list: command scripts for repeated checks). Read only: it writes nothing.

Usage: python3 tools/maint/seat-check.py [--since-line N] [--builders K]

Prints, in this order:
  1. the time (by the clock) and the board's last line; each board line after N (its number, verb,
     seat and first 200 characters);
  2. mgr's newest K builder records (its session folder named in tools/claude-coord's SEATS.conf):
     the agent id, the last write time and its cost at list price (the builder cost script's own
     function, one usage per message id);
  3. the runs on the host that a seat waits on (tests, the chain, the measures, board filings),
     each with its elapsed seconds;
  4. the memory available, and the free-ram line when it is under 2,200 MB (CLAUDE.md,
     'Free the memory yourself, at once').
"""
import argparse, glob, importlib.util, os, re, subprocess, sys, time

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BOARD = os.path.join(REPO, "planning", "build", "BOARD-EVENTS.log")
PROJ = os.path.expanduser("~/<PROJECTS>")
SEATS_CONF = os.path.expanduser("~/Documents/Claude/tools/claude-coord/SEATS.conf")
COST = os.path.join(REPO, "planning", "evidence", "AWIG-SW6E-THE-REBUILD-READ-2026-12-04", "builder_cost_at_list_price.py")
RUNS = re.compile(r"unittest|stick_copy\.py|sw6e_comparison\.py|scenarios\.py --second|make-stick|file-event\.sh|run\.py tests/")


def seat_id(name):
    try:
        for line in open(SEATS_CONF, encoding="utf-8"):
            if line.startswith(name + "="):
                return line.split("=", 1)[1].strip()
    except OSError:
        return None
    return None


def board_after(n):
    with open(BOARD, "rb") as fh:
        lines = fh.read().split(b"\n")
    if lines and lines[-1] == b"":
        lines.pop()
    last = len(lines)
    out = []
    for i in range(max(n, 0), last):
        t = lines[i].decode("utf-8", "replace")
        parts = [p.strip() for p in t.split("|", 5)]
        verb, seat = (parts[3], parts[4]) if len(parts) > 4 else ("?", "?")
        text = parts[5] if len(parts) > 5 else t
        out.append("  :%d %s %s | %s" % (i + 1, verb, seat, text[:200]))
    return last, out


def builders(k):
    sid = seat_id("mgr")
    if not sid:
        return ["  (no mgr line in SEATS.conf)"]
    files = sorted(glob.glob(os.path.join(PROJ, sid, "subagents", "agent-*.jsonl")), key=os.path.getmtime, reverse=True)[:k]
    spec = importlib.util.spec_from_file_location("bcost", COST)
    out = []
    try:
        mod = importlib.util.module_from_spec(spec)
        src = open(COST, encoding="utf-8").read().split("\nif __name__")[0]
        exec(compile(src, COST, "exec"), mod.__dict__)
        cost = mod.cost
    except Exception as exc:
        cost = None
        out.append("  (cost script not loaded: %s)" % exc)
    for f in files:
        when = time.strftime("%H:%M", time.localtime(os.path.getmtime(f)))
        aid = os.path.basename(f)[6:-6]
        if cost:
            try:
                r = cost(f)
                money = r[2] if isinstance(r, tuple) else r
                model = r[3] if isinstance(r, tuple) and len(r) > 3 else ""
                out.append("  %s last %s  list-price $%.2f  %s" % (aid, when, float(money), model))
                continue
            except Exception as exc:
                out.append("  %s last %s  (cost: %s)" % (aid, when, exc))
                continue
        out.append("  %s last %s" % (aid, when))
    return out


def runs():
    ps = subprocess.run(["ps", "-eo", "pid,etimes,pcpu,args"], stdout=subprocess.PIPE, text=True).stdout.splitlines()[1:]
    me = str(os.getpid())
    out = []
    for l in ps:
        f = l.split(None, 3)
        if len(f) < 4 or f[0] == me or "seat-check" in f[3] or "grep" in f[3].split()[0]:
            continue
        if RUNS.search(f[3]) and not f[3].startswith(("/bin/bash -c source", "timeout ")):
            out.append("  pid %s  %ss  cpu %s%%  %s" % (f[0], f[1], f[2], f[3][:150]))
    return out or ["  none"]


def memory():
    for l in open("/proc/meminfo"):
        if l.startswith("MemAvailable:"):
            mb = int(l.split()[1]) // 1024
            hint = "  UNDER 2,200 MB: run bash tools/maint/free-ram.sh" if mb < 2200 else ""
            return "  MemAvailable %d MB%s" % (mb, hint)
    return "  (no MemAvailable)"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--since-line", type=int, default=0)
    ap.add_argument("--builders", type=int, default=3)
    a = ap.parse_args()
    print("SEAT CHECK %s" % time.strftime("%Y-%m-%d %H:%M"))
    last, lines = board_after(a.since_line if a.since_line else 10 ** 9)
    print("BOARD last line :%d%s" % (last, "" if a.since_line else "  (give --since-line N for the lines after N)"))
    for l in lines:
        print(l)
    print("BUILDERS (mgr's newest %d)" % a.builders)
    for l in builders(a.builders):
        print(l)
    print("RUNS")
    for l in runs():
        print(l)
    print("MEMORY")
    print(memory())
    return 0


if __name__ == "__main__":
    sys.exit(main())
