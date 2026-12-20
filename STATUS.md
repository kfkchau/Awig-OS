# Where Awig OS stands

Dated 19 December 2026, for release v0.91. If this page and the code disagree, the code is right and this page is out of date.

**Status tags on this page.** `[v0.91 code]`: in the public code at the tag `v0.91`. `[v0.91 stick]`: shown by the image of the v0.91 stick, in the project's lab on 15 and 16 December 2026 or at the author's start of 19 December 2026 (the author's film); a claim that rests on one start names it. `[v0.7 code]`: in the earlier engine, which is not in the v0.91 code; its public state is `c7-close` (release 4) and the later commit 17c98a2 of the same engine. `[designed]`: designed on paper, not built. `[research]`: a direction of research, not built.

The project's own words on this page (the part that decides, the gate, the record, the rules in force) have their usual technical terms in the glossary of [`ARCHITECTURE.md`](./ARCHITECTURE.md).

## What you can try today

Download this repository. There are three things to run: the shell, the shipped tests and the kernel's build. Each starts from the root of the repository unless its own lines name another folder. There is also one USB stick to write; its image is published in a separate repository.

**The shell.** `[v0.91 code]` On a Linux machine with Python 3, and nothing of ours installed, run:

    cd code && python3 experiment/shell/shell.py

The shell prints, as its opening line, "This is the part of Awig OS that decides: its gate, its rules and its record." It is the code of the shell that the stick starts. Type `law` and it prints `rules in force:  483`. Type `run calc plus 3 4` and it prints `1: plus 3 4 = 7` and `decided: 15 rows in 10 acts by the one decider: L21/CREATE-INFO x10`. Type `end` and it prints `The rows of this sitting end now.` and the hash of the rows. On the project's build machine (Python 3.12.3, 15 December 2026) it started in 10.2 seconds, by the project's own account. The shell says of itself: "The shell installs nothing and writes no file."

**The shipped tests.** `[v0.91 code]` From the `code` folder, run:

    python3 run_public_suite.py

It runs the tests that can run in this folder, and it lists the rest, each with its reason, in `tests/RELEASE-SKIP-LIST.txt`. Its figures, from the project's build machine on 19 December 2026, with Python 3.12.3, run twice (in a fresh copy of the released folder with no git above it, and inside a fresh clone of the public repository; each with an empty home and no environment): in each run, of 406 test modules, 161 ran and 161 passed and 245 were skipped, each with its reason in the shipped list, and of those 245, 62 are not sorted at v0.91 (43 do not pass in a clean checkout of the source, and 19 pass in the source tree and fail in the released folder), while 2,257 cases ran and none failed; 660 cases were skipped inside modules in the first run and 657 in the second. One of the skipped modules stands in the shipped list under the class UNSTEADY, with a printed reason about the time or the load of the machine. That is not its cause: the module asks git for the folder of the old part, which is tracked nowhere, so it fails where a git history stands above the code folder, and in a clean checkout of the source too. It is named at v0.91 and is to be mended at the next release (the project's own ruling, 19 December 2026). On GitHub's newest machine image (Ubuntu 26.04) the suite was run twice by hand, on 19 and 20 December 2026, each time after a push, and it ended red both times with the same figures: 161 test modules ran, 157 passed and 4 failed, and 58 of 2,257 cases failed. The same four modules passed in both runs on the build machine, which runs Ubuntu 24.04 with Python 3.12.3; the first run on GitHub's image used Python 3.12.16. The cause is read: the four modules test one tool of the project's workshop, and the released copy of that tool has one broken line (a path of the build machine became a placeholder that the shell cannot read). The shell of Ubuntu 24.04 passes over that line; the shell of Ubuntu 26.04 stops at it. The tool is no part of the kernel. It is named at v0.91 and is to be mended at the next release; until then the check on GitHub runs on Ubuntu 24.04, the system on which this release was tested. A run by hand of that check on Ubuntu 24.04, on 20 December 2026, ended green: 161 test modules ran and 161 passed, and 2,257 cases ran and none failed. Before it runs anything it recomputes the fingerprints of the three folders it runs against and refuses if one byte has moved, and it refuses an empty run. Any test figure we give names the run it comes from.

**The kernel's build.** `[v0.91 code]` On a Linux machine with `gcc`, `binutils`, Python 3 and `qemu-system-x86_64` installed, and nothing of ours installed:

    cd code/src/awigos
    bash body/build.sh body /tmp/awig-body
    qemu-system-x86_64 -cpu qemu64 -display none -no-reboot -m 256 -rtc base=utc -serial stdio -kernel /tmp/awig-body/body.img

`[v0.91 code]` On 18 December 2026, on the project's build machine, the kernel built from the v0.91 code with gcc 13.3.0 was started once in QEMU 8.2.2 (no KVM) by the three commands above. It printed 163 lines on the serial line. 33 of them end in PASS and none holds FAIL. Three parts printed that they were absent in this plain start: the disk, the keyboard's box and the network. The last line was `BODY-HALT`. QEMU does not end by itself after `BODY-HALT`; stop it with Ctrl-C.

The last line of the build is `built /tmp/awig-body/body.elf and /tmp/awig-body/body.img` (by the project's own account of a probe on 15 December 2026). What comes up is our own kernel with no Linux beneath it. It brings up its memory and runs a check on each piece, checks its own body, and prints each check as PASS or FAIL on the serial line. Add one word to the build, for example `bash body/build.sh body /tmp/awig-body PLANT_WORKER_IMAGE_TAMPER`, and the loader refuses the changed image (by the build script's own comment; no v0.91 run of it is on record). This is the plain kernel. The full slice, the one that runs the standard Python interpreter as sealed content, builds from the same script and takes two inputs from your own machine, named in [`THIRD-PARTY.md`](./THIRD-PARTY.md); no v0.91 start of it with a network part is on record. With no disk and no network card attached, the kernel says so itself (`DISK: ABSENT`, `NET: ABSENT`) and skips those acts. `[v0.7 code]` In September the kernel opened a connection only after its record granted it. The kernel was built and booted on 19 September 2026 on a Windows laptop under Debian in WSL 2 (gcc 14.2.0, QEMU 10.0.13), with nothing of ours installed: 120 lines on the serial line, every check PASS, the last line `BODY-HALT`.

**The stick.** `[v0.91 stick]` One USB image, published as a pre-release with its page for testers: https://github.com/kfkchau/awig-os-sticks/releases/tag/v0.91. It is a proof of concept and work in progress, not a full build of the system. Our own C part starts the computer and runs one program, a shell. The new mathematical constitution decides each act typed there that proposes a change or reads a view (`law`, `record` and `hash` read directly and are put to no gate), and each act that the shell's programs write as rows, and the answer names the rule or the reason. The stick of October started, printed its checks and halted; this one starts a shell and stays up. The rows live in memory and are gone at power-off; the stick has no installer. Start it only on a computer you can afford to lose. On 19 December 2026 the author started the stick of this release on an HP laptop and filmed the start (the author's word).

`[v0.91 stick]` The evidence for the v0.91 stick is its own: the image of `173,015,040` bytes, sha256 `793d65e1152099018702dbdc040d2d0049891b443c0f90262be5971f08cea5e8`, made on 15 December 2026 from commit `af2c775428fd02bc0d0763d5e97f6d491ad1bfca`; made a second time on 16 December 2026, byte-equal; started in the lab on 15 and 16 December 2026. On 16 December 26 lines were typed and each was answered.

## What is in the v0.91 code

Three things are kept apart.

1. **Decisions over the shell's acts.** `[v0.91 code]` `[v0.91 stick]` Each act typed at the shell that proposes a change or reads a view is put to the gate and decided under the rules in force, 483 on the stick (`law`, `record` and `hash` read directly and are put to no gate). The answer names the rule it cites. An allowed act is written as rows; a refusal writes no row.
2. **The kernel's own enforcement.** `[v0.91 code]` What the kernel itself holds apart, it holds by its own C code, written by hand. It keeps rows of its own in memory, and the gate does not decide them.
3. **Governance of the kernel by the constitution.** `[designed]` It is not built. In the v0.91 code the gate decides the shell's acts, not the kernel's.

`[v0.91 stick]` Three different things are called a record on the v0.91 stick. The record that the shell decides on, 106,387 rows at the lab start of 16 December 2026 with 483 rules in force, is held in memory, and for every act of the shell it is the definitive record. The record segment, one kept file of 397,820 bytes whose rows the earlier Python engine cut (the stick's maker wrote its digests on 15 December), is read by the kernel at the start to check its three parts; no act of the shell is decided on it. The kernel's own rows are short tables of fixed size in the kernel's memory: they are unsigned, they are in no chain, the gate does not decide them, and they end with the power. [`ARCHITECTURE.md`](./ARCHITECTURE.md) sets the three out.

The part that decides:

- `[v0.91 code]` Every act of the shell that writes a row goes through one entry. One decider decides the act against the rules. One writer writes its rows. The answer names the rule that allowed the act, or the reason for the refusal.
- `[v0.91 code]` The rules are rows of the record. The decider reads them there. The founding pack, `code/src/awigos/founding/founding-pack.json`, is the rulebook as data, at version 1.85.0.
- `[v0.91 code]` A new operation can be created while the shell runs, and the gate decides its acts under the rules like those of any other operation.
- `[v0.91 code]` In the shell the record only grows. Nothing is deleted. The end of a grant is a new row.
- `[v0.91 stick]` On the stick, the shell's start records one fingerprint over the files that decide and write: the start writes 4 rows with a digest over those files.
- `[v0.91 code]` The constitution decides each act that writes a row. It does not decide what the C part that starts the computer does.

The kernel, under `code/src/awigos/body` (18 C files, 6 headers and 5 assembly files, 21,156 lines, counted on the render of the code, 15 December 2026):

- `[v0.91 code]` The kernel's three parts (core, interpreter, tree) are compared with digests that the record segment names; the build script carries a planted change for each refusal; no v0.91 run of one is on record.
- `[v0.91 code]` The kernel's definition, the twelve kinds of work it may do, lives as rows in the record. At build, the kernel's tie to those rows, their digest and their count, is generated into its source, and the kernel's own code is written by hand. The tie is shipped as generated, as `rows_digest.h`.
- `[v0.91 stick]` It runs the standard Python interpreter, unmodified, as sealed content.
- `[v0.91 code]` The kernel's code holds a network path built to open a connection only after its record grants it; no v0.91 start has run it. `[v0.7 code]` In September it did. `[designed]` Every device effect is meant to be a row. `[v0.91 stick]` On the v0.91 stick the kernel prints the devices it finds, and each of those lines ends `[record=none]`; they are not rows.
- `[v0.91 code]` The seam is one file, `code/src/awigos/bridge/host_seam.py`.

It is narrow by design: it is the record's own body, never a desktop. `[v0.91 code]` The kernel's code holds a file system for a record on a disk, with 2,048 entries and a data region of 64 MiB. `[v0.91 stick]` By its build, the C part of this stick holds no driver for a disk of the computer. Its record disk is an image in memory (132,097 sectors).

## What left the code, and where its last public state is

The part of Awig OS that decides was rebuilt on the new mathematical constitution. The mechanisms of the earlier engine are not rebuilt yet; their code stays under the tag `c7-close`.

The record and its locks:

- `[v0.7 code]` Keys and signing. An account with a key could not act without signing. Signing and sealing were real cryptography once one library was installed.
- `[v0.7 code]` The chain check. The written record was tamper-evident: a changed character was located against the last checkpoint that the engine saved.
- `[v0.7 code]` Locked content. Stored content was locked so that only its intended readers could open it, and was checked against its bytes when it was served.
- `[v0.7 code]` The handover with a signed receipt. Nothing could be deleted. Content left only by a formal handover to another party, who signed a receipt.
- `[v0.7 code]` Repair. A damaged record was repaired back to the last point that three independent checks agree on, or the engine stopped and asked.
- `[v0.7 code]` The check at the start. The engine checked its body, its record chain, its constitution and its keys before its opening act, and wrote down that two separate witnesses agreed it woke sane.

The hosted form and the tools:

- `[v0.7 code]` The hosted form on Linux. The engine governed the files, the memory, the scheduling and the sockets of a Linux machine, through a mount and a border. The border treated what arrived from outside as a draft that the rulebook decided. Two components checked each other's saved states.
- `[v0.7 code]` The founding installer (`src/founding/install.py`). `[designed]` A one-file system installer was a campaign-9 line and never shipped.
- `[v0.7 code]` The demonstration and the checks. `seed_demo.py` and `code/check.py`, the demonstration and the sixteen checks, left the public folder.
- `[v0.7 code]` The side-by-side figures. The engine measured the same acts under Linux and under our kernel. The figures are on this page as it stood at the tag `c7-close`.

## What comes next

Named as work the author has committed to, not as things you can use. Each entry closes when a stranger can check it; no dates.

- **What is being built now, and what follows, in order:** [`ROADMAP.md`](./ROADMAP.md). One line of work runs today: a live Awig OS from a USB stick, all in memory: our own kernel, the new mathematical constitution deciding each act typed at a shell that proposes a change or reads a view, no installer and no graphic front. The proof of concept is published as a pre-release with v0.91. The deciding part is rebuilt on the new constitution; the mechanisms of the earlier engine are not rebuilt yet. No installer is being built now, and every program born as an actor by one recorded act is held with the rest of the record work.
- **Carried from the outside reviews:** `[designed]` an effect that happened with no row after a crash shown as unknown, never as done; destroying content as a recorded act with a receipt, where the law requires it; more than one holder of a stage of governance over one scope.

## Designed on paper, not built

- `[designed]` The AI team that is meant to work inside it. In the design the room has two doors. `[v0.7 code]` The two doors were built and tested between two machines.
- `[designed]` Every program born on the record with its rules sealed at load (designed; held while the live stick is built; see [`ROADMAP.md`](./ROADMAP.md)). On the stick the programs are made when the stick is built, not at the shell.
- `[designed]` Running on real hardware as a system (the proof of concept stick is published as a pre-release; see [`ROADMAP.md`](./ROADMAP.md)). One HP laptop has booted test images to their halt screen three times in October 2026; that is a boot, not running. Two earlier sticks with a shell were started on an HP laptop at the author's hands (the author's word) and filmed; neither is published: on 24 November 2026 (https://www.youtube.com/watch?v=5A0M0f5vBWI) and on 13 December 2026 (https://www.youtube.com/watch?v=SD49Nd7pWbk).
- `[designed]` The rulebook itself can only be changed through the same door as everything else.

## What is not true yet

Read this before trusting it with anything that matters.

**What is checked, and what is not.** `[v0.91 stick]` Five things are kept apart.

- At its start the shell writes a start attestation: a digest over 15 of its own files, as four rows. It records which files decide and write; it is compared with no known value.
- The word `end` prints a hash of the rows from 1 to the last.
- Through the shell, rows are only added.
- The chain of the rows is not checked. The stick's screen says so: `The chain of the rows is not checked in this cut.`
- Nothing is signed and no account holds a key. The image is unsigned.

The check of integrity at the start is the kernel's: it compares its three parts with the digests that the record segment names. This is not a tamper-evident record.

**Rebuilding.** Rebuilding concerns the governing state, which is held as rows: from the rows the state can be computed again. The v0.91 code does not show a rebuild. `[v0.7 code]` The earlier engine did.

About the v0.91 code and the v0.91 stick:

- `[v0.91 code]` `[v0.91 stick]` **No account holds a key, no act is signed, and stored content is not locked for its readers.** `[v0.7 code]` The earlier engine had locks that were real only once one library was installed.
- `[v0.91 code]` `[v0.91 stick]` **The chain of the rows is not checked, and a refusal writes no row.** The shell prints the hash of the rows, so that you can compare it with your own tool. The shell says of a refusal: "This cut writes no row for a refusal."
- `[v0.91 stick]` **The stick is slow and has no installer.** The deciding part is written in Python, and a step can take seconds. By its build, the C part of this stick holds no driver for a disk of the computer. Its record disk is an image in memory. The keyboard's small Linux loads five driver modules, none a disk driver; its stock kernel has disk drivers built in, and the box shows it one USB controller and no disk controller. The rows of a sitting live in memory and are gone at power-off.
- `[v0.91 code]` **The kernel builds from the v0.91 code; no record that is kept runs on it.** Three things are kept apart.
  - **Old starts.** `[v0.91 code]` One real laptop has booted earlier builds of it from a USB stick at the author's hands, on 3, 16 and 17 October 2026, each time from its own image (the firmware's Secure Boot was turned off for the boot of 3 October: with it on, the firmware refuses the unsigned image, as it should); no stranger's machine yet, one processor, a small set of devices. The evidence folder holds the phone video of the 3 October boot, with its provenance. Lines marked FAIL on that screen are combined checks that include a record-filesystem reading, which does not pass when no record disk is mounted; the lab's passing boots print the same lines, and the run itself completed. The image written to the stick that booted that laptop is published as [test stick 1](./test-stick/README.md), SHA-256 `1f16d486…923a95`, for strangers to try on a machine they can afford to lose; that page carries the caveat.
  - **What is checked now.** `[v0.91 code]` The lines that begin `FLOOR3` are printed by the v0.91 stick too. The lab records of its starts on 15 and 16 December 2026 each have 16 of them, among them `FLOOR3C-BESIDE: OK`, `FLOOR3L: COMPLETED` and `FLOOR3C-ACTS: PASS`, and no line of either record reads FAIL. The record of 16 December is in the stick's pack. The film and the write log are in evidence/. Reports from other machines are filed as boot reports and entered in the list of machines below, dated, with the result as the screen showed it.
  - **What a rebuild lacks.** `[v0.91 code]` What a stranger can build from the v0.91 code today is the kernel's image, `body.elf` and `body.img`. The stick's image is not made again from the v0.91 code alone. The `code` folder holds the making's tools and the made copy of the record. It does not hold the three inputs from which that copy is made (private pages), nor the tool that once cut the record segment that the stick carries (it left with the old part), and the maker runs its steps inside the lab's guest, an Ubuntu 24.04 machine at the named versions. A build from the unpacked source tree was not shown.
- **One machine, one user.** Every figure we publish names the machine it comes from; each is one computer with one user at a time.
- **The record can be wrong while every view of it is right.** Once, two things created at the same instant produced two entries for one act. The checks run from the record outward, never the other way.

About the earlier engine and the review:

- `[v0.7 code]` **A known defect of the earlier engine: rename and replay.** Some programs save a file by writing a new one and renaming it over the old. On its mount of the record, the engine then held two entries for one file and the rebuild merged them; this is why the filmed demonstration of August, running real `git` on a Linux mount of the record, stopped at `git add`. The mount is not in the v0.91 code, and its code stays under the tag `c7-close`.
- **An outside AI reviewer tested the earlier engine five times.** What it found is in the section below. The written list of things still to try has not all been attempted.
- **An administrator can edit the record.** Someone with full rights on the machine can change the record. `[v0.91 code]` In the v0.91 code the chain of the rows is not checked, so a change is not located. `[v0.7 code]` The earlier engine located it.

## The list of machines

Each report that comes in adds one dated row. The rows on the day of the v0.91 release:

| Machine | Date | What it started | What the screen showed |
|---|---|---|---|
| One HP laptop, the author's | 3, 16 and 17 October 2026 | Three images, each its own (the images of 16 and 17 October are not published) | Each reached the halt screen |
| An HP laptop, the author's | 24 November 2026 | A stick with a shell (not published) | The shell's opening screen; an act allowed; BODY-HALT |
| An HP laptop, the author's | 13 December 2026 | An earlier stick of this round (not published) | A grant ended and put back; ten programs run; the sitting ended with `end` |
| An HP laptop, the author's | 19 December 2026 | The published stick of release v0.91 (the author's word; the author's film: https://www.youtube.com/watch?v=gUi4kV18XWs) | The shell; an operation created; two grants ended and put back; twelve programs run; BODY-HALT |
| A desktop, the author's (its start screen names GIGABYTE) | 19 December 2026 | The published stick of release v0.91 (the author's film: https://www.youtube.com/watch?v=ldcnGUN4rEk) | The shell printed "started in 7.4 s" (its own count of its own start); 26 lines were typed and answered; the last line was BODY-HALT. One line of the start read FAIL: DIRECTMAP, which says that the computer has more memory than the first gigabyte that this kernel maps and uses |
| An old MacBook, the author's | 19 December 2026 | The published stick of release v0.91 (the author's film: https://www.youtube.com/watch?v=oxkXh0G2-lU) | The kernel started and the shell printed its opening lines, but no key could reach it: the kernel found no keyboard controller of the old kind (its status port read 0xFF), and the box for the USB keyboard did not start (the kernel's line: "feature control does not enable VMX outside SMX"). The DIRECTMAP line read FAIL, as on the desktop. The total of the clock's checks read FAIL, as far as the film can be read; which of its four checks failed is not readable. Nothing was typed |

`[v0.91 stick]` On a computer with more than 1 GB of memory the start prints `DIRECTMAP: FAIL (... the direct map does not cover all physical RAM)` and goes on: this kernel maps and uses the first gigabyte only, and the line says that the computer has more.

## The earlier engine: what an outside AI reviewer found

`[v0.7 code]` Everything in this section concerns the earlier engine: the findings were made on it, and the earlier repairs are in it. Where a finding's mechanism is not in the v0.91 code, the section says so.

Between 8 and 9 September 2026 I ran an independent security review of the public copy of the earlier engine as it then stood: an AI reviewer, separate from the AI team that builds the system, with its own tests, twice. The build team was given its findings and nothing else, not its test programs and not its harness, so that the repairs came from our own reading of our own code at the line named, and every repair is tested from our own description of the correct behaviour. That separation is deliberate and it stays: the review will keep running against each public copy, independently of the build, to cover more of the ground each time.

Nothing they found breaks a promise made in the current round of work. Everything real that they found is older than that round, in parts of the program that round did not touch. The first report gave us eleven such items and six that were already written on this page or are the way the program is meant to work. The second report gave us twelve more, and the reviewer's own description of them is right: each part is correct on its own, and what is missing is the agreement between parts. Measuring one of the first items on a real mounted filesystem, rather than inside a test, turned up two further items of our own.

The ones that matter most, in plain words. All six concern mechanisms that left with the earlier engine (by the project's own account of the files each finding names); none is in the v0.91 code:

- A handover removed the content before the rulebook had decided whether the handover was allowed. Now the decision comes first, is written down, and only then does the content leave.
- A write the rulebook refused could still be read back through the mounted filesystem for as long as the operating system kept a copy of it. The mount now sends every read to the record instead of keeping a copy. That has a price, and the price is real: a program that maps a file into memory for shared writing is refused by the operating system; a program that writes and reads through two open handles before saving sees what was last saved, not its own unsaved write; and a second program reading a file after another program's refused write sees what was last saved, never the refused bytes. We measured all three on a real mount and kept the measurements.
- A permission that a later rule had overturned still counted when a new action asked for it. One check now decides what is still in force, and every part of the program that grants or holds something asks it.
- Two copies of the program could open the same record at once and each write the same entry number. One writer holds the pen: every change enters through one gate that cites a rule, onto one append-only record, and everything else the system shows is computed from that record. The record takes one writer at a time: an operating-system lock held for the writer's lifetime, raced in its test by ten real processes; a second copy of the program opened over the same record in one process reads but cannot write. The released code before this repair checked a pid file instead.
- Stored content was trusted by its name and not by its bytes. It is now checked against its bytes each time, and a missing item is refused rather than served as an empty file.
- A file created on the mount was written down as belonging to the administrator, whatever account created it. It is now written down as belonging to the account that created it.

The rest are smaller and are listed, one line each, with their repair, in the private repository's build record. The repairs are in the v0.7 code, with the tests that prove them.

On 13 September I ran a third round, the same way, on the previous public copy. It found four things. The one-writer rule above could be beaten by racing real processes, so two writers got in. A half-written last line in the record stopped the program from opening instead of being set aside. A value the record could not write down came back as an error instead of a refusal, and left the record refusing everything after it. And the shipped test runner would have passed an empty test folder. The first three concern mechanisms that are not in the v0.91 code; the shipped runner of the v0.91 code refuses an empty run. All four are repaired in the v0.7 code, with the tests that prove them. The review keeps running.

On 20 and 23 September two further rounds ran on the v0.7 code: a retest of every earlier finding, and a first assessment across fifty-four groups of the reviewer's own charter. The retest found the great majority of the earlier repairs hold. The new findings, repaired in the private repository on 23 and 24 September and not in the v0.7 code, in plain words:

- After an accepted recovery, one view of a file still served the damaged content while the record, its replay and a fresh mount served the recovered one. Its mechanism is not in the v0.91 code.
- A kernel call that writes from a program's memory checked the start of the range and not its end, so a bad length could stop the guest (a local stop; no escape from the box was shown).
- A proof of inclusion accepted an empty path when the leaf equalled the root. Its mechanism is not in the v0.91 code.
- Two views handed back cached objects a caller could alter. Its mechanism is not in the v0.91 code.
- A boot whose sealed artifacts were not confirmed by its own record rows could act before refusing.

One observation stays open, as unknown: in the reviewer's environment the combined build, the interpreter with the network worker, stopped with a fault in the interpreter before the network round trip. On our machine the reviewer's own pinned source, built by the report's own recipe, passed 21 starts of 21 on 24 September 2026, so no change of source can be named as a repair. The v0.91 stick is not that build: it carries no network part.

For the findings that concerned the kernel's C code:

`[v0.91 code]` Both were repaired in September 2026, and the repairs are in the v0.91 code.

- The kernel call that checked the start of a range and not its end: a kernel call that takes a range of a program's memory refuses the range when its start or its end crosses the limit, overflow included. The repair closed on 24 September 2026 in three steps, with 20, 30 and 18 tests in the project's lab (by the project's own account).
- The boot that could act before refusing: a start whose sealed parts are not confirmed by the rows of its own record ends refused before any governed act. It closed on 24 September 2026 with 25 tests in the project's lab. On the v0.91 stick the same comparison prints the three lines that end in MATCH.

No record shows that the September tests of these two repairs ran again for v0.91.

## What you can and cannot check from here

The commit numbers in `code/RENDER-STAMP.json` and `code/FREEZE.txt` belong to the private repository. You cannot look them up from here. Treat them as stamps. What you can check is the six tags on this repository, `milestone-0-seed`, `c4-close`, `c5-close`, `c7-close`, `v0.7.0` and `v0.91`, the shell, the kernel's build, and the shipped test suite with its printed fingerprints.

Five levels of checking, from the nearest to the furthest:

| Level | What you do | What the records show |
|---|---|---|
| 1. Read the code | `[v0.91 code]` Open the `code` folder at the tag `v0.91`. | Possible from the public code alone. The kernel is under `code/src/awigos/body` (21,156 lines, counted on the render of the code, 15 December 2026), and the tests are under `code/tests` (406 test modules). |
| 2. Run the shell | `[v0.91 code]` From the `code` folder, `python3 experiment/shell/shell.py` on a Linux machine with Python 3. | Possible from the public code alone. On the project's build machine (Python 3.12.3, 15 December 2026) it started in 10.2 seconds, and `law` printed `rules in force:  483`, by the project's own account. |
| 3. Run the shipped tests | `[v0.91 code]` From the `code` folder, `python3 run_public_suite.py`. | Possible from the public code alone. The figures stand under "What you can try today", in the paragraph on the shipped tests. |
| 4. Build the kernel | `[v0.91 code]` From `code/src/awigos`, `bash body/build.sh body <an out folder>`, with `gcc`, `binutils` and Python 3 installed. | Possible from the public code alone. On the project's build machine (Python 3.12.3, gcc 13.3.0, 15 December 2026) the build ended with its last line `built <out>/body.elf and <out>/body.img`, by the project's own account. The start of the built kernel is noted under "What you can try today", in the paragraph on the kernel's build. |
| 5. Make the stick's image again, byte for byte | `[v0.91 stick]` Not from the public code alone. | The making needs the project's build machine, one kept record file, and the history of the private source. The project made the image twice, on 15 and 16 December 2026, and the two are byte-equal. |

## If you want to know more

Email kelvin@rootrebuilder.org, or open an issue on this repository. Questions, criticism and your own run of the three commands are all welcome; say which machine you ran on and which commands you ran.

---

© Kelvin Chau, 2026 · This document: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
Part of the [Awig OS](./README.md) project.
