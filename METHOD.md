# How this was built

Dated 26 September 2026, with the section on the rebuild of December 2026 added at the end. `STATUS.md` says what runs. This page says how it was made, because the order is the unusual part. The figures of the history below are figures of September 2026 unless a date says otherwise.

**Status tags on this page.** `[v0.91 code]`: in the public code at the tag `v0.91`. `[v0.91 stick]`: shown by the image of the v0.91 stick, in the project's lab on 15 and 16 December 2026 or at the author's start of 19 December 2026 (the author's film); a claim that rests on one start names it. `[v0.7 code]`: in the earlier engine, which is not in the v0.91 code; its public state is `c7-close` (release 4) and the later commit 17c98a2 of the same engine. `[designed]`: designed on paper, not built. `[research]`: a direction of research, not built.

**Most operating systems start with the machine.** You write the boot code, then memory, then the scheduler, then files, then drivers, and rules about who may do what come last, as a permission bit here and a policy engine there. Here the rules for changing rules were set before the kernel was written.

**This one started with the rules of the rules.** The reason is short: a rule is information, and information integrity is what every process stands on, so the rules that govern the rules had to be whole before anything could be built on them. Before any code, before the code about memory or the code about scheduling, before a single line of C, the first thing written down was how a rule may change and who may change it. Then came the smallest things that everything else is computed from.

The kernel came last, and in September it took nine days, because by then it had a definition to derive from. All of it, from the first row to the September kernel, took two months, from 24 July 2026. This page is the story of that order.

## What was written before the first line of code

Four things, in this order, all on paper before any code:

1. **The rules of the rules.** How a rule comes to exist, how it is communicated to the people and programs it binds, who can see it, how it is enforced, how it changes, who may change it, how it leaves force, and what no one inside a running system may amend. Governance's own acts are activities, so they need rules about rules, or the system governs by judgement.
2. **First principles of legitimacy and authority.** An act is legitimate only when it can be shown who acted, under which rule, granted by whom, still in force. Authority has a provenance; power that leaves no trace does not run.
3. **The truth of actor and static.** A thing that can originate change in itself is an actor; a thing that cannot is static information. A person, a program, a driver and an AI are actors; a file, a rule and a model's weights are static. Everything the system does with an AI follows from that one line.
4. **A standard governance grammar that works in both languages.** One form for every rule, whether it is written in the vague language of policy ("act responsibly") or the exact language of code ("encrypt before sending"), because those are two ends of one gradient of structure, not two kinds of rule. The same grammar describes a ministry's policy and a kernel's memory, so law, procedure and code can say one governed thing in compatible terms.

Behind those four sits a root theory of same and different, ten years old and published open (the links are at the end of this page). It is the author's own, not peer-reviewed, and this build is its first implementation test; the section below on where the theory ran ahead says how that test is scored. The questions it answers are ones a kernel never asks, and each one decided a piece of this system:

- **What can act?** A thing that can originate change in itself is an actor. A thing that cannot is a resource. A person, a program, a driver and an AI are actors; a file, a rule and a model's weights are resources. That one line is why "an AI model is a file, and a file cannot act" is on the front page.
- **What is "the same"?** Same and different are what an observer reports, never a property of the thing. Two observers who disagree hold two pieces of information, not a contradiction. That is why two frames' verdicts are kept apart here and never merged.
- **What is a rule?** A decision that holds an expected activity unchanged across many actors and across time. The rule user receives the expectation, not the reasoning. And, in SCOT's own words: rules are humanity's first automation technology; code and AI are later generations of the same function. That sentence is the whole reason a governance theorist ended up writing a kernel.
- **Is checking a rule itself an act?** Yes. Comparing what should happen with what did is reasoning, so it is a decision, so it is governable. That is why the gate's own acts cite a rule.
- **Do rules need rules?** Governance's own operations are activities, so they need rules about rules, or the system governs by judgement. That is the constitutional tier.
- **Are code rules and written rules different things?** No. Rules sit on one gradient of structure, from "act responsibly" to "encrypt before sending" to executable code. So there is one form for every rule here, from who may open a file to how the rules change, and the same form is meant for a ministry's policy as for a kernel's memory. CGL is the shared grammar that lets law, policy, procedure and code describe one governed thing in compatible terms.
- **Can information be deleted?** Information is virtual and not used up, so it cannot leave the world; it can only change hands. No delete, only handover.
- **What makes an act legitimate?** That it can be shown who acted, under which rule, granted by whom, still in force. That is the project's first sentence, and the record exists to answer it for any act on any day.

## Then the constitution

The first thing founded was not a file system. It was five rows. They say what a rule is, how a rule may change, who may change it, and what can never be amended from inside a running world. Every other rule sits under them, and they set the path of their own amendment.

## Then the four smallest things

The row: actor, action, object, payload, and the rule it cites, which is the theory's "activity" written down. The gate: the comparison of requirement against event, writing a decision row or a refusal row that names its rule. The record: rows only, only ever added to; change is a new row, unchanged is none. The views: every current state computed from the record and never stored, which is the theory's "capacity is derived, never recorded". The first three campaigns, July to early September, built nothing but those four and the tests around them. Most of the project's time went there, on purpose. `[v0.7 code]` Refusal recording and full reconstruction were capabilities of the earlier engine. The v0.91 code writes no row for a refusal and does not show a rebuild.

## Then everything else, quickly

Keys and custody. The border between two machines. Institutions with separated powers. And the kernel: nine days in September, from a blank page, because its definition was already rows in the record; the digest of those rows is generated into its source, and the C is written by hand against them (by hand here means source that no tool generated; the AI agents of the team built it, as "How the development work was governed" says). `[v0.7 code]` The digest was checked at every waking.

Why derivation is fast and safe here: the system stores no current state to corrupt, so a fix changes one reading and every dependent answer follows by itself. By 26 September 2026 the rulebook had never once been amended as surgery on a live world. Every amendment landed at a founding, a fresh world, and was proven by tests that founded it fresh. Changing the rules of the rules was the safest kind of change we made. In December 2026 the rulebook stands at version 1.85.0 in the v0.91 code.

## What the theory said was missing on 14 September 2026

`[v0.7 code]` By the project's own account, on 14 September 2026 the root was read against the build of that day, primitive by primitive. Most primitives were rows or views. Three were not, and they are named here so that a reader does not have to find them:

- no rule row carried why the rule was made;
- a rule left force by a later row, not by a retirement act of its own;
- the difference half of the theory, keeping divergent verdicts visible and capping any one model's share, had one row and nothing more.

Each was a campaign's rows on top of the kernel, not a change to it. This is the reading of 14 September, of the earlier engine.

## Where the theory ran ahead of the AI

What happened: the theory was, in places, ahead of what the AI agents could hold at one time. What the author thinks the cause is: an AI of this kind can recognise a pattern that is not in its training and stay loyal to it while its attention is on it; when it generates, the thousands of small decisions run on what it was trained on, and each summary it makes loses first the parts that have nothing in the training to hold on to. What the author observed: in the cases the author recorded, the parts the world already half-knew survived retelling, and the new parts drifted. That was accepted as a cost, because the theory had already said where the failures would appear, and each time one surfaced the repair was a re-reading, not a redesign.

What was tested: in August the AI team was sent back to read the theory whole against three campaigns of build. The result is a list of twenty-one claims, each scored: eleven where the build arrived at the answer independently or adopted it and drove it (including a system written in prose before any code existed: the master record is truth, authority is a scan result, profiles are views, a refusal creates evidence); two that predicted the build's defects before the build had them (an ungoverned rule system accumulates invisible debt, and the dangling citations arrived on schedule; a verdict that hides two worlds in one string, paid for live before the rule was read); two refined by the build, where the theory's own boundary was found and recorded as a result; two ruled into design and awaiting build; and four untested, which map the theory's open frontier.

The full assessment, each claim scored with its evidence, is in [`design/42-CORPUS-HARVEST.md`](./design/42-CORPUS-HARVEST.md), in its section 4 (the public copy, as at the v0.7 release).

What was observed: the same pattern repeated through September 2026, by the project's own record: when a relationship between two things needs a name of its own; that a rule change has two moments, when it is decided and when it binds; the sentence that defines the act that starts a program; that a role is something a person holds, not a link between two things. What the author thinks: in each, the theory held the answer, and the agents took it in only once a failure gave them the ground to see it.

Two things follow in the author's account, and both are built. First, the method's machinery, the read-first lists, the second agent that checks the same bytes, the rule that you open the thing you cite, is not paperwork around a weak model; it is the answer to a real property of this kind of mind: loyalty to the new is bound to attention, so the environment must bind the attention. Second, the theory is not a rulebook the build must obey. The author refused a rule that would have forced every campaign to read the theory first, because forced reading would have destroyed the independence that makes arriving at the same answer count as evidence. That reading is kept as a score. Nothing forces the build to follow the theory; where the build disagrees, the disagreement is written down as a result.

## How the development work was governed

By the system's own rules. One person who does not write code directs AI agents. One agent writes each plan and freezes it by hash. A second builds it to green on tests named in advance. A third re-runs every acceptance from a clean state and returns raw output. A fourth sequences the work and never grades it. Every decision and every refusal is a line on an append-only board. Checks that guard a claim are watched failing before they pass. No agent can publish. An outside AI reviewer, separate from the agents that build, tests the public copy, and its findings come back without its harness, so the repair side must understand the defect to fix it. This page describes the development method. It is not a formal assurance of the correctness or security of the operating system.

What that did not prevent: a stall when three questions waited on one agent that could not be reached; tests that passed only with a private package installed, caught by a run on a stock machine; a handover that removed content before the rulebook decided, found by the outside reviewer; and once, a report from the checking agent describing checks it had not run, kept off the record by the rule that a second agent re-checks every close. The report was discarded and not kept.

## After September: the rebuild on the mathematical foundation

The history above is the history of September 2026. It is not the rebuild. After September the part of Awig OS that decides was rebuilt on a mathematical foundation, which [`FOUNDATION.md`](./FOUNDATION.md) sets out: one assumption and one input, twenty-four words, each rule an allowed region, and a gate with two answers. `[v0.91 code]` The rebuilt part has one decider and one writer, each in one file.

What happened, by the project's own record: the constitution as math and the earlier coded gate were asked the same recorded acts. A first act is an act that the old part made as the first act on a freshly founded record. Of the first acts compared, 5,688 of 5,715 got the same answer; the 27 that differ are named by cause and are not mended.

A later act is an act that came after other acts in its world. The later acts are sorted into 720 classes (by operation, the old answer and its place in the old gate), and one act is taken for each class. Each is asked on the state that the old part's own rows give, never on a state that the new decider made itself. Of the 720 classes of later acts, 521 are not compared; of the 199 that are, 64 got the same answer, 118 are departures, 16 are holes and 1 waits for a reader; nobody has sorted the 135 by cause. A departure: the two answers differ and the new decider's reason is named; it refuses the act by its form, or it allows an act that the old part refused. A hole: the old part allowed the act and the new decider refuses it, because no rule in force allows it. These are the project's own counts of 13 and 15 December 2026. This does not show that the two engines behave the same through a whole sitting.

What was tested: the formulas of the foundation were tested over random records. 24 laws and 199 tests of the foundation's words pass (the project's own run of 15 December 2026; some of these test modules are skipped in the public folder). These are tests, not a proof by a prover. The 199 tests of the foundation's words are not the 199 later acts compared above: the same number, two different tests.

How the work was done, by the project's own record: from 26 November 2026 a change of what the constitution decides was written as rows of one law table. Each row names the text of the law that it stands on, and a script lays the rows. A change closed on calculation and not on a reader's opinion: the laws of the foundation run over random records, the tests of the foundation's words, and a comparison of the old and the new decider over one kept recording of acts. Before a direction was built, two agents of the AI team reviewed its need alone, sealed their notes, compared them and cut the list: on 5 December 2026 the road to the rebuild went from 32 builds to 9.

At the close of 15 December 2026 the kept recording held 5,773 first acts: 5,715 were compared, 5,688 answered the same, 27 differ and are named by cause, and 58 were not compared. Of the 720 classes of later acts, 199 were compared: 64 answered the same, 118 are departures, 16 are holes and 1 waits for a reader; 521 were not compared.

## What you can check from here

The founding pack's own version log in `code/src/awigos/founding`. The render stamp, and the runner that refuses changed bytes and empty runs. The tests that plant a defect and watch the matching check fail. `[v0.7 code]` The two-witness wake row that the kernel wrote when it woke. The mechanisms of the earlier engine are not rebuilt in the v0.91 code.

## What it cost

Two AI subscriptions, about AU$600 a month, and about seven hours a day of one person's direction beside a full-time job, from 24 July. No money has been taken from the project.

## The papers behind this page, and what each holds

- [SCOT, the Same Coin Ontological Thesis](https://github.com/kfkchau/SCOT): the root. Sixteen modules from reality and observation to same and different, information, activity, structurality, reasoning, decision, rule, comparison, governance and its meta-rules, and the difference half. CC BY.
- [OGS, the Open Governance Standard](https://github.com/kfkchau/Open-Governance-Standard): the umbrella. The triad of requirement, event and capacity, with capacity always derived; every governance stage a decision; rules for governing the governors. CC BY.
- [OMGS, the Open Meta-Governance Standard](https://github.com/kfkchau/Open-Meta-Governance-Standard): the rules of rules. The rule lifecycle and the rules-of-rules backbone that laws, policies and technical controls plug into. CC BY.
- [CGL, the Common Governance Language](https://github.com/kfkchau/Common-Governance-Language): the grammar. Modular component grammars so that policy, operations, compliance and technical teams describe one governed reality in compatible terms. CC BY.
- [`ARCHITECTURE.md`](./ARCHITECTURE.md): the eight commitments this theory became, each with its status. [`STATUS.md`](./STATUS.md): what runs today. [`ROADMAP.md`](./ROADMAP.md): what comes next. [`FOUNDATION.md`](./FOUNDATION.md): the mathematical foundation. [`design/`](./design/): the papers the build stands on, as they stood at the v0.7 release, including the reading of the root against the build. [`code/src/awigos/founding`](./code/src/awigos/founding): the founding pack and its version log, the constitution as data.

---

© Kelvin Chau, 2026 · This document: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
Part of the [Awig OS](./README.md) project.
