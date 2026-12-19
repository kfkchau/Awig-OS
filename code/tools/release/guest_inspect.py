# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a guest-side reader of a given disk image: it attaches a copy read-only, takes out the boot program, the worker and the sealed bundle, and prints each third party's version as text that a command printed). NON-GOAL: no offensive capability. Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""guest_inspect.py - THE RELEASE's GUEST READ OF A GIVEN IMAGE (AWIG-SH1-K23).

    sudo python3 guest_inspect.py IMAGE-COPY WORK-FOLDER

Runs IN THE LAB GUEST, on a COPY of the image (never the boot copy). One loop on the copy, read-only; the partition that holds the boot program is
found by looking, never by a typed number; the loop is detached after use. It types NO path of an image, NO hash, NO commit and NO kernel name: the
kernel's name is the first word of the version string in the worker's own kernel header, each module's folder follows from it, each version is text
that a command printed, and a line that is only a package's version says so (the word PACKAGE-ONLY).

Output: every line of the read goes to standard output. A line that starts `V| ` is one fact of the read (name | what was read | how); the module
keeps those lines as the versions of the image. The file probetree.img (the tree module of the image, which holds the stamp) is copied to WORK/probetree.img
for the host to read. The last line is GUEST-INSPECT-END. This tool reads the image and writes only under WORK."""
import glob
import gzip
import hashlib
import os
import re
import shutil
import struct
import subprocess
import sys
import time

sys.dont_write_bytecode = True


def sh(cmd):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, errors="replace")
    return (r.stdout + r.stderr).rstrip("\n"), r.returncode


def sha(b):
    return hashlib.sha256(b).hexdigest()


def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def fact(name, value, how):
    print("V| %s | %s | %s" % (name, value, how), flush=True)


def package_of(path):
    """-> (package, version) that the guest names as the owner of PATH, or ('?', '?')."""
    pk = ""
    for cand in (path, os.path.realpath(path)):          # the guest's package database names a file by the path it was packed under: the path as given, or the real one (the merged-usr folders)
        out, _ = sh("dpkg -S '%s' 2>/dev/null | grep -v '^diversion' | head -1 | cut -d: -f1" % cand)
        pk = out.split(",")[0].strip()
        if pk:
            break
    if not pk:
        return "?", "?"
    ver, _ = sh("dpkg-query -W -f='${Version}' %s 2>/dev/null" % pk)
    return pk, ver or "?"


def main(img, work):
    mnt, x = work + "/mnt", work + "/x"
    shutil.rmtree(work, ignore_errors=True)
    os.makedirs(mnt)
    os.makedirs(x)
    print("IMAGE COPY sha256 %s size %d" % (sha_file(img), os.path.getsize(img)))
    out, rc = sh("losetup --find --show -r -P '%s'" % img)
    loop = out.split("\n")[0].strip()
    if rc != 0 or not loop.startswith("/dev/"):
        print("LOOP-FAILED " + out)
        return 1
    try:
        time.sleep(0.5)
        sh("partprobe %s" % loop)
        time.sleep(0.5)
        taken = None
        for part in sorted(glob.glob(loop + "p*")):
            if sh("mount -o ro %s %s" % (part, mnt))[1] != 0:
                continue
            if os.path.exists(mnt + "/EFI/BOOT/BOOTX64.EFI"):
                taken = part
                break
            sh("umount %s" % mnt)
        if taken is None:
            print("NO-PARTITION-HOLDS-THE-BOOT-PROGRAM")
            return 1
        for rel in ("EFI/BOOT/BOOTX64.EFI", "box/box-worker.img", "sealed.img", "probetree.img"):
            if os.path.exists(mnt + "/" + rel):
                shutil.copy(mnt + "/" + rel, x + "/" + os.path.basename(rel))
            else:
                print("ABSENT-IN-THE-IMAGE " + rel)
        names, _ = sh("cd %s && find . -type f -printf '%%p %%s\\n' | LC_ALL=C sort" % mnt)
        print("THE FILES OF THE BOOT PARTITION:\n" + names)
        sh("umount %s" % mnt)
    finally:
        sh("umount %s 2>/dev/null; losetup -d %s" % (mnt, loop))
    shutil.copy(x + "/probetree.img", work + "/probetree.img")

    # THE BOOT PROGRAM
    strs, _ = sh("strings -a -n 4 %s/BOOTX64.EFI | grep -v '^grub_' | grep -i -E 'GNU GRUB|version|[0-9]\\.[0-9]+-[0-9]|^2\\.[0-9]+' | head -12" % x)
    fact("GRUB EFI program", " ; ".join(strs.split("\n")), "strings of the boot program taken out of the image")
    pk, ver = package_of("/usr/lib/grub/x86_64-efi/monolithic/grubx64.efi")
    fact("GRUB package of the guest", "%s %s" % (pk, ver), "PACKAGE-ONLY: dpkg of the guest's own grub file, not a read of the image")

    # THE WORKER: the kernel and its modules
    b = open(x + "/box-worker.img", "rb").read()
    _magic, _lnx, koff, klen, ioff, ilen = struct.unpack_from("<8sIIIII", b, 0)
    k = b[koff:koff + klen]
    vp = struct.unpack_from("<H", k, 0x20e)[0]
    kstr = k[vp + 0x200:vp + 0x200 + 160].split(b"\0")[0].decode(errors="replace")
    kname = kstr.split(" ")[0]
    open(x + "/vmlinuz", "wb").write(k)
    gpath = "/boot/vmlinuz-" + kname
    gsha, _ = sh("sha256sum %s 2>/dev/null | cut -d' ' -f1" % gpath)
    pk, ver = package_of(gpath)
    fact("Linux kernel (bzImage member of the worker)", "%s ; package %s %s ; the guest's file of the same name %s" % (kstr, pk, ver, "equal" if gsha == sha(k) else "NOT EQUAL (%s)" % (gsha or "absent")), "the version string in the kernel's own header; dpkg -S of the guest's file")
    raw = gzip.decompress(b[ioff:ioff + ilen])
    pos, members = 0, []
    while True:
        assert raw[pos:pos + 6] == b"070701", "cpio magic at %d" % pos
        f = [int(raw[pos + 6 + 8 * i:pos + 14 + 8 * i], 16) for i in range(13)]
        fsize, nsize = f[6], f[11]
        name = raw[pos + 110:pos + 110 + nsize - 1].decode()
        ds = (pos + 110 + nsize + 3) & ~3
        data = raw[ds:ds + fsize]
        pos = (ds + fsize + 3) & ~3
        if name == "TRAILER!!!":
            break
        members.append((name, data))
    for name, data in members:
        if not name.endswith(".ko"):
            continue
        base = name.split("/")[-1][:-3]
        open(x + "/" + base + ".ko", "wb").write(data)
        info = " ; ".join("%s %s" % (fld, sh("modinfo -F %s %s/%s.ko" % (fld, x, base))[0]) for fld in ("license", "vermagic", "srcversion", "version"))
        zst, _ = sh("find /lib/modules/%s/kernel -name '%s.ko.zst' | head -1" % (kname, base))
        same, _ = sh("zstd -dc -q '%s' 2>/dev/null | sha256sum | cut -d' ' -f1" % zst) if zst else ("", 1)
        pk, ver = package_of(zst) if zst else ("?", "?")
        fact("Linux driver " + base + ".ko", "%s package %s %s ; the guest's module of the same name %s" % (info, pk, ver, "equal" if same == sha(data) else "NOT EQUAL"), "modinfo of the module taken out of the worker's initramfs; zstd -dc and dpkg -S of the guest's file")

    # THE SEALED BUNDLE: the interpreter and its libraries
    s = open(x + "/sealed.img", "rb").read()
    _sm, _sv, sn = struct.unpack_from("<8sII", s, 0)
    ents = []
    for i in range(sn):
        pb, off, ln, flag, _mt = struct.unpack_from("<104sQQII", s, 16 + 128 * i)
        ents.append((pb.split(b"\0")[0].decode(), off, ln, flag))
    files = [e for e in ents if not e[3]]
    pyexe = [e[0] for e in files if re.fullmatch(r"/usr/bin/python3\.\d+", e[0])]
    pyroot = "/usr/lib/" + os.path.basename(pyexe[0]) + "/" if pyexe else "/usr/lib/python3/"
    std = [e for e in files if e[0].startswith(pyroot)]
    nonstd = [e for e in files if not e[0].startswith(pyroot)]
    lic = [e[0] for e in ents if re.search(r"(?i)licen|copying|copyright|notice|authors", e[0].split("/")[-1])]
    fact("licence-named files of the sealed bundle", " ; ".join(lic) if lic else "NONE", "the entry names of the bundle")
    r = x + "/sealed-root"
    for p, off, ln, flag in ents:
        if flag:
            os.makedirs(r + p, exist_ok=True)
    for p, off, ln, flag in files:
        os.makedirs(os.path.dirname(r + p), exist_ok=True)
        with open(r + p, "wb") as f:
            f.write(s[off:off + ln])
        os.chmod(r + p, 0o755 if (p.startswith("/usr/bin/") or ".so" in p.split("/")[-1] or p.startswith("/lib64/")) else 0o644)
    ld = r + "/lib64/ld-linux-x86-64.so.2"
    lp = ":".join(r + d for d in ("/lib/x86_64-linux-gnu", "/usr/lib/x86_64-linux-gnu", "/usr/lib") if os.path.isdir(r + d))
    py = "%s --library-path %s" % (ld, lp)
    ldv, _ = sh("%s --version | head -1" % ld)
    fact("GNU C Library, ld.so", ldv, "the loader taken out of the bundle, --version")
    pyv, _ = sh("PYTHONHOME=%s/usr PYTHONDONTWRITEBYTECODE=1 %s %s --version" % (r, py, r + pyexe[0]))
    fact("Python interpreter", pyv, "the interpreter taken out of the bundle, run by the bundle's own loader")
    code = r'''
import sys
def t(label, f):
    try:
        print("V| " + label + " | " + str(f()) + " | the library taken out of the bundle, asked by the bundle's own python")
    except Exception as e:
        print("V| " + label + " | ERROR " + repr(e) + " | ")
def libc():
    import ctypes
    l = ctypes.CDLL("libc.so.6"); l.gnu_get_libc_version.restype = ctypes.c_char_p
    return l.gnu_get_libc_version().decode()
def ssl_v():
    import ssl
    return ssl.OPENSSL_VERSION
def zlib_v():
    import zlib
    return "runtime %s compiled %s" % (zlib.ZLIB_RUNTIME_VERSION, zlib.ZLIB_VERSION)
def expat():
    import pyexpat
    return pyexpat.EXPAT_VERSION
def sqlite():
    import sqlite3
    return sqlite3.sqlite_version
def mpd():
    import decimal
    return decimal.__libmpdec_version__
def bz2_v():
    import ctypes
    l = ctypes.CDLL("libbz2.so.1.0"); l.BZ2_bzlibVersion.restype = ctypes.c_char_p
    return l.BZ2_bzlibVersion().decode()
def lzma_v():
    import ctypes
    l = ctypes.CDLL("liblzma.so.5"); l.lzma_version_string.restype = ctypes.c_char_p
    return l.lzma_version_string().decode()
def ncurses():
    import _curses
    return _curses.ncurses_version
def rl():
    import readline
    return hex(readline._READLINE_RUNTIME_VERSION)
t("python sys.version", lambda: sys.version.replace("\n", " "))
for lab, f in (("glibc (gnu_get_libc_version)", libc), ("OpenSSL", ssl_v), ("zlib", zlib_v), ("expat", expat), ("SQLite", sqlite), ("libmpdec", mpd), ("bzip2", bz2_v), ("xz", lzma_v), ("ncurses", ncurses), ("readline", rl)):
    t(lab, f)
'''
    open(x + "/ver.py", "w").write(code)
    out, _ = sh("PYTHONHOME=%s/usr PYTHONDONTWRITEBYTECODE=1 %s %s %s/ver.py" % (r, py, r + pyexe[0], x))
    print(out)
    # each file of the bundle outside the standard library: its owner in the guest and whether the guest's file at that path has the same bytes
    for p, off, ln, flag in nonstd:
        d = s[off:off + ln]
        same = os.path.exists(p) and sha_file(p) == sha(d)
        pk, ver = package_of(p)
        fact("bundle file " + p, "%d bytes ; package %s %s ; the guest's file at the path %s" % (ln, pk, ver, "equal" if same else "NOT EQUAL"), "PACKAGE-ONLY where no runtime figure above names this file: dpkg -S and dpkg-query of the guest")
    eq = sum(1 for p, off, ln, flag in std if os.path.exists(p) and sha_file(p) == sha(s[off:off + ln]))
    with open(work + "/stdlib-paths.txt", "w") as f:
        f.write("\n".join(e[0] for e in std) + "\n")
    owners, _ = sh("xargs -a %s/stdlib-paths.txt dpkg -S 2>/dev/null | cut -d: -f1 | tr ',' '\\n' | sed 's/^ *//' | sort | uniq -c" % work)
    named = []
    for ln in owners.split("\n"):
        parts = ln.split()
        if len(parts) == 2:
            v, _ = sh("dpkg-query -W -f='${Version}' %s 2>/dev/null" % parts[1])
            named.append("package %s %s (%s files)" % (parts[1], v or "?", parts[0]))
    fact("Python standard library", "%d files under %s ; equal to the guest's file at the same path %d, differ or absent %d ; %s" % (len(std), pyroot, eq, len(std) - eq, " ; ".join(named) if named else "package ? ?"), "PACKAGE-ONLY: dpkg -S of each file's path, the owners counted; each file's bytes compared with the guest's")
    print("IMAGE COPY sha256 AFTER %s" % sha_file(img))
    print("GUEST-INSPECT-END")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
