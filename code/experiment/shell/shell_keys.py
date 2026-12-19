#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a part of the small shell over a kept copy: the reader of key events on fd 0 (the stick's input), with the echo, the erase and the step of a long answer; it names no word and writes nothing but the screen's bytes.
# NON-GOAL: no offensive capability. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""shell_keys.py - THE SHELL's READER OF KEYS (design/83 [L50] S2, O47; AWIG-SH1 S2). The file declares its words last: PART (its class), ORDER, WORDS (none).
With the flag --keys among main's argv the shell reads its lines from 4-byte key events on fd 0 instead of from text: the code as two bytes little-endian, the value as one byte (0 up, 1 down, 2 repeat), the marker as one byte (0x4B a key, 0x52 the ready form, which makes no character; any other marker makes nothing).
THE FIRST PROMPT WAITS FOR THE ROAD: the key road's ready form (0x52, written once when the road is open, before any key) is the note that the road is open; the box runs only while the shell reads fd 0, and a key typed before the road is open is lost upstream. So no prompt of any kind (the count line and the text of 'more', or the '> ' of a line) is drawn before the ready form has been read; the text of the first screen before it may stand; a key that comes before it is kept and taken after it; where the input ends with no ready form the sitting ends as at the end of input, drawing no prompt.
THE LAYOUT is the US one in this cut; its codes are the defines of linux/input-event-codes.h. A press of a printing key makes its character (a letter is shifted where exactly one of shift and caps lock stands, any other key where shift stands); Enter ends the line; the erase takes the last character off; a repeat (value 2) makes nothing, so a key pressed once is drawn once; a release moves shift only; every other key makes nothing and writes nothing.
The echo: the prompt before each line, each character after it. The screen mirror of the body draws no backspace, so the erase redraws the line after a carriage return. A line with no Enter at the end of input is not asked.
THE STEP: an answer (and the first screen) longer than the screen keeps is printed in steps; after each step one answer line of the code with the count of the lines left, then the text of 'more', then a wait for a key: Enter for the next lines, q to end the answer.
The sitting is called from main with its clock, its decider call and the error stream's writer, so this file imports os and sys only. The class holds the one name keys_read; every other name is the module's own."""
import os
import sys

sys.dont_write_bytecode = True

# THE EVENT (planning/exec/AWIG-SH1-P5K-...-V3.md design (1)): four bytes; a read of fd 0 is a multiple of four bytes (the buffer of the road holds 64 events)
EVENT_BYTES = 4
READ_EVENTS = 64
MARK_KEY, MARK_READY = 0x4B, 0x52
UP, DOWN, REPEAT = 0, 1, 2

# THE TABLE, THE US LAYOUT: each printing key by its KEY_ name in linux/input-event-codes.h, its code, its character and its shifted character (None: the key makes its own character shifted too)
PRINTING = (("KEY_1", 2, "1", "!"), ("KEY_2", 3, "2", "@"), ("KEY_3", 4, "3", "#"), ("KEY_4", 5, "4", "$"), ("KEY_5", 6, "5", "%"),
            ("KEY_6", 7, "6", "^"), ("KEY_7", 8, "7", "&"), ("KEY_8", 9, "8", "*"), ("KEY_9", 10, "9", "("), ("KEY_0", 11, "0", ")"),
            ("KEY_MINUS", 12, "-", "_"), ("KEY_EQUAL", 13, "=", "+"),
            ("KEY_Q", 16, "q", "Q"), ("KEY_W", 17, "w", "W"), ("KEY_E", 18, "e", "E"), ("KEY_R", 19, "r", "R"), ("KEY_T", 20, "t", "T"),
            ("KEY_Y", 21, "y", "Y"), ("KEY_U", 22, "u", "U"), ("KEY_I", 23, "i", "I"), ("KEY_O", 24, "o", "O"), ("KEY_P", 25, "p", "P"),
            ("KEY_LEFTBRACE", 26, "[", "{"), ("KEY_RIGHTBRACE", 27, "]", "}"),
            ("KEY_A", 30, "a", "A"), ("KEY_S", 31, "s", "S"), ("KEY_D", 32, "d", "D"), ("KEY_F", 33, "f", "F"), ("KEY_G", 34, "g", "G"),
            ("KEY_H", 35, "h", "H"), ("KEY_J", 36, "j", "J"), ("KEY_K", 37, "k", "K"), ("KEY_L", 38, "l", "L"),
            ("KEY_SEMICOLON", 39, ";", ":"), ("KEY_APOSTROPHE", 40, "'", "\""), ("KEY_GRAVE", 41, "`", "~"), ("KEY_BACKSLASH", 43, "\\", "|"),
            ("KEY_Z", 44, "z", "Z"), ("KEY_X", 45, "x", "X"), ("KEY_C", 46, "c", "C"), ("KEY_V", 47, "v", "V"), ("KEY_B", 48, "b", "B"),
            ("KEY_N", 49, "n", "N"), ("KEY_M", 50, "m", "M"), ("KEY_COMMA", 51, ",", "<"), ("KEY_DOT", 52, ".", ">"), ("KEY_SLASH", 53, "/", "?"),
            ("KEY_SPACE", 57, " ", None))
CONTROLS = (("KEY_BACKSPACE", 14), ("KEY_ENTER", 28), ("KEY_LEFTSHIFT", 42), ("KEY_RIGHTSHIFT", 54), ("KEY_CAPSLOCK", 58))
CODE = dict([(name, code) for name, code, _p, _s in PRINTING] + list(CONTROLS))
BY_CODE = dict((code, (plain, shifted)) for _n, code, plain, shifted in PRINTING)
SHIFTS = (CODE["KEY_LEFTSHIFT"], CODE["KEY_RIGHTSHIFT"])

# THE SCREEN, THE SMALLEST THE BODY DRAWS (A0-step.txt): the body serves the program no fact of its screen (src/awigos/body/diskcheck.c:1478-1496), so the step is cut for 80 columns by 25 rows, the lab's text shape (tests/test_c9_p2b_boot_on_the_screen.py:1088, :1096); a screen fact served later replaces these two figures
SCREEN_ROWS, SCREEN_COLUMNS = 25, 80
KEPT_ROWS = SCREEN_ROWS - (SCREEN_ROWS // 2 or 1)          # the rows kept after the body's jump (src/awigos/body/console.c:262): the budget of one step
TAB_STOP = 8                                               # the mirror pads a tab to a multiple of 8 (src/awigos/body/console.c:282-284)
TAIL_ROWS = 2                                              # after the last step: the time line's row and the next prompt's row

PROMPT = "> "
COUNT_LINE = "  more:     %d"                              # an answer line of the code: a label and the count of the lines left (the form of experiment/shell/shell_tell.py TELL_MORE)
CHAR, ENTER, ERASE = "char", "enter", "erase"
NEXT, QUIT, FINISHED, CLOSED = "next", "quit", "finished", "closed"


def screen_rows(text, columns=SCREEN_COLUMNS):
    """-> the screen rows that one answer line takes on the mirror: only the bytes 0x20 to 0x7E are drawn, a tab pads to the next multiple of 8, a drawn byte past the last column starts a new row (src/awigos/body/console.c:275-287), a line end inside the line starts one."""
    total = 0
    for piece in text.split("\n"):
        rows, col = 1, 0
        for b in piece.encode("utf-8"):
            if b == 9:
                while True:
                    if col >= columns:
                        rows, col = rows + 1, 0
                    col += 1
                    if col % TAB_STOP == 0 or col >= columns:
                        break
            elif 0x20 <= b <= 0x7E:
                if col >= columns:
                    rows, col = rows + 1, 0
                col += 1
        total += rows
    return total


class Counted(object):
    """the error stream while one line is answered: it passes every write on and counts the screen rows of the lines written, so that the step leaves their rows to them."""

    def __init__(self, inner):
        self.inner, self.drawn, self.tail = inner, 0, ""

    def write(self, text):
        self.tail += text
        *whole, self.tail = self.tail.split("\n")
        self.drawn += sum(screen_rows(piece) for piece in whole)
        return self.inner.write(text)

    def __getattr__(self, name):
        return getattr(self.inner, name)


class Events(object):
    """the key events of one input: whole events out of reads of fd (a pipe may split four bytes, so a part event is kept until the rest comes); only a marker of 0x4B makes a key, and a ready form (0x52) is noted as `opened`; any other marker makes nothing; 0 bytes is the end of input, and a part event at the end is dropped."""

    def __init__(self, fd):
        self.fd, self.held, self.queue, self.ended, self.opened = fd, b"", [], False, False

    def fill(self):
        """one read of fd, the ordinary output flushed before it: the whole events of it are queued (a key) or noted (the ready form); 0 bytes is the end of input."""
        sys.stdout.flush()
        data = os.read(self.fd, EVENT_BYTES * READ_EVENTS)
        if not data:
            self.ended = True
            return
        self.held += data
        whole = len(self.held) - len(self.held) % EVENT_BYTES
        for at in range(0, whole, EVENT_BYTES):
            ev = self.held[at:at + EVENT_BYTES]
            if ev[3] == MARK_KEY:
                self.queue.append((ev[0] | (ev[1] << 8), ev[2]))
            elif ev[3] == MARK_READY:
                self.opened = True
        self.held = self.held[whole:]

    def await_ready(self):
        """-> True once the ready form has been read (reading fd until it comes; a key read on the way stays queued), False at the end of input with no ready form."""
        while not self.opened:
            if self.ended:
                return False
            self.fill()
        return True

    def next(self):
        """-> (code, value) of the next key event, or None at the end of input. The ordinary output is flushed before each read."""
        while not self.queue:
            if self.ended:
                return None
            self.fill()
        return self.queue.pop(0)


class Board(object):
    """the keyboard's state: the shift keys that stand and the caps lock; each event gives what it makes."""

    def __init__(self):
        self.shift, self.caps = set(), False

    def feed(self, code, value):
        """-> (CHAR, the character) for a press of a printing key; (ENTER, None) and (ERASE, None) for a press of those keys; (None, None) for a repeat, for a release and for every other key. A shift key stands from its press to its release; caps lock turns at its press only."""
        if code in SHIFTS:
            (self.shift.add if value in (DOWN, REPEAT) else self.shift.discard)(code)
            return None, None
        if code == CODE["KEY_CAPSLOCK"]:
            self.caps = (not self.caps) if value == DOWN else self.caps
            return None, None
        if value != DOWN:                                  # the one gate: only a press makes a character, an Enter or an erase; a repeat makes nothing
            return None, None
        if code == CODE["KEY_ENTER"]:
            return ENTER, None
        if code == CODE["KEY_BACKSPACE"]:
            return ERASE, None
        if code in BY_CODE:
            plain, shifted = BY_CODE[code]
            lean = bool(self.shift) != self.caps if plain.isalpha() else bool(self.shift)
            return CHAR, (shifted if lean and shifted is not None else plain)
        return None, None


class Sitting(object):
    """one sitting of the shell over key events: the prompt, the echo, the erase, the step; the shell's own answer is asked of `handled`, the error stream is written by `on_error_stream` only."""

    def __init__(self, sh, fd=0, handled=None, on_error_stream=None, clock=None, started=0.0):
        self.sh, self.events, self.board = sh, Events(fd), Board()
        self.handled, self.on_error_stream, self.clock, self.started = handled, on_error_stream, clock, started
        self.road = None                                   # None until the first prompt asks; then True (the ready form came) or False (the input ended with none)

    def put(self, text):
        sys.stdout.write(text)

    def road_stands(self):
        """-> True where the key road's ready form has reached the shell. The first prompt asks and the shell reads fd 0 until it has (one time only: put_steps serves every answer); every later ask answers from the note. False: the input ended with no ready form, and no prompt is drawn."""
        if self.road is None:
            self.road = self.events.await_ready()
        return self.road

    def read_line(self):
        """-> the typed line, or None at the end of input (a line with no Enter at the end is not asked), and also None where the input ended with no ready form (no prompt stands before the road's ready form). The prompt is written first; each character after it; Enter writes the line end; the erase redraws the line after a carriage return (the mirror draws no backspace) and on an empty line writes nothing."""
        if not self.road_stands():
            return None
        self.put(PROMPT)
        typed = ""
        while True:
            ev = self.events.next()
            if ev is None:
                return None
            kind, char = self.board.feed(*ev)
            if kind == CHAR:
                typed += char
                self.put(char)
            elif kind == ENTER:
                self.put("\n")
                return typed
            elif kind == ERASE and typed:
                typed = typed[:-1]
                self.put("\r" + PROMPT + typed + " " + "\r" + PROMPT + typed)

    def wait(self):
        """-> NEXT at a press of Enter, QUIT at a press of q, CLOSED at the end of input; every other key makes nothing (a shift key and caps lock keep their state); nothing is echoed."""
        while True:
            ev = self.events.next()
            if ev is None:
                return CLOSED
            code, value = ev
            self.board.feed(code, value)
            if value == DOWN and code == CODE["KEY_ENTER"]:
                return NEXT
            if value == DOWN and code == CODE["KEY_Q"]:
                return QUIT

    def step_size(self, left, budget, wait_rows):
        """-> how many of the lines in `left` one step takes: all of them when their rows leave room for the rows after the last step, else lines while their rows and the wait's rows stay within the budget, and at least one."""
        rows = [screen_rows(line) for line in left]
        if sum(rows) <= budget - TAIL_ROWS:
            return len(left)
        taken, used = 0, 0
        for r in rows:
            if taken and used + r > budget - wait_rows:
                break
            taken, used = taken + 1, used + r
        return taken

    def put_steps(self, lines, used=0):
        """print the lines in steps; `used` is the rows that stay above the first step (the prompt's row and the error stream's lines of the answer). After a step that leaves lines: the count line, the text of 'more', the wait; the first of them asks road_stands, so the count line of the first screen stands only after the road's ready form (CLOSED where the input ended with none). -> FINISHED, QUIT or CLOSED."""
        left, budget = list(lines), KEPT_ROWS - used
        more = self.sh.texts_of("more")
        while left:
            wait_rows = screen_rows(COUNT_LINE % len(left)) + sum(screen_rows(t) for t in more)
            taken = self.step_size(left, budget, wait_rows)
            for line in left[:taken]:
                self.put(line + "\n")
            left = left[taken:]
            if not left:
                return FINISHED
            if not self.road_stands():
                return CLOSED
            for line in [COUNT_LINE % len(left)] + more:
                self.put(line + "\n")
            got = self.wait()
            if got != NEXT:
                return got
            budget = KEPT_ROWS
        return FINISHED

    def run(self):
        """the sitting: the first screen in steps, the start's time line, then each typed line asked of `handled`, its answer in steps, its time line after the last step; the end of input or the word end ends it. -> 0"""
        self.sh.keys_read = True
        if self.put_steps(self.sh.first_screen()) == CLOSED:
            return 0
        self.on_error_stream("started in %.1f s" % (self.clock() - self.started))
        while True:
            typed = self.read_line()
            if typed is None:
                return 0
            line = typed.strip()
            if not line:
                continue
            began, counted, real = self.clock(), None, sys.stderr
            sys.stderr = counted = Counted(real)
            try:
                answer = self.handled(self.sh, line)
            finally:
                sys.stderr = real
            took = self.clock() - began
            got = self.put_steps(answer, 1 + counted.drawn)
            if got == CLOSED:
                return 0
            self.on_error_stream("time: %.3f s" % took)
            if self.sh.ended:
                return 0


def sit(sh, fd=0, handled=None, on_error_stream=None, clock=None, started=0.0):
    """main's keys road: the sitting over the key events of fd (0 on the stick); its clock, its decider call and the error stream's writer are main's, passed in."""
    return Sitting(sh, fd, handled, on_error_stream, clock, started).run()


class ShellKeys(object):
    keys_read = False                                  # the sitting sets it True on the shell: the answer of about says the layout only where keys are read


PART = ShellKeys
ORDER = 260
WORDS = []
