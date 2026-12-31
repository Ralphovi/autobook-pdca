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
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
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

Review of issue #169, aligning Autobook’s architecture diagrams and apply documentation with Beancount proposal 0005.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines three independently observable discrepancies and a render criterion, with proposal 0005 as the authority for the documented behavior (`brief.md:12`, `docs/design/proposals/draft/0005-beancount-ledger.md:1265`, `docs/design/proposals/draft/0005-beancount-ledger.md:1951`). |
| C2 Reproduction (red pre-fix) | PASS | Stashing the patch reproduced all three gaps. The base made candidate uniqueness unconditional, routed classification straight to disposition, and omitted the step 1 return from the apply prose (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `docs/design/architecture/diagrams/c4-container.mermaid:43`, `docs/design/architecture/06-runtime-view.md:389`). |
| C3 Change | PASS | The restored diff stays within the three scoped architecture files, where implementers need consistent instructions for approval, pairing, and the ledger handoff (`brief.md:27`, `docs/design/architecture/06-runtime-view.md:365`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm both SVG renders on a browser-capable host — Chrome and Chrome Headless Shell were denied at startup, so the independent comparison establishes source-level red→green. Local typos and docs passed, package installation prevented a full local nox rerun, frozen CI completed all eight sessions, and the docs-only bundle has no pytest oracle (`gate-logs/C4-ci.log:148`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-testenv-collect.log:10`). |
| C5 Causal adequacy | PASS | The documented rules now preserve a valid chosen match despite other candidates, prevent ineligible transfer sides from being selected, and require the fresh ledger snapshot before recording decisions (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `docs/design/architecture/diagrams/c4-container.mermaid:43`, `docs/design/architecture/06-runtime-view.md:389`). |
| T1 Structure | PASS | The contract boundary remains usable for an implementer tracing both proposal and apply. The pipeline can screen ledger evidence through reader contracts while the ledger package retains the text (`docs/design/architecture/diagrams/c4-container.mermaid:53`, `docs/design/architecture/06-runtime-view.md:389`). |
| T2 Shape | PASS | The existing contract fields cover both documented handoffs, including file hashes and per-leg results. The threat-model gate found no security-relevant path touched (`docs/design/proposals/draft/0005-beancount-ledger.md:303`, `docs/design/proposals/draft/0005-beancount-ledger.md:307`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This is a design-doc change with no executable behavior to exercise. The test-environment gate found no dependency, test module, or testenv changes (`gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The PR description is drafted after Check and the substantive contribution audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm the recorded prior-art search covered merged and closed or rejected work for all three paths — the brief records the path search and merged PR #163, while the supplied one-commit target cannot corroborate older history or closed PR coverage (`brief.md:32`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the rendered diagrams let an implementer trace the FX gate before transfer pairing and distinguish ordinary from chosen-match read-back at a glance (`docs/design/architecture/diagrams/c4-container.mermaid:43`, `docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`). |

The step 6 message agrees with proposal 0005’s whole-ledger identity check, chosen-match fingerprint, source-account and currency claim scope, and trade-screen counts (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `docs/design/proposals/draft/0005-beancount-ledger.md:1830`, `docs/design/proposals/draft/0005-beancount-ledger.md:1560`, `docs/design/proposals/draft/0005-beancount-ledger.md:1347`, `docs/design/proposals/draft/0005-beancount-ledger.md:1955`). The proposal flow keeps the early match provisional, gets account currencies and booked transfer evidence from the reader, and performs side choice and reservations after FX eligibility (`docs/design/architecture/diagrams/c4-container.mermaid:16`, `docs/design/architecture/diagrams/c4-container.mermaid:20`, `docs/design/architecture/diagrams/c4-container.mermaid:43`, `docs/design/architecture/diagrams/c4-container.mermaid:53`, `docs/design/proposals/draft/0005-beancount-ledger.md:303`, `docs/design/proposals/draft/0005-beancount-ledger.md:1249`, `docs/design/proposals/draft/0005-beancount-ledger.md:1313`, `docs/design/proposals/draft/0005-beancount-ledger.md:1361`, `docs/design/proposals/draft/0005-beancount-ledger.md:1377`). The apply prose distinguishes a row whose gate result changed, an edit that makes the destination currency unknown, and a parse refusal that aborts the file (`docs/design/architecture/06-runtime-view.md:393`, `docs/design/proposals/draft/0005-beancount-ledger.md:1233`, `docs/design/proposals/draft/0005-beancount-ledger.md:1274`, `docs/design/proposals/draft/0005-beancount-ledger.md:1293`).

For visual sign-off, run this from the review bundle on a host with Mermaid CLI and Chrome. I ran both render commands against the patched sources. Chrome failed at `setsockopt`, and the headless shell retry failed at `shutdown`, both with `Operation not permitted`.

```sh
(
  set -eu
  render_dir="$PWD/review-tmp"
  mkdir -p "$render_dir"
  printf '%s\n' '{"executablePath":"/usr/bin/google-chrome","args":["--no-sandbox"]}' > "$render_dir/puppeteer.json"
  cd "${PDCA_TARGET:-target}"
  for name in booking-run-sequence c4-container; do
    mmdc -q -p "$render_dir/puppeteer.json" \
      -i "docs/design/architecture/diagrams/$name.mermaid" \
      -o "$render_dir/$name.svg"
    test -s "$render_dir/$name.svg"
  done
)
```

Open the two SVGs. Check that the step 6 label shows the chosen-match exception and trade-screen counts without clipping. Follow the main arrows through classifier, FX-leg gate, transfer pairing, disposition, batch gate, and staging, and check that the reader’s contract arrows are distinguishable from the main flow.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue 169 (diagrams agree with 0005)

One refutation landed, and one check could not be run here. The other attacks did not refute the patch.

- NEEDS-HUMAN [impl] — `docs/design/architecture/06-runtime-view.md:370-374` and `:391-404`: the patch drops the ledger-backed checks of the saved decisions that run before anything is recorded. The base intro said that `apply` "does what `decide` does", which covered them. The new text replaces that with a closed list: strict parse, version gate and current review, step 1's read, the FX-leg gate, "and only then records the decisions". Step 1 then says of `coa` and `existing` that "They are for the FX-leg gate", names only gate results as reasons to refuse the file, and goes on "Then the decisions are recorded". **Failing case:** the user marks `m` on a candidate and edits that entry in the ledger before `apply`. The FX-leg gate's result does not change. By the new text the decision is recorded, and step 3 (`:420-422`) only queues the row while the batch goes on. 0005 §8.2 (`docs/design/proposals/draft/0005-beancount-ledger.md:1554-1557`) and §18.1 ("a candidate edited since the review aborts the parse") have `decide` check the choice against the loaded ledger first: exit 5, nothing recorded. The review-file spec says `apply --from` records decisions through the same two stages (`docs/design/specs/review-file/v1.md:727-736`). The same gap covers an `a` on an ordinary created row whose account was closed after the review: 0005 §12 aborts the whole file, and that check needs `coa`. Suggested fix: say that the step 1 facts serve the FX-leg gate **and** the live checks of the saved decisions (a created row's accounts, each chosen match), that a failure there is also exit 5 with nothing recorded, and name those checks beside the gate in the intro. The order the brief fixes does not change.
- NEEDS-HUMAN [human] — Criterion 4 (both diagrams render) is not confirmed by this review. `mmdc` with the brief's config fails for both files here because the sandbox denies Chrome a socket (`socket() failed: Operation not permitted`). This is a toolchain limit, not evidence against the patch. As a partial substitute, I ran both patched files through mmdc's bundled Mermaid parser in Node, with browser objects stubbed. Both parse, and a deliberately broken file is rejected. That proves the syntax only, not the layout: the step 6 message (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`) grows from 4 to 16 wrapped lines, so look at that box when you render it.

## Attacked, could not refute

- **Red to green.** There is no test, so C4-verify's exit 77 is the expected result, not a pass. The criterion 2 grep prints `1` on the base and `0` on the patch. The criterion 1 grep still prints `1`, which the criterion allows because the line now names the exceptions (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`). Neither grep proves the meaning, so I judged that by reading.
- **Step 6 message** (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`). It has the ledger-wide unique identity, the chosen-match conditions, claims per source account and currency, and the trade-screen counts. I found no conflict with 0005 §8.2, §10.3 step 6 or §18.1. Both earlier rounds' findings on this line are addressed.
- **Container flow** (`docs/design/architecture/diagrams/c4-container.mermaid:43`, `:53-55`). The edges the parser extracts give `corr > docs > cls > fxgate > pair > disp > gate`, the order criterion 2 asks for. The reader now feeds the search, the gate and the pairing, so the ledger input lost in round 1 is back.
- **Gate outcomes** (`docs/design/architecture/06-runtime-view.md:394-402`). I compared them with 0005 §7 (`:1234-1242`, `:1269-1281`, `:1293-1297`). Round 2's case, a result that changes to "destination currency unknown" without excluding the row, is now covered. A result that changes from "unknown" to bookable is covered by the main clause ("is not the one the review showed"), although the "whether … or only …" that follows does not list it.
- **Scope.** Only the three files the brief allows are changed, and the frozen `nox -s gate` log shows all sessions passing.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches: none.** No attacker-reachable input touched: the patch changes one architecture text and two Mermaid diagrams. No code, configuration, test or fixture changes, and the writer, correlator and disposition it describes are not built.

A later builder will follow these documents, so I also checked whether the new wording would design in an outcome the threat model rates. `P` is `docs/design/proposals/draft/0005-beancount-ledger.md`.

## Findings

No finding needs a decision, and nothing is rated on the threat model's scale.

- **Note, unrated, no action required:** `docs/design/architecture/06-runtime-view.md:401-402`. "Queued with the edit kept if only the user's edit makes the destination currency unknown" does not say that the comparison is per leg.
  - **Input and who controls it:** a destination account typed over by the user in the saved review file.
  - **Concrete input:** the review showed "destination currency unknown" for `Assets:Example:One`. The user types `Assets:Example:Two`, whose `open` also names no currency, and marks the row `a`.
  - **What could go wrong:** a hasty reader could say the edit alone did not cause the result, and book the row without the new warning being shown. `P:1241-1243` rules that out: a warning shown for one account does not cover an edit to another.
  - **Why it is only a note:** line 393 sends the reader to 0005 §7 for what each result does, and 0005 is the governing text. If the paragraph is edited again, "a result the review did not show for that account" would close it.

## What was checked

- **Approval and refusal order** (`06-runtime-view.md:367-377`, `:387-404`). Decisions are recorded only after the lock, recovery, strict parse, version gate, step 1 read and the FX-leg gate. This agrees with `P:1265-1269`, so a gate refusal (exit 5) records nothing.
- **Gate outcomes** (`06-runtime-view.md:393-402`).
  - A typed-over posting that the gate excludes aborts the file, as does an unchanged `a` on a "possible FX leg".
  - A changed result on the proposed postings leaves the row out, including a change to "currency unknown" without an exclusion. This closes the iteration 2 finding, where such a row could be read as booked.
- **Read-back** (`booking-run-sequence.mermaid:71`).
  - A matched row's identity must be on one entry in the whole ledger.
  - A chosen match must still pass the predicate, be unclaimed for its source account (and currency, where the account has several), and keep its review fingerprint.
  - This agrees with `P:1560-1564` and the threat model's *What must hold* (`.oss-scanner/threat_model.md:864-884`). An edited or duplicated entry is not accepted, and a valid second leg is not refused.
- **Double booking** (`c4-container.mermaid:16-21`, `:43`). Pairing and reservations now come after the FX-leg gate, and the early match is marked provisional, as `P:1313-1318` requires. The gate and the pairing both receive the reader's facts (`:54-55`).
- **Ledger boundary and privacy.** The mid-apply return names only the existing `coa` and `existing` contracts (`P:303-306`), and the text says the ledger's text stays in the ledger package. The only edge into the model adapter is still the classifier's, so the redaction boundary does not move.
- **Test coverage.** The patch ships no test. That is not a security finding here, because there is no behaviour to exercise. `gate-logs/C4-verify.log` reports it as unverifiable, as the brief expects.

I did not render the diagrams; that is a check for the correctness review, not a security matter.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C4 Verification (red→green) — Confirm both SVG renders on a browser-capable host — Chrome and Chrome Headless Shell were denied at startup, so the independent comparison establishes source-level red→green. Local typos and docs passed, package installation prevented a full local nox rerun, frozen CI completed all eight sessions, and the docs-only bundle has no pytest oracle (`gate-logs/C4-ci.log:148`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-testenv-collect.log:10`).
- [ ] T5 Judgment — Confirm the recorded prior-art search covered merged and closed or rejected work for all three paths — the brief records the path search and merged PR #163, while the supplied one-commit target cannot corroborate older history or closed PR coverage (`brief.md:32`).
- [ ] Validation — fitness-to-purpose — Decide whether the rendered diagrams let an implementer trace the FX gate before transfer pairing and distinguish ordinary from chosen-match read-back at a glance (`docs/design/architecture/diagrams/c4-container.mermaid:43`, `docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`).
- [ ] `docs/design/architecture/06-runtime-view.md:370-374` and `:391-404`: the patch drops the ledger-backed checks of the saved decisions that run before anything is recorded. The base intro said that `apply` "does what `decide` does", which covered them. The new text replaces that with a closed list: strict parse, version gate and current review, step 1's read, the FX-leg gate, "and only then records the decisions". Step 1 then says of `coa` and `existing` that "They are for the FX-leg gate", names only gate results as reasons to refuse the file, and goes on "Then the decisions are recorded". **Failing case:** the user marks `m` on a candidate and edits that entry in the ledger before `apply`. The FX-leg gate's result does not change. By the new text the decision is recorded, and step 3 (`:420-422`) only queues the row while the batch goes on. 0005 §8.2 (`docs/design/proposals/draft/0005-beancount-ledger.md:1554-1557`) and §18.1 ("a candidate edited since the review aborts the parse") have `decide` check the choice against the loaded ledger first: exit 5, nothing recorded. The review-file spec says `apply --from` records decisions through the same two stages (`docs/design/specs/review-file/v1.md:727-736`). The same gap covers an `a` on an ordinary created row whose account was closed after the review: 0005 §12 aborts the whole file, and that check needs `coa`. Suggested fix: say that the step 1 facts serve the FX-leg gate **and** the live checks of the saved decisions (a created row's accounts, each chosen match), that a failure there is also exit 5 with nothing recorded, and name those checks beside the gate in the intro. The order the brief fixes does not change.
- [ ] Criterion 4 (both diagrams render) is not confirmed by this review. `mmdc` with the brief's config fails for both files here because the sandbox denies Chrome a socket (`socket() failed: Operation not permitted`). This is a toolchain limit, not evidence against the patch. As a partial substitute, I ran both patched files through mmdc's bundled Mermaid parser in Node, with browser objects stubbed. Both parse, and a deliberately broken file is rejected. That proves the syntax only, not the layout: the step 6 message (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`) grows from 4 to 16 wrapped lines, so look at that box when you render it.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/architecture/06-runtime-view.md docs/design/architecture/diagrams/booking-run-
- [ ] **Point 3's edit is scoped too narrowly to make chapter 6 §6.5 consistent.** The brief changes only §6.5 step 1 so that it hands contracts back "for the FX-leg gate … before any decision is recorded". The §6.5 intro (`06-runtime-view.md:367-372`) says `apply` takes the lock, recovers, checks pre-images, "and only then does what `decide` does (6.1, step 5) and books the approved rows", and the numbered list starting at `0. **Lock.**` (`:376-380`) follows. That reads as decisions recorded before steps 0 and 1. A patched step 1 would then say the opposite of the intro. Revise the scope and criterion 3 so the intro may be changed too, saying where the step 1 read, the gate and the recording of decisions fall.
- [ ] **Point 3 leaves the writer's one-call description unaddressed.** The issue says the return is undefined by "0005's writer contract". The brief answers with the reader's contracts (0005 §4.4), which define what `coa` and `existing` contain, not that *apply* hands them back midway. Chapter 5's Writer row (`05-building-block-view.md:2254`) describes "**Apply**, for a batch of approved rows: (1) *read* … (2) *filter*", with the approved rows as input before the read and no pipeline step between. `apply-in` is described as approved rows going into the ledger package (`:209`). The diagram instead has a read, a return, a gate, the decisions and only then `apply-in` (`booking-run-sequence.mermaid:58-63`). Chapter 5 is out of scope. The brief should say why that row is compatible with a two-phase apply (the lock and the step 1 hashes must survive between the two calls), or record it as a follow-up. As written, its stop rule only watches for a contradicting sentence in 0005.
- [ ] **Criterion 1 prescribes wording that is incomplete against the source it follows.** "A matched entry is still the only candidate, except a chosen match" leaves out the other exception in the same step. 0005 `:1955-1964` says that for a row the §18.1 trade screens govern, "the counts of §18.1 apply", and entries the batch just created count as claimed. Chapter 6 step 6 says the same ("Rows the trade screens govern are read back as proposal 0005 §18.1 says"). "Whose entry must still be there" is also weaker than §8.2 (`:1560-1564`): the entry must still pass the match predicate, be unclaimed by another row and keep the review fingerprint the review showed. "Still there" would accept a changed entry. Reword the required message, for example "a chosen match still meets the chosen-match conditions (other candidates may remain)", and either name the trade-screen case or say the line covers only untouched v1 matches.
- [ ] **The commands in criteria 1 and 2 can pass without the fix.** Both are single-line greps. Criterion 1 prints `0` if "still the only" and "candidate" are split by `<br/>` or reworded (the message at `:71` is already wrapped with `<br/>`). Criterion 2 prints `0` if the chain at `c4-container.mermaid:41` is merely split into two statements. The brief leaves only criterion 2's order and criterion 3's agreement to reading. State that criterion 1's required meaning is also judged by reading, and that neither grep is evidence on its own.
- [ ] T5 Judgment — Confirm the reported search covered merged and closed or rejected work for each of the three paths — the disposable target has one synthetic commit and no remote, so the brief's prior-art result could not be corroborated (`brief.md:32`).
- [ ] `docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `c4-container.mermaid:43` — criterion 4 (both diagrams render) is not verified here. `mmdc` with the brief's config exits 1 for both files because Chrome cannot start in my sandbox (`socket() failed: Operation not permitted`). A parse without a browser was also inconclusive, since Mermaid needs a DOM. This is a toolchain limit, not evidence of a broken diagram. No gate renders Mermaid either: the `docs` session in `gate-logs/C4-ci.log` runs only the docs lint, the link check and the ADR index. Please render both once at sign-off, and check that the step 6 message, now ten lines long, is still readable.
- [ ] C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) FLAKY — first run fail, confirm re-run pass (attempts: fail → pass); recorded pass (both runs in gate-logs/C4-ci.log). Confirm the red sample was environmental, not the patch — nox > * docs: success, took 2 seconds
- [ ] T5 Judgment — Confirm the affected-path search covered merged and closed or rejected work — the brief records the search and merged PR #163, and the supplied synthetic target has one base commit and no PR history to corroborate it (brief.md:32).
- [ ] `docs/design/architecture/06-runtime-view.md:370-374` and `:391-393`: the text puts the strict parse before the step 1 read and says the returned contracts are "for the FX-leg gate". 0005 also needs ledger facts for the parse itself. The strict parser aborts on an account "not open in the ledger" (`:3049-3050`), and for an `m`, `decide` re-runs the match predicate "on the loaded ledger" and aborts with exit 5 if it fails (`:1554-1557`). **Case:** the user types over a destination with an account the ledger never opens. That must be exit 5 with nothing recorded, but the described order has no ledger loaded at the parse, and the later use of `coa` is stated as the gate only. The brief's criterion 3 prescribes this order, and the unchanged diagram line `docs/design/architecture/diagrams/booking-run-sequence.mermaid:55` already had it, so this is not a builder slip. Decide whether these checks belong after step 1 (and the text should say so) or whether 0005 needs a follow-up.
- [ ] `docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `docs/design/architecture/diagrams/c4-container.mermaid:43`: criterion 4 (both diagrams render) is not confirmed here. `mmdc` with the brief's config exits 1 for both files because the sandbox blocks Chrome's startup (`socket() failed: Operation not permitted`). This is an environment limit, not evidence against the patch. Both patched files do parse with the installed Mermaid library (sanitizer and DOM stubbed), and a deliberately broken copy of each fails. Still open: layout, especially the 14-line message at `:71`. Run the two `mmdc` commands on a host with a browser and look at the pictures.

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
- Iteration delta (if iterating): Auto-iterate (round 3): rebuilding for the implementation-level findings — C4 Verification (red→green) — Confirm both SVG renders on a browser-capable host — Chrome and Chrome Headless Shell were denied at startup, so the independent comparison establishes source-level red→green. Local typos and docs passed, package installation prevented a full local nox rerun, frozen CI completed all eight sessions, and the docs-only bundle has no pytest oracle (`gate-logs/C4-ci.log:148`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-testenv-collect.log:10`).; `docs/design/architecture/06-runtime-view.md:370-374` and `:391-404`: the patch drops the ledger-backed checks of the saved decisions that run before anything is recorded. The base intro said that `apply` "does what `decide` does", which covered them. The new text replaces that with a closed list: strict parse, version gate and current review, step 1's read, the FX-leg gate, "and only then records the decisions". Step 1 then says of `coa` and `existing` that "They are for the FX-leg gate", names only gate results as reasons to refuse the file, and goes on "Then the decisions are recorded". **Failing case:** the user marks `m` on a candidate and edits that entry in the ledger before `apply`. The FX-leg gate's result does not change. By the new text the decision is recorded, and step 3 (`:420-422`) only queues the row while the batch goes on. 0005 §8.2 (`docs/design/proposals/draft/0005-beancount-ledger.md:1554-1557`) and §18.1 ("a candidate edited since the review aborts the parse") have `decide` check the choice against the loaded ledger first: exit 5, nothing recorded. The review-file spec says `apply --from` records decisions through the same two stages (`docs/design/specs/review-file/v1.md:727-736`). The same gap covers an `a` on an ordinary created row whose account was closed after the review: 0005 §12 aborts the whole file, and that check needs `coa`. Suggested fix: say that the step 1 facts serve the FX-leg gate **and** the live checks of the saved decisions (a created row's accounts, each chosen match), that a failure there is also exit 5 with nothing recorded, and name those checks beside the gate in the intro. The order the brief fixes does not change.. Deferred, not addressed here: 6 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-24

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 4 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
