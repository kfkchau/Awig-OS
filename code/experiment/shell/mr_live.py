#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · the Master Record side of the small shell's word run: the view over the programs' rows, the catalogue of the nine, the machine that runs one of them, and the live screens (the code of the staged shell part, moved here so that shell_programs.py holds no write of its own).
# NON-GOAL: no offensive capability. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""mr_live.py - the nine programs as Master Record rows: view, catalogue, machine and live screens (made here 29 Nov 2026 from the staged shell_programs.py of the owner's zip; the code is the staged code, moved)."""
import os
import sys
import time

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import mr_engine as MR

DECIDED = "decided: %d rows in %d acts by the one decider: %s"          # AWIG-SW6E PART 5N: the line after a step of a program that wrote rows: the count of its rows, the count of its acts, and each cite with the count of the acts that it cites (an answer line of the code)
MR_SENTENCES = [
    "These nine programs live natively as Master Record rows under space:programs inside space:root (z.10S).",
    "Every kind, W10 dimension, word, step, and runtime act is a line_form.py MR row (W12 existence, a text a detail cannot hold held by its hash, zero per-program Python).",
    "Sitting MR rows live in memory and end when the shell ends.",
]

WASD = {"w": "up", "s": "down", "a": "left", "d": "right"}
WIN_ARROWS = {"H": "up", "P": "down", "K": "left", "M": "right"}
ANSI_ARROWS = {"A": "up", "B": "down", "D": "left", "C": "right"}

LIVE_SPECS = {
    "snake":    {"mode": "tick", "ms": 300, "auto": "",     "view": None,   "help": "arrows / WASD steer  |  Esc quit"},
    "layers":   {"mode": "tick", "ms": 600, "auto": "down", "view": "show", "help": "Left/Right move  |  Down step  |  Space drop  |  Esc quit"},
    "calc":     {"mode": "form", "view": "tape",  "empty": "(tape is empty - try: plus 3 4)",                  "help": "plus/minus/dist/count/why  |  Esc quit"},
    "tower":    {"mode": "form", "view": "show",  "empty": "(no puzzle yet - try: new 3)",                     "help": "new N | move X Y | show  |  Esc quit"},
    "bookings": {"mode": "form", "view": "list",  "empty": "(no bookings yet - try: book standup 9 10)",       "help": "book/end/free/at/list  |  Esc quit"},
    "notes":    {"mode": "form", "view": "names", "empty": "(no notes yet - try: note shop buy milk)",         "help": "note/read/name/same/who/end  |  Esc quit"},
    "counter":  {"mode": "form", "view": "all",   "empty": "(no counters yet - try: new water 8 glass)",       "help": "new/add/take/show/all/end  |  Esc quit"},
    "tasks":    {"mode": "form", "view": "list",  "empty": "(no month yet - try: month 30)", "help": "arrows or WASD move | Space pick | Enter: type | Esc quit",
                 "screen": "view", "start": ["month 30"], "keys": {"up": "up", "down": "down", "left": "left", "right": "right", "space": "pick"}, "loud": ["pick"]},
    "stones":   {"mode": "form", "view": "show",  "empty": "(no field yet - try: field 4 4 then scatter 3 5)", "help": "arrows or WASD move | Space probe | Enter: type | Esc quit",
                 "screen": "view", "start": ["field 6 6", "scatter 5 7"], "keys": {"up": "up", "down": "down", "left": "left", "right": "right", "space": "here"}, "loud": ["here"]},
    "tictactoe": {"mode": "form", "view": "show", "empty": "(no marks yet - try: place 2 2)", "help": "arrows or WASD move | Space place | Enter: type | Esc quit",
                  "screen": "view", "start": ["view"], "keys": {"up": "up", "down": "down", "left": "left", "right": "right", "space": "here"}, "loud": ["here"]},
    "connect4": {"mode": "form", "view": "show", "empty": "(no pieces yet - try: drop 4)", "help": "Left/Right move | Space drop | Enter: type | Esc quit",
                 "screen": "view", "start": ["view"], "keys": {"left": "left", "right": "right", "space": "here"}, "loud": ["here"]},
    "memory":   {"mode": "form", "view": "show", "empty": "(no cards yet - try: new)", "help": "arrows or WASD move | Space flip | Enter: type | Esc quit",
                 "screen": "view", "start": ["new", "view"], "keys": {"up": "up", "down": "down", "left": "left", "right": "right", "space": "here"}, "loud": ["here"]},
    "battleship": {"mode": "form", "view": "show", "empty": "(no fleet yet - try: new)", "help": "arrows or WASD move | Space fire | Enter: type | Esc quit",
                   "screen": "view", "start": ["new", "view"], "keys": {"up": "up", "down": "down", "left": "left", "right": "right", "space": "here"}, "loud": ["here"]},
    "pong":     {"mode": "tick", "ms": 300, "auto": "tick", "view": "show", "help": "Up/Down or W/S move  |  Esc quit",
                 "keys": {"up": "up", "down": "down"}, "start": ["field 24 8", "width 3"]},        # the live start: the program's own words give a field and a paddle a person can play (pong 24 by 8 with a paddle of 3 cells, every cell of it met by the ball [NR-C1 M1], breakout 20 by 11 with a paddle of 4, the ball served away); the typed path never says them
    "breakout": {"mode": "tick", "ms": 300, "auto": "tick", "view": "show", "help": "Left/Right or A/D move  |  Esc quit",
                 "keys": {"left": "left", "right": "right"}, "start": ["field 20 11", "width 4"]},
    "2048":     {"mode": "form", "view": "show", "empty": "(no board yet - try: new)", "help": "arrows or WASD slide | Enter: type | Esc quit",
                 "screen": "show", "start": ["new"], "keys": {"up": "up", "down": "down", "left": "left", "right": "right"}, "loud": []},
    "sokoban":  {"mode": "form", "view": "show", "empty": "(no floor yet - try: show)", "help": "arrows or WASD move | Enter: type | Esc quit",
                 "screen": "show", "start": ["show"], "keys": {"up": "up", "down": "down", "left": "left", "right": "right"}, "loud": []},
    "village":  {"mode": "form", "view": "view", "empty": "(no village yet - try: view)", "help": "arrows or WASD walk | Space talk | 1 2 3 answer | Enter: type | Esc quit",
                 "screen": "view", "start": ["view"], "keys": {"up": "up", "down": "down", "left": "left", "right": "right", "space": "talk"}, "chars": {"1": "say 1", "2": "say 2", "3": "say 3"},
                 "loud": ["up", "down", "left", "right", "talk", "say 1", "say 2", "say 3"]},
    "dungeon":  {"mode": "form", "view": "view", "empty": "(no rooms yet - try: view)", "help": "Up forward | Down back | Left/Right turn | Enter: type | Esc quit",
                 "screen": "view", "start": ["view"], "keys": {"up": "forward", "down": "back", "left": "left", "right": "right"}, "loud": []},
    "roam":     {"mode": "form", "view": "view", "empty": "(no rooms yet - try: view)", "help": "WASD move | Left/Right turn | Up/Down look | Enter: type | Esc quit",
                 "screen": "view", "start": ["view"], "keys": {"up": "up", "down": "down", "left": "left", "right": "right"},
                 "chars": {"w": "forward", "W": "forward", "s": "back", "S": "back", "a": "step-left", "A": "step-left", "d": "step-right", "D": "step-right"}, "loud": []},        # roam's OWN key table (the dungeon keeps its own): W forward, S back, A and D the side steps; the arrows turn (Left, Right) and look (Up, Down); Enter begins a typed line; Esc alone ends. The letters are the spec's own "chars", read before the shared WASD map, so no other program's keys move
    "jump":     {"mode": "tick", "ms": 150, "auto": "tick", "view": "show", "help": "Left/Right run | Down stop | Up or Space jump | Esc quit",
                 "keys": {"left": "left", "right": "right", "down": "stop", "up": "jump", "space": "jump"}, "start": ["show"], "holds": ()},        # the clock of 150 ms (the card's 100 ms was measured: the slowest tick passed 80 ms, mtr's rule); the run is held by the program until a key sets it again; no key restarts the clock (the card)
    "text":     {"mode": "form", "view": "view", "empty": "(an empty text - type at the cursor)", "help": "type at the cursor | arrows move | Enter: new paragraph | Tab: a word | Esc quit",
                 "screen": "view", "start": [], "keys": {"up": "up", "down": "down", "left": "left", "right": "right"}, "type": {"mark": "put {key}", "space": "space", "enter": "break", "back": "take 1"}, "loud": []},        # NR-G3: the TYPE SCREEN (the runner's, layer 3): a printable key types itself at the cursor, Space one space, Backspace takes one, Enter breaks the paragraph, Tab begins a typed line for the other words
    "maze":     {"mode": "form", "view": "view", "empty": "(no maze yet - try: new 10 6)", "help": "arrows or WASD walk | Space solve | Enter: type | Esc quit",
                 "screen": "view", "start": ["new 10 6"], "keys": {"up": "up", "down": "down", "left": "left", "right": "right", "space": "solve"}, "loud": ["solve"]},
    "sheet":    {"mode": "form", "view": "view", "empty": "(an empty sheet - type what a cell holds)", "help": "arrows move | type what the cell holds | Tab: a word | Esc quit",
                 "screen": "view", "start": [], "keys": {"up": "up", "down": "down", "left": "left", "right": "right"}, "type": {"begin": "here {key}"}, "loud": []},        # NR-G3: the TYPE SCREEN with 'begin': a printable key begins the line 'here <key>', Enter sends it, Backspace mends it
    "hangman":  {"mode": "form", "view": "show", "empty": "(no word yet - try: new)", "help": "guess X | show | Esc quit",
                 "screen": "show", "start": ["new"], "keys": {}, "loud": []},
    "mastermind": {"mode": "form", "view": "show", "empty": "(no code yet - try: new)", "help": "try A B C D | show | Esc quit",
                   "screen": "show", "start": ["new"], "keys": {}, "loud": []},
    "dice":     {"mode": "form", "view": "show", "empty": "(no draws yet - try: roll 6)", "help": "roll N | flip | pick A B ... | show | Esc quit",
                 "screen": "show", "start": [], "keys": {}, "loud": []},
    "dictionary": {"mode": "form", "view": "page", "empty": "(no entries yet - try: load awig)", "help": "show/find/entries/entry/sense/example/link | Esc quit",
                   "screen": "page", "start": ["load awig"], "keys": {}, "loud": []},        # NR-G4: a form screen whose start line makes our words at once
    "history":  {"mode": "form", "view": "page", "empty": "(no text yet - try: add 1 a line)", "help": "add/change/take/save/back/diff/versions/now | Esc quit",
                 "screen": "page", "start": ["now"], "keys": {}, "loud": []},        # NR-G4: the start line 'now' makes version 0 (a peek reading writes nothing)
    "forms":    {"mode": "form", "view": "page", "empty": "(no question yet - try: ask text required Your name?)", "help": "ask/fill/answer/send/form/answers/tally | Esc quit",
                 "screen": "page", "start": [], "keys": {}, "loud": []},
    "stock":    {"mode": "form", "view": "places", "empty": "(no places yet - try: place store)", "help": "item/place/receive/move/issue/places/history | Esc quit"},        # NR-G5: a form screen; the view word places draws the table, history prints into the log
    "ledger":   {"mode": "form", "view": "trial", "empty": "(no accounts yet - try: account cash asset)", "help": "account/entry/reverse/balance/statement/trial | Esc quit"},
    "approval": {"mode": "form", "view": "requests", "empty": "(no requests yet - try: actor sam staff, then as sam)", "help": "actor/as/request/approve/reject/back/resend/requests/history | Esc quit"},
    "routes":   {"mode": "form", "view": "map", "empty": "(no places yet - try: place mill 2 2)", "help": "place/road/oneway/close/open/route/roads/map | Esc quit"},        # NR-G6: a typed screen as convert; the view word map draws the board, the marks and the last route
    "budget":   {"mode": "form", "view": "all",   "empty": "(no caps yet - try: cap food 200)",                 "help": "cap/spend/left/all  |  Esc quit"},
    "split":    {"mode": "form", "view": "owes",  "empty": "(no bills yet - try: bill dinner 90 ann ann bob)", "help": "bill NAME AMOUNT PAYER SHARERS... | owes | Esc quit"},
    "convert":  {"mode": "form", "view": "list",  "empty": "(no conversions yet - try: rate usd eur 100 92)",  "help": "rate/convert/why/list  |  Esc quit"},
    "checklist": {"mode": "form", "view": "runs", "empty": "(no runs yet - try: template trip passport tickets)", "help": "template/start/tick/left/runs  |  Esc quit"},
    "habits":   {"mode": "form", "view": "habits", "empty": "(no habits yet - try: habit run)",               "help": "habit/mark/streak/habits  |  Esc quit"},
}


# ---- the colour layer of the live screens (NR-C1): a table in the screen layer, read from colours.tsv; the programs print plain marks and lines, the screen paints them as it draws; the typed path never calls this ----
COLOURS_FILE = os.path.join(HERE, "colours.tsv")
_COLOUR_TABLE = []


def colour_table():
    """colours.tsv parsed once: {'lines': {word: (fg, bg)}, 'mode': {program: 'cells'|'any'}, 'marks': {program: [(kind, keys, fg, bg)]}, 'fallback': {colour256: colour16}}."""
    if _COLOUR_TABLE:
        return _COLOUR_TABLE[0]
    tab = {"lines": {}, "mode": {}, "marks": {}, "fallback": {}}
    sec = None
    num = lambda t: None if t == "-" else int(t)
    with open(COLOURS_FILE, encoding="utf-8", newline="") as fh:
        for ln in fh.read().replace("\r\n", "\n").split("\n"):
            if ln.startswith("["):
                sec = ln.strip()
            elif ln and not ln.startswith("#"):
                f = ln.split("\t")
                if sec == "[LINES]":
                    tab["lines"][f[0]] = (num(f[1]), num(f[2]))
                elif sec == "[MODE]":
                    tab["mode"][f[0]] = f[1]
                elif sec == "[MARKS]":
                    tab["marks"].setdefault(f[0], []).append((f[1], f[2], num(f[3]), num(f[4])))
                elif sec == "[FALLBACK16]":
                    tab["fallback"][int(f[0])] = int(f[1])
    _COLOUR_TABLE.append(tab)
    return tab


def colour_depth(env=None):
    """how many colours this terminal shows: 256, 16 or 0 (plain). The test switch AWIGOS_COLOURS (256, 16 or 0) outranks TERM; NO_COLOR gives 0; a TERM with 256 in it gives 256; dumb or none gives 0; any other TERM gives 16."""
    env = os.environ if env is None else env
    sw = env.get("AWIGOS_COLOURS")
    if sw in ("256", "16", "0"):
        return int(sw)
    if env.get("NO_COLOR"):
        return 0
    term = env.get("TERM", "")
    if not term or term == "dumb":
        return 0
    return 256 if "256" in term else 16


def _sgr(fg, bg, depth):
    """the escape that starts a colour at this depth: 256 -> 38;5;N and 48;5;N; 16 -> 30..37 / 90..97 and 40..47 / 100..107 by the fall-back table (a 256 colour is never sent to a 16-colour terminal)."""
    codes = []
    if depth == 256:
        if fg is not None:
            codes.append("38;5;%d" % fg)
        if bg is not None:
            codes.append("48;5;%d" % bg)
    else:
        fb = colour_table()["fallback"]
        if fg is not None:
            n = fb[fg]
            codes.append(str(30 + n if n < 8 else 82 + n))
        if bg is not None:
            n = fb[bg]
            codes.append(str(40 + n if n < 8 else 92 + n))
    return "\x1b[" + ";".join(codes) + "m" if codes else ""


def _put(text, fg, bg, depth):
    start = _sgr(fg, bg, depth) if (fg is not None or bg is not None) else ""
    return start + text + "\x1b[0m" if start else text


def paint_line(name, text, board, depth=None):
    """the line as the screen draws it: by its first word (the whole line), else, on a board line of a program that has marks in the table, each mark in its colour. Plain at depth 0, for a mark with no row, and for a program with no row."""
    depth = colour_depth() if depth is None else depth
    if depth == 0 or not text.strip():
        return text
    tab = colour_table()
    first = text.split()[0]
    if first in tab["lines"]:
        fg, bg = tab["lines"][first]
        return _put(text, fg, bg, depth)
    rows = [r for r in tab["marks"].get(name, ()) if r[0] != "none"]
    if not board or not rows:
        return text
    chars, toks, numbers = {}, {}, None
    for kind, keys, fg, bg in rows:
        if kind == "chars":
            for ch in keys:
                chars[ch] = (fg, bg)
        elif kind == "token":
            toks[keys] = (fg, bg)
        elif kind == "numbers":
            numbers = (fg, bg)
    import re
    parts = re.findall(r"\s+|[\[\]]|[^\s\[\]]+", text)
    def cover(tok):
        if tok in toks:
            return [(tok, toks[tok])]
        if numbers and tok.isdigit():
            return [(tok, numbers)]
        return [(ch, chars.get(ch)) for ch in tok]
    if tab["mode"].get(name, "cells") == "cells":
        for p in parts:
            if p.isspace():
                continue
            if any(c is None for _, c in cover(p)):
                return text
    out = []
    for p in parts:
        if p.isspace():
            out.append(p)
            continue
        for seg, c in cover(p):
            out.append(_put(seg, c[0], c[1], depth) if c else seg)
    return "".join(out)


def _enable_win_ansi():
    if os.name != "nt":
        return
    try:
        import ctypes
        k32 = ctypes.windll.kernel32
        h = k32.GetStdHandle(-11)
        mode = ctypes.c_uint32()
        if k32.GetConsoleMode(h, ctypes.byref(mode)):
            k32.SetConsoleMode(h, mode.value | 0x0004)
    except Exception:
        pass


def _peek_view(made, cmd):
    """Read-only view refresh against MRView: appends zero MR rows and never increments tick."""
    return made.peek(cmd)


def _read_event():
    """one key, if one waits: None (nothing), 'quit' (Esc, the ONE key that ends a live screen: the owner's ruling of 29 Nov 2026), an arrow ('up' 'down' 'left' 'right'), 'enter', 'back' (backspace), or ('ch', the character)."""
    if os.name == "nt":
        import msvcrt
        if not msvcrt.kbhit():
            return None
        ch = msvcrt.getwch()
        if ch in ("\x00", "\xe0"):
            return WIN_ARROWS.get(msvcrt.getwch())
        if ch == "\x1b":
            return "quit"
        if ch in ("\r", "\n"):
            return "enter"
        if ch == "\x08":
            return "back"
        if ch == "\t":
            return "tab"
        return ("ch", ch) if ch >= " " else None
    import select
    fd = sys.stdin.fileno()
    r, _, _ = select.select([fd], [], [], 0.0)
    if not r:
        return None
    ch = os.read(fd, 1).decode("utf-8", errors="ignore")
    if ch == "\x1b":
        r2, _, _ = select.select([fd], [], [], 0.01)
        if r2:
            seq = os.read(fd, 8).decode("utf-8", errors="ignore")
            if len(seq) >= 2 and seq[0] in "[O":
                return ANSI_ARROWS.get(seq[1])
            return None
        return "quit"
    if ch in ("\r", "\n"):
        return "enter"
    if ch in ("\x7f", "\x08"):
        return "back"
    if ch == "\t":
        return "tab"
    return ("ch", ch) if ch >= " " else None


def _read_key_nonblock():
    """the timed screens' key: an arrow or W A S D as a direction, Space as 'space', Esc as 'quit'; every other key (q too) is an ordinary key and does nothing."""
    ev = _read_event()
    if isinstance(ev, tuple):
        return "space" if ev[1] == " " else WASD.get(ev[1].lower())
    return None if ev in ("enter", "back") else ev


def _end_program(made):
    """what Esc does on every live screen: the program's own end (its word q, the module quit), so the record says the program ended; then its finish."""
    if not made.over():
        made.line("q")
    made.finish()


def _hold_for_esc(made, name=None):
    """after a natural end (LOST, WON, CLEAR) the live screen stays on the last board with the RESULT line, reads every key WITHOUT printing it, and only Esc leaves (the owner's ruling of 29 Nov 2026: Esc is the only key that ends); the held line is cleared at Esc, so the RESULT line the shell prints stands once."""
    held = "  " + made.result() + "   (Esc leaves)"
    sys.stdout.write(held if name is None else paint_line(name, held, False))
    sys.stdout.flush()
    while _read_key_nonblock() != "quit":
        time.sleep(0.02)
    sys.stdout.write("\r\x1b[K")
    sys.stdout.flush()


def _live_line(made, clean):
    """a typed line of a live screen: the key q is an ordinary key, not an end word (the line-by-line path 'run NAME q' keeps its typed q); the screen answers it as the program answers a word it has none of."""
    if clean.split()[0] == "q":
        return ["REFUSED: no line is named q"]
    return list(made.line(clean))


def _read_line_with_esc(prompt="> "):
    sys.stdout.write(prompt)
    sys.stdout.flush()
    if os.name == "nt":
        import msvcrt
        buf = []
        while True:
            ch = msvcrt.getwch()
            if ch in ("\x00", "\xe0"):
                msvcrt.getwch()
                continue
            if ch == "\x1b":
                sys.stdout.write("\n")
                sys.stdout.flush()
                return None
            if ch in ("\r", "\n"):
                sys.stdout.write("\n")
                sys.stdout.flush()
                return "".join(buf)
            if ch == "\x08":
                if buf:
                    buf.pop()
                    sys.stdout.write("\b \b")
                    sys.stdout.flush()
                continue
            if ch >= " ":
                buf.append(ch)
                sys.stdout.write(ch)
                sys.stdout.flush()
    import termios, tty
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    buf = []
    try:
        tty.setcbreak(fd)
        while True:
            ch = os.read(fd, 1).decode("utf-8", errors="ignore")
            if ch == "\x1b":
                sys.stdout.write("\n")
                sys.stdout.flush()
                return None
            if ch in ("\r", "\n"):
                sys.stdout.write("\n")
                sys.stdout.flush()
                return "".join(buf)
            if ch in ("\x7f", "\x08"):
                if buf:
                    buf.pop()
                    sys.stdout.write("\b \b")
                    sys.stdout.flush()
                continue
            if ch >= " ":
                buf.append(ch)
                sys.stdout.write(ch)
                sys.stdout.flush()
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)


def _draw_screen(title, subtitle, view_lines, empty_hint, log_lines, prompt=None, name=None):
    """one frame; with the program name given, the screen paints it by the colour table (marks on the board lines, first words on every line); with none, it is drawn plain."""
    paint = (lambda t, board: t) if name is None else (lambda t, board: paint_line(name, t, board))
    out = ["\x1b[H"]
    out.append(title + "\x1b[K\n")
    out.append(subtitle + "\x1b[K\n")
    out.append(("-" * 70) + "\x1b[K\n")
    shown = [ln for ln in view_lines if not ln.startswith("REFUSED:")]
    if shown:
        for ln in shown:
            out.append("  " + paint(ln, True) + "\x1b[K\n")
    elif empty_hint:
        out.append("  " + empty_hint + "\x1b[K\n")
    out.append(("-" * 70) + "\x1b[K\n")
    for ln in log_lines[-6:]:
        out.append("  " + paint(ln, False) + "\x1b[K\n")
    out.append("\x1b[J")
    if prompt is not None:
        out.append(prompt)
    sys.stdout.write("".join(out))
    sys.stdout.flush()


class MRRows:
    def _mr_view(self):
        """Build the MRView over the program rows in self.rec once per shell sitting."""
        if self._progs_dir is None or not self._progs_count:
            raise ValueError("no programs rows loaded in Master Record")
        if self._mr_base_view is None:
            raw_slice = self.writer.base_raw[self._progs_raw_offset:self._progs_raw_offset + self._progs_count]
            self._mr_base_view = MR.MRView.from_mr_slice(self.rec.table, self._progs_first, raw_slice)
        return self._mr_base_view

    def _mr_catalog(self):
        order, progs = self._mr_view().catalog()
        return {"sentences": MR_SENTENCES, "order": order, "programs": progs}

    def _mr_programs(self):
        """-> {name: entry} of the nine on the rows."""
        return self._mr_catalog()["programs"]

    def _program_entry(self):
        """AWIG-SW6E PART 5 SITTING 2b, item (6): THE ONE ENTRY of a program's rows: the shell's one writer, the ask that the shell hands it (shell_lines.ASK), and the hand of the rows, the person who runs the program (shell_lines.OWNER, the actor of every typed line). Made once a sitting; each stored row settles the shell's own record to the writer's (the shell reads the rows that the program has written)."""
        entry = self.__dict__.get("_entry_of_programs")
        if entry is None:
            from tools.constitution import one_writer as ow          # run only: the one writer's entry
            from shell_lines import ASK, OWNER
            entry = self._entry_of_programs = ow.ProgramEntry(self.writer, ASK, OWNER, self._settle_program_rows)
        return entry

    def decided_line(self, machine):
        """AWIG-SW6E PART 5N: THE LINE OF A STEP'S DECISIONS: the count of the rows that the step wrote and the one decider's cite of each act that wrote them (one cite, with the count of its acts, for the acts it cites), read from the entry that decided them; None where the step wrote no row (or the machine holds no entry)."""
        entry = getattr(machine, "entry", None)
        got = entry.take_decisions() if entry is not None else []
        if not got:
            return None
        cites = {}
        for _n, cite in got:
            cites[cite] = cites.get(cite, 0) + 1
        return DECIDED % (sum(n for n, _c in got), len(got), ", ".join("%s x%d" % (c, k) for c, k in cites.items()))

    def _settle_program_rows(self, _written):
        self.rec = self.writer.rec
        self._rlines, self._rtable, self._reader = None, None, None          # the reader's record is built again, over the copy and the sitting's rows, when a view is read

    def _make_mr_program(self, name, _entry=None):
        return MR.MRMachine(self._mr_view(), name, entry=self._program_entry())

    def _play_tick(self, name, entry, made, spec, interval):
        title = "LIVE %s  [MR %s in space:root]  (%d ms/tick)" % (name, entry["space_z"], int(interval * 1000))
        subtitle = spec["help"]
        if not sys.stdin.isatty():
            out = []
            for _ in range(5):
                if made.over():
                    break
                out = list(made.line(spec["auto"]))
            view_lines = _peek_view(made, spec["view"]) if spec["view"] else out
            made.finish()
            return (view_lines or out) + [made.result()]

        _enable_win_ansi()
        old_term = None
        if os.name != "nt":
            import termios, tty
            old_term = termios.tcgetattr(sys.stdin.fileno())
            tty.setcbreak(sys.stdin.fileno())
        import gc
        old_gc = gc.get_threshold()
        gc.set_threshold(old_gc[0], old_gc[1], 1000000)       # the collector's full pass walks the whole record each time it runs and one pass was measured to cost a tick (jump: 154 ms against 87 ms); the young garbage of a frame is still collected; the old threshold comes back at the end
        try:
            sys.stdout.write("\x1b[2J\x1b[?25l")
            log = []
            esc = False
            if spec["view"]:
                for ln in spec.get("start", ()):          # lines that make the screen's first frame whole (pong and breakout)
                    made.line(ln)
                last = [None]

                def view_now():                           # the board as it stands; after a natural end, the board as it was last drawn
                    now = _peek_view(made, spec["view"])
                    if made.over() and last[0] is not None:
                        return last[0]
                    last[0] = now
                    return now
                keys = spec.get("keys", {"left": "left", "right": "right", "down": "down", "space": "drop"})
                holds = spec.get("holds", ("down", "space"))       # the keys after which the tick clock starts again
                _draw_screen(title, subtitle, view_now(), "", log, None, name)
                next_tick = time.monotonic() + interval
                while not made.over():
                    ev = _read_key_nonblock()
                    if ev == "quit":
                        _end_program(made)             # the board stays as last drawn: nothing is drawn again, the RESULT line comes below it
                        esc = True
                        break
                    if ev in keys:
                        ans = list(made.line(keys[ev]))
                        log.extend(ans)
                        _draw_screen(title, subtitle, view_now(), "", log, None, name)
                        if ev in holds:
                            next_tick = time.monotonic() + interval
                    elif time.monotonic() >= next_tick:
                        ans = list(made.line(spec["auto"]))
                        log.extend(ans)
                        _draw_screen(title, subtitle, view_now(), "", log, None, name)
                        next_tick = time.monotonic() + interval
                    else:
                        time.sleep(0.01)
            else:
                turn = ""
                while not made.over():
                    t0 = time.monotonic()
                    board = list(made.line(turn))
                    _draw_screen(title, subtitle, board, "", [], None, name)
                    if made.over():
                        break
                    turn = ""
                    deadline = t0 + interval
                    while time.monotonic() < deadline:
                        ev = _read_key_nonblock()
                        if ev == "quit":
                            _end_program(made)
                            return [made.result()]
                        if ev in ("up", "down", "left", "right"):
                            turn = ev
                        time.sleep(0.01)
            made.finish()
            if not esc:
                _hold_for_esc(made, name)
            return [made.result()]
        finally:
            gc.set_threshold(*old_gc)
            if old_term is not None:
                import termios
                termios.tcsetattr(sys.stdin.fileno(), termios.TCSADRAIN, old_term)
            sys.stdout.write("\x1b[?25h\n")
            sys.stdout.flush()

    def _play_keys_form(self, name, entry, made, spec):
        """a typed-command screen whose arrow keys (and W A S D) move at once and whose Space acts at once: a key hands its word to the program as a line (the shared modules do the move); Enter, or a letter that is no W A S D, begins a typed line; Esc ends the program."""
        title = "LIVE %s  [MR %s in space:root]" % (name, entry["space_z"])
        subtitle = spec["help"]
        keys, loud, view = spec["keys"], spec.get("loud", ()), spec["screen"]
        _enable_win_ansi()
        old_term = None
        if os.name != "nt":
            import termios, tty
            old_term = termios.tcgetattr(sys.stdin.fileno())
            tty.setcbreak(sys.stdin.fileno())
        log, buf, dirty, esc = [], None, True, False
        try:
            sys.stdout.write("\x1b[2J")
            for ln in spec.get("start", ()):
                made.line(ln)
            while not made.over():
                ev = _read_event()
                if ev is None:                    # no key waits: draw what changed (a burst of keys is read first, drawn once)
                    if dirty:
                        _draw_screen(title, subtitle, _peek_view(made, view), spec["empty"], log, None if buf is None else "%s> %s" % (name, buf), name)
                        dirty = False
                    time.sleep(0.02)
                    continue
                dirty = True
                if ev == "quit":
                    esc = True
                    break
                if buf is None:
                    word = None
                    if isinstance(ev, tuple):
                        c = ev[1]
                        if c == " ":
                            word = keys.get("space")
                        elif c in spec.get("chars", {}):          # a character that is a word of its own (the digits of an answer)
                            word = spec["chars"][c]
                        elif keys and c.lower() in WASD:          # a screen with no keys of its own (typed lines only) takes every letter as the start of a line
                            word = keys.get(WASD[c.lower()])
                        else:
                            buf = c
                    elif ev == "enter":
                        buf = ""
                    elif ev in ("up", "down", "left", "right"):
                        word = keys.get(ev)
                    if word:
                        ans = list(made.line(word))
                        log.extend(ans if word in loud else [a for a in ans if a.startswith("REFUSED:")])
                elif ev == "enter":
                    clean = " ".join(buf.split())
                    buf = None
                    if clean:
                        log.append("> " + clean)
                        log.extend(_live_line(made, clean))
                elif ev == "back":
                    buf = buf[:-1]
                elif isinstance(ev, tuple):
                    buf += ev[1]
            kept = _peek_view(made, view)            # [M2] the board as it stands now, read before the end ends its things
            if not kept and made.over():             # a natural end (won, lost): the program has ended itself, and the screen holds the board it ended on
                kept = made.peek(view, after_end=True)
            _end_program(made)
            _draw_screen(title, subtitle, kept, spec["empty"], log, None, name)
            if not esc:
                _hold_for_esc(made, name)
            return [made.result()]
        finally:
            if old_term is not None:
                import termios
                termios.tcsetattr(sys.stdin.fileno(), termios.TCSADRAIN, old_term)
            sys.stdout.write("\n")
            sys.stdout.flush()

    def _play_type_form(self, name, entry, made, spec):
        """the TYPE SCREEN of NR-G3 (a screen of the runner, layer 3; the keys are data of the spec, the program does the acts): spec['type'] names the words the keys hand over. Two ways: 'mark' (a key types itself at once as the line spec['type']['mark'] with the key in it; Space, Enter and Backspace are lines of their own) or 'begin' (a printable key BEGINS the line spec['type']['begin'] with the key in it, more keys follow it, Enter sends it, Backspace mends it). The arrows are the moves of spec['keys']; Tab begins a typed line for the other words; Esc ends; the log holds the refusals of the keys and the answers of a typed line."""
        title = "LIVE %s  [MR %s in space:root]" % (name, entry["space_z"])
        subtitle = spec["help"]
        keys, kind, view = spec["keys"], spec["type"], spec["screen"]
        _enable_win_ansi()
        old_term = None
        if os.name != "nt":
            import termios, tty
            old_term = termios.tcgetattr(sys.stdin.fileno())
            tty.setcbreak(sys.stdin.fileno())
        log, buf, is_line, dirty, esc = [], None, False, True, False
        def hand(word):
            ans = list(made.line(word))
            log.extend(a for a in ans if a.startswith("REFUSED:"))
        try:
            sys.stdout.write("\x1b[2J")
            for ln in spec.get("start", ()):
                made.line(ln)
            while not made.over():
                ev = _read_event()
                if ev is None:
                    if dirty:
                        _draw_screen(title, subtitle, _peek_view(made, view), spec["empty"], log, None if buf is None else "%s> %s" % (name, buf), name)
                        dirty = False
                    time.sleep(0.02)
                    continue
                dirty = True
                if ev == "quit":
                    esc = True
                    break
                if buf is None:
                    if isinstance(ev, tuple):
                        c = ev[1]
                        if "begin" in kind:
                            buf, is_line = kind["begin"].format(key=c), False
                        elif c == " ":
                            hand(kind["space"])
                        else:
                            hand(kind["mark"].format(key=c))
                    elif ev == "tab":
                        buf, is_line = "", True
                    elif ev == "enter" and "enter" in kind:
                        hand(kind["enter"])
                    elif ev == "back" and "back" in kind:
                        hand(kind["back"])
                    elif ev in ("up", "down", "left", "right") and keys.get(ev):
                        hand(keys[ev])
                elif ev == "enter":
                    clean = " ".join(buf.split())
                    buf = None
                    if clean:
                        log.append("> " + clean)
                        log.extend(_live_line(made, clean))
                elif ev == "back":
                    buf = buf[:-1]
                    if not is_line and "begin" in kind and not buf.startswith(kind["begin"].split("{")[0] + " "):
                        buf = None                       # the key that began the line is mended: no line stands
                elif isinstance(ev, tuple):
                    buf += ev[1]
            kept = _peek_view(made, view)
            _end_program(made)
            _draw_screen(title, subtitle, kept, spec["empty"], log, None, name)
            return [made.result()]
        finally:
            if old_term is not None:
                import termios
                termios.tcsetattr(sys.stdin.fileno(), termios.TCSADRAIN, old_term)
            sys.stdout.write("\n")
            sys.stdout.flush()

    def _play_form(self, name, entry, made, spec):
        title = "LIVE %s  [MR %s in space:root]" % (name, entry["space_z"])
        subtitle = spec["help"]
        if not sys.stdin.isatty():
            ans = list(made.line(entry["example"]))
            view_lines = _peek_view(made, spec["view"])
            made.finish()
            return ans + [ln for ln in view_lines if not ln.startswith("REFUSED:")] + [made.result()]

        _enable_win_ansi()
        sys.stdout.write("\x1b[2J")
        log = []
        typed, kept = "", []
        while not made.over():
            view_lines = _peek_view(made, spec["view"])
            _draw_screen(title, subtitle, view_lines, spec["empty"], log, None, name)
            typed = _read_line_with_esc("%s> " % name)
            if typed is None:
                kept = _peek_view(made, spec["view"])        # [M2] the board as it stands now, read before the end ends its things
                _end_program(made)
                break
            clean = " ".join(typed.split())
            if not clean:
                continue
            ans = _live_line(made, clean)
            log.append("> " + clean)
            log.extend(ans)
        view_lines = kept if typed is None else _peek_view(made, spec["view"])
        _draw_screen(title, subtitle, view_lines, spec["empty"], log, None, name)
        made.finish()
        return [made.result()]

    def _open_live(self, name, entry, spec, speed_ms=None):
        if spec is None:
            return ["run %s: no live screen spec; use: run %s %s" % (name, name, entry["example"])]
        interval = spec.get("ms", 300) / 1000.0
        if speed_ms is not None:
            if not speed_ms.isdigit() or int(speed_ms) < 50:
                return ["run %s: speed must be milliseconds >= 50 (e.g. run %s 300)" % (name, name)]
            interval = int(speed_ms) / 1000.0
        made = self._make_mr_program(name, entry)
        if spec["mode"] == "tick":
            return self._play_tick(name, entry, made, spec, interval)
        if spec.get("type") and sys.stdin.isatty():
            return self._play_type_form(name, entry, made, spec)
        if "keys" in spec and sys.stdin.isatty():
            return self._play_keys_form(name, entry, made, spec)
        return self._play_form(name, entry, made, spec)
