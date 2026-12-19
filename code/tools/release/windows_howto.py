#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: release-tooling · OS-architecture
# vocabulary (a release pack folder, its packed image, a hash, a text written from the folder's files).
# NON-GOAL: no offensive capability. Validate by reading and by running its test. Full declaration: SCOPE-STATEMENT.md.
"""WINDOWS-HOW-TO writer: one text for a Windows reader of a release pack folder.

Usage:  windows_howto.py PACK_DIR

Every figure of the text is READ from the folder's own files and cross-checked; none is typed here:
  - the packed file's name and sha256, and the image's name and sha256, from SHA256SUMS;
  - the packed file is hashed and compared; the image is made by unpacking the packed file to a scratch
    place OUTSIDE the folder, hashed and compared, and its size is read from that copy;
  - HOW-TO.txt must hold the readiness sentences of its STEP 3 (virtualization on, the USB keyboard in before power-on,
    Secure Boot off) and the line that says on how many computers it was shown; the last line is copied from it;
    and the one-line paragraph that starts 'WHAT THE STICK TOUCHES ON YOUR COMPUTER:', copied after it;
  - HOW-TO.txt line 2 gives the size and the commit: the size must equal the copy's, and the commit must
    equal the commit of clean-rebuild-output.txt's 'commit=' line and its 'COMMIT:' line.
Any difference: the script refuses (exit 1) and writes nothing. Else it writes WINDOWS-HOW-TO.txt into the
folder and adds ONE line for it to SHA256SUMS (every other line kept byte for byte).
"""
import hashlib
import os
import re
import subprocess
import sys
import tempfile

OUT_NAME = "WINDOWS-HOW-TO.txt"
SUMS = "SHA256SUMS"
HEX40 = re.compile(r"\b[0-9a-f]{40}\b")


class Refuse(Exception):
    pass


def _read(pack, name):
    p = os.path.join(pack, name)
    if not os.path.isfile(p):
        raise Refuse("missing file: %s" % name)
    with open(p, "r", encoding="utf-8") as f:
        return f.read()


def _hash_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def _sums(pack):
    out = {}
    for ln in _read(pack, SUMS).splitlines():
        m = re.match(r"^([0-9a-f]{64})  (\S.*)$", ln)
        if m:
            out[m.group(2)] = m.group(1)
    return out


def _find_names(sums):
    xz = [n for n in sums if n.endswith(".img.xz")]
    if len(xz) != 1:
        raise Refuse("SHA256SUMS must name exactly one .img.xz, found %d" % len(xz))
    img = xz[0][:-3]
    if img not in sums:
        raise Refuse("SHA256SUMS has no line for the image %s" % img)
    return xz[0], img


def _commit(pack, howto_line2):
    found = {}
    m = HEX40.findall(howto_line2)
    if len(m) != 1:
        raise Refuse("HOW-TO.txt line 2 must hold exactly one 40-hex commit")
    found["HOW-TO.txt line 2"] = m[0]
    clean = _read(pack, "clean-rebuild-output.txt")
    for key, pat in (("clean-rebuild-output.txt commit=", r"commit=([0-9a-f]{40})\b"),
                     ("clean-rebuild-output.txt COMMIT:", r"^COMMIT: ([0-9a-f]{40})\s*$")):
        mm = re.search(pat, clean, re.M)
        if not mm:
            raise Refuse("no commit in %s" % key)
        found[key] = mm.group(1)
    if len(set(found.values())) != 1:
        raise Refuse("the commit differs between its sources: %r" % found)
    return m[0]


def _typed_blocks(lines):
    """FORM B: the answers of boot-answers.txt as {N: (the typed line, [the answer's lines])}."""
    out, cur = {}, None
    for l in lines:
        m = re.match(r"^=== TYPED LINE (\d+): (.*) ===$", l)
        if m:
            cur = int(m.group(1))
            out[cur] = (m.group(2), [])
        elif cur is not None:
            out[cur][1].append(l)
    return out


SERIAL_REL = os.path.join("lab-records", "boot-2", "serial-boot-full.txt")
HANDOVER = "FLOOR3C-HANDOVER:"
STAMP_RE = re.compile(r"^\s*stamp, the commit of the source:\s+([0-9a-f]{40})\s*$")


def _boot_lines_b(pack, lines):
    """FORM B: boot-answers.txt is a lab-reads module's output (no first-screen block). The first screen is
    taken from the pack's own serial (lab-records/boot-2/serial-boot-full.txt): the non-blank lines after the
    last handover line, up to the echo of typed line 1. The answer to typed line 1 begins after that echo,
    so it cannot carry the first screen."""
    blocks = _typed_blocks(lines)
    if 1 not in blocks or 3 not in blocks:
        raise Refuse("boot-answers.txt lacks typed line 1 or typed line 3")
    sp = os.path.join(pack, SERIAL_REL)
    if not os.path.isfile(sp):
        raise Refuse("missing file: %s (the whole serial of the lab boot)" % SERIAL_REL)
    with open(sp, "r", encoding="utf-8", errors="replace") as f:
        ser = f.read().splitlines()
    echo = "> " + blocks[1][0]
    e = next((i for i, l in enumerate(ser) if l.rstrip() == echo), None)
    h = None if e is None else max((i for i in range(e) if ser[i].startswith(HANDOVER)), default=None)
    if e is None or h is None:
        raise Refuse("the serial has no handover line before the echo of typed line 1")
    screen = [l for l in ser[h + 1:e] if l.strip()]
    ans3 = [l.strip() for l in blocks[3][1]]
    allowed = next((l for l in ans3 if l == "ALLOWED"), None)
    stored = next((l for l in ans3 if l.startswith("stored:")), None)
    about = next((n for n in blocks if blocks[n][0] == "about"), None)
    stamp = None
    if about is not None:
        for l in blocks[about][1]:
            m = STAMP_RE.match(l)
            if m:
                stamp = (l.strip(), m.group(1))
    if not (screen and allowed and stored and stamp):
        raise Refuse("boot-answers.txt or the serial lacks the first screen, ALLOWED, 'stored:' or the stamp line of about")
    return screen, allowed, stored, stamp


def _boot_lines(pack):
    lines = _read(pack, "boot-answers.txt").splitlines()
    start = next((i for i, l in enumerate(lines) if l.startswith("=== THE FIRST SCREEN")), None)
    end = next((i for i, l in enumerate(lines) if l.startswith("=== TYPED LINE 1")), None)
    if start is None and end is not None:
        return _boot_lines_b(pack, lines)
    if start is None or end is None or end <= start:
        raise Refuse("boot-answers.txt has no first-screen block")
    screen = [l for l in lines[start + 1:end] if l.strip()]
    allowed = next((l.strip() for l in lines if l.strip() == "ALLOWED"), None)
    stored = next((l.strip() for l in lines if l.strip().startswith("stored:")), None)
    about = next((l.strip() for l in lines if "carries no stamp" in l), None)
    if not (screen and allowed and stored and about):
        raise Refuse("boot-answers.txt lacks the first screen, ALLOWED, 'stored:' or the about line")
    return screen, allowed, stored, about


READY_MARKS = (("Secure Boot OFF", "unsigned"), ("virtualization ON", "VT-x"),
               ("BEFORE you power on", "no limit of time"))


def _readiness(howto):
    """The sentences of HOW-TO.txt's STEP 3 that decide whether a stick takes a key at all; returns the 'shown on' line."""
    for mark, need in READY_MARKS:
        if not any(mark in l and need in l for l in howto):
            raise Refuse("HOW-TO.txt lacks the STEP 3 sentence with %r" % mark)
    fact = next((l.strip() for l in howto if l.strip().startswith("SHOWN ON ONE REAL LAPTOP") and "NOT SHOWN" in l), None)
    if not fact:
        raise Refuse("HOW-TO.txt lacks the line 'SHOWN ON ONE REAL LAPTOP ... NOT SHOWN ...'")
    return fact


DIRECTMAP_MARK = "On a computer with more than 1 GB of memory one line says DIRECTMAP: FAIL"
TOUCH_MARK = "WHAT THE STICK TOUCHES ON YOUR COMPUTER:"


def _touches(howto):
    """The one-line paragraph of HOW-TO.txt that says what the stick touches on the computer; copied, never retyped."""
    para = next((l.strip() for l in howto if l.strip().startswith(TOUCH_MARK)), None)
    if not para:
        raise Refuse("HOW-TO.txt lacks the paragraph that starts %r" % TOUCH_MARK)
    return para


def gather(pack, scratch_parent=None):
    """Read and cross-check every figure. Returns a dict, or raises Refuse. Writes nothing in pack."""
    sums = _sums(pack)
    xz, img = _find_names(sums)
    xz_path = os.path.join(pack, xz)
    if not os.path.isfile(xz_path):
        raise Refuse("missing file: %s" % xz)
    if _hash_file(xz_path) != sums[xz]:
        raise Refuse("sha256 of %s differs from SHA256SUMS" % xz)
    scratch = tempfile.mkdtemp(prefix="windows-howto-", dir=scratch_parent)
    if os.path.realpath(scratch).startswith(os.path.realpath(pack) + os.sep):
        raise Refuse("scratch place is inside the pack folder")
    copy = os.path.join(scratch, img)
    with open(copy, "wb") as fo:
        r = subprocess.run(["xz", "-dc", xz_path], stdout=fo, stderr=subprocess.PIPE)
    if r.returncode != 0:
        raise Refuse("xz could not unpack %s" % xz)
    if _hash_file(copy) != sums[img]:
        raise Refuse("sha256 of the unpacked %s differs from SHA256SUMS" % img)
    size = os.path.getsize(copy)
    os.remove(copy)
    os.rmdir(scratch)
    howto = _read(pack, "HOW-TO.txt").splitlines()
    if len(howto) < 2:
        raise Refuse("HOW-TO.txt has no line 2")
    ms = re.search(r"([0-9][0-9,]*) bytes", howto[1])
    if not ms or int(ms.group(1).replace(",", "")) != size:
        raise Refuse("HOW-TO.txt line 2 size differs from the unpacked image's size")
    act = next((re.search(r"CAPITAL LETTERS: (.+)$", l).group(1).strip() for l in howto
                if "CAPITAL LETTERS:" in l), None)
    if not act:
        raise Refuse("HOW-TO.txt gives no act in capital letters")
    fact = _readiness(howto)
    touches = _touches(howto)
    screen, allowed, stored, about = _boot_lines(pack)
    commit = _commit(pack, howto[1])
    form_b = isinstance(about, tuple)
    if form_b and about[1] != commit:
        raise Refuse("the stamp of the about answer differs from the commit of the rebuild")
    directmap = next((l.strip() for l in howto if l.strip().startswith(DIRECTMAP_MARK)), None) if form_b else None
    return dict(form_b=form_b, directmap=directmap, about_stamp=about[0] if form_b else None, fact=fact, touches=touches, xz=xz, xz_sha=sums[xz], img=img, img_sha=sums[img], size=size,
                commit=commit, act=act, screen=screen,
                allowed=allowed, stored=stored, about=None if form_b else about)


def render_text(f):
    size = "{:,}".format(f["size"])
    L = []
    a = L.append
    a("PUT THE AWIG OS STICK ON A USB DRIVE FROM WINDOWS")
    a("=" * 50)
    a("")
    a("NO SEAT HAS TESTED WRITING THIS IMAGE FROM WINDOWS.")
    a("The steps below are the normal use of each tool. Nobody ran them on Windows for this image.")
    a("The tested way to write this image is Linux: see HOW-TO.txt in this folder.")
    a("")
    a("WRITING THE IMAGE ERASES EVERYTHING ON THE USB DRIVE YOU PICK.")
    a("Use a spare drive. Unplug every other USB drive and external disk first.")
    a("")
    a("The image")
    a("---------")
    a("Name: %s" % f["img"])
    a("Size: %s bytes" % size)
    a("Built from commit: %s" % f["commit"])
    a("The folder holds the image packed as %s." % f["xz"])
    a("")
    a("What you need")
    a("------------")
    a("- A Windows computer.")
    a("- A USB drive of 1 GB or more that you accept to erase.")
    a("- A tool that opens .xz files. 7-Zip is one such tool. Any other tool of your own is fine.")
    a("- A tool that writes a raw image byte for byte: Rufus (rufus.ie) or balenaEtcher (etcher.balena.io).")
    a("- A USB keyboard for the computer you start from the stick.")
    a("")
    a("Step 1. Check the packed file")
    a("-----------------------------")
    a("Copy this whole folder to the Windows computer. Open PowerShell in the folder and run:")
    a("")
    a("    Get-FileHash .\\%s -Algorithm SHA256" % f["xz"])
    a("")
    a("The result must be this value (upper or lower case):")
    a("")
    a("    %s" % f["xz_sha"])
    a("")
    a("If the result is different, the copy is damaged. Copy the file again. Do not go on.")
    a("")
    a("Step 2. Unpack the image and check it")
    a("-------------------------------------")
    a("Unpack %s with your .xz tool. With 7-Zip: right-click the file, choose 7-Zip, then Extract Here." % f["xz"])
    a("The result is the file %s, of %s bytes. If the size is different, stop." % (f["img"], size))
    a("Then run:")
    a("")
    a("    Get-FileHash .\\%s -Algorithm SHA256" % f["img"])
    a("")
    a("The result must be this value:")
    a("")
    a("    %s" % f["img_sha"])
    a("")
    a("If the result is different, unpack again. Do not write a file that fails this check.")
    a("")
    a("Step 3. Write the image to the drive")
    a("------------------------------------")
    a("With Rufus:")
    a("  1. Plug in the one drive you accept to erase.")
    a("  2. Open Rufus. Under Device, check that it shows YOUR drive (its size and its name).")
    a("  3. Click SELECT, next to Boot selection. Choose All files if you cannot see the .img file. Pick %s." % f["img"])
    a("  4. If Rufus asks for ISO Image mode or DD Image mode, choose DD Image mode.")
    a("  5. Click START. Read the warning. If the drive is the right one, click OK.")
    a("  6. Wait for READY. Close Rufus. Eject the drive.")
    a("")
    a("With balenaEtcher:")
    a("  1. Click Flash from file. Pick %s." % f["img"])
    a("  2. Click Select target. Pick your drive. Check its size and its name.")
    a("  3. Click Flash. Wait for Flash Complete. Eject the drive.")
    a("")
    a("Windows may say that the drive needs to be formatted, or show a very small drive. DO NOT FORMAT IT. Click Cancel.")
    a("")
    a("Step 4. Start the computer from the stick")
    a("-----------------------------------------")
    a("Secure Boot must be OFF. The stick is not signed. A computer with Secure Boot on refuses it.")
    a("Turn Secure Boot on again after your test if you want.")
    a("Turn the processor's virtualization ON in the same firmware setup (Intel VT-x). The USB keyboard's worker runs in a box")
    a("that needs it. With it off the box does not start.")
    a("Put a USB keyboard in a rectangular USB port BEFORE you power on. The worker waits for the keyboard with no limit of time,")
    a("and the screen shows no line for that wait. In the owner's test of this stick on a real laptop,")
    a("the USB keyboard worked and the laptop's own keyboard gave no key.")
    a(f["fact"])
    if f.get("directmap"):
        a(f["directmap"])
    a("")
    a(f["touches"])
    a("")
    a("On the HP laptop of the earlier test (other laptops differ):")
    a("  1. Shut down. Plug in the stick.")
    a("  2. Press the power button. Tap Esc at once. The HP Startup Menu opens.")
    a("  3. Press F9. A list of boot choices opens.")
    a("  4. Pick the line that starts with UEFI and names your flash drive. Do NOT pick Windows Boot Manager.")
    a("  5. Press Enter.")
    a("")
    a("What the screen shows")
    a("---------------------")
    a("The first screen of the shell, as the lab boot of this exact image printed it (boot-answers.txt):")
    a("")
    for l in f["screen"]:
        a("    " + l)
    a("")
    a("Type the act in CAPITAL LETTERS: %s" % f["act"])
    a("The first time, the shell answers %s. The lab boot printed this line after it:" % f["allowed"])
    a("")
    a("    %s" % f["stored"])
    a("")
    if f.get("form_b"):
        a("The word about prints the commit the image was made from:")
        a("")
        a("    %s" % f["about_stamp"])
    else:
        a("ONE UNTRUE SENTENCE. The word about prints this sentence:")
        a("")
        a("    %s" % f["about"])
        a("")
        a("That sentence is wrong for this image. The image carries a stamp and the commit named above.")
    a("")
    a("To stop, hold the power button until the computer turns off. Then remove the stick and start the computer as always.")
    a("")
    a("If it does not work")
    a("--------------------")
    a("- A Secure Boot message: Secure Boot is still on. Turn it off in the setup pages.")
    a("- The stick is not in the boot list: use another USB port and try again.")
    a("- A black screen for more than a minute: take a photo and send it with the model name of the computer.")
    a("")
    return "\n".join(L)


def write_pack(pack, text):
    out = os.path.join(pack, OUT_NAME)
    with open(out, "w", encoding="utf-8", newline="\n") as fo:
        fo.write(text)
    line = "%s  %s\n" % (_hash_file(out), OUT_NAME)
    sp = os.path.join(pack, SUMS)
    with open(sp, "rb") as fi:
        old = fi.read().decode("utf-8")
    keep = [l for l in old.splitlines(True) if not l.rstrip("\n").endswith("  " + OUT_NAME)]
    if keep and not keep[-1].endswith("\n"):
        keep[-1] += "\n"
    tmp = sp + ".new"
    with open(tmp, "w", encoding="utf-8", newline="\n") as fo:
        fo.write("".join(keep) + line)
    os.replace(tmp, sp)
    return out


def main(argv):
    if len(argv) != 2:
        sys.stderr.write("usage: windows_howto.py PACK_DIR\n")
        return 2
    pack = os.path.abspath(argv[1])
    try:
        f = gather(pack)
        text = render_text(f)
    except Refuse as e:
        sys.stderr.write("windows_howto: REFUSED: %s\n" % e)
        return 1
    print("wrote", write_pack(pack, text))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
