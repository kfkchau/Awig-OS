# Releases

What each public marker contains, in plain words. Every figure names the machine it came from.

## `v0.91` (release 5): the part that decides, rebuilt on the new mathematical constitution; a proof of concept stick (work in progress), rulebook version 1.85.0, 19 December 2026

The `code` folder is replaced whole. The previous contents stay in this repository's history; the tag `c7-close` holds release 4. No public release or tag was numbered v0.8 or v0.9. What changed, in plain words:

- **The part that decides, rebuilt.** The v0.91 code is the tree after the rebuild: the part that decides stands on the new mathematical constitution, and the old Python part of the kernel has left. One decider decides each act of the shell that writes a row, one writer writes its rows, and the rules are rows of the record. You start the shell on a Linux host with `cd code && python3 experiment/shell/shell.py`. The kernel's source is in `code/src/awigos/body`, and you build it from `code/src/awigos` with `bash body/build.sh body <an out folder>`.
- **One stick, in a separate repository.** With the code comes one USB image, published as a pre-release with its page for testers: https://github.com/kfkchau/awig-os-sticks/releases/tag/v0.91. The stick of October started, printed its checks and halted. This one starts a shell and stays up: the new mathematical constitution decides each act typed there that proposes a change or reads a view, and each act that the shell's programs write as rows, and the answer names the rule or the reason. A change of the law changes the answer: a grant is ended and the same act is refused; the grant is put back and the act is allowed again. The rows live in memory and are gone at power-off; the stick has no installer. The kernel runs the shell through the Python interpreter and starts a separate small Linux in a box for the USB keyboard. On 19 December 2026 the author started the stick of this release on an HP laptop and filmed the start (the author's word). The image is `awig-os-poc-shell-stick-3-DISPOSABLE-MACHINE-ONLY.img.xz` (31,836,820 bytes; the image inside, 173,015,040 bytes, SHA-256 `793d65e1152099018702dbdc040d2d0049891b443c0f90262be5971f08cea5e8`). Start it only on a computer you can afford to lose. What the foundation is designed to be: [`FOUNDATION.md`](./FOUNDATION.md).
- **What left the code.** The part of Awig OS that decides was rebuilt on the new mathematical constitution. The mechanisms of the earlier engine are not rebuilt yet; their code stays under the tag `c7-close`. Accounts and keys, the tamper-evident record, locked content, the handover with a signed receipt, repair, the hosted form on Linux, the founding installer, and the demonstration and the sixteen checks of the v0.7 release: a reader of this repository will see their files gone.

**Checked how.** On the project's build machine (Python 3.12.3, gcc 13.3.0), 15 December 2026, by the project's own account: the shell started in 10.2 seconds and printed its opening line, `law` printed `rules in force:  483`, and the kernel's build ended with its last line `built <out>/body.elf and <out>/body.img`. The shipped suite: on the project's build machine, 19 December 2026, with Python 3.12.3, twice (in a fresh copy of the released folder with no git above it, and inside a fresh clone of the public repository; each with an empty home and no environment): in each run 161 test modules ran and 161 passed; 245 were skipped, each with its reason in the shipped list, and 62 of the 245 are not sorted at v0.91 (43 do not pass in a clean checkout of the source, and 19 pass in the source tree and fail in the released folder); 2,257 cases ran and none failed; 660 cases were skipped inside modules in the first run and 657 in the second. One of the skipped modules stands in the shipped list under the class UNSTEADY, with a printed reason about the time or the load of the machine. That is not its cause: the module asks git for the folder of the old part, which is tracked nowhere, so it fails where a git history stands above the code folder, and in a clean checkout of the source too. It is named at v0.91 and is to be mended at the next release (the project's own ruling, 19 December 2026). The kernel built from the v0.91 code with gcc 13.3.0 was started once in QEMU 8.2.2 on the project's build machine on 18 December 2026: 163 lines on the serial line, 33 of them ending in PASS and none holding FAIL; three parts printed that they were absent in this plain start (the disk, the keyboard's box and the network); the last line was `BODY-HALT`.

**What it does not claim.** It is not a full build of the system: no account, no installer, no graphic front. The new constitution decides each act that writes a row. It does not decide what the C part that starts the computer does. The chain of the rows is not checked, and a refused act writes no row in the v0.91 code. It is slow: the deciding part is written in Python, and a step can take seconds. The stick's image is not made again from the v0.91 code alone: its making needs the project's build machine, one kept record file, and the history of the private source. The constitution's math is tested over random records. The proofs by a proof assistant are not done. No claim is made of speed, of resistance to attack, or of completeness.

## The test stick: one bootable image for strangers to try, 11 October 2026

Not a release of the system. One USB image, the one written to the stick that booted the author's laptop on 3 October 2026 (SHA-256 `1f16d486…923a95`), published in [`test-stick/`](./test-stick/README.md) so that other machines can be tried and their result filed. On that laptop it booted, printed its checks, and halted; it has no install step. Boot it only on a machine you can afford to lose: the page says why, and what to expect on the screen. The plain kernel for a virtual machine stays the v0.7 file below; the `body.img` inside the stick is a different build of the sources, with no boot of its own filed. The stick carries GRUB and an Ubuntu Linux kernel as cargo for a later probe; both are named in `THIRD-PARTY.md`. The source that builds this exact image is available from the author on request; what it was built from is on [`test-stick/BUILD.md`](./test-stick/BUILD.md), with one input beside the image.

## `milestone-0-seed`: the seed, 30 August 2026

The first runnable piece, kept as a tag on the last commit that carried the `seed` folder. Two files and Python 3. One rule runs in the common format, one permission runs and leaves a record you can verify, and a stranger can check both. The folder has since been replaced by the fuller `code` folder below. Its history stays under this tag.

## `c7-close`: our own kernel, rulebook version 1.55.0, 20 September 2026 (4.1 the same day: a kernel section in `code/README.md`, and one chance-prone timing case skips itself by name)

The `code` folder is replaced whole. The previous contents stay under the tag `c5-close`. Campaigns 6, 6a and 7 arrive together. What they added, in plain words:

- **The kernel (campaign 7).** The system boots on its own kernel in a virtual machine with no Linux beneath it; checks its own body, record, constitution and keys before its first act, witnessed by two bodies; pins the kernel and the interpreter in the record and refuses to start on a changed byte; runs the standard Python interpreter unmodified as sealed content; opens a network connection only after its own record grants it. The kernel's source is in `code/src/body`, and a stranger can build and boot the plain kernel with `gcc` and `qemu`. The numbers under Linux and under our kernel, side by side, are on [`STATUS.md`](./STATUS.md) as it stood at the tag `c7-close`.
- **Several machines, each its own record (campaigns 6 and 6a).** Each machine keeps its own record and its own gate; what one sends another arrives as input and is adopted under the receiver's own rules; the stage of governance each machine holds is derived from its rules; the tree of views and the loop a rule change climbs through it.
- **The first tools of the side-by-side comparison** (`code/tools/sidebyside`), begun the day after the campaign closed: they run the same acts on Linux and on our kernel and compare the two records. The comparison itself is later work, and `STATUS.md` as it stood at the tag `c7-close` says so.
- **The four repairs from the third outside review**, listed on `STATUS.md`, with the tests that prove them. The shipped runner now recomputes the fingerprints of what it runs against and refuses an empty run.

**Checked how.** On a Windows laptop under Debian in WSL 2 (Python 3.13.5), clean copy, nothing of ours installed, 20 September 2026: sixteen checks of sixteen; the shipped suite 170 test files run, 170 passed, 0 failed, 67 skipped; the same with the real locks installed (PyNaCl 1.6.2). The build team's leak scan and sixteen checks agree on its own render of the same commit. The plain kernel was built there with gcc 14.2.0 and booted in QEMU 10.0.13: 120 lines on the serial line, every check PASS, the last line `BODY-HALT`. Tests that need the build team's virtual machine skip here in three named classes, each skip saying what it needs.

**What it does not claim.** The kernel was built and tested in a virtual machine and is narrow by design; one real laptop has since booted it, as the test stick section at the top of this page says. It is slower than Linux, and `STATUS.md` as it stood at the tag `c7-close` prints by how much. The record that matters still runs on Linux until a side-by-side stretch agrees whole. Every program born on the record with its rules sealed is campaign 8 and is not built. No bytes of anyone else's code are in this folder; the full kernel build takes two inputs from your own machine, named in [`THIRD-PARTY.md`](./THIRD-PARTY.md).

## `c5-close`: the engine after campaign 5, rulebook version 1.50.0, 13 September 2026 (3.1 the same day: one chance-prone test skipped, named in its skip row)

The `code` folder is replaced whole. The previous contents stay under the tag `c4-close`. What campaign 5 added, in plain words:

- Real cryptography, off until you install one library. With it installed, signatures, key wrapping and sealed content are real, and the program seals its own signing key at startup. Without it, the keys are stand-ins of the right shape and any act that needs a real signature is refused rather than faked.
- Network actions are governed. Opening, binding, listening, connecting, accepting and closing a socket are each a recorded decision citing a rule; the live socket table is computed from those records.
- The border is governed. Something arriving from outside is a draft the rulebook decides before it has any effect; the reply seals exactly what was shown; the sender's identity is established at the door.
- One row, one receipt, two bodies. A record sent from one machine is received by another as input, and the receiver writes its own receipt in its own record.
- The firewall is rules in the record; every filtering decision is a recorded act.
- The repairs from two rounds of outside review, listed on [`STATUS.md`](./STATUS.md), with the tests that prove them.
- The test suite and the release tools ship beside the code for the first time. `run_public_suite.py` runs 94 test files on a stock machine and skips 65, each naming what it would need.

**Checked how.** Sixteen checks in `code/check.py` and the shipped suite (94 run, 94 passed, 0 failed, 65 skipped) on the Linux machine this release was cut on (Python 3.12.3). A more serious run on Windows under Debian in WSL 2 (Python 3.13.5) found a disk-batching measurement that platform cannot make, which now skips there, and one timing test that fails under load and passes alone; neither breaks a promise of the code, and the timing test is addressed in the next release. The commits in `code/RENDER-STAMP.json` and `code/FREEZE.txt` belong to the private development repository and cannot be looked up from here. Treat them as stamps. The tag above is the anchor you can check.

**What it does not claim.** The locks are real only when installed, an administrator can still read the machine's memory and the disk, and the box for the AI team is empty. The full list is in [`STATUS.md`](./STATUS.md). In the build team's exact words on the keys:

> Real cryptography is in this code and is off until you turn it on. Install the one vetted library it names and every key is real: signatures, key wrapping and sealed content are done by that library, never by our own code, and the signing seed never touches the disk. Install nothing, and the code runs exactly as the previous release did, with keys that are stand-ins of the right shape; anything that asks for a real signature is then refused rather than faked, so a real key can never quietly become a stand-in. Two limits stay true in both states: a reader who has the disk can read the sealed bytes of the secrets store, and an administrator of the running machine can read the program's memory, where the keys that open sealed content live. Protect the disk and the machine by other means; this code does not.

## `c4-close`: the engine after campaign 4, rulebook version 1.39.0, 8 September 2026

Kept under the tag `c4-close`. What campaign 4 added, in plain words:

- The written record is tamper-evident. Change one character of the history and the system can say where.
- Accounts can hold keys. An account with a key cannot act without signing. Accounts without keys work exactly as before.
- The program checks its own code at startup and writes the fingerprint into the record.
- Nothing can be deleted. The only way anything leaves is a formal handover to another party, who signs a receipt.
- Stored content is locked so that only its intended readers can open it.
- If the record is damaged, the system repairs it back to the last point that three independent checks agree on, or stops and asks. Damage is located precisely, not by throwing history away.

**Checked how.** The eight checks in `code/check.py` pass on the Linux machine this release was cut on (Python 3.12.3) and on a Windows laptop running Debian under WSL 2 (Python 3.13.5). The commit number in `code/RENDER-STAMP.json` and `code/FREEZE.txt` belongs to the private development repository and cannot be looked up from here. Treat it as a stamp. The tag above is the anchor you can check.

**What it does not claim.** The locks are not real yet, nobody has attacked it, and an administrator can still edit the file. The full list is in [`STATUS.md`](./STATUS.md). In the build team's exact words on the keys:

> Every key in this release is a stand-in of the right shape, not real cryptography. A reader of the whole record on disk can derive an open key and unseal content. Real cryptographic key material under the whole key family is the next unit. Protect the disk by other means (full-disk encryption) until it lands.

---

© Kelvin Chau, 2026 · This document: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
Part of the [Awig OS](./README.md) project.
