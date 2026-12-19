#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a reader of a run file that writes the fields of a close line: the commit, the git status
# before and after, each module with its result, the input-hash lists compared start to end, the INPUTS sentence; it runs no test, reads no record and edits no file but the one it is told to write).
# NON-GOAL: no offensive capability. Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""closeline.py - THE CLOSE LINE'S FIELDS, WRITTEN FROM A RUN.txt (AWIG-LT1; the plan list v3 law 11; the build method rule 21).

    python3 tools/test/closeline.py RUN.txt [--unit TEXT] [--level TEXT] [--tokens N] [--first-price "A to B"] [--last-price "A to B"]
                                          [--diff "git ..."] [--spot TEXT] [--baseline TEXT] [--sentence TEXT] [--out FILE]

  FROM THE FILE (read, never run): the commit at the start and at the end, the git status before and after (a heading `$ git status` or `== git status`, then the lines of `git status --short`), every module line (PASS n tests ... [module] or FAIL m of n ... [module]) with its exit line,
  the input-hash lists (a heading that holds `sha256` and `at start` or `at end`, then lines `<64 hex>  <path>`) compared start to end by path, and the sentence `INPUTS: none moved between start and end`.
  FROM THE ARGUMENTS (given, echoed as given): the unit, the level, the builder's tokens, the first and the last price named (`250,000 to 450,000`), the diff as ONE git command, the baseline compare, mgr's
  spot check and mgr's one sentence. State references (the commit, the paths) are literals of the file or of the arguments: the tool runs no git and reads no clock.
  THE RED: a module line that is not PASS, a module with a non-zero exit line, a file with no module line, a hash list at the start with none at the end, or two lists that differ by path or by hash,
  makes the line RED. A RED line carries the word RED and the reasons; the tool NEVER writes CLOSED over it. A green line carries CLOSED.
  EXIT: 0 green, 1 red, 2 the file cannot be read or an argument is bad. The line goes to standard output and, with --out, to that file as well.

The tool writes the fields the file holds; mgr's own half (the spot check, the baseline compare, the reading of a red's cause, the authority cites) is given in the arguments or left as `none`.
"""
import argparse
import re
import sys

sys.dont_write_bytecode = True

HASH_LINE = re.compile(r"^([0-9a-f]{64})  (\S.*)$")
STATUS_ENTRY = re.compile(r"^[ MADRCUT?!]{2} \S")          # a line of `git status --short`
MODULE_LINE = re.compile(r"^(PASS|FAIL)\b(.*?)\[([^\]]+)\](.*)$")
EXIT_LINE = re.compile(r"^# exit (\d+) for (\S+)")
COMMIT_START = re.compile(r"^commit(?: at the start)?:\s*(\S+)")
COMMIT_END = re.compile(r"^commit at the end:\s*(\S+)")
SENTENCE = "INPUTS: none moved between start and end"
CLOSED, RED = "CLOSED", "RED"


def parse(text):
    """-> dict of what the file holds: commits, status blocks, modules, hash lists, the sentence. Nothing is run."""
    lines = text.split("\n")
    out = {"commit_start": None, "commit_end": None, "status": [], "modules": [], "exits": {}, "lists": [], "sentence": False, "input_files": None}
    i = 0
    while i < len(lines):
        ln = lines[i]
        m = COMMIT_END.match(ln)
        if m:
            out["commit_end"] = m.group(1)
        else:
            m = COMMIT_START.match(ln)
            if m and out["commit_start"] is None:
                out["commit_start"] = m.group(1)
        if ln.startswith(("$ git status", "== git status")):
            label = None
            low = ln.lower()
            if "(before)" in low:
                label = "before"
            elif "(after)" in low:
                label = "after"
            block = []
            j = i + 1
            while j < len(lines) and STATUS_ENTRY.match(lines[j]):
                block.append(lines[j])
                j += 1
            out["status"].append([label, block])
            i = j
            continue
        m = MODULE_LINE.match(ln)
        if m:
            out["modules"].append({"result": m.group(1), "middle": m.group(2).strip(), "name": m.group(3), "tail": m.group(4).strip(), "line": ln})
        m = EXIT_LINE.match(ln)
        if m:
            out["exits"].setdefault(m.group(2), []).append(int(m.group(1)))
        low = ln.lower()
        if "sha256" in low and ("at start" in low or "at end" in low) and not HASH_LINE.match(ln):
            kind = "start" if "at start" in low else "end"
            hashes = {}
            j = i + 1
            while j < len(lines) and HASH_LINE.match(lines[j]):
                h = HASH_LINE.match(lines[j])
                hashes[h.group(2)] = h.group(1)
                j += 1
            if hashes:
                out["lists"].append((kind, hashes))
            i = j
            continue
        if ln.strip() == SENTENCE:
            out["sentence"] = True
        elif ln.startswith("INPUTS: ") and not ln.startswith("INPUTS: none moved"):
            out["input_files"] = len(ln[len("INPUTS: "):].split())
        i += 1
    return out


def counts(mod):
    """(ran, failed, skipped) of one module line: `PASS 99 tests 198.26s [m] skipped=1` or `FAIL 1 of 12 [m]`."""
    skipped = re.search(r"skipped=(\d+)", mod["tail"])
    skipped = int(skipped.group(1)) if skipped else 0
    if mod["result"] == "PASS":
        n = re.match(r"(\d+) tests", mod["middle"])
        return (int(n.group(1)) if n else 0), 0, skipped
    n = re.match(r"(\d+) of (\d+)", mod["middle"])
    return (int(n.group(2)), int(n.group(1)), skipped) if n else (0, 1, skipped)


def compare_lists(start, end):
    """-> [what differs] between a start list and an end list ({path: hash}): a path in one only, a path with two hashes."""
    diffs = []
    for p in sorted(set(start) | set(end)):
        if p not in end:
            diffs.append("%s is in the start list only" % p)
        elif p not in start:
            diffs.append("%s is in the end list only" % p)
        elif start[p] != end[p]:
            diffs.append("%s: sha256 %s at start, %s at end" % (p, start[p][:8], end[p][:8]))
    return diffs


def pairs(lists):
    """[(start, end or None)] in file order: each start list pairs with the next end list; an end list that follows a pair already made (a second take in the same file) pairs with the last start list."""
    out, pending, last = [], None, None
    for kind, h in lists:
        if kind == "start":
            if pending is not None:
                out.append((pending, None))
            pending = last = h
        else:
            start = pending if pending is not None else last
            out.append((start, h))
            pending = None
    if pending is not None:
        out.append((pending, None))
    return out


def number(text):
    return int(re.sub(r"[^0-9]", "", text))


def price(text):
    """`250,000 to 450,000` (or `250000-450000`) -> (low, high)."""
    nums = re.findall(r"\d[\d,]*", text)
    if len(nums) != 2:
        raise ValueError("a price names two numbers, `A to B`: %r" % (text,))
    return number(nums[0]), number(nums[1])


def judge(parsed):
    """-> [the reasons the file is red]; an empty list is green."""
    why = []
    if not parsed["modules"]:
        why.append("the file holds no module line")
    for mod in parsed["modules"]:
        exits = parsed["exits"].get(mod["name"], [])
        if mod["result"] != "PASS":
            why.append("%s" % mod["line"].strip())
        elif any(e != 0 for e in exits):
            why.append("%s has a PASS line and an exit line of %s" % (mod["name"], ",".join(str(e) for e in exits if e != 0)))
    for a, b in pairs(parsed["lists"]):
        if a is None:
            why.append("a hash list at the end has none at the start")
        elif b is None:
            why.append("a hash list at the start has none at the end")
        else:
            for d in compare_lists(a, b):
                why.append("input hash lists unequal: " + d)
    return why


def status_field(parsed, label):
    blocks = [b for lab, b in parsed["status"] if lab == label]
    if not blocks and label == "before" and parsed["status"] and parsed["status"][0][0] is None:
        blocks = [parsed["status"][0][1]]
    if not blocks and label == "after" and len(parsed["status"]) > 1 and parsed["status"][-1][0] is None:
        blocks = [parsed["status"][-1][1]]
    if not blocks:
        return "not in the file"
    last = blocks[-1] if label == "after" else blocks[0]
    return "empty" if not last else "%d line(s): %s" % (len(last), " | ".join(x.strip() for x in last))


def write_line(parsed, args):
    """-> (the close line, red?)."""
    why = judge(parsed)
    red = bool(why)
    mods = parsed["modules"]
    total = len(mods)
    passed = sum(1 for m in mods if m["result"] == "PASS")
    per = ", ".join("%s %d%s" % (m["name"], counts(m)[0], (" skipped=%d" % counts(m)[2]) if counts(m)[2] else "") if m["result"] == "PASS"
                    else "%s FAIL %d of %d" % (m["name"], counts(m)[1], counts(m)[0]) for m in mods)
    runs = pairs(parsed["lists"])
    if not runs:
        lists = "no hash lists in the file"
    else:
        n = sum(len(a) for a, b in runs if a is not None)
        lists = "%d list(s), %d hash line(s) at start; %s" % (len(runs), n, "EQUAL by path and by sha256" if not any(compare_lists(a, b) for a, b in runs if a is not None and b is not None) and all(a is not None and b is not None for a, b in runs) else "NOT EQUAL")
    sentence = "present" if parsed["sentence"] else "absent"
    if parsed["input_files"] is not None and not parsed["sentence"]:
        sentence += " (the INPUTS line is a list of %d file(s), no hashes)" % parsed["input_files"]
    fields = []
    fields.append("%s" % (args.unit or "(unit not given)"))
    fields.append(RED if red else CLOSED)
    fields.append("LEVEL %s" % (args.level or "(not given)"))
    commit = "commit %s at the start" % (parsed["commit_start"] or "(not in the file)")
    if parsed["commit_end"]:
        commit += ", %s at the end" % parsed["commit_end"]
    fields.append("THE BUILDER'S ONE RUN: %s, %s" % (args.run, commit))
    fields.append("%d of %d PASS: %s" % (passed, total, per or "no module"))
    fields.append("input hash lists: %s; the sentence %r: %s" % (lists, SENTENCE, sentence))
    fields.append("the fence's git status before: %s; after: %s" % (status_field(parsed, "before"), status_field(parsed, "after")))
    if red:
        fields.append("RED BECAUSE: " + " / ".join(why))
    fields.append("mgr's spot check: %s" % (args.spot or "none"))
    fields.append("baseline compare: %s" % (args.baseline or "none"))
    if args.tokens:
        t = number(args.tokens)
        text = "builder tokens %s" % format(t, ",")
        if args.first_price:
            lo, hi = price(args.first_price)
            text += " against the first name %s to %s" % (format(lo, ","), format(hi, ","))
        if args.last_price:
            lo, hi = price(args.last_price)
            verdict = "UNDER" if t < lo else "INSIDE" if t <= hi else "OVER by %s (%d percent of the high name)" % (format(t - hi, ","), round(100.0 * (t - hi) / hi))
            text += "%s the LAST name %s to %s: %s" % (" and against" if args.first_price else " against", format(lo, ","), format(hi, ","), verdict)
        fields.append(text)
    else:
        fields.append("builder tokens: not given")
    fields.append("diff: %s" % (args.diff or "(not given)"))
    if args.sentence:
        fields.append(args.sentence)
    return "; ".join(fields), red


def main(argv):
    ap = argparse.ArgumentParser(prog="closeline.py", description="write the close line's fields from a RUN.txt")
    ap.add_argument("run")
    for name in ("unit", "level", "tokens", "first-price", "last-price", "diff", "spot", "baseline", "sentence", "out"):
        ap.add_argument("--" + name)
    try:
        args = ap.parse_args(argv)
    except SystemExit:
        return 2
    try:
        with open(args.run, encoding="utf-8", errors="replace") as fh:
            parsed = parse(fh.read())
        if args.tokens:
            number(args.tokens)
        for p in (args.first_price, args.last_price):
            if p:
                price(p)
        line, red = write_line(parsed, args)
    except (OSError, ValueError) as e:
        print("closeline.py: %s" % e, file=sys.stderr)
        return 2
    print(line)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(line + "\n")
    return 1 if red else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
