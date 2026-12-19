# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-fixture · OS-architecture vocabulary (a program that reads its ordinary standard input to the end of
# input, with one floating-point value computed before and after the read, and one timed wait on the scheduler's tick). It is the ONE PROGRAM of AWIG-SH1 P5T's boots: the stick's
# own run mode runs it as a module named in /rec/runmod, so it is the real python3.12 and never a stand-in. NON-GOAL: no offensive capability. Validate by reading and by running it.
"""AWIG-SH1 P5T's program (planning/exec/AWIG-SH1-P5T-THE-BOX-AND-THE-ONE-PROGRAM-IN-TURNS-ON-THE-ONE-CPU-V5.md, THE DESIGN (2)).

CLASS A computes 2.0/3.0, reads fd 0 by os.read to the end of input, computes it again, waits 0.05 s on the scheduler's tick (the line says the wait ended), and prints ONE line with its reads, its bytes and the repr of both values.
CLASS B never reads and prints one fixed line. The line carries no time mark: two runs of the same class print the same bytes.

The module is named by /rec/runmod as `tests.fixtures.sh1_p5t_turns.turns_program.ProgramA` (or `.ProgramB`): the ledger script puts /rec on sys.path, so `tests` and `tests.fixtures` resolve
as namespace packages over the served tree, as `tests.test_ep28e_w3` does for the module that imports it.
"""
import os
import time
import unittest

LINE_A = "P5T-PROGRAM-A reads=%d bytes=%d first=%s second=%s equal=%s slept=%s"
LINE_B = "P5T-PROGRAM-B fixed line, no read of fd 0"


def run_a(fd=0):
    """the whole of class A over a descriptor: (reads, bytes, first, second, slept); the line is made by the caller."""
    first = 2.0 / 3.0
    reads = 0
    total = 0
    while True:
        chunk = os.read(fd, 4096)
        reads += 1
        if not chunk:
            break
        total += len(chunk)
    second = 2.0 / 3.0
    time.sleep(0.05)        # a timed wait on the scheduler's tick: it must END (the body's monotonic clock is not asked: a boot of the stick showed it does not follow a sleep, with no guest at all)
    slept = True
    return reads, total, first, second, slept


class ProgramA(unittest.TestCase):
    def test_reads_fd0_to_the_end_of_input_and_computes_again(self):
        reads, total, first, second, slept = run_a(0)
        print(LINE_A % (reads, total, repr(first), repr(second), first == second, slept), flush=True)
        self.assertEqual(first, second)
        self.assertTrue(slept)


class ProgramB(unittest.TestCase):
    def test_never_reads_fd0(self):
        print(LINE_B, flush=True)


# ═══════════ CLASS K (AWIG-SH1 P5K; the keys' road, part C): the program that reads the keys ═══════════
# It reads the served file /rec/runmod ONCE before its first read of fd 0 (so a read of fd 0 that gave bytes of a served file would show), then reads fd 0 by os.read: whole four-byte events (the code as two bytes
# little-endian, the value as one byte, the marker 0x4B; the ready form is code 0, value 0, the marker 0x52). It prints ONE FIRST LINE when the ready form is its first event (the sender's cue), and at the end of
# input or after N key events ONE LAST LINE with the count, the last code and value, the reads and the number of bad events (a marker that is neither 0x4B nor 0x52, a first event that is not the ready form, a
# partial event). The shell's own reader of keys and its code-to-letter table are S2's, never this file's.
LINE_K_READY = "P5K-PROGRAM-K ready"
LINE_K_END = "P5K-PROGRAM-K events=%d last=0x%04x/%d bad=%d reads=%d runmod=%s jumps=%d"
KEY_MARK = 0x4B
READY_MARK = 0x52


def run_k(n, fd=0, runmod="/rec/runmod", say=None, progress=None, keyed=None, releases=None):
    """the whole of class K over a descriptor: (events, last code, last value, bad, reads, runmod read, jumps); `say` is called with the first line when the ready form is the first event; `progress` with a line for every 100 key events (the program's own line: a boot that ends by its ceiling shows how far it read); `keyed` (AWIG-SH1 P5KM, default None: nothing is printed) with the line "K <n>" after each key event whose value is 0, a key's release, n the releases so far, and then the line "KC <n> <code>" (AWIG-SH1 K6), the release's code in decimal. It reads until the ready form and N key events have come (N = 0: until the ready form); with `releases` (AWIG-SH1 K3 M16) it reads until the ready form and that many releases have come, however many events that is: every event taken is still counted, and (with `keyed`) an event beyond two a key (a repeat, value 2; a press with a key already down; a release with none) is named by the line "KE <place> <code> <value>", place the count of events taken with it. A jump is a key event whose code is not the one after the last key event's."""
    try:
        with open(runmod, "rb") as f:
            rm_read = len(f.read()) > 0
    except OSError:
        rm_read = False
    events = bad = reads = jumps = 0
    ups = 0
    down = False
    last = (0, 0)
    seen = False
    ready = False
    buf = b""
    while (events < n if releases is None else ups < releases) or not ready:
        chunk = os.read(fd, 4096)
        reads += 1
        if not chunk:
            break
        buf += chunk
        while len(buf) >= 4 and ((events < n if releases is None else ups < releases) or not ready):
            code, value, marker = buf[0] | (buf[1] << 8), buf[2], buf[3]
            buf = buf[4:]
            if marker == READY_MARK:
                if ready or code != 0 or value != 0:
                    bad += 1
                else:
                    ready = True
                    if say is not None:
                        say(LINE_K_READY)
            elif marker == KEY_MARK and ready:
                events += 1
                if progress is not None and events % 100 == 0:
                    progress("P5K-PROGRAM-K progress events=%d" % events)
                if value == 0:
                    ups += 1
                    if keyed is not None:
                        keyed("K %d" % ups)
                        keyed("KC %d %d" % (ups, code))
                if keyed is not None and (down if value == 1 else (not down if value == 0 else True)):
                    keyed("KE %d %d %d" % (events, code, value))
                if value == 1:
                    down = True
                elif value == 0:
                    down = False
                if seen and code != last[0] + 1:
                    jumps += 1
                seen = True
                last = (code, value)
            else:
                bad += 1
    if buf and len(buf) < 4:
        bad += 1
    return events, last[0], last[1], bad, reads, rm_read, jumps


def _say(line):
    print(line, flush=True)


class _ProgramK(unittest.TestCase):
    N = 6
    RELEASES = None  # a count: the class ends after that many releases, not after N events (the measure class only)
    KEYED = False    # True: the line "K <n>" after each key's release (the measure class only)

    def test_reads_the_keys_from_fd0_and_prints_its_first_and_last_lines(self):
        events, code, value, bad, reads, rm_read, jumps = run_k(self.N, 0, say=_say, progress=_say, keyed=_say if self.KEYED else None, releases=self.RELEASES)
        print(LINE_K_END % (events, code, value, bad, reads, rm_read, jumps), flush=True)
        self.assertEqual(bad, 0)
        self.assertTrue(rm_read)


class ProgramK0(_ProgramK):
    N = 0            # the control: it reads until the ready form and ends (the same cell, no key sent)


class ProgramK6(_ProgramK):
    N = 6            # a, s, Enter: down and up of each


class ProgramK64(_ProgramK):
    N = 64           # the burst plant: 64 forms put in the buffer and read in order


class ProgramK200(_ProgramK):
    N = 200          # 100 keys, down and up of each


class ProgramK2000(_ProgramK):
    N = 2000         # 1,000 keys, down and up of each


class ProgramK200M(_ProgramK):
    N = 200          # 100 keys, down and up of each, with the line "K <n>" after each release (AWIG-SH1 P5KM: the waiting sender's cue; no clock is read)
    KEYED = True
    RELEASES = N // 2    # the class ends after its 100th release (its 'K 100' line), not after its 200th event (AWIG-SH1 K3 M16)
