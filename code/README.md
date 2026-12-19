# AWIG OS: the code

This folder is the code of AWIG OS at release v0.91. It is produced from the private source at one named point in its history: the commit that the released stick was made from. It is generated, stamped and checked, and never edited by hand. To change AWIG OS, change the source and regenerate this folder. To check that this folder is what it says it is, read `RENDER-STAMP.json`.

## What is here

    src/awigos/body/        the kernel: hand-written C and assembly, with no Linux beneath it
    src/awigos/founding/    founding-pack.json, the rulebook that every record starts from
    src/awigos/bridge/      one file: the seam through which this code reads and writes files
    tools/constitution/     the part that decides and writes: one decider, one reader, one writer
    tools/refound/          the tools that turn the rulebook into the first rows of the record
    tools/probe/            the tools that make the stick's image on the build machine
    experiment/shell/       the shell, its texts, and the made record that it reads
    experiment/             the small programs that the shell runs
    tests/                  the tests of the source repository
    run_public_suite.py     runs the tests that can run in this folder, and lists the rest
    RENDER-STAMP.json       the source commit, the generator's fingerprint, and a fingerprint of every file
    FREEZE.txt              the same in a few lines
    LICENSE                 GPLv3 for the code; LICENSE-APACHE for future tools; LICENSE-DOCS (CC BY 4.0) for documents
    LICENSING.md            what those licences mean, in plain words

## Run it

    python3 experiment/shell/shell.py
    python3 run_public_suite.py
    (cd src/awigos && bash body/build.sh body /tmp/awig-body)

The first command starts the shell on your own Linux. It is the code of the shell that the stick starts. It prints one screen that says what it is, then it waits for a line. Type `guide` for five steps, `law` for the rules in force, `CREATE-OP ?` to ask the gate what it would answer, and `end` to stop. The shell installs nothing and writes no file. The rows of a sitting live in memory and end when the shell ends.

The second command runs the tests that can run in this folder. It prints how many ran and how many it left out. Each test that it leaves out is listed in `tests/RELEASE-SKIP-LIST.txt` with its reason.

The third command builds the kernel from these files with gcc. It writes `body.elf` and `body.img` into the folder that you name.

The commands need Linux, Python 3 and, for the kernel, gcc. We ran them with Python 3.12 and gcc 13. Nothing is installed.

## What this code does

- Every act goes through one entry. One decider decides the act against the rules. One writer writes its rows. The answer names the rule that allowed the act, or the reason for the refusal.
- The rules are rows of the record. The decider reads them there.
- The owner can create a new operation while the shell runs, and the gate decides its acts under the rules like those of any other operation.
- The record only grows. Nothing is deleted. The end of a grant is a new row.
- On the stick, the shell's start records one fingerprint over the files that decide and write.

## What this code does not do yet

Release v0.7 held an engine in Python that ran under Linux. That engine is not in this folder. It left the source when every act moved to the one entry above, and its mechanisms are not rebuilt on the new form yet. Their last public state is under the tag `v0.7.0`.

- No account holds a key, and no act is signed. In the shell you act as the owner.
- The chain of the rows is not checked. The shell prints the hash of the rows, so that you can compare it with your own tool.
- Stored content is not locked for its readers.
- There is no handover with a signed receipt.
- A damaged record is not repaired.
- Nothing here governs the files, the memory, the processes or the sockets of a Linux machine.
- There is no installer, and no record on a disk. The stick runs in memory and reads and writes no disk.
- `seed_demo.py` and `check.py`, the demonstration and the eight checks of v0.7, are not here. They ran the Python engine.

Three more limits of this folder:

- The stick's image is not made again from this folder alone. Its making needs the lab guest of the build machine, one kept record file, and the history of the private source. The release carries the image with its fingerprint.
- The made record that the shell reads is shipped as it was made, in `experiment/shell/copy`. The inputs that make it again are in the private source.
- Some files under `tools/` and `tests/` served the Python engine and no longer run, for example `tools/sidebyside`. They are kept as they stood at this commit.

## How this folder was made

A program in the source repository reads the source at one commit and writes this folder. It adds the licence header to every file that lacks one, and it replaces the project's internal name in comments. It refuses to produce any file that carries a private path or lacks the header, and it records a fingerprint of every file that it writes. A second program proves that this folder can be regenerated byte for byte and has a header on every file.

The program that writes this folder, `tools/release/render.py`, is shipped here at the same commit, as source that you can read. The list of which tests run in this folder and which are left out is not taken from that shipped copy. The release tool whose fingerprint `RENDER-STAMP.json` records writes it fresh, so `run_public_suite.py` is the list that a reader runs.

Some tests and tools still carry the project's earlier internal name. It is the same project.

Every fingerprint in `RENDER-STAMP.json` is taken over the file's bytes with Unix line endings. The repository pins those line endings on download, so the fingerprints match on every platform.

## What you can and cannot check from here

The commit named in `RENDER-STAMP.json` and `FREEZE.txt` belongs to the private source repository. You cannot look it up from here, and `git` will tell you so. Treat it as a stamp. The anchor that you can check is the public tag on this repository. People who hold the private copy verified the source before publication. That is not the same as you being able to verify it, and saying so is better than leaving you to find out.

The comments in the code also mention documents from the private repository, with names like `design/16` or `planning/build`. They are the same kind of stamp: the address where a decision was written down, left in place so that the reasoning has a home. They are not files in this folder and cannot be opened from here.

What you can check is the rest: that the shell starts and answers, that the tests listed as running pass, that the kernel builds, and that `FREEZE.txt` names the rulebook version that `src/awigos/founding/founding-pack.json` carries.

## Licence

Code under GPLv3, tools under Apache 2.0, documents under CC BY 4.0. See `LICENSING.md`. Copyright (C) 2026 Kelvin Chau and AWIG OS contributors.
