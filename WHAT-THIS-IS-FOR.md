# What this is for

December 2026 | v0.91

What happens when an organisation needs to explain a decision, withdraw someone's authority or recover the governing state of a damaged system? These questions involve more than recording what happened. They also involve the rules and authority under which activities take place.

**Status tags on this page.** `[v0.91 code]`: in the public code at the tag `v0.91`. `[v0.91 stick]`: shown by the image of the v0.91 stick, in the project's lab on 15 and 16 December 2026 or at the author's start of 19 December 2026 (the author's film); a claim that rests on one start names it. `[v0.7 code]`: in the earlier engine, which is not in the v0.91 code; its public state is `c7-close` (release 4) and the later commit 17c98a2 of the same engine. `[designed]`: designed on paper, not built. `[research]`: a direction of research, not built.

Awig OS investigates how those elements can be represented in a common record (the append-only log of the system, whose entries are called rows). `[designed]` Rules, activities, decisions and institutional authority are meant to be expressed through that record, with the governing state and its views derived from it.

The following seven situations explain the intended capabilities and distinguish them from what can be tested today. The part that decides (the decision engine) was rebuilt on a mathematical foundation for v0.91, set out in [`FOUNDATION.md`](./FOUNDATION.md). See [`STATUS.md`](./STATUS.md) for the current implementation and its limitations, and the glossary in [`ARCHITECTURE.md`](./ARCHITECTURE.md) for the usual technical term behind each word of the project's own.

## 1. The decision you have to defend

Months after a decision was made, an auditor, court or freedom-of-information officer asks why it was authorised. Reconstructing the answer may involve correspondence, operational records and the recollections of the people involved. It can also be difficult to establish which version of a rule applied at the time.

`[designed]` Awig OS is designed to record governed activities with the rules that authorised them. The governing state is meant to be derived from the record, so decisions can be examined against the authority and rules in force when they were made. The recorded decision is meant to precede the governed effect.

**Try it in the v0.91 code.** `[v0.91 code]` On a Linux host with Python 3:

```sh
cd code && python3 experiment/shell/shell.py
```

Type `run calc plus 3 4`. The lines below are what the stick printed on the lab start of 16 December 2026. The same shell is meant to print them on a Linux host; no transcript of a host run of this line is given here:

```text
1: plus 3 4 = 7
decided: 15 rows in 10 acts by the one decider: L21/CREATE-INFO x10
```

This illustrates how a program's activities are decided and recorded through the common mechanism. `[v0.7 code]` The demonstration `seed_demo.py` of the earlier engine is not in the v0.91 code. This example does not establish comprehensive recording of all activities on the machine.

## 2. The "no" nobody can produce

A regulator asks which requests an institution refused during the previous quarter and why. If refusals were not captured consistently, the institution may be unable to provide a complete account.

`[designed]` The intended architecture records refusals alongside permitted activities, with the applicable rule and reason available for examination. The caller is meant to receive the reason so that it can respond appropriately to the refusal.

**Not yet rebuilt in the v0.91 code.** `[v0.91 code]` The shell explains refusals but writes no refusal row. It reports: "This cut writes no row for a refusal." `[v0.7 code]` The earlier engine wrote the refusal as a row, in its demonstration and in its census test.

## 3. The contractor who left

A contractor leaves an organisation. Their authority may be represented in several places: user groups, tokens, cached permissions and administrative records. Removing access from one place does not necessarily remove it from the others.

`[designed]` The intended architecture derives permissions from recorded grants rather than maintaining independent lists of permissions and denials. An activity for which there is no applicable grant is meant to be refused. Ending a grant is meant to change the record against which subsequent activities are decided.

**Try it on the v0.91 stick.** `[v0.91 stick]` The [tester instructions](https://github.com/kfkchau/awig-os-sticks#readme) say how to end a grant and put it back. On the lab start of 16 December 2026 the view was allowed. After `REVOKE` ended the grant, the same view was refused ("no rule allows", citing L4). After `GRANT` put the grant back, it was allowed again. Both words are in the code folder; no run of them from the code folder alone is on record. `[v0.7 code]` The earlier engine tested revocation in its suite.

## 4. The machine that was wiped

A machine is lost, damaged or compromised. Restoring its backups may leave an organisation with conflicting versions of its operational records, databases and governing rules.

`[designed]` Awig OS investigates recovery from the definitive record. The recorded actors, rules, grants and decisions are meant to give the basis for reconstructing governing state and its derived views to matching fingerprints.

Rebuilding concerns the governing state, which is held as rows: from the rows the state can be computed again. The v0.91 code does not show a rebuild. `[v0.7 code]` The earlier engine did.

This is not a promise to reconstruct every aspect of the machine. A running program's memory is outside the stated recovery scope, and content can be reconstructed only if the necessary content was recorded as rows.

**Not yet rebuilt in the v0.91 code.** `[v0.7 code]` The earlier engine removed the derived state, retained the record, replayed it and compared fingerprints, in its demonstration and in its suite. `[v0.91 code]` In the shell, `end` prints the hash of the rows for comparison with an independent tool; this is not a recovery demonstration. `[v0.91 stick]` The rows of a sitting live in memory and end when the shell ends.

## 5. The AI you let in

An organisation wants to use AI to assist with its work. A document supplied to an AI may contain instructions that attempt to redirect its behaviour. Restricting the resources an AI can access is useful, but the organisation must also govern what the AI is authorised to do with those resources.

`[designed]` In the intended Awig architecture, an AI organisation has two governed interfaces: requests it receives and proposed activities it submits. The AI's unstructured reasoning is meant not to directly change the institution's structured state. A proposed activity is meant to be subject to a governing decision, with its permission or refusal recorded.

`[designed]` For example, an AI influenced by a document might attempt to transmit information outside the organisation. If the relevant grant does not exist, the proposed activity is meant to be refused. This architecture is intended to limit damage to the authority actually granted. It does not prevent an AI from misusing authority that it legitimately holds, nor establish that all possible escape paths are closed.

**Not yet rebuilt in the v0.91 code.** `[v0.7 code]` The earlier engine implemented the border that receives outside submissions as proposals and tested it in host-and-guest environments. `[designed]` The complete AI organisation is a design objective, and the border is not rebuilt. Design 39 section 3 and design 51 in [`design/`](./design/) state the contract.

## 6. Verifying the software a machine runs

An organisation needs to know whether a machine is running the software it approved. A changed executable or substituted library may not be apparent to the person using it.

`[v0.91 code]` The Awig kernel checks the fingerprints of its kernel and of the interpreter it carries against expected values recorded for those artifacts, before its first act. A start in which either does not match is, by the code, refused before any governed act; no start of v0.91 with a changed byte is on record. These checks concern the identified artifacts and their expected fingerprints; they are not a general guarantee against tampering with the entire machine. `[v0.91 stick]` On the lab start of 15 December 2026 the three checks named core, interpreter and tree each printed MATCH. The image is unsigned, and the expected fingerprints are not shown to be authenticated.

**Try the load check of the sealed worker image in the v0.91 code.** `[v0.91 code]` Follow the build instructions in [`STATUS.md`](./STATUS.md). From `code/src/awigos`, build again with the designated test change:

```sh
bash body/build.sh body /tmp/awig-body PLANT_WORKER_IMAGE_TAMPER
```

Then start it, with the command that [`STATUS.md`](./STATUS.md) gives for the plain kernel:

```sh
qemu-system-x86_64 -cpu qemu64 -display none -no-reboot -m 256 -rtc base=utc -serial stdio -kernel /tmp/awig-body/body.img
```

The loader is expected to print `LOAD: REFUSED (digest mismatch ...)` on the serial line, and no row is written. This output is expected and is not yet shown: no v0.91 run of it is on record. The check of the kernel's parts against the record segment runs only on the stick's build. The project's own start of 18 December 2026 in QEMU was of the unchanged build and reached `BODY-HALT`; it did not include this test change.

## 7. The file that becomes a program

A document contains a macro. A background program operates without a visible window. An AI model is loaded into a running process. In each case it matters when information becomes part of an activity and who is responsible for that activity.

`[designed]` The design distinguishes static information from actors capable of originating change. It proposes a recorded act of creating an actor when a program is loaded, with its identity and rule set sealed at that point. The program's authority is constrained by its declared scope and applicable grants. This would make the existence and activities of programs examinable through the record. An AI model remains information until a program loads and uses it.

**Not yet implemented as designed in the v0.91 code.** `[v0.91 code]` The recorded activities of the shell's programs are decided by one decider and written by one writer. `[v0.91 stick]` The word `programs` lists forty programs; all but the clock are on the record. Those programs are prepared when the image is built, not created as independent actors through the shell. `[designed]` The recorded birth of every program, with its rules sealed, is designed and not built. See [`ROADMAP.md`](./ROADMAP.md).

---

Awig OS is not a blockchain. It uses one writer per record, rather than a shared consensus mechanism or token. Its research proposition is that the definitive record can constitute governed state, not merely report on it afterwards.
