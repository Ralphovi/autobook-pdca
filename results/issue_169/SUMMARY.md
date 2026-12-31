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

Issue #169 aligns two architecture diagrams and the apply walkthrough with proposal 0005 on chosen-match read-back, FX and transfer ordering, and the step 1 ledger snapshot handoff.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines three independently observable documentation discrepancies and pins the intended match and apply behavior to proposal 0005 (`brief.md:12`, `docs/design/proposals/draft/0005-beancount-ledger.md:1265`, `docs/design/proposals/draft/0005-beancount-ledger.md:1951`). |
| C2 Reproduction (red pre-fix) | PASS | Stashing the patch reproduced the unqualified only-candidate rule, the flow that bypassed the FX and pairing nodes, and the missing return in the apply prose (base lines `docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `docs/design/architecture/diagrams/c4-container.mermaid:41`, `docs/design/architecture/06-runtime-view.md:380`). |
| C3 Change | PASS | The restored diff touches exactly the two diagrams and §6.5, keeping the correction within the three files named by the brief. `git diff --check` passed (`brief.md:17`, `docs/design/architecture/06-runtime-view.md:371`, `docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `docs/design/architecture/diagrams/c4-container.mermaid:43`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm both SVG renders on a browser-capable host — all three source checks went red→green, spelling and docs passed locally, and frozen CI passed all eight sessions. Local package installation blocked a full CI rerun, both browsers were denied at startup, and the docs-only bundle has no pytest oracle (`gate-logs/C4-ci.log:148`, `gate-logs/C4-verify.log:10`, `review-render/booking-run-sequence-headless.log:5`). |
| C5 Causal adequacy | PASS | The read-back keeps a valid chosen match with competing candidates and refuses ambiguous identity, the FX gate and pairing receive ledger evidence, and apply checks live decisions before staging while preserving per-row gate outcomes (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `docs/design/architecture/diagrams/c4-container.mermaid:53`, `docs/design/architecture/06-runtime-view.md:393`, `docs/design/proposals/draft/0005-beancount-ledger.md:1274`, `docs/design/proposals/draft/0005-beancount-ledger.md:1829`). |
| T1 Structure | PASS | The normaliser-to-staging path makes the ordering visible, and the reader edges distinguish the inputs needed for matching, FX checks, and pairing (`docs/design/architecture/diagrams/c4-container.mermaid:43`, `docs/design/architecture/diagrams/c4-container.mermaid:53`, `docs/design/architecture/06-runtime-view.md:41`). |
| T2 Shape | PASS | `coa` and `existing` are established contracts and the ledger text stays with the ledger package. The frozen threat-model scope check found only documentation paths outside its trigger (`docs/design/architecture/06-runtime-view.md:390`, `docs/design/proposals/draft/0005-beancount-ledger.md:303`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | The patch updates design documentation only. The test-environment gate found no dependency, test module, or testenv file to check (`gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check, and their substantive audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm the recorded prior-art search still covers merged and closed or rejected work on all three paths — the brief records merged PR #163 and no competing work, and the supplied path history contains only the synthetic base commit (`brief.md:32`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the rendered diagrams and §6.5 together give implementers enough detail to preserve a valid chosen match, pair only eligible transfers, and finish live checks before decisions are recorded (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:60`, `docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `docs/design/architecture/diagrams/c4-container.mermaid:43`, `docs/design/architecture/06-runtime-view.md:390`). |

For C4 and Validation, run this from the patched checkout on a host where Chrome can start. Both commands should exit zero and produce nonempty SVGs. Open the outputs and check that the step 6 message is legible, with the chosen-match exception and the trade-screen count rule visible, and that the flow shows FX gating before transfer pairing, with ledger inputs to both.

```sh
(
  set -e
  output_dir=$(mktemp -d)
  printf '%s\n' '{"executablePath":"/usr/bin/google-chrome","args":["--no-sandbox"]}' > "$output_dir/puppeteer.json"
  for name in booking-run-sequence c4-container; do
    mmdc -q -p "$output_dir/puppeteer.json" \
      -i "docs/design/architecture/diagrams/$name.mermaid" \
      -o "$output_dir/$name.svg"
    test -s "$output_dir/$name.svg"
  done
  printf '%s\n' "$output_dir"
)
```

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 169, diagrams-agree-with-0005

One finding, about scope. I tried to refute the three criteria themselves and could not.

## Finding

- NEEDS-HUMAN [human] — `docs/design/architecture/diagrams/booking-run-sequence.mermaid:61`: the new step 1 text and the diagram now differ on what happens between the ledger package's return (`:60`) and the recording of decisions (`:62`). The text (`docs/design/architecture/06-runtime-view.md:392-396`, intro `:373-374`) puts two things there: the FX-leg gate, and the checks of the saved decisions against the step 1 snapshot. The diagram shows only the gate. **Concrete case:** the user marks `m` on a candidate and edits that entry before `apply`. The text says exit 5, nothing recorded (`:400-401`), as 0005 does (`docs/design/proposals/draft/0005-beancount-ledger.md:1554-1557`, `:3634-3636`). In the diagram no message makes that check: the strict parse (`:55`) comes before the read, and `:61` is only the gate, so the choice appears to be recorded at `:62`. The text is right and the diagram is incomplete. The base text did not name these checks, so this patch makes the difference visible. This is tagged `[human]` because the brief puts "every other message" of the diagrams out of scope, and criterion 3 asks only for agreement on the return itself, which holds. Choose one: allow a short addition to `:61` (for example "FX-leg gate again and the checks of the saved decisions, on the step 1 snapshot"), or accept it as a follow-up.

## Attempted, could not refute

- **Criterion 4, rendering (left open in earlier rounds).** Both patched diagrams render here: `mmdc` exits 0 for each, to SVG and to PNG. `/usr/bin/google-chrome` fails in this sandbox (`socket() failed: Operation not permitted`). The cached `chrome-headless-shell` 151.0.7922.47 works with `--no-sandbox --single-process --no-zygote`. I looked at both PNGs: the step 6 message is complete and inside its `alt` box, and the container flow reads in the intended order.
- **Red and green of the greps.** Criterion 1 prints `1` on the base and `1` on the patch. That is allowed, because the matching line (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`) now names the exceptions. Criterion 2 goes from `1` to `0`. As the brief says, neither is proof on its own, so I judged both by reading.
- **Step 6 message** (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`). The chosen-match conditions, the claim per source account and currency, the identity unique in the whole ledger and the trade-screen counts agree with 0005 `:1347`, `:1560-1564`, `:1829-1837`, `:1951-1960` and `:3629-3632`. I found no valid match that the wording rejects, and no edited or duplicated entry that it accepts.
- **Container flow** (`docs/design/architecture/diagrams/c4-container.mermaid:43`, `:53-55`). The order is the search, bill matcher, classifier, FX-leg gate, pairing, disposition, batch gate, staging. The reader's edges to the gate and the pairing match what 0005 `:1224-1230` and `:1377-1393` need. The edge to `corr` still points at the ledger search.
- **Order in the §6.5 intro** (`docs/design/architecture/06-runtime-view.md:370-375`). It agrees with 0005 `:1265-1269` and `:1725-1731`, and with diagram messages `:54-:62` apart from the finding above.
- **The two outcome examples in step 1** (`docs/design/architecture/06-runtime-view.md:400-405`). I tried a trade row whose clearing account was closed, which queues only that row (0005 `:3475-3479`). The word "ordinary" excludes it correctly. I also tried an untouched row whose gate result changed without the row being excluded, which is left out and reported (0005 `:1234-1237`). The text covers it.
- **Gate evidence.** `gate-logs/C4-ci.log` shows all eight sessions successful. I re-ran `typos` on `docs/design/architecture` and `docs/tools/lint_docs.py`, and both pass. I did not re-run the full `nox -s gate`. C4-verify is unverifiable (exit 77) because the patch ships no test, as the brief expects. The patch touches only the three allowed files.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches: none.** No attacker-reachable input touched: the patch changes one architecture chapter and two Mermaid diagrams. No code, configuration, fixture or dependency changes, and the text describes a writer that is designed but not built.

**No findings.** A design text can still lead a later builder into an unsafe order, so I read the changed lines against the threat model's *What must hold* and proposal 0005 (`docs/design/proposals/draft/0005-beancount-ledger.md`). By reading only; nothing here can be run.

- **Nothing recorded before the checks** (`docs/design/architecture/06-runtime-view.md:371-375`, `:390-398`). The order is strict parse, version gate and current review, step 1 read, FX-leg gate, live checks of the saved decisions, then recording. This agrees with 0005 §7 (`:1265-1269`) and §8.2 (`:1554-1557`), and leaves no path where a refused file records a decision.
- **Refuse the file, or leave out one row** (`06-runtime-view.md:398-405`). The exit 5 examples match 0005 §8.2, §12 (`:3049-3054`) and §18.1 (`:3635`). The per-row example matches §7 (`:1234-1237`): a changed gate result leaves the row out, so it is not booked on an approval that never showed it. The example is limited to rows with no typed-over account, so it does not weaken the abort for typed-over postings (`:1277-1281`).
- **Matched rows at read-back** (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`). The message keeps the match predicate, the review fingerprint, the claim per source account and currency, and one entry per identity in the whole ledger. An edited entry, or a copy with the same `autobook-id`, does not pass as the approved match. It agrees with 0005 §8.2 (`:1560-1564`) and §10.3 steps 3 and 6, and with the threat model's chosen-match bullets.
- **Double booking through a transfer** (`docs/design/architecture/diagrams/c4-container.mermaid:43`, `:53-55`). Pairing now follows the FX-leg gate, and the early match is marked provisional. Both the gate and the pairing receive `existing`, which holds the evidence for the amount-independent transfer screen.
- **Boundary and privacy** (`06-runtime-view.md:390-392`). Only the `coa` and `existing` contracts leave the ledger package, and the ledger text stays inside. No new edge leads to the model adapter, a log or paperless. The diff contains no memo, IBAN, credential or real name.
- **Tests.** There is no security-relevant code change, so a missing test is not a finding. `gate-logs/C4-verify.log` reports UNVERIFIABLE, as the brief expects for a docs-only patch.

I did not render the diagrams; that is not a security question.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C4 Verification (red→green) — Confirm both SVG renders on a browser-capable host — all three source checks went red→green, spelling and docs passed locally, and frozen CI passed all eight sessions. Local package installation blocked a full CI rerun, both browsers were denied at startup, and the docs-only bundle has no pytest oracle (`gate-logs/C4-ci.log:148`, `gate-logs/C4-verify.log:10`, `review-render/booking-run-sequence-headless.log:5`).
- [x] T5 Judgment — Confirm the recorded prior-art search still covers merged and closed or rejected work on all three paths — the brief records merged PR #163 and no competing work, and the supplied path history contains only the synthetic base commit (`brief.md:32`).
- [x] Validation — fitness-to-purpose — Decide whether the rendered diagrams and §6.5 together give implementers enough detail to preserve a valid chosen match, pair only eligible transfers, and finish live checks before decisions are recorded (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:60`, `docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `docs/design/architecture/diagrams/c4-container.mermaid:43`, `docs/design/architecture/06-runtime-view.md:390`).
- [x] `docs/design/architecture/diagrams/booking-run-sequence.mermaid:61`: the new step 1 text and the diagram now differ on what happens between the ledger package's return (`:60`) and the recording of decisions (`:62`). The text (`docs/design/architecture/06-runtime-view.md:392-396`, intro `:373-374`) puts two things there: the FX-leg gate, and the checks of the saved decisions against the step 1 snapshot. The diagram shows only the gate. **Concrete case:** the user marks `m` on a candidate and edits that entry before `apply`. The text says exit 5, nothing recorded (`:400-401`), as 0005 does (`docs/design/proposals/draft/0005-beancount-ledger.md:1554-1557`, `:3634-3636`). In the diagram no message makes that check: the strict parse (`:55`) comes before the read, and `:61` is only the gate, so the choice appears to be recorded at `:62`. The text is right and the diagram is incomplete. The base text did not name these checks, so this patch makes the difference visible. This is tagged `[human]` because the brief puts "every other message" of the diagrams out of scope, and criterion 3 asks only for agreement on the return itself, which holds. Choose one: allow a short addition to `:61` (for example "FX-leg gate again and the checks of the saved decisions, on the step 1 snapshot"), or accept it as a follow-up.
- [x] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/architecture/06-runtime-view.md docs/design/architecture/diagrams/booking-run-
- [x] **Point 3's edit is scoped too narrowly to make chapter 6 §6.5 consistent.** The brief changes only §6.5 step 1 so that it hands contracts back "for the FX-leg gate … before any decision is recorded". The §6.5 intro (`06-runtime-view.md:367-372`) says `apply` takes the lock, recovers, checks pre-images, "and only then does what `decide` does (6.1, step 5) and books the approved rows", and the numbered list starting at `0. **Lock.**` (`:376-380`) follows. That reads as decisions recorded before steps 0 and 1. A patched step 1 would then say the opposite of the intro. Revise the scope and criterion 3 so the intro may be changed too, saying where the step 1 read, the gate and the recording of decisions fall.
- [x] **Point 3 leaves the writer's one-call description unaddressed.** The issue says the return is undefined by "0005's writer contract". The brief answers with the reader's contracts (0005 §4.4), which define what `coa` and `existing` contain, not that *apply* hands them back midway. Chapter 5's Writer row (`05-building-block-view.md:2254`) describes "**Apply**, for a batch of approved rows: (1) *read* … (2) *filter*", with the approved rows as input before the read and no pipeline step between. `apply-in` is described as approved rows going into the ledger package (`:209`). The diagram instead has a read, a return, a gate, the decisions and only then `apply-in` (`booking-run-sequence.mermaid:58-63`). Chapter 5 is out of scope. The brief should say why that row is compatible with a two-phase apply (the lock and the step 1 hashes must survive between the two calls), or record it as a follow-up. As written, its stop rule only watches for a contradicting sentence in 0005.
- [x] **Criterion 1 prescribes wording that is incomplete against the source it follows.** "A matched entry is still the only candidate, except a chosen match" leaves out the other exception in the same step. 0005 `:1955-1964` says that for a row the §18.1 trade screens govern, "the counts of §18.1 apply", and entries the batch just created count as claimed. Chapter 6 step 6 says the same ("Rows the trade screens govern are read back as proposal 0005 §18.1 says"). "Whose entry must still be there" is also weaker than §8.2 (`:1560-1564`): the entry must still pass the match predicate, be unclaimed by another row and keep the review fingerprint the review showed. "Still there" would accept a changed entry. Reword the required message, for example "a chosen match still meets the chosen-match conditions (other candidates may remain)", and either name the trade-screen case or say the line covers only untouched v1 matches.
- [x] **The commands in criteria 1 and 2 can pass without the fix.** Both are single-line greps. Criterion 1 prints `0` if "still the only" and "candidate" are split by `<br/>` or reworded (the message at `:71` is already wrapped with `<br/>`). Criterion 2 prints `0` if the chain at `c4-container.mermaid:41` is merely split into two statements. The brief leaves only criterion 2's order and criterion 3's agreement to reading. State that criterion 1's required meaning is also judged by reading, and that neither grep is evidence on its own.
- [x] T5 Judgment — Confirm the reported search covered merged and closed or rejected work for each of the three paths — the disposable target has one synthetic commit and no remote, so the brief's prior-art result could not be corroborated (`brief.md:32`).
- [x] `docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `c4-container.mermaid:43` — criterion 4 (both diagrams render) is not verified here. `mmdc` with the brief's config exits 1 for both files because Chrome cannot start in my sandbox (`socket() failed: Operation not permitted`). A parse without a browser was also inconclusive, since Mermaid needs a DOM. This is a toolchain limit, not evidence of a broken diagram. No gate renders Mermaid either: the `docs` session in `gate-logs/C4-ci.log` runs only the docs lint, the link check and the ADR index. Please render both once at sign-off, and check that the step 6 message, now ten lines long, is still readable.
- [x] C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) FLAKY — first run fail, confirm re-run pass (attempts: fail → pass); recorded pass (both runs in gate-logs/C4-ci.log). Confirm the red sample was environmental, not the patch — nox > * docs: success, took 2 seconds
- [x] T5 Judgment — Confirm the affected-path search covered merged and closed or rejected work — the brief records the search and merged PR #163, and the supplied synthetic target has one base commit and no PR history to corroborate it (brief.md:32).
- [x] `docs/design/architecture/06-runtime-view.md:370-374` and `:391-393`: the text puts the strict parse before the step 1 read and says the returned contracts are "for the FX-leg gate". 0005 also needs ledger facts for the parse itself. The strict parser aborts on an account "not open in the ledger" (`:3049-3050`), and for an `m`, `decide` re-runs the match predicate "on the loaded ledger" and aborts with exit 5 if it fails (`:1554-1557`). **Case:** the user types over a destination with an account the ledger never opens. That must be exit 5 with nothing recorded, but the described order has no ledger loaded at the parse, and the later use of `coa` is stated as the gate only. The brief's criterion 3 prescribes this order, and the unchanged diagram line `docs/design/architecture/diagrams/booking-run-sequence.mermaid:55` already had it, so this is not a builder slip. Decide whether these checks belong after step 1 (and the text should say so) or whether 0005 needs a follow-up.
- [x] `docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `docs/design/architecture/diagrams/c4-container.mermaid:43`: criterion 4 (both diagrams render) is not confirmed here. `mmdc` with the brief's config exits 1 for both files because the sandbox blocks Chrome's startup (`socket() failed: Operation not permitted`). This is an environment limit, not evidence against the patch. Both patched files do parse with the installed Mermaid library (sanitizer and DOM stubbed), and a deliberately broken copy of each fails. Still open: layout, especially the 14-line message at `:71`. Run the two `mmdc` commands on a host with a browser and look at the pictures.
- [x] T5 Judgment — Confirm the recorded prior-art search covered merged and closed or rejected work for all three paths — the brief records the path search and merged PR #163, while the supplied one-commit target cannot corroborate older history or closed PR coverage (`brief.md:32`).
- [x] Criterion 4 (both diagrams render) is not confirmed by this review. `mmdc` with the brief's config fails for both files here because the sandbox denies Chrome a socket (`socket() failed: Operation not permitted`). This is a toolchain limit, not evidence against the patch. As a partial substitute, I ran both patched files through mmdc's bundled Mermaid parser in Node, with browser objects stubbed. Both parse, and a deliberately broken file is rejected. That proves the syntax only, not the layout: the step 6 message (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`) grows from 4 to 16 wrapped lines, so look at that box when you render it.

## 7. Proven / not proven
- Proven by which oracle: gates overall = unverifiable; passed: C4-ci (./engine/nox.sh gate), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: C4-verify (unverifiable), T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-24

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 4 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- Follow-up (`booking-run-sequence.mermaid:61`): show the live checks of the saved decisions beside the FX-leg gate on the step 1 snapshot, as chapter 6 §6.5 step 1 says.
- Follow-up (chapter 5 Writer row, `05-building-block-view.md:2254`): say that apply's read returns contracts before the batch is written.
