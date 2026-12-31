# Result — issue 169 / diagrams-agree-with-0005

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: Two architecture diagrams disagree with proposal 0005 in three places.
  1. `docs/design/architecture/diagrams/booking-run-sequence.mermaid:71` (step 6) says that every matched entry must be "still the only candidate". A match the user chose with `m` is kept while other candidates remain (0005 §10.3 step 6, `:1951-1955`; §8.2, `:1560-1564`; `docs/design/architecture/06-runtime-view.md:429-433` already says it).
  2. `docs/design/architecture/diagrams/c4-container.mermaid:41` draws `norm --> corr --> docs --> cls --> disp --> gate`. The transfer pairing after the FX-leg gate is only words in the Correlator's label (`:16`), so the drawn flow has all of the correlator's work before the classifier.
  3. `booking-run-sequence.mermaid:60` draws a return from the ledger package to the commands in the middle of apply (`L-->>A: step 1 contracts (coa, existing, file hashes)`). The text of apply's step 1 (`06-runtime-view.md:380-385`) does not say that anything is handed over there.
- Success criterion: In the patched tree:
  1. `grep -c 'still the only candidate' docs/design/architecture/diagrams/booking-run-sequence.mermaid` prints `0`, or every line it finds also names the exceptions. The step 6 message says all three parts of 0005 §10.3 step 6 (`:1951-1964`), in few words: a matched entry is still the only candidate; a **chosen match** still meets the chosen-match conditions instead (§8.2, `:1560-1564`: it passes the match predicate, no other row claims it, and it still has the review fingerprint the review showed), and other candidates may remain; rows the trade screens govern are read back by §18.1's counts. "Still there" is not enough for a chosen match, because it would accept an edited entry.
  2. `grep -cE 'corr --> docs --> cls --> disp' docs/design/architecture/diagrams/c4-container.mermaid` prints `0`. Following the arrows from the normaliser, the order is: the `match_existing` search, the bill matcher, the classifier, the FX-leg gate, the transfer pairing, the disposition, the batch gate, staging. The FX-leg gate and the pairing are each visible as a node or as an edge of the flow, not only inside a label of a node that stands before the classifier.
  3. The diagram and the text agree on the mid-apply return. The intro of chapter 6 §6.5 (`06-runtime-view.md:367-372`) no longer reads as if decisions were recorded before steps 0 and 1. It gives the order of 0005 §7 (`:1265-1269`) and §6.1 step 5: lock, recovery and pre-image check, strict parse of the saved file, step 1's read, the FX-leg gate on that snapshot, then the decisions are recorded, then the rest of the steps. Step 1 says what the ledger package hands back after the read (the `coa` and `existing` contracts, the latter with every file's SHA-256), what it is for (the FX-leg gate on the step 1 snapshot, before any decision is recorded), and that the ledger's text stays in the ledger package. The diagram's message keeps saying the same.
  4. Both changed diagrams render: `mmdc -q -p <config> -i <file> -o <file>.svg` exits 0 for each (see *Notes for Do* for `<config>`). The output files are not part of the patch.
  5. `git diff --name-only` lists only the two diagrams and `docs/design/architecture/06-runtime-view.md`.
  6. `nox -s gate` passes.

  Neither `grep` is evidence on its own. The message at `:71` is wrapped with `<br/>`, and the chain at `:41` could be split into two statements, so both can print `0` without the fix. The required meaning of criteria 1, 2 and 3 is judged by reading, and `build-notes.md` quotes the changed lines beside the 0005 sentence each one follows.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: make the two diagrams and chapter 6 §6.5 (its intro and step 1) agree with proposal 0005 in the three places above. / out of scope: any edit to 0005 or to chapter 5; `c4-context.mermaid`; every other message or node of the two diagrams, except what a changed flow needs to stay readable; drawing blocks that are not in 0005; any claim that a drawn block is already built (these are design diagrams).

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took 2 seconds
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): unverifiable — patch ships no test (changed: docs/design/architecture/06-runtime-view.md docs/design/architecture/diagrams/booking-run-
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

Review issue #169, which aligns the booking sequence, container flow, and apply narrative with proposal 0005.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines the read-back exceptions, screening order, and locked snapshot handoff precisely enough to check each against proposal 0005 (`brief.md:12`, `docs/design/proposals/draft/0005-beancount-ledger.md:1265`, `docs/design/proposals/draft/0005-beancount-ledger.md:1951`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the sequence applied the sole-candidate rule without exceptions, the flow jumped from classification to disposition, and apply step 1 described no contract return (`patch.diff:19`, `patch.diff:41`, `patch.diff:68`). |
| C3 Change | PASS | The restored patch matches the supplied diff byte for byte and changes only the three specified documents, keeping the review within issue #169's design scope (`brief.md:27`, `patch.diff:1`, `patch.diff:33`, `patch.diff:46`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm both SVG renders on a browser-capable host — Chrome was denied at startup, so the independent comparison establishes source-level changes and the frozen pytest oracle records no bundle test (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `docs/design/architecture/diagrams/c4-container.mermaid:43`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Scope the chosen-match claim to the source account and, for a multi-currency source, its currency — “no other row claims it” reads as entry-wide exclusivity and would reject a valid second leg of the same ledger entry (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `docs/design/proposals/draft/0005-beancount-ledger.md:1347`, `docs/design/proposals/draft/0005-beancount-ledger.md:1537`). |
| T1 Structure | PASS | The proposal arrows expose the gate before pairing, the ledger evidence still feeds the match search, and the apply snapshot stays behind the existing typed-contract boundary (`docs/design/architecture/diagrams/c4-container.mermaid:43`, `docs/design/architecture/diagrams/c4-container.mermaid:53`, `docs/design/architecture/06-runtime-view.md:389`). |
| T2 Shape | PASS | The three changed paths are architectural documentation, and the frozen scanner found no security-relevant path touched (`patch.diff:1`, `patch.diff:33`, `patch.diff:46`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | The booking workflow is described in documentation only, so there is no executable behavior to exercise for this row (`patch.diff:1`, `patch.diff:33`, `patch.diff:46`). |
| T4 Contribution | N/A | The PR description is drafted after Check by design, and the contribution audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm the reported search covered merged and closed or rejected work for each of the three paths — the disposable target has one synthetic commit and no remote, so the brief's prior-art result could not be corroborated (`brief.md:32`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the rendered diagrams and chapter 6 give implementers enough detail to preserve valid chosen matches, screen before pairing, and record decisions only after checking the locked snapshot (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `docs/design/architecture/diagrams/c4-container.mermaid:43`, `docs/design/architecture/06-runtime-view.md:369`). |

### Verification evidence

- The literal sequence grep returned `1` on both revisions. Only the patched line includes the chosen-match exception and the trade-screen count reference. The flow grep went from `1` to `0`, and tracing the patched arrows confirmed match search, bill matching, classification, FX-leg screening, transfer pairing, disposition, batch gate, then staging. The patched apply text places the `coa` and `existing` return before the FX-leg check on the writer's snapshot and before staging records decisions. These were source checks on the stashed and restored target (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:60`, `docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `docs/design/architecture/diagrams/c4-container.mermaid:43`, `docs/design/architecture/06-runtime-view.md:389`).
- Locally, `git diff --check`, the nox spelling session, and the nox docs session passed. The full local `nox -s gate` could not install required dependencies, including the pinned Ruff and mypy versions. The frozen run passed on retry with 3,196 tests and successful spelling and docs sessions. The first attempt failed on socketserver output in an unchanged review-file test. The test-environment gate found no dependency, test module, or testenv changes, so collection was unnecessary for this patch (`gate-logs/C4-ci.log:136`, `gate-logs/C4-ci.log:300`, `gate-logs/C4-ci.log:330`, `gate-logs/C4-testenv-collect.log:10`).
- For C4 sign-off, run the following from the patched checkout on a host where Chrome can start. Open both SVGs and check that the step 6 message is fully visible beside its arrow and that the flow clearly shows the FX-leg gate before transfer pairing (`brief.md:16`, `brief.md:64`).

  ```sh
  set -e
  out=$(mktemp -d)
  printf '%s\n' '{"executablePath":"/usr/bin/google-chrome","args":["--no-sandbox"]}' > "$out/chrome.json"
  for name in booking-run-sequence c4-container; do
    mmdc -q -p "$out/chrome.json" -i "docs/design/architecture/diagrams/$name.mermaid" -o "$out/$name.svg"
  done
  printf 'SVG files are in %s\n' "$out"
  ```

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue 169 / diagrams-agree-with-0005

`0005` = `docs/design/proposals/draft/0005-beancount-ledger.md`. All lines are on the patched tree at `$PDCA_TARGET`, whose diff is identical to `patch.diff`.

**Result:** the three corrections the brief asks for hold up. Two smaller defects are in what the patch added, and the render criterion has no evidence I could reproduce.

## Findings

- NEEDS-HUMAN [impl] — `docs/design/architecture/diagrams/c4-container.mermaid:53` — splitting the Correlator dropped a ledger input. On the base, the one `corr` node held both the match search and the pairing, and `reader -->|"existing"| corr` fed both. Now that edge reaches only the search; the new `fxgate` (`:20`) and `pair` (`:21`) nodes have no edge from the reader at all. Both need one. Concrete case: A's −105 was booked as +105 to B, and B's +98 line arrives later. 0005 §7 (`:1380-1390`) catches it only by an amount-independent check against booked entries, which is the raw material §4.4 puts in `existing` (`:304`). The gate reads each destination's `open` directive (`:1225-1230`), which is `coa`. The patch contradicts itself here: `06-runtime-view.md:389-392` says `coa` and `existing` are handed over "for the FX-leg gate", while the diagram shows neither reaching it. Suggested fix: add `reader -->|"coa"| fxgate`, `reader -->|"existing"| fxgate` and `reader -->|"existing"| pair`. The brief's scope allows "what a changed flow needs to stay readable".
- NEEDS-HUMAN [impl] — `docs/design/architecture/06-runtime-view.md:393-395` — the new step 1 text gives the gate two outcomes for the whole file: "a refusal there is exit code 5, with nothing recorded. When it passes, the decisions are recorded". 0005 §7 has a third, per row. Concrete case: the `open` directive of an unimported destination changed after the review, and the user typed over none of that row's postings. 0005 (`:1273-1279`) leaves that row out, reports it, and lets the rest of the batch go on; it is not exit 5. Only a row with a typed-over posting that the gate excludes aborts the file. Read literally, the new text turns one row's problem into a halted batch. Suggested fix: one clause saying that a row the gate now excludes, with no typed-over posting, is left out and reported while the rest goes on. The diagram's `booking-run-sequence.mermaid:61` has the same shorthand, but this patch did not change it.
- NEEDS-HUMAN [human] — `docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `c4-container.mermaid:43` — criterion 4 (both diagrams render) is not verified here. `mmdc` with the brief's config exits 1 for both files because Chrome cannot start in my sandbox (`socket() failed: Operation not permitted`). A parse without a browser was also inconclusive, since Mermaid needs a DOM. This is a toolchain limit, not evidence of a broken diagram. No gate renders Mermaid either: the `docs` session in `gate-logs/C4-ci.log` runs only the docs lint, the link check and the ADR index. Please render both once at sign-off, and check that the step 6 message, now ten lines long, is still readable.

## Attempted and not refuted

- **Criterion 1, step 6 message** (`booking-run-sequence.mermaid:71`). The grep still prints `1`, which the brief allows because the same message names the exceptions. It carries all the chosen-match conditions of 0005 §8.2 (`:1560-1564`): the predicate, no claim by another row, the review fingerprint, and that other candidates may remain. It also carries the §18.1 counts for trade-screen rows. It would not accept an edited entry. It contains no `;`.
- **Criterion 2, order of the flow** (`c4-container.mermaid:43`). The grep prints `0`, and the fix is real rather than a split statement: match search, bill matcher, classifier, FX-leg gate, pairing, disposition, batch gate, staging. That matches 0005 §7 and `06-runtime-view.md:41`.
- **Criterion 3, order in the §6.5 intro** (`06-runtime-view.md:367-374`). It matches 0005 §10.3's opening (lock, recovery, pre-images, parse, version gate and current review) and §7 (`:1265-1269`, the gate on the step 1 snapshot before any decision is recorded). It also agrees with diagram lines `:54-63`. I found no 0005 sentence that contradicts the mid-apply return.
- **Criterion 5, files changed.** Only the three allowed files.

## On the gate evidence

- `C4-verify` is unverifiable because the patch ships no test, as the brief predicted. There is no red→green proof to attack; the judgement rests on reading.
- `C4-ci` is recorded as `fail`, then `pass`. The first run failed in `tests/test_review_file.py:1141`, where a traceback from a local test HTTP server's thread landed in another test's captured stderr. A docs-only patch cannot cause that, so it is an existing flaky test, not a finding against this diff. I did not re-run the gate.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): issue 169

**Attacker-reachable inputs this diff touches: none.** The patch changes one architecture chapter and two Mermaid diagrams. No code, test, configuration or CI file changes, so no statement, memo, review file, paperless metadata, model output or rule pack is handled differently.

**No findings.**

The writer is not built yet, and these pages describe it. I therefore checked whether the new wording would lead an implementer to break a property in `.oss-scanner/threat_model.md`. The proposal is `docs/design/proposals/draft/0005-beancount-ledger.md`.

- **Refusals and recording** (`docs/design/architecture/06-runtime-view.md:367-377`): decisions are recorded only after the lock, recovery, strict parse, version and current-review checks, the step 1 read and the FX-leg gate. This matches proposal 0005 §7 and §10.3, and keeps "a refusal records nothing of its own in staging". The old intro could be read as recording before the read.
- **Ledger-package boundary** (`docs/design/architecture/06-runtime-view.md:389-395`): only the `coa` and `existing` contracts leave the package, and the ledger's text stays inside. This matches §4.4. The gate uses the same snapshot whose hashes are compared before the exchange, so the text adds no gap between check and use.
- **Chosen match in the read-back** (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`): other candidates may remain, but the predicate, the absence of another claim and the review fingerprint are all still required. An entry edited after the review is therefore still refused. An ordinary match must still be the only candidate.
- **Double-booking** (`docs/design/architecture/diagrams/c4-container.mermaid:16-22,43`): the FX-leg gate now stands before the transfer pairing, as §7 requires. The match search is still limited to the source account and marked provisional. The batch gate still stands before staging, and the redaction boundary at the model adapter is unchanged.

**Not a finding:** the diagram message at `booking-run-sequence.mermaid:71` does not repeat that a chosen match's identity must resolve to exactly one entry (§8.2). It is a summary, and §8.2 and the threat model both state the rule in full.

**Test coverage:** the patch ships no test. That is not a security gap here, because no behaviour changes. `C4-verify` is unverifiable for the same reason. I did not render the diagrams.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C4 Verification (red→green) — Confirm both SVG renders on a browser-capable host — Chrome was denied at startup, so the independent comparison establishes source-level changes and the frozen pytest oracle records no bundle test (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `docs/design/architecture/diagrams/c4-container.mermaid:43`, `gate-logs/C4-verify.log:10`).
- [ ] C5 Causal adequacy — Scope the chosen-match claim to the source account and, for a multi-currency source, its currency — “no other row claims it” reads as entry-wide exclusivity and would reject a valid second leg of the same ledger entry (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `docs/design/proposals/draft/0005-beancount-ledger.md:1347`, `docs/design/proposals/draft/0005-beancount-ledger.md:1537`).
- [ ] T5 Judgment — Confirm the reported search covered merged and closed or rejected work for each of the three paths — the disposable target has one synthetic commit and no remote, so the brief's prior-art result could not be corroborated (`brief.md:32`).
- [ ] Validation — fitness-to-purpose — Decide whether the rendered diagrams and chapter 6 give implementers enough detail to preserve valid chosen matches, screen before pairing, and record decisions only after checking the locked snapshot (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `docs/design/architecture/diagrams/c4-container.mermaid:43`, `docs/design/architecture/06-runtime-view.md:369`).
- [ ] `docs/design/architecture/diagrams/c4-container.mermaid:53` — splitting the Correlator dropped a ledger input. On the base, the one `corr` node held both the match search and the pairing, and `reader -->|"existing"| corr` fed both. Now that edge reaches only the search; the new `fxgate` (`:20`) and `pair` (`:21`) nodes have no edge from the reader at all. Both need one. Concrete case: A's −105 was booked as +105 to B, and B's +98 line arrives later. 0005 §7 (`:1380-1390`) catches it only by an amount-independent check against booked entries, which is the raw material §4.4 puts in `existing` (`:304`). The gate reads each destination's `open` directive (`:1225-1230`), which is `coa`. The patch contradicts itself here: `06-runtime-view.md:389-392` says `coa` and `existing` are handed over "for the FX-leg gate", while the diagram shows neither reaching it. Suggested fix: add `reader -->|"coa"| fxgate`, `reader -->|"existing"| fxgate` and `reader -->|"existing"| pair`. The brief's scope allows "what a changed flow needs to stay readable".
- [ ] `docs/design/architecture/06-runtime-view.md:393-395` — the new step 1 text gives the gate two outcomes for the whole file: "a refusal there is exit code 5, with nothing recorded. When it passes, the decisions are recorded". 0005 §7 has a third, per row. Concrete case: the `open` directive of an unimported destination changed after the review, and the user typed over none of that row's postings. 0005 (`:1273-1279`) leaves that row out, reports it, and lets the rest of the batch go on; it is not exit 5. Only a row with a typed-over posting that the gate excludes aborts the file. Read literally, the new text turns one row's problem into a halted batch. Suggested fix: one clause saying that a row the gate now excludes, with no typed-over posting, is left out and reported while the rest goes on. The diagram's `booking-run-sequence.mermaid:61` has the same shorthand, but this patch did not change it.
- [ ] `docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `c4-container.mermaid:43` — criterion 4 (both diagrams render) is not verified here. `mmdc` with the brief's config exits 1 for both files because Chrome cannot start in my sandbox (`socket() failed: Operation not permitted`). A parse without a browser was also inconclusive, since Mermaid needs a DOM. This is a toolchain limit, not evidence of a broken diagram. No gate renders Mermaid either: the `docs` session in `gate-logs/C4-ci.log` runs only the docs lint, the link check and the ADR index. Please render both once at sign-off, and check that the step 6 message, now ten lines long, is still readable.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/architecture/06-runtime-view.md docs/design/architecture/diagrams/booking-run-
- [ ] C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) FLAKY — first run fail, confirm re-run pass (attempts: fail → pass); recorded pass (both runs in gate-logs/C4-ci.log). Confirm the red sample was environmental, not the patch — nox > * docs: success, took 2 seconds
- [ ] **Point 3's edit is scoped too narrowly to make chapter 6 §6.5 consistent.** The brief changes only §6.5 step 1 so that it hands contracts back "for the FX-leg gate … before any decision is recorded". The §6.5 intro (`06-runtime-view.md:367-372`) says `apply` takes the lock, recovers, checks pre-images, "and only then does what `decide` does (6.1, step 5) and books the approved rows", and the numbered list starting at `0. **Lock.**` (`:376-380`) follows. That reads as decisions recorded before steps 0 and 1. A patched step 1 would then say the opposite of the intro. Revise the scope and criterion 3 so the intro may be changed too, saying where the step 1 read, the gate and the recording of decisions fall.
- [ ] **Point 3 leaves the writer's one-call description unaddressed.** The issue says the return is undefined by "0005's writer contract". The brief answers with the reader's contracts (0005 §4.4), which define what `coa` and `existing` contain, not that *apply* hands them back midway. Chapter 5's Writer row (`05-building-block-view.md:2254`) describes "**Apply**, for a batch of approved rows: (1) *read* … (2) *filter*", with the approved rows as input before the read and no pipeline step between. `apply-in` is described as approved rows going into the ledger package (`:209`). The diagram instead has a read, a return, a gate, the decisions and only then `apply-in` (`booking-run-sequence.mermaid:58-63`). Chapter 5 is out of scope. The brief should say why that row is compatible with a two-phase apply (the lock and the step 1 hashes must survive between the two calls), or record it as a follow-up. As written, its stop rule only watches for a contradicting sentence in 0005.
- [ ] **Criterion 1 prescribes wording that is incomplete against the source it follows.** "A matched entry is still the only candidate, except a chosen match" leaves out the other exception in the same step. 0005 `:1955-1964` says that for a row the §18.1 trade screens govern, "the counts of §18.1 apply", and entries the batch just created count as claimed. Chapter 6 step 6 says the same ("Rows the trade screens govern are read back as proposal 0005 §18.1 says"). "Whose entry must still be there" is also weaker than §8.2 (`:1560-1564`): the entry must still pass the match predicate, be unclaimed by another row and keep the review fingerprint the review showed. "Still there" would accept a changed entry. Reword the required message, for example "a chosen match still meets the chosen-match conditions (other candidates may remain)", and either name the trade-screen case or say the line covers only untouched v1 matches.
- [ ] **The commands in criteria 1 and 2 can pass without the fix.** Both are single-line greps. Criterion 1 prints `0` if "still the only" and "candidate" are split by `<br/>` or reworded (the message at `:71` is already wrapped with `<br/>`). Criterion 2 prints `0` if the chain at `c4-container.mermaid:41` is merely split into two statements. The brief leaves only criterion 2's order and criterion 3's agreement to reading. State that criterion 1's required meaning is also judged by reading, and that neither grep is evidence on its own.

## 7. Proven / not proven
- Proven by which oracle: gates overall = unverifiable; passed: C4-ci (./engine/nox.sh gate), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: C4-verify (unverifiable), T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C4 Verification (red→green) — Confirm both SVG renders on a browser-capable host — Chrome was denied at startup, so the independent comparison establishes source-level changes and the frozen pytest oracle records no bundle test (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `docs/design/architecture/diagrams/c4-container.mermaid:43`, `gate-logs/C4-verify.log:10`).; C5 Causal adequacy — Scope the chosen-match claim to the source account and, for a multi-currency source, its currency — “no other row claims it” reads as entry-wide exclusivity and would reject a valid second leg of the same ledger entry (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `docs/design/proposals/draft/0005-beancount-ledger.md:1347`, `docs/design/proposals/draft/0005-beancount-ledger.md:1537`).; `docs/design/architecture/diagrams/c4-container.mermaid:53` — splitting the Correlator dropped a ledger input. On the base, the one `corr` node held both the match search and the pairing, and `reader -->|"existing"| corr` fed both. Now that edge reaches only the search; the new `fxgate` (`:20`) and `pair` (`:21`) nodes have no edge from the reader at all. Both need one. Concrete case: A's −105 was booked as +105 to B, and B's +98 line arrives later. 0005 §7 (`:1380-1390`) catches it only by an amount-independent check against booked entries, which is the raw material §4.4 puts in `existing` (`:304`). The gate reads each destination's `open` directive (`:1225-1230`), which is `coa`. The patch contradicts itself here: `06-runtime-view.md:389-392` says `coa` and `existing` are handed over "for the FX-leg gate", while the diagram shows neither reaching it. Suggested fix: add `reader -->|"coa"| fxgate`, `reader -->|"existing"| fxgate` and `reader -->|"existing"| pair`. The brief's scope allows "what a changed flow needs to stay readable".; `docs/design/architecture/06-runtime-view.md:393-395` — the new step 1 text gives the gate two outcomes for the whole file: "a refusal there is exit code 5, with nothing recorded. When it passes, the decisions are recorded". 0005 §7 has a third, per row. Concrete case: the `open` directive of an unimported destination changed after the review, and the user typed over none of that row's postings. 0005 (`:1273-1279`) leaves that row out, reports it, and lets the rest of the batch go on; it is not exit 5. Only a row with a typed-over posting that the gate excludes aborts the file. Read literally, the new text turns one row's problem into a halted batch. Suggested fix: one clause saying that a row the gate now excludes, with no typed-over posting, is left out and reported while the rest goes on. The diagram's `booking-run-sequence.mermaid:61` has the same shorthand, but this patch did not change it.. Deferred, not addressed here: 7 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-24

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 4 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
