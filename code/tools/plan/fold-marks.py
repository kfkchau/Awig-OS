#!/usr/bin/env python3
"""THE FOLD OF THE ARCHITECT's MARKS, ONE COMMAND (owner's word 'go all', 11 Dec 2026, on mtr's list:
a command script for the fold that mtr repeats several times a day).

A countersign with marks binds a fold: the marks are copied WORD FOR WORD from the board line that
holds them, appended under a marked-line head, and the text above the marks stays byte-equal to the
text that was signed. This script does exactly that and checks it; it never edits the text above.

Usage:
  python3 tools/plan/fold-marks.py --text PLAN.md --signed SHA256 --board-line N --start 'TEXT'
                                   --head 'archi's, 11 Dec 2026 10:43 (board :13425 COUNTERSIGNED; :13426)'
                                   [--more-line N2 --more-start 'TEXT2'] [--dry]

  --signed      the sha256 of the text as the countersign names it: the file must equal it NOW.
  --board-line  the board line that holds the marks; --start the exact words the marks begin with
                (the marks run from there to the line's end).
  --more-line / --more-start   a second board line of marks (a mark split over two lines).
  --dry         print what would be appended; write nothing.

Exit 0: folded (or the dry run printed); the new sha256 and line count are printed, and the head of the
file is proved byte-equal to the signed text. Exit 2: the text is not the signed text, a start is not
found, or the cite check of the folded text reports UNRESOLVED, MISSING or BEYOND-EOF (the fold is then
undone, the file restored byte for byte).
"""
import argparse, hashlib, os, re, subprocess, sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BOARD = os.path.join(REPO, "planning", "build", "BOARD-EVENTS.log")


def board_line(n):
    with open(BOARD, "rb") as fh:
        for i, line in enumerate(fh, 1):
            if i == n:
                return line.decode("utf-8").rstrip("\n")
    raise SystemExit("fold-marks: the board has no line %d" % n)


def mark_from(n, start):
    line = board_line(n)
    i = line.find(start)
    if i < 0:
        raise SystemExit("fold-marks: board line %d does not hold the words %r" % (n, start))
    return line[i:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--text", required=True)
    ap.add_argument("--signed", required=True)
    ap.add_argument("--board-line", type=int, required=True)
    ap.add_argument("--start", required=True)
    ap.add_argument("--head", required=True)
    ap.add_argument("--more-line", type=int)
    ap.add_argument("--more-start")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    path = a.text if os.path.isabs(a.text) else os.path.join(REPO, a.text)
    before = open(path, "rb").read()
    if hashlib.sha256(before).hexdigest() != a.signed.lower():
        print("fold-marks: REFUSED: the text is not the signed text (now %s)" % hashlib.sha256(before).hexdigest())
        return 2
    marks = [mark_from(a.board_line, a.start)]
    if a.more_line:
        marks.append(mark_from(a.more_line, a.more_start or ""))
    plural = "S" if len(marks) > 1 else ""
    add = "\n## MARKED LINE%s: %s, folded word for word by mtr. %s where %s from anything above.\n" % (
        plural, a.head, "They govern" if plural else "It governs", "they differ" if plural else "it differs")
    add += "".join("- %s\n" % m for m in marks)
    if not before.endswith(b"\n"):
        add = "\n" + add
    if a.dry:
        sys.stdout.write(add)
        return 0
    with open(path, "ab") as fh:
        fh.write(add.encode("utf-8"))
    after = open(path, "rb").read()
    if after[:len(before)] != before:
        open(path, "wb").write(before)
        print("fold-marks: REFUSED: the head moved; restored")
        return 2
    cp = subprocess.run([sys.executable, os.path.join(REPO, "tools", "plan", "plancites.py"), "--advise", path],
                        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    sm = re.search(r"^SUMMARY .*$", cp.stdout, re.M)
    summary = sm.group(0) if sm else "(no SUMMARY)"
    bad = [k for k in ("UNRESOLVED", "MISSING", "BEYOND-EOF") if re.search(r"%s ([1-9]\d*)" % k, summary)]
    if bad or not sm:
        open(path, "wb").write(before)
        print("fold-marks: REFUSED by the cite check (%s); restored. %s" % (", ".join(bad) or "no summary", summary))
        return 2
    print("FOLDED %s" % os.path.relpath(path, REPO))
    print("  head byte-equal to the signed text %s" % a.signed.lower())
    print("  sha256 %s  lines %d" % (hashlib.sha256(after).hexdigest(), after.count(b"\n")))
    print("  %s" % summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
