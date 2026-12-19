# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary (a repository test that takes a GIVEN disk image, reads each third party's version out of a copy in the lab guest, boots a byte-equal copy there while typing the lines of one data file at the shell, and judges the hash of the copy, the echoes, the prompts, the act ALLOWED and stored, its second try REFUSED, the hash answer read against the tree at the image's own commit, and the end). NON-GOAL: no offensive capability. It writes no file of the tree and runs no boot unless an image is named. Validated by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SH1-K23 - THE RELEASE's LAB READS OF A GIVEN IMAGE, AS ONE TEST THAT JUDGES (planning/exec/AWIG-SH1-K23-THE-RELEASES-LAB-READS-OF-A-GIVEN-IMAGE-AS-ONE-TEST-THAT-JUDGES-V3.md).

THE ONE CLAIM: the release's two lab reads of a given image run as one repository test that judges.

  OPT-IN        the environment names the image (RELEASE_IMAGE) and its expected sha256 (RELEASE_IMAGE_SHA256); the module skips with ONE line of reason where no image is named, the
                file is absent, its sha256 differs, the guest does not answer or the two host locks are not held (the way tests/test_c9_p3r_the_second_stick.py skips).
  THE VERSIONS  a copy of the image is read in the guest by tools/release/guest_inspect.py (no typed path, hash, commit or kernel name); the stamp of the image's own tree module is read
                on the host by the reading of the tree module of tests/test_awigos_sh1_s3a_the_sticks_tree_of_the_shell_and_its_stamp.py, over src/awigos/body/mkdisk.py's constants.
  THE BOOT      a byte-equal copy is booted by the shell test's _boot_stick with a sender of this module's own (SW6-T3's helpers, then a main on the kit's pattern), which types each line of
                tests/release_lab_reads_lines.txt; the sender is set for that one boot and put back.
  THE JUDGEMENT the copy's sha256 equal before and after; each typed line's echo in order, with the prompt after it; no Traceback and no line that starts EXC; a line that writes rows has its
                'stored:' line read back equal; the tested act ALLOWED and stored, its second try REFUSED; the answer of the hash line equal to the sha256 over the first n lines of the copy
                file at the image's own commit (n taken from the data file); the end line after 'end'. Each failed judgement is a red with the line quoted.
  THE EVIDENCE  with RELEASE_EVID named, the run keeps the image's name and sha256, the versions, the boot's whole serial and the cut answers in that folder."""
import base64
import hashlib
import importlib
import os
import re
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
for _p in (os.path.join(ROOT, "src"), HERE):
    if _p not in sys.path:
        sys.path.append(_p)

LINES_FILE = os.path.join(HERE, "release_lab_reads_lines.txt")
INSPECT_FILE = os.path.join(ROOT, "tools", "release", "guest_inspect.py")
COPY_FILE = "experiment/shell/copy/candidate-founding.lines"          # the copy's file in the tree at the image's commit (experiment/shell/shell.py names the folder)
EVID = os.environ.get("RELEASE_EVID")
WAIT_S = 2400                                                          # the boot's own ceiling: a long answer pages by Enter, and the boot ends on its own marker
GUEST_DIR = "k23"
HANDOVER = "FLOOR3C-HANDOVER:"
STORED = re.compile(r"^  stored: .*read back equal$")


def _mod(name):
    return importlib.import_module(name)


def _sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def keep(name, text):
    """the run's evidence: one file in the folder that RELEASE_EVID names, when it names one."""
    if not EVID:
        return
    os.makedirs(EVID, exist_ok=True)
    with open(os.path.join(EVID, name), "w", encoding="utf-8") as fh:
        fh.write(text)


def typed_lines():
    with open(LINES_FILE, encoding="utf-8") as fh:
        return [ln for ln in fh.read().split("\n") if ln != ""]


def the_act(lines):
    """-> the tested act: the first typed line that is a CREATE-OP with names and no '?' (its second try is the next equal line)."""
    for ln in lines:
        if ln.startswith("CREATE-OP ") and not ln.endswith("?"):
            return ln
    return None


def hash_n(lines):
    """-> (the index of the hash line, its n): the first typed line 'hash N'."""
    for i, ln in enumerate(lines):
        m = re.fullmatch(r"hash (\d+)", ln)
        if m:
            return i, int(m.group(1))
    return None, None


def skip_reason(env, guest=True):
    """-> None when the image is named, present and the one named, and (guest=True) the guest answers and both host locks are held; else the ONE line of reason."""
    img = env.get("RELEASE_IMAGE", "")
    want = env.get("RELEASE_IMAGE_SHA256", "").strip().lower()
    if not img:
        return "SKIP RELEASE-LAB: RELEASE_IMAGE names no image"
    if not os.path.isfile(img):
        return "SKIP RELEASE-LAB: RELEASE_IMAGE is not a file"
    if not want:
        return "SKIP RELEASE-LAB: RELEASE_IMAGE_SHA256 names no hash"
    if _sha256_file(img) != want:
        return "SKIP RELEASE-LAB: the sha256 of RELEASE_IMAGE differs from RELEASE_IMAGE_SHA256"
    if not guest:
        return None
    p2a, p3n = _mod("test_c9_p2a_machine_shapes"), _mod("test_c9_p3n_the_stick_matrix")
    if os.environ.get("AWIGOS_GUEST_BLOCKED") or not p2a._guest_reachable():
        return "SKIP RELEASE-LAB: needs the lab guest over SSH -p 2222"
    if not p3n.locks_held():
        return "SKIP RELEASE-LAB: not run under both host locks (tools/test/run.py --guest takes them)"
    return None


# ---------------------------------------------------------------------------------------------------------------------------------- the judgement (pure: a serial and the typed lines)
def cut_answers(serial, lines):
    """-> (the answer block of each typed line, problems): the serial text from each typed line's echo '> <line>' up to the next typed line's echo; the last block stops at SITTING-HELD:."""
    ls = serial.replace("\r", "").split("\n")
    h = [i for i, ln in enumerate(ls) if ln.startswith(HANDOVER)]
    if len(h) != 1:
        return None, ["no single %s line in the serial (found %d)" % (HANDOVER, len(h))]
    body = ls[h[0] + 1:]
    at, prev, problems = [], 0, []
    for ln in lines:
        j = next((i for i in range(prev, len(body)) if body[i] == "> " + ln), None)
        if j is None:
            problems.append("the echo '> %s' is not in the serial after the echo before it (the sender stopped, or the order broke)" % ln)
            at.append(None)
            continue
        at.append(j)
        prev = j + 1
    blocks = []
    for n, j in enumerate(at):
        if j is None:
            blocks.append(None)
            continue
        nxt = next((at[m] for m in range(n + 1, len(at)) if at[m] is not None), None)
        end = nxt if nxt is not None else len(body)
        if nxt is None:
            held = [i for i in range(j, len(body)) if body[i].startswith("SITTING-HELD:")]
            end = held[0] if held else len(body)
        blocks.append(body[j + 1:end])
    return blocks, problems


def judge(serial, lines, want_hash):
    """-> the problems of one boot's serial, each with the line quoted; [] when every judgement of the design holds."""
    blocks, problems = cut_answers(serial, lines)
    if blocks is None:
        return problems
    act, (hi, hn) = the_act(lines), hash_n(lines)
    seen_act = 0
    for n, ln in enumerate(lines):
        b = blocks[n]
        if b is None:
            continue
        for x in b:
            if x.startswith("Traceback") or "Traceback (most recent call last)" in x:
                problems.append("a Traceback after '%s': %r" % (ln, x))
        wrote = [x for x in b if x.startswith("  wrote:")]
        stored = [x for x in b if x.startswith("  stored:")]
        if wrote and not stored:
            problems.append("'%s' wrote rows and shows no 'stored:' line" % ln)
        for x in stored:
            if not STORED.match(x):
                problems.append("'%s': the stored line is not 'read back equal': %r" % (ln, x))
        if ln == act:
            seen_act += 1
            first = b[0] if b else ""
            if seen_act == 1 and not (first == "ALLOWED" and wrote and stored):
                problems.append("the tested act's first answer is not ALLOWED with its stored line: %r" % first)
            if seen_act == 2 and first != "REFUSED":
                problems.append("the tested act's second answer is not REFUSED: %r" % first)
        if n == hi:
            if "the hash of the rows 1 to %d: %s" % (hn, want_hash) not in b:
                problems.append("the answer of '%s' is not 'the hash of the rows 1 to %d: %s'; the answer was %r" % (ln, hn, want_hash, [x for x in b if x.startswith("the hash")]))
        if ln == lines[-1] and ln == "end" and "The rows of this sitting end now." not in b:
            problems.append("the end line 'The rows of this sitting end now.' is not after 'end': %r" % b[:3])
    if seen_act < 2:
        problems.append("the tested act was typed %d times in the serial, not twice" % seen_act)
    for x in serial.replace("\r", "").split("\n"):
        if x.startswith("EXC"):
            problems.append("a line that starts EXC: %r" % x)
    return problems


def _copy_bytes(commit):
    """(BUILD 1B-2) -> the copy file's bytes at COMMIT: from the tree where the commit still held the copy (an image of an earlier commit: git history keeps it), else from the made copy of the commit's seed in the one place (the tree keeps none)."""
    if subprocess.run(["git", "cat-file", "-e", "%s:%s" % (commit, COPY_FILE)], cwd=ROOT, capture_output=True).returncode == 0:
        return _mod("era_pin").blob_at(commit, COPY_FILE)          # the estate's one home for a path as it stood at a commit (tests/era_pin.py)
    sys.path.insert(0, ROOT)
    try:
        from tools.probe import stick_copy
    finally:
        sys.path.remove(ROOT)
    with open(os.path.join(stick_copy.find(commit), "carry", COPY_FILE), "rb") as fh:
        return fh.read()


def expected_hash(commit, n):
    """-> the sha256 over the first n lines (str.splitlines(True)) of the copy file at COMMIT, as the shell hashes its rows 1 to n; an n above the copy's row count is refused."""
    rows = _copy_bytes(commit).decode("utf-8").splitlines(True)
    if n > len(rows):
        raise AssertionError("n %d is above the copy's row count %d at the image's commit" % (n, len(rows)))
    return hashlib.sha256("".join(rows[:n]).encode("utf-8")).hexdigest()


def stamp_of(probetree_bytes):
    """-> the commit in the STICK-STAMP entry of the image's tree module, read as the shell test's tree module is, checked as 40 hex."""
    s3a = _mod("test_awigos_sh1_s3a_the_sticks_tree_of_the_shell_and_its_stamp")
    entries, _order, _rlen = s3a.parse_module(probetree_bytes)
    blob = entries[s3a.STAMP]
    text = blob.decode("ascii")
    if not (text.endswith("\n") and re.fullmatch(r"[0-9a-f]{%d}" % (20 * 2), text[:-1])):
        raise AssertionError("the stamp is not 40 hex and one line end: %r" % blob)
    return text[:-1]


def version_problems(raw):
    """-> the problems of the guest read: it ended, it read versions, none an error, no file of the guest unequal, the drivers' vermagic names the kernel's own name."""
    out = []
    if "GUEST-INSPECT-END" not in raw:
        out.append("the guest read did not end (no GUEST-INSPECT-END)")
    facts = [ln[3:].split(" | ") for ln in raw.split("\n") if ln.startswith("V| ")]
    if not facts:
        out.append("the guest read printed no version line")
    for f in facts:
        if len(f) < 2 or "ERROR" in f[1] or "NOT EQUAL" in f[1] or "package ? ?" in f[1]:
            out.append("a version line is an error, an unequal file or a file with no owner named: %r" % f)
    kern = [f for f in facts if f[0].startswith("Linux kernel")]
    if len(kern) != 1:
        out.append("the read names %d kernels, not one" % len(kern))
    else:
        kname = kern[0][1].split(" ")[0]
        for f in facts:
            if f[0].startswith("Linux driver") and "vermagic " + kname not in f[1]:
                out.append("the driver %r does not name the kernel %r in its vermagic" % (f[0], kname))
    return out, facts


def the_answers_file(blocks, lines, sha):
    res = ["# BOOT ANSWERS of the byte-equal copy of the image (sha256 %s), typed in this order:" % sha, "# " + " | ".join(lines),
           "# each answer is the serial text from the typed line's echo up to the next typed line's echo, verbatim", ""]
    for n, ln in enumerate(lines):
        res.append("=== TYPED LINE %d: %s ===" % (n + 1, ln))
        res.append("> " + ln)
        res += (blocks[n] if blocks[n] is not None else ["(the echo is not in the serial)"]) + [""]
    return "\n".join(res) + "\n"


# ---------------------------------------------------------------------------------------------------------------------------------- the sender
SENDER_MAIN = r'''
NAMES.update({".": "dot", "/": "slash", "@": "shift-2", "?": "shift-slash"})
LINES = @@LINES@@
sock_path, ser, limit = sys.argv[1], sys.argv[2], float(sys.argv[3])
STALL = 30.0
PAUSE = 2.2
SETTLE = 0.5
s = socket.socket(socket.AF_UNIX)
s.connect(sock_path)
time.sleep(0.3)
s.recv(4096)
s.settimeout(0.05)
t0 = time.time()
marks, sent, last_send, echoed = {}, [], [0.0], [False]


def mark(name):
    if name not in marks:
        marks[name] = round(time.time() - t0, 1)


def text():
    try:
        return open(ser, errors="replace").read().replace("\r", "")
    except Exception:
        return ""


def after_handover(t):
    i = t.find("FLOOR3C-HANDOVER:")
    if i < 0:
        return None
    j = t.find("\n", i)
    return t[j + 1:] if j >= 0 else ""


def press(k):
    s.send(("sendkey %s\n" % k).encode())
    last_send[0] = time.time()
    sent.append(k)
    time.sleep(SETTLE)
    try:
        s.recv(4096)
    except Exception:
        pass


def pace():
    gap = PAUSE - (time.time() - last_send[0])
    if gap > 0:
        time.sleep(gap)


def type_line(word):
    for i, k in enumerate(keys_of(word)):
        press(k)
        if i >= len(word):
            break
        want = "> " + word[:i + 1]
        while True:
            a = after_handover(text())
            if a is not None and last_line(a) == want:
                echoed[0] = True
                break
            waited = time.time() - last_send[0]
            if not echoed[0] and waited >= PAUSE:
                break
            if waited >= STALL:
                return "stalled at key %d (%s) after %.1f s" % (i, k, waited)
            if time.time() - t0 > limit:
                return "limit"
            time.sleep(0.05)
    return None


idx, err, paged, mark_at = 0, None, 0, 0
state = "prompt"
while time.time() - t0 < limit and idx < len(LINES) and err is None:
    a = after_handover(text())
    if a is not None:
        mark("handover")
        more = len(re.findall(r"^  more: ", a, re.M))
        asked = len(re.findall(r"^Press Enter for the next lines", a, re.M))
        if more > paged and asked >= more:
            pace()
            press("ret")
            paged += 1
            continue
        if state == "prompt":
            ready = more == paged and last_line(a) == "> " and (idx > 0 or re.search(r"^started in ", a, re.M))
            if ready and (idx == 0 or len(a) > mark_at + 3):
                mark_at = len(a)
                err = type_line(LINES[idx])
                mark("sent_%d" % idx)
                state = "answer"
        elif state == "answer":
            if more == paged and asked == more and a[mark_at:].endswith("\n> ") and len(a) > mark_at + 3:
                mark("answer_%d" % idx)
                idx += 1
                state = "prompt"
                if idx < len(LINES):
                    mark_at = len(a)
                    err = type_line(LINES[idx])
                    mark("sent_%d" % idx)
                    state = "answer"
                    if idx == len(LINES) - 1:
                        mark("last_sent")
                        idx = len(LINES)
    time.sleep(0.1)
print("KEYS-SENT paged=%d idx=%d of %d err=%s" % (paged, idx, len(LINES), err))
print("KEYS-LIST " + " ".join(sent))
print("TIMES " + " ".join("%s=%s" % kv for kv in sorted(marks.items())))
'''


def sender_text(lines):
    """-> the sender: SW6-T3's helpers (the key names and the last line), then this module's main with the lines put in as text."""
    return _mod("test_awigos_sw6_t3_the_stick_writes_an_act_and_reads_it_back").SENDER_HELPERS + SENDER_MAIN.replace("@@LINES@@", repr(list(lines)))


# ---------------------------------------------------------------------------------------------------------------------------------- the host cases (always run)
class TestHostCases(unittest.TestCase):
    """What the module claims without a guest: its data, its skips, its text, and the judge itself on a serial that it builds."""

    def good_serial(self, lines, n=7):
        blocks = {"?": ["the axis operation, place 1 of 3"], "why": ["why: no answer yet"], "about": ["This is the small shell"], "guide": ["This guide has five steps"],
                  "end": ["The rows of this sitting end now.", "the hash of the rows 1 to 99: x"]}
        act = the_act(lines)
        seen = []
        out = ["boot noise", "FLOOR3C-HANDOVER: handover"]
        hi, hn = hash_n(lines)
        for i, ln in enumerate(lines):
            out.append("> " + ln)
            if ln == act:
                seen.append(ln)
                out += (["ALLOWED", "  cite:   L21/CREATE-OP", "  wrote:   2 rows at lines 1 to 2", "  stored:  w1-2.rows, 2 rows, read back equal"] if len(seen) == 1 else ["REFUSED", "  write:   refused at the write"])
            elif i == hi:
                out += ["the hash of the rows 1 to %d: %s" % (hn, "ab" * n)]
            else:
                out += blocks.get(ln, ["an answer of '%s'" % ln])
        out.append("SITTING-HELD: held")
        return "\n".join(out) + "\n"

    def test_the_data_file_holds_the_how_to_lines_then_one_line_of_each_word_of_rows_22_to_31_then_end(self):
        lines = typed_lines()
        self.assertEqual(lines[-1], "end")
        self.assertEqual(lines.count("end"), 1)
        act = the_act(lines)
        self.assertEqual(lines.count(act), 2, "the tested act is typed twice")
        first, second = [i for i, ln in enumerate(lines) if ln == act]
        tail = lines[second + 1:-1]
        words = [ln.split(" ")[0] for ln in tail]
        for w in ("GRANT", "REVOKE", "why", "tell", "may", "law", "record", "view"):
            self.assertIn(w, words, "no line of the word %s after the act's second try" % w)
        self.assertLess(words.index("GRANT"), words.index("REVOKE"), "GRANT stands before its REVOKE")
        self.assertTrue(any(re.fullmatch(r"view \S+ at \d+", ln) for ln in tail), "the line of 'view NAME at N'")
        i, n = hash_n(lines)
        self.assertIsNotNone(n, "a 'hash N' line")
        self.assertNotIn("qwzx blorf", lines, "the kit's extra nonsense line is not in the how-to")

    def test_no_text_of_the_module_the_script_or_the_data_holds_a_hash_a_commit_a_path_of_an_image_or_a_kernel_name(self):
        for p in (os.path.abspath(__file__), LINES_FILE, INSPECT_FILE):
            with open(p, encoding="utf-8") as fh:
                text = fh.read()
            self.assertEqual(re.findall(r"\b[0-9a-f]{%d,%d}\b" % (40, 64), text), [], p)
            self.assertEqual(re.findall("/ho" + "me/|/Down" + "loads/|\\.img\\.xz|-gener" + "ic", text), [], p)

    def test_the_data_file_holds_no_private_name_no_path_of_this_laptop_and_no_address(self):
        with open(LINES_FILE, encoding="utf-8") as fh:
            text = fh.read()
        self.assertEqual(re.findall(r"kel" + r"vin|ch" + r"au|/ho" + r"me|~|\b\d+\.\d+\.\d+\.\d+\b|@\S+\.(?:com|org|net)", text, re.I), [], "the data file's lines")

    def test_no_image_named_skips_with_one_line_and_boots_nothing(self):
        r = skip_reason({}, guest=False)
        self.assertTrue(r.startswith("SKIP RELEASE-LAB: ") and "\n" not in r and "names no image" in r, r)

    def test_a_named_image_whose_sha256_differs_skips_with_one_line_and_an_absent_file_skips_too(self):
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, "x.img")
            with open(f, "wb") as fh:
                fh.write(b"not the image")
            r = skip_reason({"RELEASE_IMAGE": f, "RELEASE_IMAGE_SHA256": "0" * 64}, guest=False)
            self.assertIn("differs", r)
            self.assertIn("names no hash", skip_reason({"RELEASE_IMAGE": f}, guest=False))
            self.assertIsNone(skip_reason({"RELEASE_IMAGE": f, "RELEASE_IMAGE_SHA256": _sha256_file(f)}, guest=False), "the named file with its own hash passes the host steps")
            self.assertIn("not a file", skip_reason({"RELEASE_IMAGE": os.path.join(d, "absent.img"), "RELEASE_IMAGE_SHA256": "0" * 64}, guest=False))

    def test_the_judge_passes_a_good_serial_and_each_plant_reds_it_with_the_line_quoted(self):
        lines = typed_lines()
        good = self.good_serial(lines)
        want = "ab" * 7
        self.assertEqual(judge(good, lines, want), [])
        plants = {
            "the second answer wants ALLOWED": (good.replace("REFUSED", "ALLOWED"), "second answer is not REFUSED"),
            "the first answer is REFUSED": (good.replace("ALLOWED", "REFUSED", 1), "first answer is not ALLOWED"),
            "the stored line is unequal": (good.replace("read back equal", "read back DIFFERENT"), "stored line is not 'read back equal'"),
            "the stored line is gone": (good.replace("  stored:  w1-2.rows, 2 rows, read back equal\n", ""), "shows no 'stored:' line"),
            "a Traceback in an answer": (good.replace("why: no answer yet", "Traceback (most recent call last):"), "a Traceback after"),
            "an EXC line": (good.replace("boot noise", "EXC: vector 14"), "starts EXC"),
            "the hash is another": (good.replace("ab" * 7, "cd" * 7), "is not 'the hash of the rows 1 to"),
            "the end line is gone": (good.replace("The rows of this sitting end now.", "nothing"), "the end line"),
            "an echo is gone": (good.replace("> tell CREATE-OP\n", ""), "the echo '> tell CREATE-OP'"),
        }
        for name, (serial, quote) in plants.items():
            got = judge(serial, lines, want)
            self.assertTrue(any(quote in p or quote.replace("'", "") in p.replace("'", "") for p in got), "%s: not named; got %r" % (name, got))

    def test_an_n_above_the_copys_row_count_is_refused_by_the_module(self):
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        rows = _copy_bytes(head).decode("utf-8").splitlines(True)
        self.assertEqual(expected_hash(head, 1), hashlib.sha256(rows[0].encode("utf-8")).hexdigest())
        with self.assertRaises(AssertionError):
            expected_hash(head, len(rows) + 1)

    def test_the_sender_text_is_one_program_that_compiles_and_holds_the_lines_as_text(self):
        lines = typed_lines()
        text = sender_text(lines)
        compile(text, "sender", "exec")
        self.assertIn(repr(list(lines)), text)
        ns = {}
        exec(_mod("test_awigos_sw6_t3_the_stick_writes_an_act_and_reads_it_back").SENDER_HELPERS, ns)
        ns["NAMES"].update({".": "dot", "/": "slash", "@": "shift-2", "?": "shift-slash"})
        keys = ns["keys_of"]("GRANT CAT.ai OBJ.device@ai GRANT/BIND-DEVICE/ai ?")
        for k in ("shift-g", "dot", "shift-2", "slash", "minus", "spc", "shift-slash", "ret"):
            self.assertIn(k, keys)

    def test_the_module_names_neither_the_boot_program_literal_nor_a_skip_decorator(self):
        with open(os.path.abspath(__file__), encoding="utf-8") as fh:
            text = fh.read()
        self.assertNotIn("qemu-system" + "-x86_64", text, "the module boots only through the shell test's _boot_stick")
        self.assertNotIn("@unittest." + "skip", text)

    def test_the_versions_judge_reds_an_error_an_unequal_file_and_a_driver_that_names_another_kernel(self):
        ok = "V| Linux kernel (bzImage) | 1.2.3-9-x (buildd) ; package p 1 ; same | h\nV| Linux driver a.ko | vermagic 1.2.3-9-x SMP | m\nGUEST-INSPECT-END\n"
        self.assertEqual(version_problems(ok)[0], [])
        self.assertTrue(version_problems(ok.replace("GUEST-INSPECT-END", ""))[0])
        self.assertTrue(version_problems(ok.replace("package p 1", "NOT EQUAL"))[0])
        self.assertTrue(version_problems(ok.replace("vermagic 1.2.3-9-x", "vermagic 9.9.9"))[0])
        self.assertTrue(version_problems(ok.replace("1.2.3-9-x SMP", "ERROR 'x'"))[0])
        self.assertTrue(version_problems(ok.replace("package p 1", "package ? ?"))[0])


# ---------------------------------------------------------------------------------------------------------------------------------- the guest cases (opt-in)
class TestTheGivenImageInTheLab(unittest.TestCase):
    """THE ONE ACCEPTANCE on the image that the environment names: one guest read, one boot, every judgement."""
    sha = None
    raw = None
    stamp = None
    boot = None
    serial = None

    @classmethod
    def setUpClass(cls):
        why = skip_reason(os.environ)
        if why:
            raise unittest.SkipTest(why)
        s3b = _mod("test_awigos_sh1_s3b_the_shell_as_the_bodys_one_program_on_the_stick")
        p3n = _mod("test_c9_p3n_the_stick_matrix")
        cls.image = os.environ["RELEASE_IMAGE"]
        cls.sha = _sha256_file(cls.image)
        keep("image.txt", "image name: %s\nsha256 before: %s\n" % (os.path.basename(cls.image), cls.sha))
        s3b._mem_wait()
        gs = "%s/%s" % (s3b.GSCRATCH, GUEST_DIR)
        s3b.g("mkdir -p %s; sudo -n rm -rf %s/*" % (gs, gs))
        with tempfile.TemporaryDirectory() as d:
            host_copy = os.path.join(d, "copy.img")
            with open(cls.image, "rb") as src, open(host_copy, "wb") as dst:
                for c in iter(lambda: src.read(1 << 20), b""):
                    dst.write(c)
            if _sha256_file(host_copy) != cls.sha:
                raise AssertionError("the host copy is not byte-equal to the image")
            p3n._scp_to_guest(host_copy, gs + "/probe.img")
        rc, o, e = s3b.g("cp %s/probe.img %s/inspect.img; sha256sum %s/probe.img %s/inspect.img | cut -d' ' -f1" % (gs, gs, gs, gs), timeout=300)
        cls.gs, cls.s3b = gs, s3b
        cls.guest_before = o.split()
        # THE VERSIONS (the guest read)
        with open(INSPECT_FILE, "rb") as fh:
            s3b.g("cat > %s/guest_inspect.py" % gs, data=fh.read())
        rc, o, e = s3b.g("sudo -n python3 %s/guest_inspect.py %s/inspect.img %s/work 2>&1" % (gs, gs, gs), timeout=1500)
        cls.raw = o
        keep("guest-read-raw.txt", o)
        rc, o, e = s3b.g("base64 -w0 %s/work/probetree.img" % gs, timeout=900)
        cls.tree_read = rc
        if rc == 0:
            cls.stamp = stamp_of(base64.b64decode(o))
        # THE BOOT (the shell test's _boot_stick, with this module's sender for this one boot)
        lines = typed_lines()
        saved = s3b.SENDER_PY
        s3b.SENDER_PY = sender_text(lines)
        try:
            cls.boot = s3b._boot_stick("%s/probe.img" % gs, GUEST_DIR, WAIT_S, sender_sock=True)
        finally:
            s3b.SENDER_PY = saved
        cls.serial = cls.boot["serial"]
        rc, o, e = s3b.g("sha256sum %s/probe.img %s/inspect.img | cut -d' ' -f1" % (gs, gs), timeout=300)
        cls.guest_after = o.split()
        keep("serial-boot-full.txt", "# ended=%s elapsed=%.1f s\n# the sender said: %s\n%s" % (cls.boot["ended"], cls.boot["elapsed"], (cls.boot["sent"] or "").replace("\n", " | "), cls.serial))
        blocks, _problems = cut_answers(cls.serial, lines)
        if blocks is not None:
            keep("boot-answers.txt", the_answers_file(blocks, lines, cls.sha))

    @classmethod
    def tearDownClass(cls):
        if getattr(cls, "image", None):
            keep("image-sha256-after.txt", "image sha256 after: %s\nguest copies before: %s\nguest copies after: %s\n" % (_sha256_file(cls.image), cls.guest_before, getattr(cls, "guest_after", None)))

    def test_1_the_copies_are_byte_equal_before_and_after_the_boot_and_the_guest_read_ends(self):
        self.assertEqual(self.guest_before, [self.sha, self.sha], "the guest's copies before")
        self.assertEqual(self.guest_after, [self.sha, self.sha], "the guest's copies after the boot")
        self.assertEqual(_sha256_file(self.image), self.sha, "the named file after the run")

    def test_2_the_versions_are_read_from_the_image_and_the_stamp_is_40_hex(self):
        problems, facts = version_problems(self.raw)
        keep("versions.txt", "\n".join(" | ".join(f) for f in facts) + "\n")
        self.assertEqual(problems, [])
        self.assertEqual(self.tree_read, 0, "the guest's copy of the tree module came back")
        self.assertRegex(self.stamp, r"^[0-9a-f]{40}$")

    def test_3_the_boot_is_judged_line_by_line(self):
        lines = typed_lines()
        _i, n = hash_n(lines)
        want = expected_hash(self.stamp, n)
        problems = judge(self.serial, lines, want)
        keep("judgement.txt", "image sha256 %s\ncommit of the stamp %s\nhash n %d\nproblems: %r\nended=%s elapsed=%.1f s\n" % (self.sha, self.stamp, n, problems, self.boot["ended"], self.boot["elapsed"]))
        self.assertEqual(problems, [])


def tearDownModule():
    s3b = sys.modules.get("test_awigos_sh1_s3b_the_shell_as_the_bodys_one_program_on_the_stick")
    if s3b is not None:
        try:
            s3b.tearDownModule()
        except Exception:
            pass


if __name__ == "__main__":
    unittest.main()
