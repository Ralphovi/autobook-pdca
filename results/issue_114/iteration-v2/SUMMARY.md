# Result — issue 114 / render-architecture-diagrams

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: The three architecture diagrams in `docs/design/architecture/diagrams/` were rewritten for the ledger design in #101 (`e9983e3`) and edited since in #152, #153 and `3a6b648` (#155). They have **never been rendered**: they were checked by reading only. They are `c4-context.mermaid`, `c4-container.mermaid` and `booking-run-sequence.mermaid`, referenced from ch.3 `:17`, ch.5 `:15` and ch.6 `:14`.

  Two problems are visible at Plan without a renderer:
  - **The propose path skips its preconditions.** In `booking-run-sequence.mermaid:13-14`, `propose` goes straight from `D->>A: autobook propose FILE…` to `A->>L: read coa, corpus, existing`. Proposal 0005 requires `propose` to do three things **before it reads the ledger or parses a file**:
    - take the writer lock (§10.6, `0005-beancount-ledger.md:2201-2207`; §17, `:2788`);
    - look for a batch journal and refuse with exit 4 while one exists, since `propose` never recovers one itself (§10.4, `:1998-2003`);
    - re-hash the kept pre-images, refusing with exit 4 while one has changed (§10.6, `:2240-2243`).
    The files are then read once, into memory (§5, `:718-720`). Before all of this, still before the lock, `propose` checks its arguments (a malformed one is exit 2; ch.6 `06-runtime-view.md:82-89`). Only the `apply` branch shows a lock (`:35`).
  - **The apply path skips its first step.** `apply` "first opens and checks the review file (§12), then takes the writer lock" (0005 `:1490`); §12 (`:2528-2534`) puts the `--from FILE` check **before the writer lock**, as the command's first step, and a refusal there is exit 5 (§4.3, "not private"). The diagram goes from `D->>A: autobook apply --from FILE` (`:34`) straight to "take the writer lock" (`:35`).
  - **The sequence diagram does not render (confirmed at Plan, `mmdc` 12.2.0 with the system Chrome, on `origin/main` `80f10c1`).** `mmdc` exits 1 with `Parse error … (identity, currencies, dedup, … got ','`. The source line is `:17`, `A->>A: parse OFX; admit each statement…`: Mermaid's sequence grammar ends a statement at `;`, so the text after it is parsed as a new statement. `:25` and `:44` also carry a `;` in message text. Mermaid's escape for a semicolon is `#59;`; rewording without one is fine too. `c4-context.mermaid` and `c4-container.mermaid` render (exit 0); their layout was not reviewed at Plan.
- Success criterion: With the patch applied:
  1. **Each diagram renders without errors.** `mmdc -i docs/design/architecture/diagrams/<name>.mermaid -o "$tmp/<name>.svg"` exits 0 for all three files and prints no parse error. No message or label is silently cut. The comparison, per message or label: take the source text, decode Mermaid entities (`#59;` → `;`, `<br/>` → a space) and collapse whitespace; take the SVG's text for that element (all its `<text>`/`<tspan>` content concatenated) and collapse whitespace the same way; the two are equal. **Layout:** on the rendered SVG, no label overlaps another or is clipped, judged by eye; the PR body states this per diagram, and a layout change Do makes is made only to meet it.
  2. **The diagrams match proposal 0005 and the chapter text that references them** (ch.3 for the context, ch.5 for the containers, ch.6 §6.1 for the run). In particular:
     - (a) **Preconditions before parsing.** The `propose` path shows, in this order: the argument check (exit 2, before the lock; ch.6 `:82-89`); the writer lock; the journal check (exit 4 while a journal exists; `propose` does not recover); the kept pre-image check (exit 4 while one changed); and only then the ledger read and the OFX parse, with each file read once.
     - (b) **The apply path.** It first shows the review-file check before the lock (§12 `:2528`; a refusal is exit 5, nothing recorded), then keeps the lock, the journal recovery and the pre-image check before the strict parse (`:35-36`), the **checked atomic exchange** (step 5), and the **read-back and assertions** (steps 6–7). Exit codes 4, 5 and 6 sit where 0005 §4.3 puts them.
     - (c) **The driver outside the system boundary.** In the sequence diagram, Autobook's participants (commands, staging, ledger package) are grouped in one `box` labelled Autobook, with the driver, the user, paperless and the ledger files outside it. The context and container diagrams keep the driver outside the `autobook` subgraph, as they already do.
     - (d) **The container diagram's pipeline order follows 0005 §5**, which governs here: dedup and the overlap rule are part of admission and run before its balance check (0005 `:519`; ch.5 §5.2 *Admission and dedup*, `05-building-block-view.md:207`), as the current diagram already draws it (`c4-container.mermaid:42`) and the sequence diagram's admission step does (`:17`). 0005's §3 sketch (`:189`, "normalise → dedup → correlate") and ch.5 `:51` contradict §5; Do does not follow them and does not edit them, and the PR body records the discrepancy as a follow-up for the text. Line keys are assigned in admission. The staging node lists the tables 0005 §11 defines, or says "§11 tables" instead of a partial list.
  3. `./engine/nox.sh gate` (C4-ci) passes: typos, the docs lint and relative links.
  4. The PR body records each diagram's render command, `mmdc` version and result, and every change made to match the text, each with the 0005 / chapter section it follows.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: Render the three `.mermaid` files with mermaid-cli and fix every syntax or layout error. Correct what contradicts proposal 0005 and the referencing chapters, as criterion 2 lists. Where a chapter's text itself contradicts 0005, follow 0005 in the diagram and name the chapter line in the PR body; do not edit the chapter. / out of scope:
  - **a Mermaid check in CI or in `nox -s gate`** (human decision at Plan, 2026-12-06). It is not cheap: the docs checks are standard-library Python (`.github/docs-check/`, `noxfile.py:127-139`), and `mmdc` needs Node and a headless Chrome. The PR body states this.
  - committing rendered SVG or PNG files: diagrams are Mermaid source, never binary (`02-constraints.md:68`);
  - editing ch.3, ch.5, ch.6 or proposal 0005;
  - new diagrams.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): unverifiable — patch ships no test (changed: docs/design/architecture/diagrams/booking-run-sequence.mermaid docs/design/architecture/di
- C4 test environment imports every test module (pytest --collect-only): pass — the patch changes no dependency, test module or testenv/ file — nothing to check
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — no security-relevant path touched
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review whether the three Autobook architecture diagrams render without losing labels and accurately show the booking flow and system boundary for issue #114.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines separate checks for syntax, text fidelity, layout and design accuracy, and resolves which source governs admission order without widening the docs-only scope (`brief.md:19–26`, `docs/design/proposals/draft/0005-beancount-ledger.md:519`). |
| C2 Reproduction (red pre-fix) | PASS | The base sequence independently reproduced the comma parse error after the unescaped semicolon and showed a ledger read before any preconditions. Both base C4 diagrams passed the grammar check (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:13–17` at base, `review-render/parser.log:2–9`). |
| C3 Change | PASS | The applied diff is confined to the three requested Mermaid sources. It neither edits the governing docs nor adds CI machinery or generated images (`patch.diff:1`, `patch.diff:105`, `patch.diff:151`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm the browser-backed renders and full label text on a Chrome-capable host. I reproduced grammar red→green, but Chrome failed before parsing on both trees, and pytest exit 77 supplies no render evidence. The text check must include the C4 `foreignObject` labels (`review-render/parser.log:6–10`, `review-render/after/booking-run-sequence.log:3–6`, `gate-logs/C4-verify.log:7–10`, `docs/design/architecture/diagrams/c4-context.mermaid:21`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Distinguish the provisional match search from FX-gated transfer pairing, and distinguish requesting the step-1 snapshot from sending the final `apply-in` contract. The sequence puts transfer correlation before the FX decision and sends a contract that requires FX results before computing them (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:31–33,52–56`, `docs/design/architecture/06-runtime-view.md:41`, `docs/design/proposals/draft/0005-beancount-ledger.md:296,1044–1048`). |
| T1 Structure | PASS | The three views keep the external driver distinct from Autobook. The sequence box encloses only commands, the ledger package and staging, and admission owns the line-key and dedup steps (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:10–18`, `docs/design/architecture/diagrams/c4-context.mermaid:5–9`, `docs/design/architecture/diagrams/c4-container.mermaid:4–12,39–41`). |
| T2 Shape | PASS | This changes design diagrams only. No executable security boundary, dependency, or data fixture changed, so the threat-model gate correctly found no relevant path (`patch.diff:1,105,151`, `gate-logs/T2-threat-model.log:7–10`). |
| T3 Runtime | N/A | No application runtime or test-environment inputs changed. The collection gate explicitly did not collect tests for this docs-only diff (`gate-logs/C4-testenv-collect.log:7–10`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The substantive audit is deferred by design and reruns at publish (`gate-logs/T4-contribution.log:7–10`). |
| T5 Judgment | NEEDS-HUMAN | Decide whether to rely on Plan’s by-path upstream search for precedent across these three files. The search is recorded, but the supplied target has only the snapshot commit and no remote or PR refs to independently corroborate merged or closed-unmerged work (`brief.md:45`, `patch.diff:1,105,151`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Judge the three rendered SVGs at readable size and record the per-diagram result. Grammar alone cannot show whether labels collide, clip or obscure the system boundary (`brief.md:20,27`, `docs/design/architecture/diagrams/booking-run-sequence.mermaid:11–18,53–67`). |

The disposable base identifies itself as `80f10c1`. I stashed the patch, ran `mmdc` 12.2.0 against all three base diagrams, restored the patch and reran all three. System Chrome failed with `setsockopt: Operation not permitted` at startup on both trees. Chrome Headless Shell also failed at startup, at `shutdown`. Neither produced SVG. The separate Mermaid grammar rerun used DOM stubs. It does establish the sequence’s syntax regression and repair, but not text fidelity or layout.

The independent `nox -s typos docs` rerun passed, including six docs-check tests, 153 relative links with zero broken, and the ADR checks (`review-render/docs-and-typos.log:1–20`). The frozen full CI gate also passed, with 746 tests passed, one skipped and 15 deselected (`gate-logs/C4-ci.log:68–70,83–108`). No instance-scoped gate output claims to have rendered a Mermaid diagram.

The patched sequence now shows the pre-lock checks, the journal and pre-image ordering, the stale-review refusal and the step-1 FX check before recording decisions (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:21–30,47–56`). The remaining C5 issue is how the diagram orders and names the handoffs. Chapter 6 places transfer pairing, side choice and reservations after classification and the FX gate, whereas an early source-account match search is provisional (`docs/design/architecture/06-runtime-view.md:41,233–242`). The final `apply-in` carries the FX gate results and inputs, so showing a snapshot request first and the final handoff after the gate would preserve the distinction. The review found no new capability probe or runtime guard.

### Render and visual sign-off

From the review workspace on a host where Chrome can launch, with the disposable `PDCA_TARGET` pointing to the patched tree, run the commands below. If using a normal checkout with the fix already committed, set `PDCA_BASE` to the pre-fix commit.

```sh
dir=docs/design/architecture/diagrams
out="$PWD/review-render/signoff"
mkdir -p "$out/before" "$out/after"
printf '%s\n' '{"executablePath":"/usr/bin/google-chrome","args":["--no-sandbox","--headless=new"]}' > "$out/puppeteer.json"
mmdc --version
for name in c4-context c4-container booking-run-sequence; do
  git -C "$PDCA_TARGET" show "${PDCA_BASE:-HEAD}:$dir/$name.mermaid" > "$out/before/$name.mermaid" || break
  mmdc -p "$out/puppeteer.json" -i "$out/before/$name.mermaid" -o "$out/before/$name.svg"
  printf 'before %s exit %s\n' "$name" "$?"
  mmdc -p "$out/puppeteer.json" -i "$PDCA_TARGET/$dir/$name.mermaid" -o "$out/after/$name.svg"
  printf 'after %s exit %s\n' "$name" "$?"
done
```

Expect both base C4 diagrams to render, the base sequence to report the parse error, and all three patched diagrams to exit zero without parse errors. Compare every source message and label to the corresponding SVG element, decoding Mermaid entities and treating line breaks as spaces before collapsing whitespace. Inspect content of `foreignObject` as well as SVG `text` and `tspan`, since a text-only selector misses the default HTML C4 labels. Open the three patched SVGs in a browser and inspect at full size for clipping or overlap, especially around the sequence boundary and multiline writer messages, the container’s admission and staging labels, and the context’s driver-to-Autobook label. Record the command, version, result and layout judgment per diagram in the PR body, along with the planned chapter/proposal discrepancy.

<!-- pdca:leaf-complete -->

### Advisory — adversary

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

### Advisory — security-review

# Advisory security review — issue 114 / render-architecture-diagrams

**Attacker-reachable inputs this diff touches: none.** The patch changes only three Mermaid diagram sources in `docs/design/architecture/diagrams/`. Nothing in `src/`, `tests/`, `noxfile.py` or `tools/` loads, parses or renders them. I grepped the target outside `docs/` for `mermaid` and `diagrams/` and found no match. None of the eight untrusted inputs in the threat model (`.oss-scanner/threat_model.md`, "Where untrusted input enters") can reach these files: statement contents, plugin output, FITID, model output, rule packs, the review file as read back, paperless metadata and downloaded originals.

What I checked:

- **Privacy and fixture rules (rubric *Privacy*).** The changed text has no memo, IBAN, correspondent name, document content, account name or credential. Every label describes behaviour (exit codes, step names, table names). No finding.
- **Whether the diagrams misstate a security property.** These are design views that implementers follow. A diagram that showed a weaker order could mislead an implementer, so I checked each security-relevant claim the patch adds against proposal 0005 and the chapters:
  - The writer lock, the journal refusal and the pre-image check come before the ledger read and the OFX parse in `propose`. This matches the invariant "nothing reads the ledger or a statement before the writer lock and the journal and pre-image checks".
  - In `apply`, the review-file privacy check (exit 5) comes before the lock.
  - The FX-leg gate runs on the step 1 snapshot before decisions are recorded.
  - The step "checked atomic exchange" replaces the old wording "atomic replace" (`c4-container.mermaid:30` after the patch). This matches the rubric's *Ledger writes* class, which rejects a plain rename.
  - The context diagram adds "original checksum" to what the driver hands over. This matches 0005 `:223` and `:234` (passed on stdin via `--originals-from -`, used only to reject a file, never to admit one) and ch.3 `03-context-and-scope.md:53`.
  
  None of these makes a guarantee look stronger or weaker than the text. Whether the orderings match 0005 is the reviewer's job (fix adequacy), not a security finding.
- **Trust boundary in the diagrams.** The new `box Autobook` in the sequence diagram puts the driver, the user, paperless-ngx and the ledger files outside the box. That matches ch.3 and the threat model, where the driver and paperless are outside Autobook's boundary. Paperless still has only a metadata arrow (`A->>PL: bill metadata for the batch window`). No arrow shows document content or a correspondent name going to staging or the model adapter. No finding.
- **The patch's own test.** It is docs only. The brief ("Falsifiability") expects C4-verify to report UNVERIFIABLE (77), and `check-gates.json` agrees. No security-relevant behaviour needs a test. The T2 threat-model gate reports "no security-relevant path touched", which agrees with this review.

No findings.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C4 Verification (red→green) — Confirm the browser-backed renders and full label text on a Chrome-capable host. I reproduced grammar red→green, but Chrome failed before parsing on both trees, and pytest exit 77 supplies no render evidence. The text check must include the C4 `foreignObject` labels (`review-render/parser.log:6–10`, `review-render/after/booking-run-sequence.log:3–6`, `gate-logs/C4-verify.log:7–10`, `docs/design/architecture/diagrams/c4-context.mermaid:21`).
- [ ] C5 Causal adequacy — Distinguish the provisional match search from FX-gated transfer pairing, and distinguish requesting the step-1 snapshot from sending the final `apply-in` contract. The sequence puts transfer correlation before the FX decision and sends a contract that requires FX results before computing them (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:31–33,52–56`, `docs/design/architecture/06-runtime-view.md:41`, `docs/design/proposals/draft/0005-beancount-ledger.md:296,1044–1048`).
- [ ] T5 Judgment — Decide whether to rely on Plan’s by-path upstream search for precedent across these three files. The search is recorded, but the supplied target has only the snapshot commit and no remote or PR refs to independently corroborate merged or closed-unmerged work (`brief.md:45`, `patch.diff:1,105,151`).
- [ ] Validation — fitness-to-purpose — Judge the three rendered SVGs at readable size and record the per-diagram result. Grammar alone cannot show whether labels collide, clip or obscure the system boundary (`brief.md:20,27`, `docs/design/architecture/diagrams/booking-run-sequence.mermaid:11–18,53–67`).
- [ ] **Is the by-eye layout condition met? Arrows and self-loops run through message text** (`booking-run-sequence.mermaid:35,38,53,61,64,65,72` for arrows; `:48,50,59,67` for self-loops). At 3× scale, the arrow line of every multi-line message runs through its last text line, for example:
- [ ] **The build-step-5 note is now in the wrong place** (`booking-run-sequence.mermaid:57`). The note "until build step 5 the driver calls autobook decide instead … nothing written" now comes *after* three steps that need the writer: `A->>L apply-in` (`:52`), the writer's step 1 snapshot (`:53-54`) and the FX-leg gate on that snapshot (`:55`). Before build step 5 there is no writer and no step 1 snapshot. ch.6 `06-runtime-view.md:66-68` says the run "ends after the review file", with `decide` recording decisions and writing nothing. 0005 `:1044-1046` has `decide` run the FX gate on the saved review under the configuration in force, not on a step 1 snapshot. As drawn, `decide` appears to run apply-in and step 1. Fix: move the note to just after `:51` (the version gate), or reword it to say `decide` stops after the version gate and records the decisions.
- [ ] **The diagram adds a writer→commands return mid-apply that 0005's contract does not define** (`booking-run-sequence.mermaid:54`, `L-->>A: the step 1 snapshot`, then `:58-67` where L carries on with steps 2–7 without being called again).
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/architecture/diagrams/booking-run-sequence.mermaid docs/design/architecture/di
- [ ] **Criterion 2(d) cannot be met, because its sources contradict each other.** It requires the container pipeline order to "follow 0005 §3 (`0005-beancount-ledger.md:181-202`) and ch.5 §5.1/§5.2", and also says "Line keys are assigned in admission".
- [ ] **Criterion 2(b) and the "peer to mirror" make the apply branch start with the lock, but 0005 puts a review-file check before the lock.** 0005 `:1490` says "`apply` first opens and checks the review file (§12), then takes the writer lock". §12 `:2528` adds "**Before the writer lock**, as the command's first step… `decide` and `apply` first inspect `--from FILE`", and a refusal there is exit 5 ("not private", §4.3 `:279`).
- [ ] **The text check in Criterion 1 cannot be tested as worded.** It asks that "every message text in the source appears whole in the SVG's text". The brief itself suggests Mermaid's `#59;` escape, and with that escape the source text (`…#59; admit…`) never appears literally in the SVG, which shows `;`. If Mermaid wraps or splits text into `<tspan>`s, a literal substring check fails as well. Name the comparison instead: the source text with entities decoded, compared with the concatenated `<text>` content per message. Otherwise each Check will judge "whole" differently.
- [ ] **Scope says "fix every syntax or layout error", but no criterion defines a layout error.** The brief says the c4 diagrams' "layout was not reviewed at Plan", and Criterion 1 checks only exit code and text. A layout change Do makes therefore has no criterion to test it against, and a layout defect Do misses can't be marked red. Either drop "layout" from Scope, or state an observable condition (for example, no overlapping or clipped labels in the rendered SVG, checked by eye and recorded in the PR body).
- [ ] **Criterion 2(c) adds something to the diagram rather than fixing a contradiction.** It requires a new `box` labelled Autobook in the sequence diagram. The thread asks for "the driver outside the system boundary", and the sequence diagram already labels the driver "(separate project)" (`:5`). Adding the box means reordering the participants, because `PL` at `:7` sits between `A` and `S`/`L`. That is an extra visual change the success criterion depends on. This is acceptable only if the human agrees that it is what the issue means.
- [ ] **The bundled `sources/0005-beancount-ledger.md` is stale compared with the target.** At its `:1998-2003` it holds recovery's exchange-back text, at `:2201-2207` "A displaced version is never deleted", and at `:2240-2243` §11 staging. All the brief's citations are correct only against `$PDCA_TARGET`/`origin/main 80f10c1`. A Do or Check leaf that reads `sources/` will find every 0005 citation pointing at the wrong text. The brief should say explicitly that line numbers refer to `origin/main 80f10c1`, not to `sources/`.
- [ ] C1 Spec — Confirm the brief’s path-based prior-art disposition against upstream history and closed or rejected work — the brief records the check, but the supplied target has only a synthetic base and no PR refs or remote to corroborate it (`brief.md:45`).

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — C4 Verification (red→green) — Confirm the browser-backed renders and full label text on a Chrome-capable host. I reproduced grammar red→green, but Chrome failed before parsing on both trees, and pytest exit 77 supplies no render evidence. The text check must include the C4 `foreignObject` labels (`review-render/parser.log:6–10`, `review-render/after/booking-run-sequence.log:3–6`, `gate-logs/C4-verify.log:7–10`, `docs/design/architecture/diagrams/c4-context.mermaid:21`).; C5 Causal adequacy — Distinguish the provisional match search from FX-gated transfer pairing, and distinguish requesting the step-1 snapshot from sending the final `apply-in` contract. The sequence puts transfer correlation before the FX decision and sends a contract that requires FX results before computing them (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:31–33,52–56`, `docs/design/architecture/06-runtime-view.md:41`, `docs/design/proposals/draft/0005-beancount-ledger.md:296,1044–1048`).; **The build-step-5 note is now in the wrong place** (`booking-run-sequence.mermaid:57`). The note "until build step 5 the driver calls autobook decide instead … nothing written" now comes *after* three steps that need the writer: `A->>L apply-in` (`:52`), the writer's step 1 snapshot (`:53-54`) and the FX-leg gate on that snapshot (`:55`). Before build step 5 there is no writer and no step 1 snapshot. ch.6 `06-runtime-view.md:66-68` says the run "ends after the review file", with `decide` recording decisions and writing nothing. 0005 `:1044-1046` has `decide` run the FX gate on the saved review under the configuration in force, not on a step 1 snapshot. As drawn, `decide` appears to run apply-in and step 1. Fix: move the note to just after `:51` (the version gate), or reword it to say `decide` stops after the version gate and records the decisions.. Deferred, not addressed here: 9 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-06

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
