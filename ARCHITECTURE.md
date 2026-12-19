# Awig OS: architecture

This page describes how Awig OS is built. It has two main parts. The part that decides (a decision engine) decides each act that is put to the gate. The kernel starts the computer and, on the v0.91 stick, runs the shell, where a person types acts. Awig OS uses its own words for its parts, because the shell prints them: the gate, the record, a row. The glossary below gives each word its usual technical term. The [README](./README.md) introduces the project. [STATUS.md](./STATUS.md) records what can be run and what has been tested.

**Status tags on this page.** `[v0.91 code]`: in the public code at the tag `v0.91`. `[v0.91 stick]`: shown by the image of the v0.91 stick, in the project's lab on 15 and 16 December 2026 or at the author's start of 19 December 2026 (the author's film); a claim that rests on one start names it. `[v0.7 code]`: in the earlier engine, which is not in the v0.91 code; its public state is `c7-close` (release 4) and the later commit 17c98a2 of the same engine. `[designed]`: designed on paper, not built. `[research]`: a direction of research, not built.

**What changed since October.** The part of Awig OS that decides was rebuilt on a mathematical foundation that is designed to stand on one assumption and one input. Its code has twenty-four words, each rule an allowed region, and a gate with two answers. [FOUNDATION.md](FOUNDATION.md) sets it out.

The September engine decided each act by checks written by hand in its code; by the project's own account, a count of 26 November 2026 found 291 of them. The author's direction of 2 November 2026 was that the new constitution does all that the old one does and more, in a different way: the rules stand as rows of the record, and one decider reads them against a foundation that is written as formulas. That was a direction and not a result: [STATUS.md](./STATUS.md) lists, under "What left the code", what the earlier engine did that the new part does not yet do. On 4 December 2026 the author ruled that the old part is not patched to fit. It is rebuilt, so that every act that proposes a change or reads a view goes through one entry (`law`, `record` and `hash` read directly and are put to no gate): one decider decides and one writer writes.

## Glossary

| The project's word | The usual term | What it is in the v0.91 code |
|---|---|---|
| the part that decides | decision engine | Python: one decider (`loop.py`) and one writer (`one_writer.py`), with readers of the copy and of views. It decides each act of the shell that is put to it, and writes the rows of an allowed act. |
| the gate | decision step (policy decision point) | The step in which an act is proposed, its form is looked at, and then whether it lies in a rule's region. The answer is allowed, naming the rule, or refused, naming the reason. |
| an act | a governed request | A request to change the record or to read a view, which the gate decides. A person types it at the shell, or a program proposes it. |
| the record | append-only log | The rows, which the shell only adds to, in memory. Three things are called a record on the v0.91 stick; see section 0.3. |
| a row | log entry | One line of the record. |
| a rule | policy | An allowed region: it states only what is allowed. Rules are rows of the record. |
| the rules in force | the active policy set | The rules the decider reads now. `law` prints `rules in force:` followed by 483 on the v0.91 stick. |
| the constitution | the base policy set | The 24 words and the constitutional rules, set out in [FOUNDATION.md](./FOUNDATION.md). In the v0.91 code the founding holds constitution and law together. This release does not show that the decider treats the constitutional rules differently from the others. |
| the founding pack | the rulebook as data | `code/src/awigos/founding/founding-pack.json`, at version 1.85.0. |
| the kernel (the C part) | operating-system kernel | x86-64, in C and assembly, under `code/src/awigos/body`; on the stick it loads one program and starts a small Linux for the keyboard. |
| the box | enclosure (a virtual machine) | A box that the processor's virtualization keeps apart for the processor's own accesses, in which the kernel starts a small Linux for the USB keyboard. The kernel gives it the one real USB controller; nothing in this code limits that controller's own memory access. The screen prints its lines with the prefix `BOX-`. |
| the shell | interactive command shell | The program in which a person types acts. On the stick it is the program that the one interpreter runs. |
| a program | application | One of the programs the word `programs` lists at the shell. On the stick they are made as rows when the stick is built, not at the shell. The clock, one of them, is not on the record (section 0.2). |
| a module | shared component | A block of rows that programs share. |
| the record segment | kept data file | One kept file on the stick, 397,820 bytes (`probeseg-switched.img`), whose rows the old part cut earlier. |
| the start attestation | start-up fingerprint (not a measured boot) | At its start the shell writes a digest over 15 of its own files, as four rows. It is compared with no known value. |
| the seam | interface layer | One file, `code/src/awigos/bridge/host_seam.py`. It names the twelve kinds of work. |
| an actor | an agent that changes information | `[designed]` A person, a program, a driver or an AI. Information never acts. |
| a view | derived read-out | Information the system computes from the record. |
| awig-awig | a deployment's complete rule set | `[designed]` Self-written, legible and machine-executable. The code does not use the term. |

## 0. Architectural overview

Awig OS investigates how constitutional governance can become a foundation of computation. `[designed]` Its central proposition is that rules, authority, activities and changes to the governing state can be expressed through a common record architecture, rather than kept as separate systems that can disagree.

Awig OS is a research project. The part that decides and the kernel are experimental research implementations, and neither is a finished product. The pages say how far each goes.

### 0.1 Components and implementation boundary

The v0.91 code holds two principal parts.

| Component | Role | In the v0.91 code |
|---|---|---|
| The part that decides (decision engine) | Decides each proposed act under the rules in force and writes the rows of an allowed act | `[v0.91 code]` Python, rebuilt on the mathematical foundation: one decider and one writer, with readers of the copy and of views |
| The kernel (operating-system kernel) | Starts the computer and, on the stick, runs the shell | `[v0.91 code]` x86-64, in C and assembly, under `code/src/awigos/body` |

The shell gives a person access to the part that decides. `[v0.91 code]` By the project's own account of a run of 15 December 2026 in a copy of the render, it starts on a Linux host with Python 3.12.3. `[v0.91 stick]` It also runs on the bootable USB image, where the kernel starts the computer and the shell is the program the kernel runs. These are two distinct arrangements, and running the shell on a Linux host does not exercise the kernel.

Builds of the kernel from October 2026, not the v0.91 stick, booted one HP laptop from a USB stick (the October images); [STATUS.md](./STATUS.md) gives the dates. `[v0.91 stick]` On 19 December 2026 the author showed the v0.91 stick on an HP laptop (the author's film).

`[v0.91 stick]` No Linux kernel runs beneath the Awig kernel. On the stick the kernel's first line, after GRUB's, says so: `Awig OS body: memory bring-up (no Linux beneath)`.

`[v0.91 stick]` The computer's firmware starts GRUB from the stick, and GRUB loads the Awig kernel with its parts. The kernel is hand-written C and assembly, apart from one generated header, and no Linux kernel runs beneath it. It first compares its parts with the rows of the record segment. Then it loads one program: the unmodified Python 3.12 interpreter, with its C library and its standard library, from one sealed image whose digest it checks. The kernel's own loader starts the interpreter, the kernel itself answers the interpreter's system calls, and the interpreter runs the shell.

`[v0.91 stick]` The USB keyboard takes a second road. The kernel starts a small Linux (a Linux guest) with 128 MiB of memory, inside a box that the processor's virtualization (Intel VT-x) keeps apart for the processor's own accesses. The small Linux loads five driver modules (hid, usbhid, hid-generic, xhci-pci-renesas, xhci-pci), none a disk driver. Its stock kernel has disk drivers built in, and the box shows it one USB controller and no disk controller. Nothing in this code limits that controller's own memory access, as the glossary's row on the box says.

`[v0.91 stick]` What the box may touch is a declared list that the kernel prints at each start: the one USB controller, the clock chip, and devices that the kernel imitates for it. Of the clock chip, a read of its data port and a write of its index port are passed; a write of its data port is dropped, so the box never sets the computer's clock. That is by the code; no start measured the clock before and after. The box also makes the port, clock and PCI accesses that the declared list names, and the kernel serves or refuses them. The box keeps a row for the first exit of each class and direction and counts the repeats. A port that its declared list does not name is refused, with a row, and the small Linux goes on. An exit of a kind the box does not serve ends the small Linux, with a row that names it; so does a full table of rows (64 places).

`[v0.91 stick]` The one thing the box sends to the shell is one number for each key event, through one port, which the kernel hands to the shell's input. The Python interpreter does not run inside the box.

`[v0.91 stick]` On the lab start of 16 December 2026 the box handed over 1,513 keys and dropped none, and the kernel's own keyboard road read none. On the author's start of 19 December 2026 the kernel printed that the first byte from the computer's own keyboard controller opened the shell's road (the author's film; by the project's own account).

The release's pack names glibc, openssl and a Python build because the sealed image carries them as files for the interpreter.

The screen also prints `The keys are read as a US keyboard.` `[v0.91 stick]`

### 0.2 Three things kept apart

1. **Decisions over the shell's acts.** `[v0.91 code]` `[v0.91 stick]` Each act typed at the shell that proposes a change or reads a view is put to the gate and decided under the rules in force, 483 on the stick (the words that only read, such as `law`, `record` and `hash`, are asked of no gate). The answer names the rule it cites. An allowed act is written as rows; a refusal writes no row.
2. **The kernel's own enforcement.** `[v0.91 code]` What the kernel itself holds apart, it holds by its own C code, written by hand. It keeps rows of its own in memory, and the gate does not decide them.
3. **Governance of the kernel by the constitution.** `[designed]` It is not built. In the v0.91 code the gate decides the shell's acts, not the kernel's.

`[v0.91 stick]` The shell says of a refusal by the gate: `This cut writes no row for a refusal.` The kernel keeps what it refuses at its own crossings as rows of its own in memory, up to a fixed number, and it counts the rest.

`[v0.91 stick]` One of the forty programs the stick lists, the clock, is not on the record; the screen says so. The one decider decides each act of the other programs' rows before it is written.

### 0.3 The records on the v0.91 stick

Three different things are called a record on the v0.91 stick. Each has one name below: the shell's record, the record segment, the kernel's own rows.

First, the shell's record: 106,387 rows at the lab start of 16 December 2026, with 483 rules in force. It is made on the build machine from the rulebook, shipped on the stick and held in memory. Every act that you type, if it proposes a change or reads a view, is decided against it, and the rows of an allowed act are added to it in memory. It is the shell's record, the one that the gate decides every act of the shell on, except the clock program's.

Second, the record segment: one kept file of 397,820 bytes, whose rows the earlier Python engine cut; the stick's maker added the digests of the three built parts and its own digest. The kernel reads it at the start for one purpose: the kernel checks the segment against its digest, and the kernel's three parts must match the digests that it names. By the project's own account, no act of the shell is decided on it.

Third, the kernel's own rows: short tables of fixed size in the kernel's memory. They hold what the kernel served and what it refused at its own crossings. They are unsigned, they are in no chain, the gate does not decide them, and they end with the power.

The shell also stores each written act as one file in an image that the kernel holds in memory, and reads it back. By its build, the C part of this stick holds no driver for a disk of the computer. Its record disk is an image in memory: the kernel prints `DISK: ABSENT` and `DISK: MEMORY IMAGE 132097 sectors (no device is read or written)`.

`[v0.91 code]` The kernel's code holds a file system for a record on a disk, with 2,048 entries and a data region of 64 MiB. By its build, the v0.91 stick's C part holds no driver for a disk of the computer.

### 0.4 The relationship between the design and the code

`[designed]` The part that decides is meant to serve also as an executable specification: the kernel is to be tested against it, act for act, the same acts under both.

`[v0.7 code]` The earlier engine was a governing layer in Python, built so that the rules ran and could be tested before any kernel existed. Its mechanisms and results must not be assumed to apply unchanged to the v0.91 code. The measurements that compared the same acts under Linux and under the kernel belong to the v0.7 code.

A defect in a mechanism is not a defect in its contract, and the pages say which is which: a test that fails is listed with what it needs; a promise the code does not yet keep is listed under what is not true yet.

The model is intelligence-neutral. `[designed]` A person, a program, a driver and an AI are the same kind of actor to the gate, told apart only by what each can prove and holds.

## 0a. What the rules cannot change

`[designed]` `[v0.7 code]` Every act reaches the record through one gate, which writes a decision citing its rule, or a refusal citing its rule, as a row. Exactly four kinds of row are written without a gate decision, each named and bounded, and every one passes through the store's single appender: the founding rows that bring a world into existence; the two-stream audit mirror; the chain-anchor ceremony; and the gate's own refusal and effect-failure rows. These four are the floor below the rules: what deciding itself stands on. A rule can change what the gate decides. No rule can remove the appender, the chain or the founding they rest on, and a rule the world was founded on refuses retirement while the world runs. In the v0.91 code a refusal is not written as a row.

`[v0.91 code]` The one decider decides each act and the one writer writes the rows of an allowed act. A refusal writes no row, and the chain of the rows is not checked. The four kinds of row above are therefore a design, and not a statement of what the v0.91 code does.

`[v0.7 code]` The earlier engine wrote the four kinds in `src/kernel/gate.py` (the founding rows and the refusal and effect-failure rows), `src/kernel/protection.py` (the two audit streams) and `src/kernel/store.py` (the chain anchor). Those files are not in the v0.91 code.

### Founding authority and operating authority

`[designed]` The design puts the human owner above the whole, never inside it. METHOD.md records that the founding was five rows: what a rule is, how a rule may change, who may change it, and what can never be amended from inside a running world. Every other rule sits under them, and they set the path of their own amendment. The words, the principles and the constitutional rules are meant to be the constitution: written before installation ends, and unchangeable through the gate; this release does not show that the decider enforces it. The law is made by acts after that, and acts can amend it. The split between constitution and law is a design, not a running split: the founding holds constitution and law together. The rulebook stands at version 1.85.0 in the v0.91 code. By the account of [METHOD.md](./METHOD.md), to 26 September 2026 every amendment of it landed at a founding, a fresh world, and none as surgery on a live world.

`[v0.91 stick]` The shell tells the tester: `You act as the owner, and this cut has no account.` The v0.91 code holds no authenticated account. A design position of the author is not evidence that every act of the owner is decided under the constitution today.

`[v0.91 code]` The first row of the rulebook is the owner's act that founds the record. It states how a row is hashed, that the place of a row in the record is its order, that an act names an actor, an action, an object and a target, and that every decision and every refusal cites a rule. Among the root laws that follow, the rulebook states: "the constitutional records themselves refuse amendment and retirement"; "no governed act may be made invisible, and no amendment may lower the audit floor"; and "root authority is never orphaned (the owner may not remove their own authority without a valid human successor) and is never transferred to a pure-agentic actor".

These are statements of the rulebook. This release does not show, test by test, which of them the v0.91 decider enforces. The first row also names how a key is bound to an account; v0.91 has no keys.

## 0b. Information, actors and decisions

### Information integrity

A rule is information: a row in the record, and a row never acts. `[designed]` So the information is the thing to keep whole, and the integrity of a process stands on the integrity of the information it is decided from. The record is meant to be the definitive source of the governing state. Rules in force, authority and other views are computed from the recorded information, so a change to the rules reaches every answer computed after it, without a separate edit to each one.

Above the working rules sit the rules of the rules: how a rule comes to exist, how it is told to those it binds, who can see it, how it is enforced, how it changes, and who may change it. `[designed]` They are meant to be the most protected information in the system.

`[designed]` Rebuilding concerns the governing state, which is held as rows: from the rows the state is meant to be computable again. The v0.91 code does not show a rebuild. `[v0.7 code]` The earlier engine did.

This is not a claim that unrecorded content, volatile execution state or every external effect can be recovered. The rows of a sitting at the shell live in memory and end when the shell ends. [WHAT-THIS-IS-FOR.md](./WHAT-THIS-IS-FOR.md) explains the distinction through an example.

### Actors and structured activities

`[designed]` Actors are the only things that change information, and they do it under rules, which are information. A rule never acts. An actor is never a rule. Static information never changes anything. A program's source and an AI model's weights are information; a running program, a driver, a person or an AI is an actor.

A further line is drawn between the unstructured and the structured, what is said and what is done. `[designed]` Prose, an AI's included, never moves the system. The gate decides the matching structured request against the rules, and an allowed change is rows in the record.

### Decisions, effects and time

`[designed]` A decision is written down before its act takes effect. For a change defined entirely in the record, writing the allowed row is the change. For an effect outside the record, the allowance and the completion are two things, and a decision alone cannot show that the effect completed.

`[designed]` A row carries two times: when it was written, which the record itself stamps, and when it was decided, which the record bounds (the v0.91 row lines print three time values; this release does not say what each is). So the order of acts can be checked afterwards and never has to be reconstructed.

## 1. Eight architectural commitments

Each commitment carries its status in tags, so that the design is not mistaken for the code.

### 1.1 Record what happened, compute everything else.

`[designed]` One append-only record is meant to be the definitive source of the governing state. Views, indexes and screens are computed from it and are replaceable without a competing source of truth.

`[v0.91 code]` The rules are rows of the record, which the decider reads there, and the record only grows. This describes how the engine works. It is not protection against an administrator who edits the stored data.

`[v0.7 code]` Rebuilding every view to matching fingerprints, hash for hash, was done by the earlier engine. It is not in the v0.91 code; section 0b says what rebuilding covers.

### 1.2 Information and actors, kept apart.

`[designed]` Information never acts. A program's files are information. A program becomes an actor only when the system loads it, on the record, with its rules sealed, and it cannot ask for more than it declared. An AI model is a file until a program loads it: the weights stay information, and the program that loads and uses the model is the actor.

`[v0.91 code]` The start compares the kernel and the interpreter with digests named by the record segment, and by its code refuses a start that does not match; no start of v0.91 with a changed byte is on record. The programs on the stick are made when the stick is built, not at the shell.

`[designed]` Every program is to have a birth row, with its rules sealed at load.

### 1.3 One rule format, and a permission is one shape.

`[designed]` Every rule, from who may open a file to how the rules change, has the same readable, executable form. There is no privileged rule syntax for privileged actors. Each deployment's complete rule set is its awig-awig: self-written, legible, machine-executable. A permission is one actor, one action, one object, one target; changing it reshapes that one rule by recorded edits, and never stacks a second rule on top.

`[v0.91 code]` A rule states only what is allowed, and the rules are rows of the record.

`[v0.7 code]` The earlier engine used this rule format.

### 1.4 Views never act.

`[designed]` A view is information the system computes. It has no code, no box and no pen. Only the system makes a view, and a program's own reading of the record is a private belief.

`[v0.91 code]` The reader computes views from the record. A view is never a decision.

### 1.5 A gate wherever a pen is, and nowhere else.

`[designed]` Deciding happens in exactly one place per record, beside the rules in force. The pen is the writer. History, content and views may live anywhere. On the way to a decision every view a change touches may mark it go or no-go, and the mark stays on the record; but a mark is sight, and only the gate has force.

`[v0.91 code]` `[v0.91 stick]` One decider decides each act of the shell that is put to it (the clock program is outside it), and one writer writes the rows of an allowed act. On the stick they run in the environment the kernel provides. A refusal is not written as a row.

`[designed]` The design has many machines, each with its own record.

### 1.6 Every actor in a box with two openings.

`[designed]` One opening faces the actor's user (the demand side) and one faces the system (the supply side), and there is no third. Actors never talk to each other directly; the system is the only medium, which is why the record is meant to be complete. The person holds one opening only, and that is what makes the person the end user. An AI organisation, with several perspectives and separated powers under its own constitution in the system's rule format, is a tenant of this box. Unstructured work is delegated to it. Structured work is always performed by the system.

`[designed]` An AI may meet a malicious instruction in a document and attempt an act its user did not intend. The turned document arrives on the demand side. Whatever the AI organisation then wants arrives on the supply side, as a proposal that the gate decides against the rules. What this bounds is the damage: it is bounded to the grants the organisation holds, and a turned organisation can still misuse those grants. An outside submission becomes a draft the gate decides (`design/51`).

`[v0.7 code]` The two openings and the border for outside submissions were built and tested in test worlds between a host and a guest. They are not in the v0.91 code.

`[designed]` The design puts every program in a box at load, with the AI organisation inside it (`design/39`).

`[v0.91 code]` The kernel's enclosed Linux (the box) is an enclosure of its own kind. It is not the constitutional two-interface model.

### 1.7 One handshake for everything outside.

`[designed]` Who, by signature; what code, by fingerprint; sane memory, by the record chain; then one signed row and one signed receipt. A device, a foreign program, another organisation and a person use the same mechanics, graded by what each can prove. The grading is not built.

`[v0.7 code]` The border and the receipt were built and tested in test worlds.

### 1.8 The identity of the running software is checked at the start.

`[v0.91 code]` By its code, the kernel, with no Linux kernel beneath it, compares its parts with the record segment and refuses to start on a mismatch; no start of v0.91 with a mismatch is on record. The kernel's own definition is rows; its tie to them, their digest, is generated into its source. Nothing shows that the expected fingerprints are themselves authenticated, and the image is unsigned.

`[v0.91 code]` On 18 December 2026, on the project's build machine, the kernel built from the v0.91 code with gcc 13.3.0 was started once in QEMU 8.2.2. It printed 163 lines; 33 end in PASS and none holds FAIL. The disk, the keyboard's box and the network printed that they were absent, and the check of its parts against the record segment did not run in it. The last line was `BODY-HALT`. `[v0.91 stick]` The stick's start ran the checks: on the lab start of 15 December 2026 the three checks named core, interpreter and tree each printed MATCH.

`[v0.7 code]` The earlier engine also checked its record, its constitution and its keys before it acted, witnessed by two bodies, and checked the digest at every waking.

Five things are kept apart.
- At its start the shell writes a start attestation: a digest over 15 of its own files, as four rows. It records which files decide and write; it is compared with no known value.
- The word `end` prints a hash of the rows from 1 to the last.
- Through the shell, rows are only added.
- The chain of the rows is not checked. The stick's screen says so: `The chain of the rows is not checked in this cut.`
- Nothing is signed by the shell or the kernel, and no account holds a key; no signature of the image is in the pack. The image is unsigned.

The check of integrity at the start is the kernel's: it compares its three parts with the digests that the record segment names. This is not a tamper-evident record.

Awig OS does not prescribe what your rules should say. The position of the owner is in section 0a.

## 2. Implementation method: a recorded definition and two performers

### 2.1 Developing the kernel against a definition

The kernel's definition, the twelve kinds of work it may do, lives as rows in the record. `[v0.91 code]` At build, the kernel's tie to those rows, their digest and their count, is generated into its source; the kernel's own code is written by hand; the project says it is read whole. The public build uses the supplied `rows_digest.h`; making that file again needs earlier code that is not in the v0.91 code.

A generated digest identifies one definition. It does not prove that every behaviour of the kernel conforms to it.

`[v0.7 code]` The earlier engine checked the running parts against that digest at every waking, or refused to act, and regenerated the tie to the same bytes.

### 2.2 Two performers under one definition

`[designed]` Two performers can carry one definition. One is a governing layer under a Linux carrier. Beside it stands the freestanding C kernel, with no Linux kernel beneath it. `[v0.7 code]` The same acts were run under both. `[designed]` Nothing above the seam knows which performer is beneath it. A compatibility layer preserves interfaces; the seam preserves meaning: the same act, decided by the same rule, leaves the same row whichever performer carries it out.

`[v0.91 code]` The seam is one file, `code/src/awigos/bridge/host_seam.py`.

`[v0.7 code]` The earlier engine was the Linux performer and read the numbers of both side by side. The v0.91 code does not rebuild it, and the shell on a Linux host is not the earlier hosted system.

`[designed]` An earlier route, replacing a minimal Linux core subsystem by subsystem, is history, and is marked as history in `design/16`. The route in force is the one of this section, in `design/47` and `design/54`.

### 2.3 Executable specification and verification

`[designed]` The part that decides is meant to be an executable specification in the sense that the kernel is tested against it, act for act. The aim is behavioural agreement. Such tests give evidence about the cases examined. They are not a proof, and nothing here is formally verified; seL4 is the bar this project has not reached.

How the making itself was run, by the system's own rules and in what order, is on [`METHOD.md`](./METHOD.md).

## 2a. Why a kernel of our own

`[designed]` The claim of Awig OS is about the record. The question is whether a change of state is allowed under a rule, how the authority for it was established, and how the decision and its result are written down. The kernel is meant to have a writable surface limited to the record's declared acts (append, write-once, one writer), and every device effect and every device discovery is meant to be a row. A small core of our own is meant to keep the trusted base enumerable: source files a person can read in a sitting. This is a research design choice.

`[v0.91 stick]` The kernel prints the devices it finds, and each of those lines ends `[record=none]`. They are not rows. The image is unsigned.

### Enclosed workers and external effects

Linux is not excluded from the architecture. `[v0.91 code]` It serves as an enclosed driver worker, not as the kernel beneath the Awig kernel. What the worker may touch is a declared list that the kernel prints at each start. The box keeps a row for the first exit of each class and direction and counts the repeats. A port that its declared list does not name is refused, with a row, and the small Linux goes on. An exit of a kind the box does not serve ends the small Linux, with a row that names it; so does a full table of rows (64 places). `[v0.91 stick]` On the stick this worker carries the USB keyboard (section 0.1).

`[designed]` This moves the hard problem to the seam: a worker that acts outside its grant, lies about completion, or completes an effect and crashes before its row is written. Authorisation, attempted execution and confirmed completion are three things. [`STATUS.md`](./STATUS.md) says which are built, and carries the effect with an unknown outcome from the outside reviews.

`[v0.91 code]` The new mathematical constitution does not decide the kernel's own operations. The coverage of the gate on the stick is the one in section 0.2.

## 2b. Programs built as rows from shared modules

`[v0.91 stick]` On the v0.91 stick the word `programs` lists forty programs. By the project's own measure of 11 December 2026 ([the count](./README.md#programs-built-as-rows-from-shared-modules)): 39 programs built as rows, 6,929 rows of their own, 149 shared modules, a mean reuse of 49 percent. `[v0.91 stick]` On the lab start of 16 December 2026, `run calc plus 3 4` typed at the shell printed `1: plus 3 4 = 7`.

`[v0.91 stick]` The lab start of 16 December 2026 ran three programs by name: calc, notes and clock. The 39 programs of the measure are the forty that the stick lists, less the clock.

How the shared modules were found, by the project's own account of its method of 29 November 2026: before a round of programs was built, each act of each program was listed with the words of the constitution that it rests on, and the lists were set side by side. A step that two or more programs need became a module that belongs to no program, named by what it does. After each batch the lists were made again, and a part of one program that proved to be the same as a part of another moved into a module.

## 3. The theoretical foundations

Awig OS applies a wider body of research on information, authority and governance to the architecture of a computing system. The mathematical foundation of the rebuilt part that decides is set out in [FOUNDATION.md](./FOUNDATION.md).

| Research foundation | Relationship to Awig OS |
|---|---|
| [Same Coin Ontological Thesis (SCOT)](https://github.com/kfkchau/SCOT) | The root of the theory: the treatment of information, actors and governance. |
| [Open Governance Standard (OGS)](https://github.com/kfkchau/Open-Governance-Standard) | The home of the theory. |
| [Open Meta-Governance Standard (OMGS)](https://github.com/kfkchau/Open-Meta-Governance-Standard/) | A kernel for governing rules themselves: rules about rules, who may make them, how they change, and how a change is recorded. |
| [Common Governance Language (CGL)](https://github.com/kfkchau/Common-Governance-Language) | The grammar through which governing requirements are expressed in compatible terms. |

`[designed]` The rule lifecycle becomes the system's change process, the ontology becomes its information schema, and the roles of rule user, rule maker and decision maker become accounts with recorded, traceable permissions. The v0.91 code holds no individual account.

OMGS is CC BY 4.0. Anyone can implement it, in any system, open or closed, without contacting this project.

## 4. Milestone 0: the seed

The seed milestone is deliberately minimal:

> One rule executes in the standard format; one permission runs and leaves a verifiable trace; a third party can independently verify both.

The full rule engine, the border and the kernel grew from that seed. It stays available under the tag `milestone-0-seed` as a small historical reference that can be run (no stranger's run is on record). Its worth is an executable rule and its trace, not the completeness of what came after.

## 5. What ships, and the one warning

The runnable code is in the [`code`](./code/) folder. It is generated from the private source and checked, never edited by hand. It holds the part that decides, its tests and tools, and the kernel's source under `code/src/awigos/body`. No bytes of anyone else's code are included; the two inputs the full kernel build takes from your own machine are named in [`THIRD-PARTY.md`](./THIRD-PARTY.md). The USB image is a separate artifact. Its making needs the project's build machine, one kept record file and the history of the private source, so it is not made again from the public code alone; [RELEASES.md](./RELEASES.md) gives its build limits and its identity, and [STATUS.md](./STATUS.md) gives the commands, the test machines and the evidence, and says in plain words what you can try today, what exists but is not public yet, and what is only designed. Directions of research are on [ROADMAP.md](./ROADMAP.md). The design papers are in [`design/`](./design/) as they stood at the v0.7 release; they are not rendered again for v0.91, and the paper behind the new foundation is a draft that is not among them.

One warning matters to anyone who runs it on real data. **Do not put real secrets behind the v0.91 code or the v0.91 stick.** `[v0.91 code]` No account holds a key, no act is signed, and stored content is not locked for its readers. The chain of the rows is not checked, and a refused act writes no row. `[v0.7 code]` The earlier engine had keys, signing, sealed content and a checked chain; its signatures and seals were real only when its one vetted library was installed, and stand-ins otherwise; do not infer them from it.

`[v0.91 stick]` The bootable proof of concept runs in memory, and the rows of a sitting end at power-off. It has no installer and no graphical interface. The project has not established formal verification, general hardware compatibility or resistance to attack. Read the warnings and hardware notes of the release page before trying the stick.

Two things about the numbers. The commits named in `code/RENDER-STAMP.json` and `code/FREEZE.txt` belong to the private repository and cannot be looked up from here; the tags `milestone-0-seed`, `c4-close`, `c5-close`, `c7-close` and `v0.91` on this repository are the anchors you can check. And the test suite ships: `code/run_public_suite.py` runs the tests that can run in this folder and lists the rest, so any test count we publish names the machine it ran on (on the project's build machine, 19 December 2026, with Python 3.12.3 (by the project's own account), twice (in a fresh copy of the released folder with no git above it, and inside a fresh clone of the public repository; each with an empty home and no environment): in each run 161 test modules ran and 161 passed; 245 were skipped, each with its reason in the shipped list; 2,257 cases ran and none failed; 660 cases were skipped inside modules in the first run and 657 in the second; [STATUS.md](./STATUS.md) lists the skips).

---

© Kelvin Chau, 2026 · This document: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
Part of the [Awig OS](./README.md) project, delivered under the [Open Governance Standard](https://github.com/kfkchau/Open-Governance-Standard).
For attribution, citation, or inquiries: [https://au.linkedin.com/in/kfkchau](https://au.linkedin.com/in/kfkchau)
