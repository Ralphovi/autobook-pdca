# Adversarial review — issue 114 / render-architecture-diagrams

I re-ran the proof myself on this host: `mmdc` 12.2.0 with `/usr/bin/google-chrome` and the brief's puppeteer config. Chrome started this time, so this is a real render, not a grammar-only check. The scratch output is in `render/` in this sandbox. Target: `$PDCA_TARGET` (HEAD `fb42fe0`, base `80f10c1`, with the patch in the working tree).

## Evidence (red→green): reproduced, not refuted

- **Red→green holds.** Before the patch (`git show HEAD:` of each file), the renders exit 0, 0 and 1. The sequence diagram fails with `Parse error on line 15`, the `;` in the message at `booking-run-sequence.mermaid:17` on base. After the patch, `docs/design/architecture/diagrams/{c4-context,c4-container,booking-run-sequence}.mermaid` all exit 0 and print no parse error. The proof does exercise the production artifacts.
- **Text fidelity (criterion 1) holds.** I decoded and whitespace-collapsed every source message and compared it with the SVG text:
  - Sequence diagram: all 52 `->>`/`-->>` messages equal their concatenated `messageText` lines, and no SVG text is left over.
  - Context diagram: 22 of 22 quoted labels found.
  - Container diagram: 36 of 36 quoted labels found.
  - For the C4 diagrams I read `foreignObject` HTML labels. The iteration-1 objection about `foreignObject` (T5) is therefore answered: the labels are present and complete.
- **C4-verify = 77 is by design** (`gate-logs/C4-verify.log:7-10`, docs-only patch). This is not a refutation. The render above is the real check.

## Refutation attempts that landed

- NEEDS-HUMAN [human] — **Is the by-eye layout condition met? Arrows and self-loops run through message text** (`booking-run-sequence.mermaid:35,38,53,61,64,65,72` for arrows; `:48,50,59,67` for self-loops). At 3× scale, the arrow line of every multi-line message runs through its last text line, for example:
  - "pre-image changed is exit 4)" at `:53`;
  - "the owned file" at `:64`;
  - "only against a statement it discards is discarded too)" at `:38`.

  Each self-loop's curve crosses the last line of its step, for example "a journal recovery that ran stands" at `:50` and "kept pre-images unchanged)" at `:67`. Separately, the L and S lifelines cross the text of every `A->>A` step.

  The patch's `messageAlign: left` (`:1-5`) does not cause this. I re-rendered without the front matter, and again with `wrap: true` and no `<br/>`: both overlap the same way, so this is how Mermaid 12 draws multi-line messages. The C4 diagrams are clean apart from edges running through subgraph titles (`c4-container.mermaid:6,8,15,28`).

  Criterion 1 forbids a *label* overlapping a label. Whether an arrow through text counts is the human's call, and the PR body has to state it per diagram. If it does count, the builder could move the parentheticals into `Note right of A:` blocks, which Mermaid sizes separately. Iteration 1 was sent back partly on layout, so this should not be quietly accepted.
- NEEDS-HUMAN [impl] — **The build-step-5 note is now in the wrong place** (`booking-run-sequence.mermaid:57`). The note "until build step 5 the driver calls autobook decide instead … nothing written" now comes *after* three steps that need the writer: `A->>L apply-in` (`:52`), the writer's step 1 snapshot (`:53-54`) and the FX-leg gate on that snapshot (`:55`). Before build step 5 there is no writer and no step 1 snapshot. ch.6 `06-runtime-view.md:66-68` says the run "ends after the review file", with `decide` recording decisions and writing nothing. 0005 `:1044-1046` has `decide` run the FX gate on the saved review under the configuration in force, not on a step 1 snapshot. As drawn, `decide` appears to run apply-in and step 1. Fix: move the note to just after `:51` (the version gate), or reword it to say `decide` stops after the version gate and records the decisions.
- NEEDS-HUMAN [human] — **The diagram adds a writer→commands return mid-apply that 0005's contract does not define** (`booking-run-sequence.mermaid:54`, `L-->>A: the step 1 snapshot`, then `:58-67` where L carries on with steps 2–7 without being called again).
  - 0005 §4.4 (`0005-beancount-ledger.md:296`) gives the writer only `apply-in` and `apply-out`.
  - The same row says `apply-in` already carries "the per-leg FX gate results and the gate's inputs". The diagram sends `apply-in` at `:52`, before the step-1 FX gate at `:55` produces those results.
  - The label "the step 1 snapshot" also reads as ledger bytes crossing the ledger-package boundary (AGENTS.md: nothing outside the ledger package parses ledger text).

  This tension sits in 0005 itself: ch.6 `:44` and 0005 `:1046-1048` require the step-1 gate before decisions are recorded, and §4.4 gives no channel for it. Editing 0005 is out of scope for Do. The human should decide whether the PR body records it as a follow-up for the text (as 2(d) does for §3 `:189`). The label could also become something like "step 1 load results (coa, existing)".

## Attempted to refute; could not

- **2(a), propose preconditions (`booking-run-sequence.mermaid:22-30`).** The order is: argument check, exit 2, before the lock (ch.6 `:82-89`); lock, exit 4 (0005 `:2201-2207`); journal refused, not recovered, exit 4 (`:1998-2003`); kept pre-images "changed or missing", exit 4 (`:2240-2248`); each OFX file read once, into memory (`:718-720`); then ledger read and parse/admission. All correct.
- **2(b), apply.**
  - Review-file check before the lock, exit 5, nothing recorded, no journal recovered (`:48`), matching §12 `:2528-2548`.
  - Lock, recover, pre-images (`:49`), matching `:1490-1491`.
  - Strict parse plus the "changed since first check" refusal, exit 5, where a recovery that ran stands (`:50`), matching `:2549-2557` and §4.3 row 5.
  - Version gate and current review, exit 3 (`:51`), matching `:1492-1504`.
  - FX gate on the step 1 snapshot, exit 5, before decisions are recorded (`:55-56`), matching `:1046-1048`. This answers the iteration-1 C5 finding.
  - The checked exchange (`:64`) and read-back/assertions (`:65,67`) are present.
- **2(c), boundary.** The `box Autobook` (`:12-16`) holds A, L and S. D, U, F and PL are outside, and the render confirms it. The claim in the `:8` comment that text "stays inside the Autobook box" holds on the render.
- **2(d), container pipeline.**
  - The `dedup` node and edge are gone, with no dangling reference; line keys are folded into Admission before the balance check (`c4-container.mermaid:11,41`).
  - The staging label (`:26`) lists exactly the nine tables in 0005 §11 (`:2312` `statements` … `:2438` `preimages`).
  - The CLI list (`:7`) now covers every `autobook` verb in 0005 and the architecture chapters (adds `resolve`).
  - The context diagram's added "original checksum" (`c4-context.mermaid:21`) matches 0005 §4.1/§5.
- **The gate.** C4-ci passes (`gate-logs/C4-ci.log`: `docs: success`, 0 broken links).
- **Criterion 4 (PR body) is unverified, not refuted.** T4 is deferred: `pr-description.md` is not drafted yet. The render command, `mmdc` version, per-diagram layout statement and §3 `:189` / ch.5 `:51` follow-up all have to appear there at publish.
<!-- pdca:leaf-complete -->
