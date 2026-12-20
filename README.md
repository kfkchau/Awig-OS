<p align="center"><img src="./assets/awig-logo-light.png" alt="The Awig OS mark: water branching down through green rice terraces, with six village roofs at the top" width="320"></p>

# Awig OS

*An operating system with its own kernel. It follows a thousand-year-old way of governing.*

*Record what happened, compute everything else.*

<p align="center"><img src="./assets/awig-os-v0.91-three-machines-loop.gif" alt="The v0.91 stick starts on three of the author's computers: an HP laptop and a desktop come up as a shell; on an old MacBook the shell opens and no key can reach it" width="560"></p>

*`[v0.91 stick]` The v0.91 stick on three of the author's computers on 19 December 2026, parts sped up. The films at real speed: [an HP laptop](https://www.youtube.com/watch?v=gUi4kV18XWs), [a desktop](https://www.youtube.com/watch?v=ldcnGUN4rEk) and [an old MacBook](https://www.youtube.com/watch?v=oxkXh0G2-lU), where no key could reach the shell.*

**What it is.** Awig OS is an operating system built around one idea. `[designed]` Every act on the computer passes a written rule, and the act and its reason are kept in one record. `[v0.91 code]` It has its own kernel. It is pre-alpha: a proof of concept, and not a system for daily work.

**What you can try today.** `[v0.91 stick]` Write the v0.91 image to a USB stick and start a computer from it. It comes up as a shell. Ask for a view, and it is allowed. End the grant behind the view, and the same ask is refused. Put the grant back, and it is allowed again. The author did this on one HP laptop on 19 December 2026 (the author's film). The page for testers says how, step by step: https://github.com/kfkchau/awig-os-sticks#readme. `[v0.91 code]` The same shell also starts on a Linux machine with Python 3, by one command, under "Start the shell" below.

**Before you start the stick.** Start it only on a computer you can afford to lose. No one measured what the stick does to a computer's own disks before and after a start.

**Status tags on this page.** `[v0.91 code]`: in the public code at the tag `v0.91`. `[v0.91 stick]`: shown by the image of the v0.91 stick, in the project's lab on 15 and 16 December 2026 or at the author's start of 19 December 2026 (the author's film); a claim that rests on one start names it. `[v0.7 code]`: in the earlier engine, which is not in the v0.91 code; its public state is `c7-close` (release 4) and the later commit 17c98a2 of the same engine. `[designed]`: designed on paper, not built. `[research]`: a direction of research, not built.

---

## Status, December 2026 (v0.91)

**What changed since October.** The stick published in October started, printed its checks and halted. `[v0.91 stick]` The v0.91 stick stays up as a shell until you type `end`, and at that shell a change of a grant changes the answer to the same ask. Behind it, the part of Awig OS that decides was rebuilt on a mathematical foundation: one assumption and one input, twenty-four words, each rule an allowed region, and a gate with two answers, ALLOWED or REFUSED. [FOUNDATION.md](FOUNDATION.md) sets it out.

The September engine decided each act by checks written by hand in its code; a count of 26 November 2026 found 291 of them (the author's count). The rebuilt part keeps the rules as rows of the record, and one decider reads them against a foundation that is written as formulas: one decider decides and one writer writes. The author's direction was that the new constitution does all that the old one does and more, in a different way. That is a direction and not a result: [`STATUS.md`](./STATUS.md) lists, under "What left the code", what the earlier engine did that the new part does not yet do, and [`METHOD.md`](./METHOD.md) reports where the answers of the two parts still differ. The dated history of the rebuild is in [`ARCHITECTURE.md`](./ARCHITECTURE.md).

The project's own words are the names the shell prints. An act is a request to change the record or to read a view. The gate decides it against the rules in force. The record is an append-only log, and each entry of it is a row. The part that decides is the decision engine, and the constitution is the founding rules. The glossary in [`ARCHITECTURE.md`](./ARCHITECTURE.md) gives every word its usual technical term.

| | Today |
|---|---|
| Architecture | x86-64, one processor |
| Linux beneath the kernel | `[v0.91 stick]` No Linux kernel runs beneath the Awig kernel. The kernel's first line on the screen says so: `Awig OS body: memory bring-up (no Linux beneath)`. The stick also carries a small Linux worker for the USB keyboard; it is set out in [`ARCHITECTURE.md`](./ARCHITECTURE.md) |
| The part that decides | `[v0.91 code]` Rebuilt on the new mathematical constitution: one decider and one writer, each in one file (`loop.py`, `one_writer.py`). It runs as a shell on a Linux host. `[v0.91 stick]` On the stick the shell is the one program that the kernel loads, as the stick's screen says; the keyboard's small Linux worker runs apart in its box. `[v0.91 code]` It does not yet decide what the C part that starts the computer does |
| Boots in | `[v0.91 stick]` The v0.91 stick was started on one HP laptop at the author's hands on 19 December 2026 (the author's word; the author's film), and in the lab on 15 and 16 December 2026. On the same 19 December it was started on two more of the author's computers, a desktop and an old MacBook; on the MacBook no key could reach the shell ([`STATUS.md`](./STATUS.md) lists what each screen showed). Its page for testers: https://github.com/kfkchau/awig-os-sticks/releases/tag/v0.91. A stranger's machine: not yet. The plain kernel: QEMU (multiboot; the kernel built from the v0.91 code was started there once on 18 December 2026 with QEMU 8.2.2 on the project's build machine, where the disk, the keyboard's box and the network printed that they were absent, and reached `BODY-HALT`). The earlier images: one HP laptop from a USB stick, at the author's hands: three boots (the author's word), on 3, 16 and 17 October 2026, each from its own image and each reaching its halt screen; the images of 16 and 17 October are not published. The 3 October image is published as [test stick 1](./test-stick/README.md), for a machine you can afford to lose; what yours does, pass or fail, is filed as a [boot report](../../issues/new?template=boot-report.md) |
| Formally verified | No. Tested by checks that can fail, not proven; seL4 is the bar not reached |
| Written in | The kernel: C and assembly, 21,156 lines in 18 C files, 6 headers and 5 assembly files (counted on the render of the code, 15 December 2026), in [`code/src/awigos/body`](./code/src/awigos/body). The part that decides and the shell are written in Python |
| Memory | `[v0.91 code]` Physical, virtual and heap management, each checked at boot |
| User-mode isolation | `[v0.91 code]` Built. A program the kernel does not trust runs in ring 3 and crosses by one door; its trespass and its refusal are checked at boot |
| Scheduler | `[v0.91 code]` The kernel serves thread and futex calls; the shapes of both are checked at boot. A preemptive scheduler is not shown for v0.91 |
| Disk and network | `[v0.91 code]` The code holds an ATA driver (left out of the stick's build) and a virtio-net driver; a boxed network worker is built only in other builds and has no v0.91 start on record. With no device attached the kernel says so and skips those acts |
| Standard Python on it | `[v0.91 stick]` Yes, unmodified: the stick's screen prints `the REAL unmodified /usr/bin/python3.12` |
| Same bytes on rebuild | Not measured for the plain kernel built from the v0.91 code. The stick's image was made twice from one commit and the two are byte-equal (15 and 16 December 2026). `[v0.7 code]` A plain image of 65,588 bytes and one fingerprint over repeated builds (Debian, gcc 14.2.0, binutils 2.44) |
| Self-check | `[v0.91 stick]` On the stick the kernel compares its three parts at every start (three MATCH lines). `[v0.91 code]` The build script carries a planted fault for each check; no v0.91 run of one is on record. This is a check of integrity at the start. It is not a tamper-evident record |
| What it is for | `[designed]` Every act passes a written rule and is recorded, refusals included. `[v0.91 code]` The one decider names the rule or the reason for each act typed at the shell that proposes a change or reads a view (`law`, `record` and `hash` read directly and are put to no gate), and a refusal writes no row |
| Licence and stage | GPLv3, pre-alpha |

`[v0.7 code]` The earlier engine kept the record on a Linux-hosted governing layer, and the kernel ran the same acts beside it.

**Build it and boot it.** On a Linux machine with `gcc`, `binutils`, Python 3 and `qemu-system-x86_64`, and nothing of ours installed, from the root of this repository:

    cd code/src/awigos
    bash body/build.sh body /tmp/awig-body
    qemu-system-x86_64 -cpu qemu64 -display none -no-reboot -m 256 -rtc base=utc -serial stdio -kernel /tmp/awig-body/body.img

`[v0.91 code]` On 18 December 2026, on the project's build machine, the kernel built from the v0.91 code with gcc 13.3.0 was started once in QEMU 8.2.2 (no KVM) by the three commands above. It printed 163 lines on the serial line. 33 of them end in PASS and none holds FAIL. Three parts printed that they were absent in this plain start: the disk, the keyboard's box and the network. The last line was `BODY-HALT`.

The last line of the build is `built /tmp/awig-body/body.elf and /tmp/awig-body/body.img` (by the project's own account of a probe on 15 December 2026). Every check prints PASS or FAIL on the serial line, and the last line is `BODY-HALT`. QEMU does not end by itself after `BODY-HALT`; stop it by hand (Ctrl-C). This is the plain kernel; the full build and everything that is not true yet are in [`STATUS.md`](./STATUS.md).

**Start the shell.** On a Linux machine with Python 3, and nothing of ours installed, from the root of this repository (open a new terminal if you ran the build above, which changed the folder):

    cd code && python3 experiment/shell/shell.py

The shell prints this opening line: "This is the part of Awig OS that decides: its gate, its rules and its record." Type `law` and it prints `rules in force:  483`. Type `run calc plus 3 4` and it prints `1: plus 3 4 = 7` and `decided: 15 rows in 10 acts by the one decider: L21/CREATE-INFO x10`. Type `end` and it prints `The rows of this sitting end now.` and the hash of the rows. It started in 10.2 seconds on the project's build machine (Python 3.12.3, 15 December 2026), by the project's own account. The shell says of itself: "The shell installs nothing and writes no file."

---

## 0. What Awig OS is designed to do

Everything that can change something on a computer is an actor: a program, a driver, an AI, a person. Awig OS is being built so that every actor is known, boxed and answerable. It is built by one person directing AI agents under written rules of its own. `[designed]` Until it runs, a program is only a file, and a file cannot act. When it runs, it acts only through written rules, and every yes and every no is written down with its reason. `[v0.91 code]` The one decider names the rule or the reason for each act typed at the shell that proposes a change or reads a view, and a refusal writes no row. `[designed]` Who may change the rules is itself a rule, so the question who has authority to change authority has a recorded answer.

### One record, five functions

`[designed]` All of it is kept in one book that is only ever added to. The one book does five jobs that are normally five separate systems:

1. The rulebook: what anyone may do.
2. The logbook: what anyone did. `[designed]` Every yes and every no, each with the rule and the reason. `[v0.91 code]` A refusal writes no row.
3. The constitution: how the rules themselves may change.
4. The institution: who holds which seat and which power right now.
5. The machine's blueprint: the kernel's own definition, against which its code is written. `[v0.91 code]` The digest of the definition is generated into the kernel's source.

`[designed]` Because it is one book, the five are meant not to drift apart: a view that disagrees with the book is a defect to be investigated, and not a competing source of authority.

### What v0.91 demonstrates

`[v0.91 code]` The part of Awig OS that decides runs as a shell on the new mathematical constitution, and our own kernel builds from the source in this repository. `[v0.91 stick]` No Linux kernel runs beneath the Awig kernel; its first line on the stick's screen is `Awig OS body: memory bring-up (no Linux beneath)`. The plain kernel prints `Awig OS body: memory bring-up (nested guest, no Linux beneath)`. The stick also carries a small Linux worker for the USB keyboard; it is set out in [`ARCHITECTURE.md`](./ARCHITECTURE.md).

`[v0.91 stick]` Published with v0.91, as a proof of concept and work in progress, is a live Awig OS from a USB stick, all in memory: our own kernel, the new mathematical constitution deciding each act typed at a shell that proposes a change or reads a view, no installer and no graphic front. `[v0.91 code]` The constitution decides the acts typed at the shell that propose a change or read a view; it does not yet decide what the C part that starts the computer does. What is true today is in [`STATUS.md`](./STATUS.md); what comes next is in [`ROADMAP.md`](./ROADMAP.md).

### Programs built as rows from shared modules

`[v0.91 stick]` On the v0.91 stick the word `programs` lists forty programs. By the project's own measure of 11 December 2026 (names compared with the stick's list; rows not counted again at the release commit), counted from the programs' specifications and not from runs: 39 programs built as rows, 6,929 rows of their own, 149 shared modules, a mean reuse of 49 percent, where reuse is the share of a program's rows that come from shared modules. One program on that list, the clock, is not on the record; the screen says so. `[v0.91 code]` In the v0.91 code, `run calc plus 3 4` typed at the shell prints `1: plus 3 4 = 7`.

`[v0.91 stick]` The lab start of 16 December 2026 ran three programs by name: calc, notes and clock. The 39 programs of the measure are the forty that the stick lists, less the clock.

How the shared modules were found, by the project's own account: before a round of programs was built, each act of each program was listed with the words of the constitution that it rests on, and the lists were set side by side. A step that two or more programs need became a module that belongs to no program, named by what it does. After each batch the lists were made again, and a part of one program that proved to be the same as a part of another moved into a module.

### For a careful reader

Most operating systems start from the machine and add rules on top: a permission here, a policy engine there, a log beside it all. Awig OS starts from the other end. It begins with a written theory of legitimate authority, who may act, under which rule, granted by whom, and makes the machine an instance of that theory. `[v0.91 code]` Each act typed at the shell that proposes a change or reads a view is decided, and the answer names the rule that allowed it or the reason for the refusal. An allowed change is written as rows of the record. `[designed]` Every refusal is recorded the same way. `[v0.91 code]` The v0.91 code writes no row for a refusal yet. A thing here is either information or an actor. Information never acts. `[designed]` An actor exists from the moment the system loads it, on the record, and can do only what its rules allow.

Many organisations keep five things in five places: a rulebook, an audit log, an institution, a constitution, and the machine that acts, and reads its own history from copies of copies. Here they are one record and five names for it. `[designed]` The record is the definitive, the one source that holds what happened; every view, every log, every screen is derived from it. Rebuilding concerns the governing state, which is held as rows: from the rows the state can be computed again. The v0.91 code does not show a rebuild. `[v0.7 code]` The earlier engine did. Fix the definitive and the derivative follows. `[designed]` One kind of rule governs everything the rules govern, from who may open a file to how the rules themselves may change, with no special language for anyone. `[designed]` An AI organisation lives inside it on the far side of one boundary: what it says stays unstructured, what the institution does is structured rows, and nothing crosses from the one to the other except by passing a rule.

What that is for, in seven situations, with an exercise where one exists: [`WHAT-THIS-IS-FOR.md`](./WHAT-THIS-IS-FOR.md). The decision you have to defend, the "no" nobody can produce, the contractor who left, the machine that was wiped, the AI you let in, verifying the software a machine runs, the file that becomes a program.

### How this relates to existing work

Several parts of this have precedents, named here before you look for them. Capability systems (KeyKOS, EROS, seL4) decide by held authority instead of by user. Reference monitors (Flask, SELinux) separate the rule from the enforcement. Event-sourced systems rebuild state from a log. Drawbridge ran a Windows library OS over a closed set of 45 downcalls. The project's question is how these can be brought together around a record of governing authority: not only whether an act is allowed, but under which rule, granted by whom, amended how, and still in force. Access is decided. Authority has a provenance.

### Questions about the design

- **Is this an audit log?** An audit log is usually written after the act. `[designed]` The row is the act: the thing happens because the row exists, and a no costs a row exactly as a yes does. `[v0.91 code]` A refusal writes no row.
- **Is this a blockchain?** No consensus, no token, one pen. `[designed]` Many records, each its own institution, exchanging signed receipts; no chain shared by all. `[v0.7 code]` The earlier engine made the receipts. The v0.91 code does not rebuild them.
- **Is this SELinux, or capabilities?** `[designed]` Those systems decide whether an act may happen, and some log what they refused. This one is meant to answer under which rule, granted by whom, changed how, still in force, for any day in the past.
- **Why a kernel, and not a layer on seL4 or Linux?** The author's argument: a layer hosted on another kernel cannot, by itself, control every act of the host kernel: the host's own is a third door it cannot close. `[v0.91 code]` So the kernel is ours, it is written, and it was started once (18 December 2026). The seam declares twelve kinds of work; which of them the v0.91 kernel does is not shown. `[designed]` Nothing reaches the hardware another way; that is not shown for the v0.91 code yet. seL4's proofs are the bar. The design is in [`ARCHITECTURE.md`](./ARCHITECTURE.md).
- **Where is the AI?** An AI model is a file of numbers, and a file cannot act. What acts is the program that loads it, and `[designed]` that program meets the world at two doors only. `[v0.7 code]` The doors were built and tested between two machines. [`STATUS.md`](./STATUS.md) says so. Intelligence level does not imply authority. `[designed]` An AI here holds exactly the grants on the record and cannot create authority by deciding it has it.
- **Can data be deleted?** Not here. `[designed]` There is no destroy: content changes hands by a handover with a receipt. `[v0.7 code]` The earlier engine did the handover. `[v0.91 code]` In the shell the record only grows and no typed word deletes. What that means for personal data is an open contract and [`STATUS.md`](./STATUS.md) lists it under what is not true yet.

### What can be independently examined?

Four things a stranger would watch for, and where each stands:

1. **A kernel that boots with no Linux kernel beneath it and runs a program it does not trust.** `[v0.7 code]` Done in campaign 7: it boots in a virtual machine, refuses to start on a changed byte, and runs the standard Python interpreter as sealed content. `[v0.91 code]` You can build and boot the plain kernel from `code/src/awigos/body`; the project's build machine did so once, on 18 December 2026, to `BODY-HALT`, with the disk, the keyboard's box and the network absent. `[v0.91 stick]` The v0.91 stick was started on one HP laptop at the author's hands on 19 December 2026 (the author's film). The October images booted one HP laptop at the author's hands on 3, 16 and 17 October 2026. A stranger's machine has not been shown, and an install to disk is not being built now.
2. **A hostile security review.** Five rounds of the earlier engine, by a separate AI reviewer; the findings and repairs are on [`STATUS.md`](./STATUS.md).
3. **An outside contributor landing something substantial.** None yet.
4. **One system that is not Awig OS using the same rules and record.** None yet.

When all four are true this page will say so.

### Where to read next

| Document | What it explains |
|---|---|
| [`FOUNDATION.md`](./FOUNDATION.md) | The new mathematical foundation. |
| [`ARCHITECTURE.md`](./ARCHITECTURE.md) | The technical design and component relationships. |
| [`WHAT-THIS-IS-FOR.md`](./WHAT-THIS-IS-FOR.md) | Practical problems the architecture is intended to address. |
| [`STATUS.md`](./STATUS.md) | Current implementation, tests and limitations. |
| [`RELEASES.md`](./RELEASES.md) | Changes and evidence associated with public versions. |
| [`METHOD.md`](./METHOD.md) | The research and AI-assisted development process. |
| [`ROADMAP.md`](./ROADMAP.md) | Development priorities and planned capabilities. |
| [`GOVERNANCE.md`](./GOVERNANCE.md) | How project decisions and contributions are governed. |
| [`NAMING.md`](./NAMING.md) and [`LICENSING.md`](./LICENSING.md) | The project's heritage, commitments and licensing arrangements. |

The rest of this page is why. It starts with water.

## 1. Start with the water

Rain falls on a volcano in Bali. It runs down through black rock and forest, and by the time it reaches the rice terraces it has become the most political substance on the island. Everyone's field needs it. No one's field may take it all.

For about a thousand years, the farming communities of Bali have governed that water together. They are called **subak**. Their meeting places are water temples. Their method is deliberation. Their protocol is ritual. In 2012, UNESCO inscribed the subak system as a World Heritage of humanity.

Each subak, and each Balinese village, writes and keeps its own rulebook. The rulebook is called the ***awig-awig***.

An awig-awig is a constitution written by the community it governs. The people who live under the rules are the people who make them. It is written down, so any member can read it. It is amended in the open, by a known process, in front of everyone. It binds because it is shared, not because someone stronger imposed it.

Water flows through everyone's fields. Rules are written by everyone's hands. Decisions are made where everyone can see. That design kept a complex, life-critical, shared system alive for a millennium, through empires, colonisers and modernity, without ever being owned by anyone.

This project holds that the same design is the honest way to govern the most powerful shared flow of our own time: computation and AI.

## 2. What the philosophy asks of the machine

Awig OS is an attempt to build that design into the foundation of a computer system. Not as a feature. As the ground.

`[designed]` Every deployment of Awig OS writes and keeps its own machine-readable rulebook, its own awig-awig. The system does not tell you what your rules should be. It is meant to keep your rules yours, written, and real.

`[designed]` All rules in the system share one common, readable, executable format. There is no privileged syntax for privileged actors. What governs you can be read by you.

`[designed]` Like water through the terraces, every exercise of permission leaves a visible trace. Authority that leaves no trace does not run. The powerful are not asked to be good. They are structured to be seen. `[v0.91 code]` A refusal writes no row, and the gate does not decide what the C part that starts the computer does.

`[designed]` Every act, by an agent or a person, crosses one gate as its own decision, citing the written rule that allowed it, and the row of that decision is the act. `[v0.91 code]` The one decider decides each act typed at the shell that proposes a change or reads a view and names the rule or the reason, and a refusal writes no row. `[designed]` An AI organisation inside it meets the world at two openings only, what it is asked and what it asks for, and nothing arriving at the second executes until a rule says so. `[v0.7 code]` The two openings were built and proved in test worlds. `[designed]` Making every program on the machine live in that box, born by a row with its rules sealed, is held; the work that came out as the live stick is this release.

`[designed]` AI inside Awig OS lives as a governed community, not an oracle. It is bounded, inspectable, constitutional, and the human owner stands above the whole, the way subak members stand above their own institutions.

The commons stays common. This project takes no trademark, sells nothing, and is licensed so that no one, however large, can close it and sell it back to the world with the accountability stripped out. The license is this project's first rule: written down, binding on everyone, heaviest on the strongest. See [`LICENSING.md`](./LICENSING.md).

## 3. The name

This project is named in homage to the awig-awig and subak traditions of Bali and Lombok, Indonesia. The acknowledgment, and four standing commitments about the name, including that this project will never claim or assert any exclusive right over it, are kept whole at [`NAMING.md`](./NAMING.md). Corrections to how the heritage is described are welcome now and always.

## 4. How this project governs itself

A project about governance keeps its own awig-awig, visibly. [`GOVERNANCE.md`](./GOVERNANCE.md) records how decisions here are proposed, discussed, and made, and can be amended only by the process it describes. Decisions of consequence are recorded in the open, including rejections. A community that keeps its refusals honest keeps its acceptances meaningful.

Until a contributor community forms, the project runs as a single maintainer with a full written trace, and moves to community governance as participation grows, the way a rulebook grows with its village.

## 5. The machine

The technical design is in [`ARCHITECTURE.md`](./ARCHITECTURE.md): what Awig OS is as software, how it is built, its rule engine, its AI organisation.

Two things are here, and neither is a product yet. `[v0.91 code]` The part that decides, in Python, rebuilt on the new mathematical constitution: one decider and one writer, each in one file. And beside it our own kernel, in C, with no Linux kernel under it, which you can build from the source today (the project's build machine did so once, on 18 December 2026). `[v0.7 code]` The earlier engine was a governing layer in Python: the record, the gate, the rules and the views, built so that the rules ran and could be tested before any kernel existed, with the kernel tested against it, act for act. `[designed]` The design is the contract that the v0.91 code implements in part. `STATUS.md` says what is true today.

The code you can run is in the [`code`](./code/) folder. The part that decides runs with Python 3 and nothing else (`cd code && python3 experiment/shell/shell.py`); the kernel under `code/src/awigos/body` builds with `gcc` and boots in `qemu` (started once on the project's build machine on 18 December 2026, to `BODY-HALT`, with the disk, the keyboard's box and the network absent). The folder carries its own [`code/README.md`](./code/README.md), a fingerprint of every file in `code/RENDER-STAMP.json`, and the program's own test suite (on the project's build machine, 19 December 2026, with Python 3.12.3, twice (in a fresh copy of the released folder with no git above it, and inside a fresh clone of the public repository; each with an empty home and no environment): in each run 161 test modules ran and 161 passed; 245 were skipped, each with its reason in the shipped list, and 62 of the 245 are not sorted at v0.91 (43 do not pass in a clean checkout of the source, and 19 pass in the source tree and fail in the released folder); 2,257 cases ran and none failed; 660 cases were skipped inside modules in the first run and 657 in the second). `[v0.7 code]` The demonstration and the sixteen checks belong to the earlier engine. [`STATUS.md`](./STATUS.md) says in plain words what you can try today, what exists but is not public yet, what is only designed, and the one warning.

The theory it is built from is the [Open Governance Standard](https://github.com/kfkchau/Open-Governance-Standard), and under it the [Open Meta-Governance Standard](https://github.com/kfkchau/Open-Meta-Governance-Standard/): a kernel for governing rules themselves, rules about rules. Read them if that interests you. Awig OS is an attempt to run that theory.

**Where this stands, December 2026.** In December 2026 release v0.91 is published (release 5; no release was numbered v0.8 or v0.9): the part of Awig OS that decides is rebuilt on the new mathematical constitution, and one USB stick runs it. `[v0.91 stick]` Our own C part starts a computer and runs one program, a shell, and the constitution decides each act typed there that proposes a change or reads a view, and each act that the shell's programs write as rows. On 19 December 2026 the author started the stick of this release on an HP laptop and filmed the start (the author's word). The stick is work in progress, not a full build of the system. The code in this repository is the code of that stick; the stick's image is not made again from the public code alone, and [`STATUS.md`](./STATUS.md) says why. The stick: https://github.com/kfkchau/awig-os-sticks/releases/tag/v0.91. You can start the shell on a Linux machine and build the kernel from `code/src/awigos/body`; the commands are in the status box above and on [`STATUS.md`](./STATUS.md), which also lists what the stick does not do. What comes next is in [`ROADMAP.md`](./ROADMAP.md).

## 6. Contributing

Code, architecture review, documentation, translation (Bahasa Indonesia especially), and critique of the governance model itself are all welcome. Read [`GOVERNANCE.md`](./GOVERNANCE.md) first. Substantial proposals follow a simple written flow: proposal, open discussion, recorded decision. Accepted or rejected, both are preserved. Contributions carry a Developer Certificate of Origin sign-off (see [`LICENSING.md`](./LICENSING.md)).

## 7. License

In short: the ideas travel free with attribution, and the code stays open forever, for everyone, no matter who touches it. The plain-language explanation is in [`LICENSING.md`](./LICENSING.md).

---

The farmers of the subak never asked whether ordinary people could govern something complex and vital. They wrote their rules and opened the water. The systems that govern your days have rulebooks too. Could you read them if you asked?

---

© Kelvin Chau, 2026
Named in homage to the *awig-awig* and *subak* traditions of Bali and Lombok, Indonesia.
Documentation licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); code under [GPLv3](https://www.gnu.org/licenses/gpl-3.0.html). See [`LICENSING.md`](./LICENSING.md).
For attribution, citation, or inquiries: kelvin@rootrebuilder.org · [https://au.linkedin.com/in/kfkchau](https://au.linkedin.com/in/kfkchau) · or open an issue here.
