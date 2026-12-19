# Reporting a security problem

Email **security@rootrebuilder.org** with "security" in the subject line. Do not open a public issue. Include the line from `code/FREEZE.txt`, your operating system, and the smallest steps that show the problem. For a fault on the stick, name the image by its sha256 in place of the line from `code/FREEZE.txt`: `793d65e1152099018702dbdc040d2d0049891b443c0f90262be5971f08cea5e8` is the published image's.

You will get an acknowledgement within a few days. We agree a disclosure date with you and credit you when it is fixed, unless you ask us not to.

**Status tags on this page.** `[v0.91 code]`: in the public code at the tag `v0.91`. `[v0.91 stick]`: shown by the image of the v0.91 stick, in the project's lab on 15 and 16 December 2026 or at the author's start of 19 December 2026 (the author's film); a claim that rests on one start names it. `[v0.7 code]`: in the earlier engine, which is not in the v0.91 code; its public state is `c7-close` (release 4) and the later commit 17c98a2 of the same engine. `[designed]`: designed on paper, not built. `[research]`: a direction of research, not built.

## Read this before you report

Awig OS is at an early stage. Do not put real secrets behind it yet. The kernel in `code/src/awigos/body` builds from the v0.91 code. That build was started once in QEMU 8.2.2 on the project's build machine on 18 December 2026 (the disk, the keyboard's box and the network printed that they were absent) and reached `BODY-HALT`. Earlier builds of it booted one HP laptop, three times in October 2026. Two USB images are published for machines you can afford to lose: test stick 1 of October and the proof of concept stick of v0.91. The release `c7-close` also carries a kernel image for a virtual machine. Do not run it on a computer that holds anything you need.

No lock on an account or on content is in the v0.91 code. No account holds a key, no act is signed, and stored content is not locked for its readers. `[v0.7 code]` The earlier engine had keys, signing and locked content.

**What is checked, and what is not.** `[v0.91 stick]` Five things are kept apart.

- At its start the shell writes a start attestation: a digest over 15 of its own files, as four rows. It records which files decide and write; it is compared with no known value.
- The word `end` prints a hash of the rows from 1 to the last.
- Through the shell, rows are only added.
- The chain of the rows is not checked. The stick's screen says so: `The chain of the rows is not checked in this cut.`
- Nothing is signed and no account holds a key. The image is unsigned.

The check of integrity at the start is the kernel's: it compares its three parts with the digests that the record segment names. This is not a tamper-evident record.

## What counts as a security problem here

- An act that gets past the one decider without being decided.
- An allowed act whose rows the one writer does not write.
- Anything deleted from the record through the running shell: in the shell it only grows.
- The kernel starting, or acting, with a changed byte in itself or in the interpreter it carries, without refusing.
- A program under the kernel reaching the disk, the network or another program by any way that is not a recorded act.

The part of Awig OS that decides was rebuilt on the new mathematical constitution. The mechanisms of the earlier engine are not rebuilt yet; their code stays under the tag `c7-close`. `[v0.7 code]` The earlier engine also promised that a refusal is written down, that the chain catches a change to the history, that content is removed only with a signed receipt, and that content is read only with a key. The v0.91 code does not make those promises.

## What does not count, for now

- Reading the stored content. Known, and stated above. Reading a running program's memory: no protection against it is claimed.
- A refusal that writes no row. Known: the v0.91 code writes no row for a refusal.
- A change to the history of the rows, or an administrator editing the record, made outside the running shell. Known: the chain of the rows is not checked, so a change is not located, and nothing stops the edit.
- Timing and hardware side channels, and denial of service. Out of scope until stated otherwise.
- The kernel on real hardware beyond the machines in the list of machines in [`STATUS.md`](./STATUS.md), on more than one processor, or with devices beyond the few it names. Not built yet, and `STATUS.md` says so.

---

© Kelvin Chau, 2026 · This document: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
Part of the [Awig OS](./README.md) project.
