# Result — issue 208 / held-match-exception-at-decide

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: Proposal 0005 does not know the "held match", though the review-file specification already relies on it. After the user has chosen a match, an identical copy of the entry can appear. The next review shows both on one line, so no line can carry the row's `m`. The specification then keeps the match without marking it (`v1.md:1008-1013`, `:1036-1064`), and says that this departs from 0005 (its open question 31). Three sections of 0005 say the opposite at `decide`:
  - §8.2 requires the identity to resolve "to exactly one entry … at `decide`, at apply, in the read-back, in recovery and in `autobook resolve`" (`0005:1560-1564`);
  - §10.3 makes the batch "exactly the rows marked `a` in this file" plus "every chosen match … marked `m` in it" (`0005:1742-1757`), and withdraws an `approved` row "that this file omits or no longer marks `a`" and "a match an earlier `decide` recorded from an `m` that this file no longer carries" (`0005:1758-1762`). A held match's file carries neither mark and may leave the row out;
  - §18.1 requires the chosen entry to "be the only entry with that identity (an identical second entry makes the choice ambiguous and queues the row)" at apply, in the read-back and in recovery (`0005:3627-3632`), and then has `decide` run "the same check under the writer lock" (`:3634-3635`) and adds that "a chosen identity must still resolve to exactly one entry (§8.2)" for every leg (`:3640-3641`). These last two contradict a held match.

  Read strictly, an unchanged re-review either withdraws the user's match or is refused whole, for a copy that review showed. Both were rejected.
- Success criterion: In the patched tree:
  1. §8.2, right after "at `decide`, at apply, in the read-back, in recovery and in `autobook resolve`; other candidates may remain", names one exception, at `decide` only: a chosen match that the review recorded as **held**, because it shows the entry on one line with an identical copy. The text says that:
     - the row must still be `approved` with that match when `decide` reads the file. Where a later decision has changed the row, the file is refused (exit 5): a held match is kept, never chosen again;
     - the file saved unchanged, or without the row, then keeps the match, as the same choice seen again;
     - the held identity may resolve to the entry and the identical copies of it that the review showed, at least one and no more than shown, and **each of them must still have the review fingerprint the review showed**;
     - so a further copy, an edit of any of them (also one that keeps its `autobook-id`), or a deletion that leaves none refuses the file (exit 5), and nothing is recorded;
     - at apply, in the read-back, in recovery and in `autobook resolve` exactly one entry is still required.
  2. §10.3's paragraph on the batch (`0005:1742-1766`) agrees with criterion 1, by a reference to §8.2. A held match that the file keeps, unchanged or by leaving the row out, **is in the batch**: `apply` queues it while the copy exists and accepts the match once the copy is gone. Three places need it: the sentence that says what the batch is, and both clauses of the withdrawal (a row the file "omits or no longer marks `a`", and an `m` it "no longer carries"). "A stored approval is never a substitute for the file being applied" stays as it is and still holds, because the file names the review that recorded the match as held; the text must not read as an exception to it.
  3. §18.1 (`0005:3627-3641`) agrees in all three sentences. The identical second entry queues the row **at apply** while the copy exists, and the row stays `approved`. "`decide` runs the same check" and "a chosen identity must still resolve to exactly one entry (§8.2)" each allow the held match at `decide` by a reference to §8.2.
  4. `.oss-scanner/threat_model.md:864-868`, which repeats the rule with "at `decide`", carries the same exception in a short clause, so the threat model and the proposal agree.
  5. `git diff --name-only` lists 0005 and `.oss-scanner/threat_model.md` only, and the hunks in 0005 are inside §8.2, §10.3's paragraph on the batch, and §18.1's *How a queued row is decided*.
  6. No other passage of 0005 contradicts the exception. Do searches 0005 for `exactly one entry`, `only entry`, `chosen match`, `no longer carries`, `same check`, `batch is exactly` and `identical`, also where a term is split over two lines, and lists each hit in `build-notes.md` with "agrees" or the reason it was changed.
  7. `nox -s gate` passes.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: the held-match exception at `decide`, as decided in the issue on 2026-12-13, wherever 0005 or the threat model states the opposite. / out of scope: `v1.md` (its open question 31 is closed at #197, and #211 edits the file in this batch); any relaxation at apply, in the read-back, in recovery or in `autobook resolve`; `search` matches, which are never held (`v1.md`, open question 31); the per-candidate `m` (#206); code; other stale words in the threat model, such as "an orphan rebind" in the same item.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took 2 seconds
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): unverifiable — patch ships no test (changed: .oss-scanner/threat_model.md docs/design/proposals/draft/0005-beancount-ledger.md)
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

Review of #208, which aligns proposal 0005 and the threat model with how `decide` preserves a held chosen match and how `apply` handles duplicates.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm which rule governs a retry after the held match was applied and an edit that leaves one valid entry of the held identity — the brief can require exit 5 where v1 specifies a no-op or accepts the surviving entry (`brief.md:17`, `brief.md:20`, `docs/design/specs/review-file/v1.md:832`, `docs/design/specs/review-file/v1.md:952`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the brief's search returned zero and the base required one entry at `decide`, which would refuse the unchanged review in C32 (`docs/design/proposals/draft/0005-beancount-ledger.md:1560`, `docs/design/specs/review-file/v1.md:2207`). |
| C3 Change | PASS | The reverse patch check and file list confirm the submitted change is confined to the three planned proposal passages and the threat model (`docs/design/proposals/draft/0005-beancount-ledger.md:1566`, `docs/design/proposals/draft/0005-beancount-ledger.md:1770`, `docs/design/proposals/draft/0005-beancount-ledger.md:3653`, `.oss-scanner/threat_model.md:873`). |
| C4 Verification (red→green) | PASS | The textual repro went from zero to two hits and the patched docs and spelling checks passed locally. Frozen CI passed all eight sessions and the bundle verifier exited 77 because the docs-only patch has no test (`docs/design/proposals/draft/0005-beancount-ledger.md:1573`, `gate-logs/C4-ci.log:148`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Reconcile §8.2's one-line-per-entry rule with R2's shared line and distinguish that display rule from the identity-scoped count — otherwise the case where a different identity shares the fingerprint can lose its held approval (`docs/design/proposals/draft/0005-beancount-ledger.md:1538`, `docs/design/proposals/draft/0005-beancount-ledger.md:1567`, `docs/design/specs/review-file/v1.md:422`, `docs/design/specs/review-file/v1.md:2327`). |
| T1 Structure | PASS | The batch and trade passages refer to the central exception, letting readers trace the file's approval and the later uniqueness check to the same rule (`docs/design/proposals/draft/0005-beancount-ledger.md:1782`, `docs/design/proposals/draft/0005-beancount-ledger.md:3658`). |
| T2 Shape | PASS | The threat model bounds `decide` by the identity and fingerprint of the match held in the review, preserving the ledger-wide uniqueness check for application and recovery (`.oss-scanner/threat_model.md:867`, `.oss-scanner/threat_model.md:873`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | The two changed files specify behavior in prose. The test-environment gate found no dependency, test module or test-environment change to collect (`gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The PR description is drafted after Check and the substantive contribution audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm merged and closed or rejected work by both affected paths — the brief records a path search and names prior PRs, but the supplied target has one synthetic commit and no remote, so the search results cannot be corroborated from the supplied evidence (`brief.md:38`, `docs/design/proposals/draft/0005-beancount-ledger.md:1566`, `.oss-scanner/threat_model.md:873`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether an unchanged or shortened review should retain the user's approval while the ledger copy is resolved — `apply` can proceed with the rest of the batch and keeps this row approved until its identity is unique (`docs/design/proposals/draft/0005-beancount-ledger.md:1775`, `docs/design/proposals/draft/0005-beancount-ledger.md:3653`, `docs/design/specs/review-file/v1.md:2573`). |

### Evidence

- The target's synthetic base names the brief's `3e067b0`. I stashed the patch, read the base clauses against v1, and restored the patch. The post-fix read confirmed inclusion in the batch, both withdrawal exceptions, and the `decide` boundary for identity uniqueness. The reverse patch check and `git diff --check` passed after restoration. The multiline search of 0005 surfaced the remaining display contradiction in C5. The patch adds no capability probe or runtime guard. (`brief.md:5`, `docs/design/proposals/draft/0005-beancount-ledger.md:1775`, `docs/design/proposals/draft/0005-beancount-ledger.md:1782`, `docs/design/proposals/draft/0005-beancount-ledger.md:3665`)
- The local `nox -s gate` ran `typos` and the docs session successfully. Its other substantive sessions could not install packages including Ruff, mypy, pytest and hatchling. The frozen CI run shows those sessions completed, with 3,196 tests passed and no licence problems. The frozen bundle verifier exercised no pytest red→green. (`gate-logs/C4-ci.log:118`, `gate-logs/C4-ci.log:129`, `gate-logs/C4-ci.log:148`, `gate-logs/C4-verify.log:7`)
- Apply the same saved held review after one valid copy remains, then replay it while the row is still staged as `applied`. The v1 table gives the same choice a no-op and limits G2 to outcomes that record. For the edit case, start with two identical hand-written entries and change one entry's narration. One entry still has the held identity and fingerprint, so the v1 count rule can accept it. The proposal's identity and fingerprint bounds permit that survivor, and its blanket `approved` rule creates ambiguity for the applied retry. (`docs/design/specs/review-file/v1.md:754`, `docs/design/specs/review-file/v1.md:832`, `docs/design/specs/review-file/v1.md:950`, `docs/design/specs/review-file/v1.md:1019`, `docs/design/proposals/draft/0005-beancount-ledger.md:1570`, `docs/design/proposals/draft/0005-beancount-ledger.md:1581`)
- In C209, Autobook's entry A and a hand-written entry B share a fingerprint and one candidate line. The unchanged review keeps A with a held count of one. Adding a second A refuses the file even though the saved line showed two entries. Describing both the shared line and the separate count in §8.2 resolves the contradiction inside the proposal. (`docs/design/specs/review-file/v1.md:610`, `docs/design/specs/review-file/v1.md:2327`, `docs/design/proposals/draft/0005-beancount-ledger.md:1538`)

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 208 / held-match-exception-at-decide

Lines are in the patched tree at `$PDCA_TARGET`. `0005` is
`docs/design/proposals/draft/0005-beancount-ledger.md`, `v1.md` is
`docs/design/specs/review-file/v1.md`.

## Findings

- NEEDS-HUMAN [impl] — `0005:1570-1572` refuses a retry that the specification accepts. The new text says without qualification that "the row must still be `approved` with that match when `decide` reads the file", and otherwise the file "is refused (exit 5)".
  **Failing case:** a review holds a match. The user removes the copy, and `apply --from` that file accepts the match (the outcome `0005:1775-1777` promises), so the row is now `applied`. The same file is handed to `decide` or `apply` again. By the new sentence it exits 5, because the row is not `approved`. By `v1.md:832` (`applied`, `match`, Same `yes`: no-op, a retry) and `v1.md:948-952` (G2 "judges only an outcome that records") it is accepted and nothing changes. `v1.md` C14 and C206 show the same retry for a marked match.
  The patch also disagrees with the sentence after it, `0005:1581-1582`: "The same choice seen again is a no-op on an applied row". A held match kept is defined there as "the same choice seen again" (`0005:1569-1570`). The brief's criterion 1 has the same gap, since it copies `v1.md:934-943` without the qualification at `:948-952`.
  **Fix:** a short clause, for example "on a row not yet applied, the row must still be `approved` with that match".

- NEEDS-HUMAN [human] — `0005:1576-1578` does not meet criterion 1 as written, and the brief looks like the one that is wrong. The brief says "an edit of any of them (also one that keeps its `autobook-id`)" refuses the file. The patch refuses only an edit that keeps the `autobook-id`, or one that leaves no entry of the identity.
  **Case that differs:** two identical hand-written entries are shown (`count` 2), and the user edits one. Its content hash changes (`0005:1463-1467`), so the held identity resolves to the other entry alone, unedited. The brief's wording refuses this file; the patch's list does not. `v1.md:952-960` requires one to `count` entries of that identity, each with the held fingerprint, so it accepts the file, as the patch does.
  I would keep the patch's wording. Sign-off should accept the departure knowingly instead of recording criterion 1 as met to the letter.

## Attempted and not refuted

- **Red to green.** There is no test to re-run, so C4-verify's UNVERIFIABLE is the expected result. `identical copies` occurs 0 times in 0005 on the base and is present after the patch. The target's diff is identical to `patch.diff`. I did not re-run `nox -s gate`; `gate-logs/C4-ci.log` shows every session successful. That gate checks links, spelling and code, so it says nothing about whether the wording is right.
- **§10.3 (`0005:1770-1788`).** The batch sentence and both withdrawal clauses cover a held match, and "A stored approval is never a substitute" is unchanged. The text bases the decision on the review the file names, so it does not read as an exception to that rule.
- **§18.1 (`0005:3652-3667`).** All three sentences agree with §8.2, and the row stays `approved` when `apply` queues it (`v1.md` C32).
- **An identical entry with another identity (`v1.md` C209).** "Same identity and review fingerprint" (`0005:1574`) keeps such an entry out of the count.
- **Leftover contradictions.** I searched 0005 for the brief's terms, including terms split over two lines, and for withdrawal and retry wording. Step 3 (`0005:1851-1854`) and `.oss-scanner/threat_model.md:877-882` require exactly one entry but do not name `decide`, so they still hold. The threat model's finding at `:1210-1214` concerns applied rows and accepted fingerprints, and agrees too.
- **Scope.** Only the two named files change, and the hunks stay inside the named passages.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): issue 208, held-match exception at `decide`

**Attacker-reachable inputs this diff touches:** no code path. The diff changes only text in proposal 0005 and the threat model. The rule it relaxes governs two inputs the threat model calls untrusted: the review file as handed back (item 5) and ledger saves by other writers (item 4).

**Verdict: no finding needs action.** There is no NEEDS-HUMAN item.

## What I checked

- **A match accepted over a doubled entry (High on the scale).** The relaxation is limited to `decide`. Apply, the read-back, recovery and `autobook resolve` still require exactly one entry (`docs/design/proposals/draft/0005-beancount-ledger.md:1578-1579`, `:1851-1857`, `:3650-3655`). While a copy exists, apply queues the row. The threat model's High bullet on an identity that resolves to more than one entry is unchanged and not contradicted.
- **An edited entry passing as the approved one (High).** Every entry of the held identity must keep the shown review fingerprint (`0005:1572-1576`, `.oss-scanner/threat_model.md:873-876`). Input tried by reading: copy an Autobook entry with its `autobook-id`, then change the copy's destination posting after the review. The file is refused with exit 5 and nothing is recorded.
- **A copy the review did not show.** Input: the review shows two copies, the user adds a third, and the file is saved as written. The upper bound refuses it. This matches C200 and C209 in `docs/design/specs/review-file/v1.md:2323` and `:2327`.
- **An old review overriding a later decision.** Input: the row is rejected with `x` through another review, then the older file is applied with the row left out. The row must still be `approved` with that match, so the file is refused (`0005:1570-1572`; C205, `v1.md:2325`). The existing code already enforces this in `_check_reasserted`, `src/autobook/pipeline/decide.py`.
- **A booking without the user's approval (Critical).** A held match is now in the batch even when its row is left out of the file (`0005:1770-1788`). This creates no entry, because a matched row writes nothing. It only keeps a match the user chose earlier, and only while the file's own review records it as held. The specification requires a comment above the row that says the match is kept and how to end it (`v1.md:1036-1050`).
- **Automatic matches.** The exception names chosen matches only, so `search` matches gain nothing.
- **Privacy, money, documents and model output.** The diff does not touch them.

## Note, no action required

- **Unrated (wording), `.oss-scanner/threat_model.md:873-876` and `0005:1572-1576`.** The exception restates the fingerprint condition but not the other two: the entry passes the match predicate and is unclaimed by another row. Read alone, it could be taken as the full list of checks for a held match. The rest of the text settles it: `0005:3657-3660` has `decide` run the same check, with only the shown copies excepted, and `v1.md` (G2) says the claim is checked "as for any `match`". The code's claim check, `_check_claims` in `decide.py`, has no exemption for a held match. A misreading would also be caught at apply, which repeats both conditions. If the passage is edited again, "the other conditions still hold" would close the gap.

## Limits

- This was a review by reading. No reproducer was run, since the patch changes no executable code. The entry-count, fingerprint and predicate checks at `decide` were judged as written rules, not as running code.
- The patch ships no test, as the brief expects for a docs-only change. `C4-verify` is therefore unverifiable, and I do not count that as a finding.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm which rule governs a retry after the held match was applied and an edit that leaves one valid entry of the held identity — the brief can require exit 5 where v1 specifies a no-op or accepts the surviving entry (`brief.md:17`, `brief.md:20`, `docs/design/specs/review-file/v1.md:832`, `docs/design/specs/review-file/v1.md:952`).
- [ ] C5 Causal adequacy — Reconcile §8.2's one-line-per-entry rule with R2's shared line and distinguish that display rule from the identity-scoped count — otherwise the case where a different identity shares the fingerprint can lose its held approval (`docs/design/proposals/draft/0005-beancount-ledger.md:1538`, `docs/design/proposals/draft/0005-beancount-ledger.md:1567`, `docs/design/specs/review-file/v1.md:422`, `docs/design/specs/review-file/v1.md:2327`).
- [ ] T5 Judgment — Confirm merged and closed or rejected work by both affected paths — the brief records a path search and names prior PRs, but the supplied target has one synthetic commit and no remote, so the search results cannot be corroborated from the supplied evidence (`brief.md:38`, `docs/design/proposals/draft/0005-beancount-ledger.md:1566`, `.oss-scanner/threat_model.md:873`).
- [ ] Validation — fitness-to-purpose — Decide whether an unchanged or shortened review should retain the user's approval while the ledger copy is resolved — `apply` can proceed with the rest of the batch and keeps this row approved until its identity is unique (`docs/design/proposals/draft/0005-beancount-ledger.md:1775`, `docs/design/proposals/draft/0005-beancount-ledger.md:3653`, `docs/design/specs/review-file/v1.md:2573`).
- [ ] `0005:1570-1572` refuses a retry that the specification accepts. The new text says without qualification that "the row must still be `approved` with that match when `decide` reads the file", and otherwise the file "is refused (exit 5)". **Failing case:** a review holds a match. The user removes the copy, and `apply --from` that file accepts the match (the outcome `0005:1775-1777` promises), so the row is now `applied`. The same file is handed to `decide` or `apply` again. By the new sentence it exits 5, because the row is not `approved`. By `v1.md:832` (`applied`, `match`, Same `yes`: no-op, a retry) and `v1.md:948-952` (G2 "judges only an outcome that records") it is accepted and nothing changes. `v1.md` C14 and C206 show the same retry for a marked match. The patch also disagrees with the sentence after it, `0005:1581-1582`: "The same choice seen again is a no-op on an applied row". A held match kept is defined there as "the same choice seen again" (`0005:1569-1570`). The brief's criterion 1 has the same gap, since it copies `v1.md:934-943` without the qualification at `:948-952`. **Fix:** a short clause, for example "on a row not yet applied, the row must still be `approved` with that match".
- [ ] `0005:1576-1578` does not meet criterion 1 as written, and the brief looks like the one that is wrong. The brief says "an edit of any of them (also one that keeps its `autobook-id`)" refuses the file. The patch refuses only an edit that keeps the `autobook-id`, or one that leaves no entry of the identity. **Case that differs:** two identical hand-written entries are shown (`count` 2), and the user edits one. Its content hash changes (`0005:1463-1467`), so the held identity resolves to the other entry alone, unedited. The brief's wording refuses this file; the patch's list does not. `v1.md:952-960` requires one to `count` entries of that identity, each with the held fingerprint, so it accepts the file, as the patch does. I would keep the patch's wording. Sign-off should accept the departure knowingly instead of recording criterion 1 as met to the letter.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: .oss-scanner/threat_model.md docs/design/proposals/draft/0005-beancount-ledger.md)
- [ ] **The batch sentence in the same §10.3 paragraph also contradicts a held match, and no criterion covers it.** `0005:1742-1757` says "**The batch is exactly the rows marked `a` in this file** … plus every **chosen match** (§8.2) marked `m` in it", and that `apply --from FILE` validates a choice from the same file. A held match's file carries neither `a` nor `m`, and may omit the row. `v1.md:1051-1054` still decodes it as `match` and approves it again, and C32 (`v1.md:2207`) says "`apply` queues it while the copy exists". Read as written, `apply --from` leaves the row out of the batch, for instance after the user has removed the copy. Criterion 2 excepts only the withdrawal rule, whose first clause (`0005:1758-1760`, "omits or no longer marks `a`") also catches this row. `0005:1765-1766`, "A stored approval is never a substitute for the file being applied", is in the same place. Revise criterion 2 to say whether a held match the file keeps (unchanged or omitted) is in the batch, and to cover the batch sentence and both withdrawal clauses.
- [ ] **Criterion 1 loses a refusal case, so it would loosen the rule beyond the issue.** It refuses "a further copy, an edit or a deletion that leaves no entry of it". Editing one of the two copies while keeping its `autobook-id` leaves entries of that identity, no more than the review showed, so the criterion's wording does not refuse it. `v1.md:957-959` refuses it: "… or an entry of it with another fingerprint refuses the file". The issue says "A further copy, or an edit, refuses the file as today", and C136 (`v1.md:2303`) is the case of an edit under an unchanged `autobook-id`. Require that every entry of the held identity still has the review fingerprint the review showed, and refuse otherwise. The Notes' definition of "identical" does not put that condition into the required text.
- [ ] **The §18.1 diagnosis is wrong, and criterion 3 misses the sentences that actually contradict at `decide`.** The brief says `0005:3630-3632` speaks of a second entry "without saying when". The same sentence starts at `0005:3627-3629` with "validated as §8.2 says, at apply, in the read-back and in recovery". The conflict is what follows:
- [ ] **Criterion 1's first bullet drops the "row still holds it" condition.** "The file saved unchanged, or without the row, keeps the match" is unconditional. `v1.md:941-944` and `:1060-1064` refuse the file (exit 5) where a later decision has changed the row (C205). That condition appears only under *Notes for Do* ("The exception never makes a new choice…"), not among the things criterion 1 says the text must state. The lead-in "that an `approved` row already holds" can be read as describing the row at review time. Add it to criterion 1's bullets so a reviewer can check for it.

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C5 Causal adequacy — Reconcile §8.2's one-line-per-entry rule with R2's shared line and distinguish that display rule from the identity-scoped count — otherwise the case where a different identity shares the fingerprint can lose its held approval (`docs/design/proposals/draft/0005-beancount-ledger.md:1538`, `docs/design/proposals/draft/0005-beancount-ledger.md:1567`, `docs/design/specs/review-file/v1.md:422`, `docs/design/specs/review-file/v1.md:2327`).; `0005:1570-1572` refuses a retry that the specification accepts. The new text says without qualification that "the row must still be `approved` with that match when `decide` reads the file", and otherwise the file "is refused (exit 5)". **Failing case:** a review holds a match. The user removes the copy, and `apply --from` that file accepts the match (the outcome `0005:1775-1777` promises), so the row is now `applied`. The same file is handed to `decide` or `apply` again. By the new sentence it exits 5, because the row is not `approved`. By `v1.md:832` (`applied`, `match`, Same `yes`: no-op, a retry) and `v1.md:948-952` (G2 "judges only an outcome that records") it is accepted and nothing changes. `v1.md` C14 and C206 show the same retry for a marked match. The patch also disagrees with the sentence after it, `0005:1581-1582`: "The same choice seen again is a no-op on an applied row". A held match kept is defined there as "the same choice seen again" (`0005:1569-1570`). The brief's criterion 1 has the same gap, since it copies `v1.md:934-943` without the qualification at `:948-952`. **Fix:** a short clause, for example "on a row not yet applied, the row must still be `approved` with that match".. Deferred, not addressed here: 7 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-24

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 4 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
