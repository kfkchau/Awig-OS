#!/bin/bash
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · machine register. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
# C9-P2i — ONE COMMAND MAKES THE STICK (planning/exec/C9-P2i-THE-OWNERS-FIRST-BOOT.md §2.1, A0/A1, RE-MINT 1;
# design/61 B1 v0.16; archi :6116 option C). Run FROM THIS HOST. It exports one commit (default HEAD) as a
# clean tree, carries it into the pinned lab guest, and there restates, step for step and in the same order,
# the build P1k's A4 `setUpClass` performs (tests/test_c9_p1k_probe_on_the_stick.py: `_seed`, `_build`,
# `_probe_tree`, `_mkseg`, the stage copy, then tools/probe/mkprobe.sh). It copies the one file, probe.img,
# back to <out-file> on the host and prints the commit, the size and the sha256. Build only: no src/ edit, no
# package install, no boot, and NO BLOCK DEVICE is opened by this tool on the host; the guest's mkprobe.sh
# attaches loops to its own scratch file only (its own loop conditions). NON-GOAL: no offensive capability.
# Validate by building and reading. Full declaration: SCOPE-STATEMENT.md.
#
# THE SEGMENT IS A PINNED INPUT (archi :6116; AWIG-SW6E PART 6, sitting 1, archi's [A3]). The segment (probeseg.img) is a CUT RECORD that the old part cut: its rows carry the time they were cut, so two cuts differ.
# THIS TOOL NO LONGER CUTS ONE. The stick's making takes the segment ONLY as a KEPT INPUT FILE named with its hash by the sidecar beside it. B1's byte-identical rebuild certifies the BUILT artifacts and the ASSEMBLY;
# the segment is named by its sha.
#   --segment <file> REQUIRED (no --segment is refused at once, exit 2, before any guest call). The tool NEVER cuts. It REFUSES (exit 6, the reason named) unless sha256(<file>) equals
#                    the sidecar's segment line (checked before any build) AND the core, sealed and probetree
#                    it has just built equal the sidecar's three. Same commit + same pinned segment => a
#                    byte-identical stick. The sidecar <file>.sidecar holds four lines:
#                        core <sha256>  sealed <sha256>  probetree <sha256>  segment <sha256>
#                    The sidecar is the tool's own provenance check, not a reading of
#                    the segment's rows; the body's own walker (C9-P1f) proves the rows at boot.
#
# THE STEPS, AND THE ONE NAMED DIFFERENCE FROM P1k's A4 (A0):
#   1 seed     P1k tars the WORKING TREE (src tests tools/probe, minus __pycache__); this tool exports the
#              COMMIT with `git archive` (same three roots). Same bytes whenever the working tree equals the
#              commit for those roots; the commit is the stated input, so two runs name one source.
#   2 build    cd clean/src/awigos && LEDGER=1 bash body/build.sh body <out>                     (P1k _build)
#   3 tree     cd clean && AWIGOS_PROBETREE=1 AWIGOS_RUNMOD=<P1k RUNMOD> PYTHONPATH=src
#              python3 src/awigos/body/mkdisk.py <probetree.img>                                (P1k _probe_tree)
#   4 segment  the built three compared with the sidecar; the kept segment file carried in, its sha re-checked
#   5 stage    cp probetree.img probeseg.img into <out>       (mkprobe.sh's HAVE_PROBE_EXTRA presence-switch)
#   6 stick    bash clean/tools/probe/mkprobe.sh <out> <work> <probe.img>
#   7 carry    scp probe.img to <out-file>; the host re-hashes it and must equal the guest's hash.
#   1c copy    (AWIG-SW6E SK-1, ONLY with --shell; after 1 and before 2) the stick carries the LAW OF ITS OWN COMMIT: tools/probe/stick_copy.py makes the chain's copy on the HOST from `git archive` of the
#              commit (never the working tree; the chain's steps 1, 2a, 3, 4 with the flags of planning/method/AWIG-CHAIN-FLAGS.txt; the shell's texts maker over THAT copy), and the build's ONE check
#              (stick_copy.py check) REFUSES a copy whose record names another commit, whose seed is not the commit's own, or whose files are not the record's. The checked copy replaces the guest seed's
#              experiment/shell/copy/ and texts/ (the tree keeps no copy since build 1B-2: a seed of an earlier commit may still carry the kept copy of 21 Nov, removed in the guest first; the made copy stands in the one place on the host); the guest recomputes the sha256 of the carried list and it must
#              equal the record's. The record and the list of every file's sha256 are written beside the image (<out-file>.copy-record, <out-file>.copy-files) and the record is printed.
#              Why on the host: the chain reads its inputs from the commit's own tree (the held world, the stream copy, the blobs, the flags file, the side file), needs 1.5 GB of memory and takes about a quarter of an hour; the guest holds none of them.
#
# Usage:  tools/probe/make-stick.sh <out-file> [commit] --segment <probeseg.img> [--box] [--shell]
#         --box  (AWIG-SH1 P5I) builds the stick's ONE WORKER first (tools/probe/box/build-worker.sh, in the guest) so mkprobe.sh carries it once with its digest;
#                without it the stick is today's, byte for byte.
#         --shell (AWIG-SH1 S3A) carries the SHELL's tree in place of src and tests: the seed gains experiment/shell, tools/constitution and tools/refound,
#                and step 3 writes probetree.img from the one list named below (SHELL_TREE_LIST) plus ONE stamp, STICK-STAMP, that holds the source commit
#                and one line end and nothing else (no time, no hash of a file), so the tree's digest covers it and two builds of one commit are one image;
#                without it the stick is today's, byte for byte (step 3 is the P1k line, unchanged).
#                (AWIG-SW6-T3) under --shell the stick ALSO carries the record disk's image as one more module (step 5c, the record-disk maker of the lab, then mkprobe.sh loads it as the module recdisk),
#                and the tree gains ONE file, experiment/shell/store-folder.txt, whose one line is the folder where the shell stores each written act (never a file of the repository).
# Exit:   0 made · 2 refused arguments · 3 guest kernel not pinned · 4 a build step failed · 5 a carry's sha
#         differed · 6 the pinned segment refused (sidecar missing/malformed, segment sha, or built shas)
#         · 7 the chain's copy refused (the record names another commit, the seed is not the commit's, a file is not the record's)
# Env:    MAKE_STICK_GUEST_DIR  the guest scratch folder (default <HOME>/make-stick-<pid>); removed at
#                               the end unless MAKE_STICK_KEEP=1. A test names its own.
#         MAKE_STICK_COPY_DIR   (--shell) the host folder of the chain's copy (default: THE ONE PLACE, the folder of the commit's seed under the made-copies folder, stick_copy.py place; this variable is for a scratch run). A folder that already holds
#                               STICK-COPY-RECORD.txt is not made again: it is CHECKED against the commit and carried (the way to build twice from one copy).
set -euo pipefail

USAGE="usage: make-stick.sh <out-file> [commit] --segment <probeseg.img> [--box] [--shell]"
POS=()
SEGFILE=""
BOX=""
SHELLTREE=""
while [ $# -gt 0 ]; do
    case "$1" in
        --segment) [ $# -ge 2 ] || { echo "REFUSED: --segment needs a file. $USAGE" >&2; exit 2; }
                   SEGFILE="$2"; shift 2 ;;
        --segment=*) SEGFILE="${1#--segment=}"; shift ;;
        --box) BOX=1; shift ;;
        --shell) SHELLTREE=1; shift ;;
        -*) echo "REFUSED: unknown option $1. $USAGE" >&2; exit 2 ;;
        *) POS+=("$1"); shift ;;
    esac
done
[ "${#POS[@]}" -ge 1 ] && [ "${#POS[@]}" -le 2 ] || { echo "REFUSED: $USAGE" >&2; exit 2; }
[ -n "$SEGFILE" ] || { echo "REFUSED: --segment <probeseg.img> is required: the stick's making takes the segment only as a kept input file named with its hash, and never cuts one. $USAGE" >&2; exit 2; }
OUTFILE="${POS[0]}"
REV="${POS[1]:-HEAD}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
RUNMOD="test_c9_p1k_probe_on_the_stick.TestRunProbeOnBody"   # P1k's RUNMOD, the probe tree's named run class
# THE SHELL's TREE (AWIG-SH1 S3A; read only under --shell). THE ONE LIST, named once: a name that ends in / is a folder carried whole, a name with * is a
# pattern over one folder, any other name is one file. Never a file under src/, tests/, experiment/shell/tests/ or experiment/shell/make/ (step 3 refuses it).
SHELL_SEED_ROOTS="experiment/shell tools/constitution tools/refound experiment/base experiment/kit experiment/calc experiment/tower experiment/bookings experiment/clock experiment/notes experiment/counter experiment/tasks experiment/snake experiment/stones experiment/layers"
SHELL_TREE_LIST="experiment/shell/shell.py experiment/shell/shell_*.py experiment/shell/writer.py experiment/shell/start.py experiment/shell/mr_live.py experiment/shell/mr_engine.py experiment/shell/colours.tsv experiment/shell/copy/ experiment/shell/texts/ experiment/shell/programs/ \
experiment/base/*.py experiment/kit/*.py experiment/kit/*.tsv experiment/calc/*.py experiment/calc/*.tsv experiment/tower/*.py experiment/tower/*.tsv \
experiment/bookings/*.py experiment/bookings/*.tsv experiment/clock/*.py experiment/clock/*.tsv experiment/notes/*.py experiment/notes/*.tsv \
experiment/counter/*.py experiment/counter/*.tsv experiment/tasks/*.py experiment/tasks/*.tsv experiment/stones/*.py experiment/stones/*.tsv \
experiment/layers/*.py experiment/layers/*.tsv experiment/snake/game.py experiment/snake/readings.py experiment/snake/typed.py \
experiment/snake/MEANINGS.tsv \
tools/constitution/births.py tools/constitution/born_in_candidate.py tools/constitution/code_registrations.py tools/constitution/kept_old_code.py tools/refound/kept_old_gate.py tools/constitution/live_reading.py tools/constitution/key_state_reader.py tools/constitution/old_prior_act_readings.py tools/constitution/derivation_reader.py \
tools/constitution/rules_as_regions.py tools/constitution/sw6e_comparison.py tools/refound/new_founding.py tools/refound/table_gen.py tools/refound/lift.py tools/refound/names_audit.py \
tools/refound/df1_value_check.py tools/refound/papers_tables.py tools/refound/translate.py tools/refound/rule_table.py \
tools/constitution/__init__.py tools/constitution/write_acts.py tools/constitution/copy_reader.py tools/constitution/scenarios.py tools/constitution/loop.py tools/constitution/words.py \
tools/constitution/region_query.py tools/constitution/region_store.py tools/constitution/vocab_world.py tools/constitution/row_check.py \
tools/constitution/reader.py tools/constitution/declared_in_record.py tools/constitution/one_writer.py tools/constitution/grant_rows.py tools/refound/line_form.py tools/refound/time_codec.py"
SHELL_COPY_PATH="experiment/shell/copy"                     # (AWIG-SW6E SK-1) the chain's copy of the commit, at the path the shell reads (/rec/experiment/shell/copy)
SHELL_TEXTS_PATH="experiment/shell/texts"                   # (AWIG-SW6E SK-1) the shell's texts made over that copy at the build
SHELL_PROGRAMS_PATH="experiment/shell/programs"             # (AWIG-SW6E PR-1) the programs' rows made over that copy and those texts at the build (the kept rows of the seed are removed in the guest first)
COPY_RECORD="STICK-COPY-RECORD.txt"; COPY_FILES="STICK-COPY-FILES.sha256"     # the record stick_copy.py writes and checks, and the list of every carried file's sha256
STICK_STAMP="STICK-STAMP"                                   # the stamp's path in the tree, served at /rec/STICK-STAMP; its bytes: the commit and one line end
SHELL_STORE_PATH="experiment/shell/store-folder.txt"        # (AWIG-SW6-T3) the ONE file the tree gains under --shell: the shell reads its first line at its start as the store folder
SHELL_STORE_FOLDER="/rec/store"                             # (AWIG-SW6-T3) that folder, in the record the memory image holds: the tree step writes it as the file's one line
GD="${MAKE_STICK_GUEST_DIR:-<HOME>/make-stick-$$}"
case "$GD" in
    <HOME>/?*) ;;
    *) echo "REFUSED: MAKE_STICK_GUEST_DIR must be a folder under <HOME>/ (got: $GD)" >&2; exit 2 ;;
esac
case "$GD" in *[[:space:]\;\&\|\$\`\'\"\\*?]*|*..*) echo "REFUSED: unsafe guest dir: $GD" >&2; exit 2 ;; esac

refuse6() { echo "REFUSED (pinned segment): $1" >&2; echo "NO STICK WRITTEN" >&2; exit 6; }
sha_of() { sha256sum "$1" | cut -d' ' -f1; }

PIN_CORE=""; PIN_SEALED=""; PIN_TREE=""; PIN_SEGMENT=""; SEG_SHA=""
if [ -n "$SEGFILE" ]; then
    # the pinned segment, checked BEFORE any build: its sidecar's four lines, then its own sha.
    [ -f "$SEGFILE" ] || refuse6 "segment file not found: $SEGFILE"
    [ -f "$SEGFILE.sidecar" ] || refuse6 "sidecar not found: $SEGFILE.sidecar"
    mapfile -t CAR < "$SEGFILE.sidecar"
    [ "${#CAR[@]}" -eq 4 ] || refuse6 "sidecar $SEGFILE.sidecar has ${#CAR[@]} lines, not 4"
    i=0
    for key in core sealed probetree segment; do
        line="${CAR[$i]}"
        [[ "$line" =~ ^$key\ ([0-9a-f]{64})$ ]] || refuse6 "sidecar line $((i+1)) is not '$key <sha256>': $line"
        case "$key" in
            core) PIN_CORE="${BASH_REMATCH[1]}" ;; sealed) PIN_SEALED="${BASH_REMATCH[1]}" ;;
            probetree) PIN_TREE="${BASH_REMATCH[1]}" ;; segment) PIN_SEGMENT="${BASH_REMATCH[1]}" ;;
        esac
        i=$((i+1))
    done
    SEG_SHA="$(sha_of "$SEGFILE")"
    [ "$SEG_SHA" = "$PIN_SEGMENT" ] || refuse6 "segment sha mismatch: sha256($SEGFILE)=$SEG_SHA, sidecar segment=$PIN_SEGMENT"   # GUARD:segment-sha
fi

SSH=(<SSH-INVOCATION> -i "$HOME<KEYPATH>" -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null
     -o LogLevel=ERROR -o ConnectTimeout=15 -o BatchMode=yes <GUEST>)
SCP=(scp -P 2222 -i "$HOME<KEYPATH>" -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null
     -o LogLevel=ERROR -o ConnectTimeout=15 -o BatchMode=yes)

COMMIT="$(git -C "$ROOT" rev-parse --verify "$REV^{commit}")"
KREL="$("${SSH[@]}" uname -r)"
[ "$KREL" = "6.8.0-134-generic" ] || { echo "REFUSED: guest kernel is $KREL, pinned 6.8.0-134-generic" >&2; exit 3; }

cleanup() {
    if [ "${MAKE_STICK_KEEP:-}" != "1" ]; then
        "${SSH[@]}" "sudo -n rm -rf -- '$GD'" >/dev/null 2>&1 || true
    fi
}
trap cleanup EXIT

echo "MAKE-STICK: commit=$COMMIT guest-dir=$GD"
# 1 seed: the commit's own tree, three roots.
# (AWIG-SH1 S3A: under --shell the seed gains the shell's three roots, EXTRA_ROOTS.)
EXTRA_ROOTS=""
[ -z "$SHELLTREE" ] || EXTRA_ROOTS="$SHELL_SEED_ROOTS"
git -C "$ROOT" archive --format=tar "$COMMIT" src tests tools/probe $EXTRA_ROOTS | gzip -n \
    | "${SSH[@]}" "rm -rf '$GD' && mkdir -p '$GD/clean' '$GD/tmp' && tar -xzf - -C '$GD/clean'"
# 1c copy (AWIG-SW6E SK-1, ONLY with --shell): the chain's copy of THIS commit, made on the host from git archive, checked once, carried into the seed in place of the kept copy and its texts
if [ -n "$SHELLTREE" ]; then
    # (BUILD 1B-2) THE ONE PLACE: with no MAKE_STICK_COPY_DIR the copy is the one place's copy of the commit's SEED (stick_copy.py place); the copy of an earlier commit of the same seed is found and carried, and is checked by seed
    if [ -n "${MAKE_STICK_COPY_DIR:-}" ]; then
        CARRY="$MAKE_STICK_COPY_DIR"; SEED_FLAG=""; MAKE_DEST=(--out "$CARRY" --work "$CARRY/work")
    else
        CARRY="$(python3 -I "$HERE/stick_copy.py" find --commit "$COMMIT" 2>/dev/null || python3 -I "$HERE/stick_copy.py" place --commit "$COMMIT")"; SEED_FLAG="--by-seed"; MAKE_DEST=()
    fi
    mkdir -p "$CARRY"
    if [ ! -f "$CARRY/$COPY_RECORD" ]; then
        echo "MAKE-STICK: the chain's copy of $COMMIT is made now on the host (git archive of the commit; chain steps 1, 2a, 3, 4; the shell's texts over that copy): $CARRY"
        python3 -I "$HERE/stick_copy.py" make --commit "$COMMIT" "${MAKE_DEST[@]}" > "$CARRY/make.log" 2>&1 \
            || { tail -20 "$CARRY/make.log" >&2; echo "FAILED: the chain's copy" >&2; exit 4; }
    else
        echo "MAKE-STICK: the chain's copy in $CARRY was made before; it is checked against $COMMIT and carried"
    fi
    python3 -I "$HERE/stick_copy.py" check --commit "$COMMIT" --dir "$CARRY" $SEED_FLAG > "$CARRY/check.log" 2>&1 \
        || { cat "$CARRY/check.log" >&2; echo "NO STICK WRITTEN" >&2; exit 7; }
    cat "$CARRY/check.log"
    sed 's/^/COPY-RECORD: /' "$CARRY/$COPY_RECORD"
    # the seed above holds the kept copy of 21 Nov and its texts (the seed line is unchanged); they are removed in the guest and the chain's copy of THIS commit is carried in their place
    "${SSH[@]}" "rm -rf -- '$GD/clean/$SHELL_COPY_PATH' '$GD/clean/$SHELL_TEXTS_PATH' '$GD/clean/$SHELL_PROGRAMS_PATH'"
    tar -C "$CARRY/carry" --exclude=WRITE-ACTS.tsv -cf - experiment | gzip -n | "${SSH[@]}" "tar -xzf - -C '$GD/clean'"
    G_LIST="$("${SSH[@]}" "cd '$GD/clean' && find $SHELL_COPY_PATH $SHELL_TEXTS_PATH $SHELL_PROGRAMS_PATH -type f | LC_ALL=C sort | xargs sha256sum")"
    G_DIGEST="$(printf '%s\n' "$G_LIST" | sha256sum | cut -d' ' -f1)"
    [ "$G_DIGEST" = "$(sha_of "$CARRY/$COPY_FILES")" ] || { echo "FAILED: the copy carried into the guest ($G_DIGEST) is not the record's list" >&2; exit 5; }
    echo "COPY-DIGEST: $G_DIGEST (the guest's own sha256 of the carried list equals the record's)"
fi
"${SSH[@]}" "chmod +x '$GD/clean/tools/probe/mkprobe.sh'"
# 2 build
if [ -n "$SHELLTREE" ]; then
    # AWIG-SH1 S3B, ONLY with --shell: the body's one program is the shell (the build define SHELL_ON_STICK, which builds on the same LEDGER stack); the build line below is the line of the else branch with the one switch added.
    "${SSH[@]}" "cd '$GD/clean/src/awigos' && SHELL_ON_STICK=1 LEDGER=1 bash body/build.sh body '$GD/out' > '$GD/out.log' 2>&1" \
        || { "${SSH[@]}" "tail -40 '$GD/out.log'" >&2; echo "FAILED: body build" >&2; exit 4; }
else
"${SSH[@]}" "cd '$GD/clean/src/awigos' && LEDGER=1 bash body/build.sh body '$GD/out' > '$GD/out.log' 2>&1" \
    || { "${SSH[@]}" "tail -40 '$GD/out.log'" >&2; echo "FAILED: body build" >&2; exit 4; }
fi
# 3 tree
if [ -n "$SHELLTREE" ]; then
    # AWIG-SH1 S3A, ONLY with --shell: the shell's tree in place of src and tests. ONE python run in the guest, from the seed's own src: it reads the list's files from the
    # seed folder, adds the one stamp (the commit, which reaches it by this string, and one line end), sorts by path and writes probetree.img by mkdisk's public
    # build_probe_tree_module with no run name (length 0: the shell's start is named by the body's own script, never by /rec/runmod).
    SHELL_TREE_PY='import fnmatch, os, re, sys
from awigos.body import mkdisk
commit, out, stamp, listing = sys.argv[1:5]
store = sys.argv[5:7]
if not re.fullmatch("[0-9a-f]{40}", commit):
    sys.exit("the stamp holds a source commit of 40 hex characters, got: %r" % commit)
NOT_CARRIED = ("src/", "tests/", "experiment/shell/tests/", "experiment/shell/make/")
def walk(top):
    for dirpath, dirnames, filenames in os.walk(top):
        dirnames[:] = sorted(d for d in dirnames if d != "__pycache__")
        for name in sorted(filenames):
            if not name.endswith((".pyc", ".pyo")):
                yield os.path.join(dirpath, name)
paths = set()
for ent in listing.split():
    if ent.endswith("/"):
        found = list(walk(ent.rstrip("/")))
    elif "*" in ent:
        top, pat = os.path.split(ent)
        found = [os.path.join(top, n) for n in sorted(os.listdir(top)) if fnmatch.fnmatchcase(n, pat) and os.path.isfile(os.path.join(top, n))]
    else:
        found = [ent]
    if not found:
        sys.exit("the list names nothing: %s" % ent)
    paths.update(os.path.normpath(p).replace(os.sep, "/") for p in found)
files = []
for p in sorted(paths):
    if p == stamp or p.startswith(NOT_CARRIED) or not os.path.isfile(p) or os.path.islink(p):
        sys.exit("a path the shell tree must not carry or cannot read: %s" % p)
    with open(p, "rb") as f:
        files.append((p, f.read()))
if store:
    if store[0] in paths or store[0] == stamp or store[0].startswith(NOT_CARRIED):
        sys.exit("a path the shell tree must not carry or cannot read: %s" % store[0])
    files.append((store[0], (store[1] + "\n").encode("ascii")))
files.append((stamp, (commit + "\n").encode("ascii")))
files.sort(key=lambda pb: pb[0])
blob = mkdisk.build_probe_tree_module(files, None)
with open(out, "wb") as f:
    f.write(blob)
print("SHELL-TREE: entries=%d file-bytes=%d module-bytes=%d longest-path=%d stamp=%s" % (len(files), sum(len(b) for _p, b in files), len(blob), max(len(p) for p, _b in files), stamp))'
    "${SSH[@]}" "cd '$GD/clean' && TMPDIR='$GD/tmp' PYTHONPATH=src python3 - '$COMMIT' '$GD/probetree.img' '$STICK_STAMP' '$SHELL_TREE_LIST' '$SHELL_STORE_PATH' '$SHELL_STORE_FOLDER' > '$GD/tree.log' 2>&1" <<< "$SHELL_TREE_PY" \
        || { "${SSH[@]}" "tail -20 '$GD/tree.log'" >&2; echo "FAILED: shell tree" >&2; exit 4; }
    "${SSH[@]}" "grep '^SHELL-TREE' '$GD/tree.log'"
else
"${SSH[@]}" "cd '$GD/clean' && TMPDIR='$GD/tmp' AWIGOS_PROBETREE=1 AWIGOS_RUNMOD=$RUNMOD PYTHONPATH=src \
    python3 src/awigos/body/mkdisk.py '$GD/probetree.img' > '$GD/tree.log' 2>&1" \
    || { "${SSH[@]}" "tail -20 '$GD/tree.log'" >&2; echo "FAILED: probe tree" >&2; exit 4; }
fi
# the three built artifacts' shas (the sidecar's first three lines)
read -r B_CORE B_SEALED B_TREE < <("${SSH[@]}" "cd '$GD' && sha256sum out/core.img out/sealed.img probetree.img" \
    | cut -d' ' -f1 | paste -sd' ')
[ -n "$B_TREE" ] || { echo "FAILED: could not hash the built artifacts" >&2; exit 4; }
# 4 segment
if [ -n "$SEGFILE" ]; then
    MISMATCH=""
    [ "$B_CORE" = "$PIN_CORE" ] || MISMATCH="$MISMATCH core sha mismatch (built $B_CORE, sidecar $PIN_CORE);"
    [ "$B_SEALED" = "$PIN_SEALED" ] || MISMATCH="$MISMATCH sealed sha mismatch (built $B_SEALED, sidecar $PIN_SEALED);"
    [ "$B_TREE" = "$PIN_TREE" ] || MISMATCH="$MISMATCH probetree sha mismatch (built $B_TREE, sidecar $PIN_TREE);"
    [ -z "$MISMATCH" ] || refuse6 "the built artifacts are not the ones the segment names:$MISMATCH"   # GUARD:provenance
    "${SCP[@]}" "$SEGFILE" "<GUEST>:$GD/probeseg.img"
    G_SEG="$("${SSH[@]}" "sha256sum '$GD/probeseg.img'" | cut -d' ' -f1)"
    [ "$G_SEG" = "$SEG_SHA" ] || { echo "FAILED: carried segment sha $G_SEG != $SEG_SHA" >&2; exit 5; }
    echo "SEGMENT: $SEG_SHA pinned ($SEGFILE; sidecar core, sealed, probetree equal the built three)"
fi
# 5 stage
"${SSH[@]}" "cp '$GD/probetree.img' '$GD/out/probetree.img' && cp '$GD/probeseg.img' '$GD/out/probeseg.img'"
# 5b worker (AWIG-SH1 P5I, ONLY with --box): the stick's one worker, built in the guest from the one declared list; mkprobe.sh then carries it by presence
if [ -n "$BOX" ]; then
    "${SSH[@]}" "bash '$GD/clean/tools/probe/box/build-worker.sh' '$GD/out' > '$GD/box-worker.log' 2>&1" \
        || { "${SSH[@]}" "tail -30 '$GD/box-worker.log'" >&2; echo "FAILED: box worker" >&2; exit 4; }
fi
# 5c record disk (AWIG-SW6-T3, ONLY with --shell): the body's record disk in memory, made by the lab's own maker over the seed's tree and put in the out folder as recdisk.img; mkprobe.sh then carries it by presence as the module recdisk
if [ -n "$SHELLTREE" ]; then
    "${SSH[@]}" "cd '$GD/clean' && TMPDIR='$GD/tmp' python3 tools/probe/mkrecdisk.py '$GD/out/recdisk.img' > '$GD/recdisk.log' 2>&1" \
        || { "${SSH[@]}" "tail -20 '$GD/recdisk.log'" >&2; echo "FAILED: record disk image" >&2; exit 4; }
    "${SSH[@]}" "cat '$GD/recdisk.log'" | sed 's/^/RECDISK: /'
fi
# 6 stick
"${SSH[@]}" "bash '$GD/clean/tools/probe/mkprobe.sh' '$GD/out' '$GD/mkprobe-work' '$GD/probe.img' > '$GD/mkprobe.log' 2>&1" \
    || { "${SSH[@]}" "tail -30 '$GD/mkprobe.log'" >&2; echo "FAILED: mkprobe.sh" >&2; exit 4; }
# the inputs' own hashes, so a difference between two runs is located, not only detected
"${SSH[@]}" "cd '$GD' && sha256sum out/body.img out/core.img out/sealed.img probetree.img probeseg.img probe.img" \
    | sed 's/^/COMPONENT: /'
GSHA="$("${SSH[@]}" "sha256sum '$GD/probe.img'" | cut -d' ' -f1)"
# 7 carry
mkdir -p "$(dirname "$OUTFILE")"
"${SCP[@]}" "<GUEST>:$GD/probe.img" "$OUTFILE"
HSHA="$(sha_of "$OUTFILE")"
[ "$HSHA" = "$GSHA" ] || { echo "FAILED: carried file sha $HSHA != guest sha $GSHA" >&2; exit 5; }
# the copy's record and its list beside the image (SK-1, --shell)
if [ -n "$SHELLTREE" ]; then
    cp "$CARRY/$COPY_RECORD" "$OUTFILE.copy-record"
    cp "$CARRY/$COPY_FILES" "$OUTFILE.copy-files"
    echo "COPY-KEPT: $OUTFILE.copy-record $OUTFILE.copy-files (the made copy stays in $CARRY)"
fi
echo "STICK: $OUTFILE"
echo "COMMIT: $COMMIT"
echo "SIZE: $(stat -c%s "$OUTFILE")"
echo "SHA256: $HSHA"
