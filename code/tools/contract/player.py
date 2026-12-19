#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling ·
# Vocabulary is OS-architecture and regression tooling (a tiny freestanding guest generated from a table of port accesses taken from
# a family's graded expectation rows, played against the body's hypervisor in the lab guest's nested qemu, and the scratch clone that
# prints the ordered port accesses so the two can be compared). NON-GOAL: no offensive capability of any kind. The instrument reads
# and never gates; it writes no device and edits no src in the tree. Full declaration: SCOPE-STATEMENT.md.
"""C9-IP5 (design/74 parts P4 and P5 step 1) — THE PLAYER: a family's PLAY events made into a tiny guest, booted under the box.

  python3 tools/contract/player.py --family timer|pci [--shape plain|controller] [--store DIR] --build OUTDIR
        HOST ONLY. Writes OUTDIR/acts.c from the family's newest PLAY event for that kernel shape (store.current_play), builds the fixture
        tests/fixtures/c9_p5_player with its own build.sh (gcc -m32, GNU ld) and wraps the image as the box's guest module
        OUTDIR/player.mod. Prints the play id and the module's sha256. (This is the OLD absolute player, whose bytes the filed IP5 boots' module hashes pin;
        `--run` boots the position-independent player of C9-MAINT-15, build_module_pi, buildpi.sh.)
  python3 tools/contract/player.py --make-recorder DIR [--base REV] [--patch PATH]
        A SCRATCH CLONE of this repository at REV with the recorder diff applied and committed (the diff is filed as evidence).
        The recorder is never in the tree: the product box gets no new print.
  python3 tools/contract/player.py --family timer|pci [--shape ...] --run TAG --out DIR [--recorder DIR] [--ceiling S] [--provisional] [--fault WORD]
        GUEST. Builds the module, builds the body of the recorder clone on the lab guest (cached by commit), boots the module under
        it (one nested boot, the guest-wide lock, its own pidfile) and writes DIR/TAG-serial.txt. The first boot of a new kind is a
        WATCHED RUN under a PROVISIONAL ceiling the caller LABELS (--provisional); the repeats take a ceiling derived from it.
  python3 tools/contract/player.py --kernel plain|controller --run TAG --out DIR [--recorder DIR] [--ceiling S] [--provisional] [--fault WORD]
        GUEST. The lab's stock kernel booted to its init's line under the recorder clone's body (the TARGET recording): `plain` is
        the shape without a USB controller, `controller` the shape of C9-P3k (a controller and a read-only stick on the line).

  python3 tools/contract/player.py --family mem [--store DIR] --build OUTDIR
        C9-IP6a (the memory access kind). HOST ONLY. The act table is not a PLAY event: it is READ FROM THE ROWS of family LX68-MEM
        (R1 and R2: the reads the lab kernel's early boot makes below 1 MiB, each `reads N byte(s) at guest-physical 0xADDR`), builds the
        position-independent memory player (tests/fixtures/c9_p5_player/memplayer.c, buildmem.sh) and wraps it as OUTDIR/player.mod. An
        address no row names is never generated (`--addr 0xADDR` asks for one and is refused). `--family mem --run TAG --out DIR
        --recorder CLONE` boots it like any family (CLONE is the box under test: a scratch clone WITHOUT the recorder, since a read of RAM
        does not exit and a recorder would add nothing). tools/contract/tune.py --memory reads the serial.

  python3 tools/contract/player.py --family irq [--store DIR] --build OUTDIR
        C9-IP6b (the interrupt-wait kind). HOST ONLY. The act table is READ FROM THE ROWS of family LX68-DEVIRQ (R1: the controller's interrupt-line byte,
        R4: `issues N No-Op commands on the controller's command ring, each completion raising line L`), builds the position-independent interrupt
        player (tests/fixtures/c9_p5_player/irqplayer.c, buildirq.sh) and wraps it as OUTDIR/player.mod. A count no row states (`--count N`) is
        not generated. `--family irq --run TAG --out DIR --recorder CLONE` boots it on the nested qemu line WITH the controller (no stick: a stick
        adds port events the act does not ask for); CLONE is the box under test. tools/contract/tune.py --irq reads the serial.

Everything that can be done without the guest is done on the host. A boot waits for host memory (MemAvailable at least 1.5 GiB) and
for the guest's own conditions (zero nested qemu, enough free memory) and takes the guest's one-boot lock (tests/body_boot_guard.py's
LOCKED prefix); the caller wraps the whole command in the host's two locks. Nothing here edits a mask, a row or the box.
"""
import argparse
import hashlib
import os
import re
import subprocess
import sys
import time

try:
    from . import store as S
except ImportError:  # run as a script: tools/contract is sys.path[0]
    import store as S

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
FIXTURE = os.path.join(REPO, "tests", "fixtures", "c9_p5_player")
P3E_FIXTURE = os.path.join(REPO, "tests", "fixtures", "c9_p3e_linux")
EVID = os.path.join(REPO, "planning", "evidence",
                    "C9-IP5-THE-PLAYER-PLAYS-A-FAMILYS-ROWS-AGAINST-THE-BOX-AND-IS-TUNED-TO-THE-REAL-KERNELS-RECORDED-ACTS")
RECORDER_DIFF = os.path.join(EVID, "recorder-clone-diff.txt")

PLAYER_RAM_MIB = 16
PLAYER_CMDLINE = "player=1"
KERNEL_RAM_MIB = 128
KERNEL_CMDLINE = "console=ttyS0,115200 earlyprintk=serial,ttyS0,115200 rdinit=/init panic=-1"   # tests/test_c9_p3e_a CMDLINE
INIT_LINE = "INIT-LINE: hello from /init (pid 1) in the box"
END_RE = "BODY-HALT|BOX: FAIL|BOX: none"
HOST_MEM_FLOOR_KB = 1572864          # 1.5 GiB (the host rule: wait, retry, never stack boots)
WD = "<HOME>/ip5-w"            # the guest scratch folder; removed at the unit's close
SSH = ["<SSH-INVOCATION>", "-o", "StrictHostKeyChecking=no", "-o", "UserKnownHostsFile=/dev/null", "-o", "LogLevel=ERROR",
       "-o", "ConnectTimeout=15", "-o", "BatchMode=yes", "-i", os.path.expanduser("<KEYPATH>"), "<GUEST>"]
QEMU = "qemu-system-x86_64 -enable-kvm -cpu host -display none -no-reboot -m 256 -rtc base=utc"
STICK = WD + "/stick.img"
CONTROLLER = "-drive if=none,id=stick,file=%s,format=raw,readonly=on -device qemu-xhci -device usb-storage,drive=stick" % STICK
SHAPES = {"plain": "", "controller": CONTROLLER}


# ───────────────────────────────────────────────────────────────────────────────── the act table (host only)

def play_for(store_dir, family_name, shape="plain"):
    """The newest PLAY event of the family tuned to `shape`, read from the store (the only source the player has)."""
    fam = S.FAMILY_NAMES.get(family_name, family_name)
    if fam not in S.FAMILY_PORTS:
        raise SystemExit("player: family %r has no declared port set (known: %s)" % (family_name, ", ".join(sorted(S.FAMILY_NAMES))))
    st = S.load(store_dir)
    play = S.current_play(st, fam, shape)
    if play is None:
        raise SystemExit("player: the store %s holds no PLAY event for %s shape %s" % (store_dir, fam, shape))
    problems = S.validate(st, git=False)
    if problems:
        raise SystemExit("player: the store does not pass its own rules: %s" % problems[0])
    return play


def acts_c(play):
    """The C text of the act table of one PLAY event (struct act of tests/fixtures/c9_p5_player/player.c)."""
    rows = []
    for a in play["acts"]:
        until = a["until"]
        rows.append("    { 0x%xu, %du, 0x%xu, 0x%xu, 0x%x, %d, %d, %d, 0, 0, 0 },   /* %s */" % (
            a["value"] or 0, a["n"], until["mask"] if until else 0, until["want"] if until else 0, a["port"],
            0 if a["op"] == "OUT" else 1, a["size"], 1 if until else 0, a["row"]))
    return ("/* generated by tools/contract/player.py from PLAY %s of %s: do not edit */\n"
            "struct act { unsigned value, n, mask, want; unsigned short port; unsigned char op, size, until, p0, p1, p2; };\n"
            "const struct act ACTS[] = {\n%s\n};\n"
            "const unsigned NACTS = %du;\n") % (play["id"], play["family"], "\n".join(rows), len(play["acts"]))


# ───────────────────────────────────────────────────────────────────────────────── the memory kind (C9-IP6a)

MEM_FAMILY = "LX68-MEM"
MEM_READ_ROWS = ("LX68-MEM-R1", "LX68-MEM-R2")    # the rows whose act is a read the box must ANSWER (R3's read ends the guest and is never played)
MEM_ACT = re.compile(r"^reads ([124]) bytes? at guest-physical (0x[0-9a-fA-F]+)$")


def mem_acts(store_dir, addrs=None):
    """The memory act table, READ FROM THE ROWS of LX68-MEM named in MEM_READ_ROWS (each row's `act` is exactly `reads N byte(s) at
    guest-physical 0xADDR`). `addrs`, when given, is the list of addresses the caller wants played: an address that no such row names is
    refused, never generated. Returns [{"row", "addr", "size"}] in row order."""
    st = S.load(store_dir)
    rows = {ev.get("id"): ev for _fn, _ln, ev in st.events if ev.get("ev") == "ROW" and ev.get("family") == MEM_FAMILY}
    acts = []
    for rid in MEM_READ_ROWS:
        row = rows.get(rid)
        if row is None:
            raise SystemExit("player: the store %s has no row %s of family %s (the memory player's acts are read from it)" % (store_dir, rid, MEM_FAMILY))
        m = MEM_ACT.match(row["act"])
        if not m:
            raise SystemExit("player: the act of row %s is not `reads N byte(s) at guest-physical 0xADDR`: %r" % (rid, row["act"]))
        acts.append({"row": rid, "addr": int(m.group(2), 16), "size": int(m.group(1))})
    if addrs is not None:
        known = {a["addr"] for a in acts}
        for ad in addrs:
            if ad not in known:
                raise SystemExit("player: no row of %s names guest-physical 0x%x (the rows name %s); an address no row names is not generated" % (
                    MEM_FAMILY, ad, ", ".join("0x%x" % k for k in sorted(known))))
        acts = [a for a in acts if a["addr"] in set(addrs)]
    return acts


def macts_c(acts):
    """The C text of the memory act table (struct macta of tests/fixtures/c9_p5_player/memplayer.c)."""
    rows = "\n".join("    { 0x%xu, %du },   /* %s */" % (a["addr"], a["size"], a["row"]) for a in acts)
    return ("/* generated by tools/contract/player.py from the rows %s of %s: do not edit */\n"
            "struct macta { unsigned addr, size; };\n"
            "const struct macta MACTS[] __attribute__((visibility(\"hidden\"))) = {\n%s\n};\n"
            "const unsigned NMACTS __attribute__((visibility(\"hidden\"))) = %du;\n") % (
                ", ".join(a["row"] for a in acts), MEM_FAMILY, rows, len(acts))


def build_mem_module(acts, outdir, base="0x100000"):
    """Build the memory player for `acts` into outdir: returns the path of player.mod. Host only (gcc -m32, GNU ld, python3)."""
    os.makedirs(outdir, exist_ok=True)
    cfile = os.path.join(outdir, "macts.c")
    with open(cfile, "w") as f:
        f.write(macts_c(acts))
    r = subprocess.run(["bash", os.path.join(FIXTURE, "buildmem.sh"), outdir, cfile, base], capture_output=True, timeout=300)
    if r.returncode != 0:
        raise SystemExit("player: the memory fixture did not build:\n" + r.stdout.decode(errors="replace") + r.stderr.decode(errors="replace"))
    mod = os.path.join(outdir, "player.mod")
    r = subprocess.run([sys.executable, os.path.join(FIXTURE, "mkmod.py"), os.path.join(outdir, "memplayer.img"), PLAYER_CMDLINE,
                        str(PLAYER_RAM_MIB), mod], capture_output=True, timeout=60)
    if r.returncode != 0:
        raise SystemExit("player: mkmod failed: " + r.stderr.decode(errors="replace"))
    return mod


# ───────────────────────────────────────────────────────────────────────────────── the interrupt-wait kind (C9-IP6b)

IRQ_FAMILY = "LX68-DEVIRQ"
IRQ_LINE_ROW = "LX68-DEVIRQ-R1"      # `reads the controller's interrupt-line byte (L) and the PIIX3's four route entries`
IRQ_ACT_ROW = "LX68-DEVIRQ-R4"       # `issues N No-Op commands on the controller's command ring, each completion raising line L`
IRQ_LINE_ACT = re.compile(r"^reads the controller's interrupt-line byte \((\d+)\) and the PIIX3's four route entries$")
IRQ_ACT = re.compile(r"^issues (\d+) No-Op commands on the controller's command ring, each completion raising line (\d+)$")
IRQ_EXTRA = "-device qemu-xhci"      # the controller on the line, no stick (a stick adds port events the act does not ask for)


def irq_acts(store_dir, count=None):
    """The interrupt-wait act table, READ FROM THE ROWS of LX68-DEVIRQ: [{"row", "n", "line"}]. R4's act states N and the line, R1's states the line the
    chipset routes; the two must agree. `count`, when given, is the number the caller wants: a number the row does not state is refused, never generated."""
    st = S.load(store_dir)
    rows = {ev.get("id"): ev for _fn, _ln, ev in st.events if ev.get("ev") == "ROW" and ev.get("family") == IRQ_FAMILY}
    for rid in (IRQ_LINE_ROW, IRQ_ACT_ROW):
        if rid not in rows:
            raise SystemExit("player: the store %s has no row %s of family %s (the interrupt player's act is read from it)" % (store_dir, rid, IRQ_FAMILY))
    m1 = IRQ_LINE_ACT.match(rows[IRQ_LINE_ROW]["act"])
    m4 = IRQ_ACT.match(rows[IRQ_ACT_ROW]["act"])
    if not m1:
        raise SystemExit("player: the act of row %s is not `reads the controller's interrupt-line byte (L) and the PIIX3's four route entries`: %r" % (
            IRQ_LINE_ROW, rows[IRQ_LINE_ROW]["act"]))
    if not m4:
        raise SystemExit("player: the act of row %s is not `issues N No-Op commands on the controller's command ring, each completion raising line L`: %r" % (
            IRQ_ACT_ROW, rows[IRQ_ACT_ROW]["act"]))
    n, line = int(m4.group(1)), int(m4.group(2))
    if int(m1.group(1)) != line:
        raise SystemExit("player: row %s names line %s and row %s names line %d" % (IRQ_LINE_ROW, m1.group(1), IRQ_ACT_ROW, line))
    if count is not None and count != n:
        raise SystemExit("player: no row of %s states %d commands (row %s states %d); a count no row states is not generated" % (IRQ_FAMILY, count, IRQ_ACT_ROW, n))
    return [{"row": IRQ_ACT_ROW, "n": n, "line": line}]


def iacts_c(acts):
    """The C text of the interrupt act table (struct iact of tests/fixtures/c9_p5_player/irqplayer.c)."""
    rows = "\n".join("    { %du, %du },   /* %s */" % (a["n"], a["line"], a["row"]) for a in acts)
    return ("/* generated by tools/contract/player.py from the rows %s and %s of %s: do not edit */\n"
            "struct iact { unsigned n, line; };\n"
            "const struct iact IACTS[] __attribute__((visibility(\"hidden\"))) = {\n%s\n};\n"
            "const unsigned NIACTS __attribute__((visibility(\"hidden\"))) = %du;\n") % (IRQ_LINE_ROW, IRQ_ACT_ROW, IRQ_FAMILY, rows, len(acts))


def build_irq_module(acts, outdir, base="0x100000"):
    """Build the interrupt player for `acts` into outdir: returns the path of player.mod. Host only (gcc -m32, GNU ld, objcopy, python3)."""
    os.makedirs(outdir, exist_ok=True)
    cfile = os.path.join(outdir, "iacts.c")
    with open(cfile, "w") as f:
        f.write(iacts_c(acts))
    r = subprocess.run(["bash", os.path.join(FIXTURE, "buildirq.sh"), outdir, cfile, base], capture_output=True, timeout=300)
    if r.returncode != 0:
        raise SystemExit("player: the interrupt fixture did not build:\n" + r.stdout.decode(errors="replace") + r.stderr.decode(errors="replace"))
    mod = os.path.join(outdir, "player.mod")
    r = subprocess.run([sys.executable, os.path.join(FIXTURE, "mkmod.py"), os.path.join(outdir, "irqplayer.img"), PLAYER_CMDLINE,
                        str(PLAYER_RAM_MIB), mod], capture_output=True, timeout=60)
    if r.returncode != 0:
        raise SystemExit("player: mkmod failed: " + r.stderr.decode(errors="replace"))
    return mod


def build_module(play, outdir):
    """Build the player for `play` into outdir: returns the path of player.mod. Host only (gcc -m32, GNU ld, python3)."""
    os.makedirs(outdir, exist_ok=True)
    acts = os.path.join(outdir, "acts.c")
    with open(acts, "w") as f:
        f.write(acts_c(play))
    r = subprocess.run(["bash", os.path.join(FIXTURE, "build.sh"), outdir, acts], capture_output=True, timeout=300)
    if r.returncode != 0:
        raise SystemExit("player: the fixture did not build:\n" + r.stdout.decode(errors="replace") + r.stderr.decode(errors="replace"))
    mod = os.path.join(outdir, "player.mod")
    r = subprocess.run([sys.executable, os.path.join(FIXTURE, "mkmod.py"), os.path.join(outdir, "player.img"), PLAYER_CMDLINE,
                        str(PLAYER_RAM_MIB), mod], capture_output=True, timeout=60)
    if r.returncode != 0:
        raise SystemExit("player: mkmod failed: " + r.stderr.decode(errors="replace"))
    return mod


def build_module_pi(play, outdir, base="0x100000"):
    """C9-MAINT-15. Build the POSITION-INDEPENDENT player for `play` into outdir: returns the path of player.mod. Host only (gcc -m32, GNU ld, objcopy, python3).
    The layout of C9-IP6a tells a guest its RAM at the host-physical base, and the old player (build_module) is linked to one address with a fixed stack, so it
    cannot run there; this one finds its own base. It prints the same lines. `build_module` is untouched (the filed IP5 boots' module hashes pin its bytes); the
    optional `base` links the image at another address (the host test of position independence links it at two)."""
    os.makedirs(outdir, exist_ok=True)
    acts = os.path.join(outdir, "acts.c")
    with open(acts, "w") as f:
        f.write(acts_c(play))
    r = subprocess.run(["bash", os.path.join(FIXTURE, "buildpi.sh"), outdir, acts, base], capture_output=True, timeout=300)
    if r.returncode != 0:
        raise SystemExit("player: the position-independent fixture did not build:\n" + r.stdout.decode(errors="replace") + r.stderr.decode(errors="replace"))
    mod = os.path.join(outdir, "player.mod")
    r = subprocess.run([sys.executable, os.path.join(FIXTURE, "mkmod.py"), os.path.join(outdir, "playerpi.img"), PLAYER_CMDLINE,
                        str(PLAYER_RAM_MIB), mod], capture_output=True, timeout=60)
    if r.returncode != 0:
        raise SystemExit("player: mkmod failed: " + r.stderr.decode(errors="replace"))
    return mod


def sha256_file(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


# ───────────────────────────────────────────────────────────────────────────────── the recorder clone (scratch only)

def make_recorder(dest, base="HEAD", patch=RECORDER_DIFF):
    """A scratch clone of this repository at `base` with the recorder diff applied and committed. Returns the clone's commit."""
    if os.path.exists(dest):
        raise SystemExit("player: %s exists; a recorder clone is made fresh" % dest)
    if os.path.realpath(dest).startswith(os.path.realpath(REPO) + os.sep):
        raise SystemExit("player: a recorder clone is never inside the tree")
    rev = subprocess.run(["git", "-C", REPO, "rev-parse", base], capture_output=True, check=True).stdout.decode().strip()
    for cmd in (["git", "clone", "-q", "--shared", "--no-checkout", REPO, dest],
                ["git", "-C", dest, "checkout", "-q", rev],
                ["git", "-C", dest, "apply", os.path.abspath(patch)],
                ["git", "-C", dest, "-c", "user.name=ip5", "-c", "user.email=ip5@scratch", "commit", "-q", "-am",
                 "C9-IP5 recorder (scratch clone only)"]):
        r = subprocess.run(cmd, capture_output=True)
        if r.returncode != 0:
            raise SystemExit("player: %s failed: %s" % (" ".join(cmd[:4]), r.stderr.decode(errors="replace")))
    return subprocess.run(["git", "-C", dest, "rev-parse", "HEAD"], capture_output=True, check=True).stdout.decode().strip()


# ───────────────────────────────────────────────────────────────────────────────── the guest (boots)

def ssh(cmd, timeout=120, data=None):
    return subprocess.run(SSH + [cmd], capture_output=True, timeout=timeout, input=data)


def require_guest():
    r = ssh("uname -r; command -v qemu-system-x86_64 >/dev/null && echo QEMU; sudo -n true && echo SUDO; command -v gcc >/dev/null && echo GCC", timeout=40)
    out = r.stdout.decode(errors="replace")
    if r.returncode != 0 or "6.8.0-134-generic" not in out or "QEMU" not in out or "SUDO" not in out or "GCC" not in out:
        raise SystemExit("player: the pinned guest (6.8.0-134-generic) is not reachable over <SSH-INVOCATION>: %r" % out[:200])


def host_wait(limit_s=3600):
    waited = 0
    while True:
        avail = 0
        with open("/proc/meminfo") as fh:
            for ln in fh:
                if ln.startswith("MemAvailable"):
                    avail = int(ln.split()[1])
        if avail >= HOST_MEM_FLOOR_KB:
            sys.stderr.write("host MemAvailable %d kB ok after %d s\n" % (avail, waited))
            return avail
        if waited >= limit_s:
            raise SystemExit("player: host MemAvailable %d kB below the floor after %d s" % (avail, waited))
        time.sleep(20)
        waited += 20


def _tar(paths, root):
    return subprocess.run(["tar", "-czf", "-", "--exclude=__pycache__", "-C", root] + paths, capture_output=True, check=True).stdout


def build_body(srcroot, fault=""):
    """Build the body of the clone `srcroot` on the guest (cached by the clone's commit and the build.sh FAULT word, a -D<FAULT> flag:
    the real alternate compiled build of a plant); returns the guest folder holding body.img."""
    head = subprocess.run(["git", "-C", srcroot, "rev-parse", "HEAD"], capture_output=True, check=True).stdout.decode().strip()
    st = subprocess.run(["git", "-C", srcroot, "status", "--porcelain", "--untracked-files=no"], capture_output=True, check=True).stdout.decode().strip()
    if st:
        raise SystemExit("player: the clone tree is not committed: " + st)
    if fault and not re.fullmatch(r"[A-Z0-9_]+", fault):
        raise SystemExit("player: a fault word is upper-case letters, digits and underscores: %r" % fault)
    key = head[:12]
    out = "%s/out-%s%s" % (WD, key, "-" + fault if fault else "")
    if "HAVE" not in ssh("test -f %s/body.img && echo HAVE" % out, timeout=40).stdout.decode():
        r = ssh("mkdir -p %s && rm -rf %s/s-%s && mkdir -p %s/s-%s && tar -xzf - -C %s/s-%s" % (WD, WD, key, WD, key, WD, key),
                timeout=180, data=_tar(["src"], srcroot))
        if r.returncode != 0:
            raise SystemExit("player: seeding the guest failed: " + r.stderr.decode(errors="replace"))
        r = ssh("cd %s/s-%s/src && if [ -d awigos/body ]; then cd awigos; fi && nice -n 5 bash body/build.sh body %s '%s' > %s.log 2>&1; echo rc=$?" % (WD, key, out, fault, out), timeout=900)
        if "rc=0" not in r.stdout.decode():
            raise SystemExit("player: the guest build failed:\n" + ssh("tail -40 %s.log" % out, timeout=40).stdout.decode(errors="replace"))
    return out


def kernel_module():
    """The stock kernel's guest module (the lab's own /boot kernel, READ and never modified; the P3e fixture's recipe). Cached on the guest."""
    mod = "%s/kernel-module.img" % WD
    if "HAVE" in ssh("test -f %s && echo HAVE" % mod, timeout=40).stdout.decode():
        return mod
    r = ssh("mkdir -p %s/fx && tar -xzf - -C %s/fx" % (WD, WD), timeout=120, data=_tar(["tests/fixtures/c9_p3e_linux"], REPO))
    if r.returncode != 0:
        raise SystemExit("player: seeding the kernel fixture failed")
    r = ssh("sudo -n cp /boot/vmlinuz-6.8.0-134-generic %s/vmlinuz && sudo -n chown ubuntu %s/vmlinuz && cd %s/fx/tests/fixtures/c9_p3e_linux && "
            "bash build.sh %s/vmlinuz '%s' %d %s" % (WD, WD, WD, WD, KERNEL_CMDLINE, KERNEL_RAM_MIB, mod), timeout=300)
    if r.returncode != 0:
        raise SystemExit("player: the kernel module did not build: " + r.stdout.decode(errors="replace") + r.stderr.decode(errors="replace"))
    return mod


def push(local, remote):
    with open(local, "rb") as fh:
        r = ssh("cat > %s" % remote, timeout=120, data=fh.read())
    if r.returncode != 0:
        raise SystemExit("player: push failed: " + r.stderr.decode(errors="replace"))


BOOT_SCRIPT = r'''
READY=0; AVAIL=0; NESTED=1
for _k in $(seq 1 20); do
  AVAIL=$(free -m | awk '/Mem:/{print $7}'); NESTED=$(pgrep -c -x qemu-system-x86)
  if [ "$AVAIL" -ge 1000 ] && [ "$NESTED" -eq 0 ]; then READY=1; break; fi
  sleep 15
done
[ "$READY" -eq 1 ] || { echo BOOT-SKIPPED avail=$AVAIL nested=$NESTED; exit 0; }
rm -f @SER@ @PIDF@
( flock -w 3600 @LOCK@ setsid sudo -n timeout --signal=KILL @CEIL@ @QEMU@ @EXTRA@ -serial file:@SER@ -kernel @OUT@/body.img -initrd @MOD@ -pidfile @PIDF@ </dev/null >/dev/null 2>&1 & )
for _i in $(seq 1 36000); do [ -f @PIDF@ ] && break; sleep 0.1; done
T0=$(date +%s.%N)
ENDED=ceiling
while :; do
  if grep -aqE '@ENDRE@' @SER@ 2>/dev/null; then ENDED=marker; break; fi
  _p=$(sudo -n cat @PIDF@ 2>/dev/null); if [ -z "$_p" ] || ! sudo -n kill -0 "$_p" 2>/dev/null; then ENDED=qemu-exited; break; fi
  NOW=$(date +%s.%N); if [ "$(echo "$NOW - $T0 > @WAIT@" | bc -l)" = 1 ]; then break; fi
  sleep 0.1
done
T1=$(date +%s.%N)
echo ENDED=$ENDED ELAPSED=$(echo "$T1 - $T0" | bc -l)
sleep 1
_p=$(sudo -n cat @PIDF@ 2>/dev/null || true); if [ -n "$_p" ] && grep -qaF -- @PIDF@ /proc/$_p/cmdline 2>/dev/null; then sudo -n kill -9 $_p 2>/dev/null || true; fi; sudo -n rm -f @PIDF@
echo ===SERIAL===
cat @SER@ | tr -d '\r'
'''


def boot(out, module, tag, wait_s, extra=""):
    """One nested boot of `out`/body.img with the guest module `module` (a guest path). The boot law: host memory floor, the guest's
    zero-nested and free-memory wait, the guest-wide one-boot lock, this boot's own -pidfile, stopped only by its own pid. The boot
    ends on END_RE in the serial or after `wait_s` seconds of its own clock (a ceiling is never made longer to pass).
    Returns {"serial", "elapsed", "ended"}."""
    sys.path.insert(0, os.path.join(REPO, "tests"))
    import body_boot_guard as bbg
    host_wait()
    ser, pidf = "%s/serial-%s.txt" % (WD, tag), "%s/qemu-%s.pid" % (WD, tag)
    rep = {"@SER@": ser, "@PIDF@": pidf, "@LOCK@": bbg.GUEST_LOCK, "@CEIL@": str(int(wait_s) + 95), "@QEMU@": QEMU, "@EXTRA@": extra,
           "@OUT@": out, "@MOD@": module, "@WAIT@": str(wait_s), "@ENDRE@": END_RE}
    script = BOOT_SCRIPT
    for k in sorted(rep, key=len, reverse=True):
        script = script.replace(k, rep[k])
    t0 = time.time()
    r = ssh("bash -s", timeout=int(wait_s) + bbg.LOCK_WAIT_S + 300, data=script.encode())
    txt = r.stdout.decode(errors="replace")
    if "BOOT-SKIPPED" in txt:
        raise SystemExit("player: boot skipped as unsafe on the guest: " + txt[:200])
    head, _, serial = txt.partition("===SERIAL===\n")
    m = re.search(r"ENDED=(\S+) ELAPSED=([0-9.]+)", head)
    ended, elapsed = (m.group(1), float(m.group(2))) if m else ("unknown", -1.0)
    sys.stderr.write("driver wall %.1f s; ended=%s elapsed=%.2f s (ceiling %s s)\n" % (time.time() - t0, ended, elapsed, wait_s))
    ssh("rm -f %s" % ser, timeout=40)
    return {"serial": serial, "elapsed": elapsed, "ended": ended}


def save_boot(b, outdir, tag, header_extra):
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "%s-serial.txt" % tag)
    with open(path, "w") as f:
        f.write("# boot %s: ended=%s elapsed=%.2f s (guest clock: the qemu's pidfile to the marker, its exit or the ceiling) %s\n" % (
            tag, b["ended"], b["elapsed"], header_extra))
        f.write(b["serial"])
    return path


def main(argv=None):
    ap = argparse.ArgumentParser(description="C9-IP5: the player (a family's PLAY events as a tiny guest) and its recorder.")
    ap.add_argument("--family")
    ap.add_argument("--kernel", choices=sorted(SHAPES))
    ap.add_argument("--shape", choices=sorted(SHAPES), default="plain", help="the kernel shape the family's PLAY is tuned to")
    ap.add_argument("--store", default=S.DEFAULT_STORE)
    ap.add_argument("--build", metavar="OUTDIR")
    ap.add_argument("--make-recorder", metavar="DIR")
    ap.add_argument("--base", default="HEAD")
    ap.add_argument("--patch", default=RECORDER_DIFF)
    ap.add_argument("--run", metavar="TAG")
    ap.add_argument("--out", default=".")
    ap.add_argument("--recorder", help="the recorder clone (made by --make-recorder)")
    ap.add_argument("--addr", type=lambda v: int(v, 0), action="append", help="(--family mem) play only this guest-physical address: refused when no row names it")
    ap.add_argument("--count", type=int, help="(--family irq) the number of commands to issue: refused when no row states it")
    ap.add_argument("--fault", default="", help="a build.sh FAULT word (a plant's real alternate build), e.g. PLANT_BOX_PIT_HOST_STAMP")
    ap.add_argument("--ceiling", type=float, default=60.0)
    ap.add_argument("--provisional", action="store_true", help="LABEL this ceiling an estimate (a watched run)")
    a = ap.parse_args(argv)
    if a.make_recorder:
        print("recorder clone %s at commit %s" % (a.make_recorder, make_recorder(a.make_recorder, a.base, a.patch)))
        return 0
    if a.family == "mem" and a.build:
        acts = mem_acts(a.store, a.addr)
        mod = build_mem_module(acts, a.build)
        print("MEM %s (%d acts: %s) -> %s sha256 %s" % (MEM_FAMILY, len(acts), ", ".join("%s 0x%x" % (x["row"], x["addr"]) for x in acts), mod, sha256_file(mod)))
        return 0
    if a.family == "irq" and a.build:
        acts = irq_acts(a.store, a.count)
        mod = build_irq_module(acts, a.build)
        print("IRQ %s (%d acts: %s) -> %s sha256 %s" % (IRQ_FAMILY, len(acts), ", ".join("%s n=%d line=%d" % (x["row"], x["n"], x["line"]) for x in acts), mod, sha256_file(mod)))
        return 0
    if a.family and a.build:
        play = play_for(a.store, a.family, a.shape)
        mod = build_module(play, a.build)
        print("PLAY %s (%d acts) -> %s sha256 %s" % (play["id"], len(play["acts"]), mod, sha256_file(mod)))
        return 0
    if a.run and (a.family or a.kernel):
        if not a.recorder:
            raise SystemExit("player: --run needs --recorder (a clone made by --make-recorder)")
        require_guest()
        out = build_body(os.path.abspath(a.recorder), a.fault)
        ssh("mkdir -p %s && test -f %s || truncate -s 1M %s" % (WD, STICK, STICK), timeout=40)
        if a.family == "mem":
            import tempfile
            bdir = tempfile.mkdtemp(prefix="ip6a-player-")
            acts = mem_acts(a.store, a.addr)
            local = build_mem_module(acts, bdir)
            mod = "%s/mod-%s.img" % (WD, a.run)
            push(local, mod)
            extra, what = SHAPES["plain"], "memory player %s rows %s module sha256 %s" % (MEM_FAMILY, ",".join(x["row"] for x in acts), sha256_file(local))
        elif a.family == "irq":
            import tempfile
            bdir = tempfile.mkdtemp(prefix="ip6b-player-")
            acts = irq_acts(a.store, a.count)
            local = build_irq_module(acts, bdir)
            mod = "%s/mod-%s.img" % (WD, a.run)
            push(local, mod)
            extra, what = IRQ_EXTRA, "interrupt player %s rows %s,%s n=%d module sha256 %s" % (IRQ_FAMILY, IRQ_LINE_ROW, IRQ_ACT_ROW, acts[0]["n"], sha256_file(local))
        elif a.family:
            play = play_for(a.store, a.family, a.shape)
            import tempfile
            bdir = tempfile.mkdtemp(prefix="ip5-player-")
            local = build_module_pi(play, bdir)       # C9-MAINT-15: the lab-run path boots the position-independent player
            mod = "%s/mod-%s.img" % (WD, a.run)
            push(local, mod)
            extra, what = SHAPES[a.shape], "player %s %s shape %s module sha256 %s" % (play["family"], play["id"], a.shape, sha256_file(local))
        else:
            mod, extra, what = kernel_module(), SHAPES[a.kernel], "stock kernel shape %s" % a.kernel
        b = boot(out, mod, a.run, a.ceiling, extra)
        if a.family:
            import shutil
            shutil.rmtree(bdir, ignore_errors=True)
        path = save_boot(b, a.out, a.run, "ceiling=%s%s %s recorder=%s" % (
            a.ceiling, " PROVISIONAL" if a.provisional else "", what + (" fault=" + a.fault if a.fault else ""), os.path.abspath(a.recorder)))
        print("BOOT %s ended=%s elapsed=%.2f -> %s" % (a.run, b["ended"], b["elapsed"], path))
        return 0
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
