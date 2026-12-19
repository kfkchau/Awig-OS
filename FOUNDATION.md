# The mathematical foundation of Awig OS, as it is being rebuilt

**Where this stands, December 2026.** A design in draft, and one proof of concept that runs. It is work in progress. This page says what the foundation is designed to be, what of it runs today, and what it does not claim.

The project's own words (the gate, the record, a row, a rule) have their usual technical terms in the glossary of [ARCHITECTURE.md](./ARCHITECTURE.md).

## One assumption, one input

Awig OS is designed to stand on one assumption, the distinction between same and different, and on one input, the reports of devices.

## Twenty-four words

The constitution has 24 words, its defined terms. The first is that distinction. Each of the other 23 is built only from the words above it. The whole numbers, order, counting, sum and difference are among the things built, not imported. In the design, multiplication and division are neither built nor used by any row.

The words, in their order: distinction; dot; tag; direction; bound; line; unit; distance, count, sum and difference; nested; dimension; time; entity; world; situation; change; happening; crossing; representation; interaction; observation; recording; actor; act; identity.

## A rule is an allowed region

A rule states only what is allowed. The set of acts that a rule allows is its allowed region. A forbidding is a smaller allowed region, and an act that lies outside every allowed region is refused.

## The gate has two answers

An act is proposed. The gate looks at its form first, then at whether it lies in a rule's allowed region. If the act is allowed, the gate names the rule. If it is refused, the gate names the reason.

A refusal is an answer that names its reason. In the design every decision is a row of the record. On the v0.91 stick a refusal writes no row; the shell says so itself.

## Constitution and law

In the design (the design paper's draft of 6 November 2026), the words, the first principles and the constitutional rules are the constitution: written before installation ends, and unchangeable through the gate. The law is made by acts after that, and acts can amend it. This is a design, not a running split: the founding holds constitution and law together, and v0.91 does not show the two kept apart.

## What runs today

- **A proof of concept on a USB stick.** A stick starts a computer into a shell, and the constitution decides each act that proposes a change or reads a view: an act that a person types, and each act of the rows that a program writes (the clock writes none). A change of the law changes the answer, with no change of code; here the law that changes is a grant. On 19 December 2026 the author started the published stick on an HP laptop and filmed the start: a view was allowed, the grant behind it was ended and the same view was refused, and the grant was put back and the view was allowed again (the author's film). The author had shown the same on 13 December 2026, on one laptop (the author's word, an HP), with the first stick of this round, which is not published. The page for testers says how to repeat it: https://github.com/kfkchau/awig-os-sticks#readme
- **The old gate's answers, compared.** The constitution as math and the earlier coded gate were asked the same recorded acts. Of 5,773 first acts, 5,715 were compared: 5,688 got the same answer, 27 differ (14 departures, 13 holes) and are named by cause and are not mended (by the project's own account), and 58 were not compared. Of the 720 classes of later acts, 521 are not compared; of the 199 that are, 64 got the same answer, 118 are departures, 16 are holes and 1 waits for a reader; nobody has sorted the 135 by cause (the project's own count, 13 and 15 December 2026). A departure: the two answers differ and the new decider's reason is named. A hole: the old part allowed the act and the new decider refuses it, because no rule in force allows it. [`METHOD.md`](./METHOD.md) says what a first act and a later act are. This does not show that the two engines behave the same through a whole sitting.
- **The math is tested.** The laws are run over random records, and the foundation's words have checks: 24 laws and 199 checks pass (the project's own run, 15 December 2026). These are tests, not a proof by a prover. The 199 checks of the foundation's words are not the 199 later acts compared above: the same number, two different tests.
- **Programs as rows.** 39 programs are written as rows, with 6,929 rows of their own and 149 shared modules; the mean reuse is 49 percent (the project's own measure, 11 December 2026). They are made when the stick is built, not at the shell.

## What it does not claim

- The constitution decides each act that writes a row. It does not decide what the C part that starts the computer does (by the project's own account).
- The proofs of the constitution by a proof assistant are not done.
- A second lock in the machine's chip is not built.
- The split between constitution and law is a design.
- The v0.91 stick has no account and no key, and the chain of its rows is not checked (the screen's words).
- The mechanisms of the earlier engine (accounts and keys, the tamper-evident record, locked content, handover, repair) are not rebuilt on the new constitution yet; the installer of the roadmap is not built either.
- A language for the core, each word of the constitution as a fixed piece of the chip's instructions, is a research direction. Nothing is built from it.
- The design paper behind this page is a draft and is not in the public tree as of commit 17c98a2.

---

© Kelvin Chau, 2026 · This document: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
Part of the [Awig OS](./README.md) project.
