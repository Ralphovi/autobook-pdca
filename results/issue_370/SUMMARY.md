# Result — issue 370 / the-current-gate-decides-the-offer

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: `review-file` loads the current ledger and configuration, but shows and records the FX-leg gate's result that the last `propose` stored, and takes the offer from it (`src/autobook/pipeline/review_file.py:1403`, legs from `:1142-1185`). After the user changes an `open` directive or a source's currencies, and before the next `propose`, the review is wrong in both directions. Both were reproduced on `main` with an ambiguous row that two ordinary entries fit:
  - **The gate no longer holds the row** (its destination has been given the line's currency): the review still writes the comment `FX gate: … destination currency unknown` and offers `full`, and `decide` accepts `m` on either entry, although nothing is left to confirm.
  - **The gate now holds the row** (its destination no longer names the currency): the review shows no gate result and offers `no_chosen_match`, and an `a` is left out with exit 0.
- Success criterion: Through `autobook propose`, a change of the chart or the configuration, `review-file` and `decide`, with no second `propose` unless a case names one, on synthetic data (case 5 has its own set-up):
  1. A row stored as "destination currency unknown" with two ordinary candidates, whose destination's `open` then names the line's currency: the recorded offer is `no_chosen_match`, there is no `FX gate:` comment, the recorded gate result is empty, and `m` on a candidate is refused with exit 5 and nothing recorded. The line `queued: destination currency unknown; ambiguous match` stays until the next `propose`: it is staging's reason (*Scope*).
  2. A row stored with an empty gate result and two ordinary candidates, whose proposed destination the gate would now hold: the recorded offer is `full`, the `FX gate:` comment and the recorded gate result name the account, currency and result in force, and `m` on a candidate is recorded as the chosen match.
  3. As 2, where the gate would now exclude the destination (an FX leg or two currencies): `a` with the account unchanged is refused with exit 5 and nothing recorded.
  4. Cases 2 and 3 for a proposed split, where the comment names the part's account.
  5. The four parts of case C231 marked `STORED_GATE` in `tests/review_file_cases.py` (`:1035`, `:1037`, `:1044`, `:1046`) are covered by tests and no longer a defect. They are about a row that is matched (`search`) **and** has a proposed account or split. `propose` writes no proposal on a matched row, so these tests set it with SQL, as `test_the_comment_of_an_offered_match_says_what_a_does` does (`tests/test_review_candidates.py:1880-1886`). A test of an unmatched row does not cover them.
  6. Without a change since `propose`, every review is byte for byte what it is today, apart from its IDs. That includes a row with gate legs and no proposed account (a guess into an account that is not imported and whose `open` names GBP only, `STERLING` in `tests/test_fx_gate.py`, which validation discarded): it keeps its `FX gate:` comment and the offer `full`.
  7. The row of case 6 without a proposed account, once the `open` of that account names EUR only: no `FX gate:` comment, an empty recorded gate result, and the offer `no_chosen_match` with two ordinary candidates.
  8. As case 1 with **one** ordinary candidate (`match_held` is set): the recorded offer is `no_chosen_match` and the gate result is empty; `m` and `a` are both refused with exit 5 and nothing recorded; the comment says that an entry may be this line and to run `autobook propose` again, and offers neither `a`, `m` nor a create. The next `propose` makes the row `match_existing` with that entry.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: Which gate result `review-file` uses for the comments, the offer, the marks and the review record of a listed row. / out of scope: the other items of #350; the queue reason in the review, which stays staging's; `unverified` rows (#38); the version gate that will refuse such a review (#46); storing a new gate result (only `propose` writes staging's); what `decide` does when the chart changes after the review; listing `out_of_scope` rows (#375).

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (38 of 333 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: src/autobook/pipeline/disposition.py src/autobook/pipeline
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review issue #370, which makes the current ledger and configuration determine the FX warning, available marks, and saved baseline in `autobook review-file`.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines both directions of FX eligibility change, the unchanged-review guarantee, and the next step when a single candidate has nothing left to confirm. C231 agrees that an unchanged approval into a newly excluded leg must exit 5 (`brief.md:9`, `docs/design/specs/review-file/v1.md:3073`). |
| C2 Reproduction (red pre-fix) | PASS | With the production patch stashed, both stale-offer directions, the single-candidate release, and the matched account and split cases failed against synthetic ledgers (`tests/test_review_candidates.py:2241`, `tests/test_review_candidates.py:2270`, `tests/test_review_candidates.py:2376`, `tests/test_review_candidates.py:2643`). |
| C3 Change | NEEDS-HUMAN | Decide whether issue #370 may change the staging format within schema version 7. After patched `propose` saved a kept edit into a closed EUR account, pre-fix `review-file` refused the row with exit 2. With a closed GBP account it instead showed the new metadata as a held FX leg (`src/autobook/staging.py:123`, `src/autobook/staging.py:592`, `src/autobook/pipeline/disposition.py:822`). |
| C4 Verification (red→green) | PASS | Independent pytest runs yielded 38 failed and 295 passed with the fix stashed, then 333 passed with it restored. Frozen evidence confirms 5,077 CI tests passed and the container collected 5,089 tests (`gate-logs/C4-verify.log:17`, `gate-logs/C4-verify.log:1741`, `gate-logs/C4-ci.log:155`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN | Decide whether to preserve unchanged reviews for legacy kept edits at the cost of missing some live FX changes. On a split staged by the base binary, I closed the previously open part and switched it to GBP. The fresh review saved an empty gate and `no_chosen_match`. Unchanged `a` exited 0 and left the row pending, where case 4 calls for exit 5 (`brief.md:12`, `src/autobook/pipeline/review_file.py:1401`, `src/autobook/pipeline/review_parser.py:954`). |
| T1 Structure | PASS | The offer, warning, and saved result all consume the same evaluated legs. Eligibility remains in the shared pure FX gate and money stays in integer cents through review (`src/autobook/pipeline/review_file.py:1382`, `src/autobook/pipeline/review_file.py:1473`, `src/autobook/pipeline/review_file.py:1108`). |
| T2 Shape | PASS | The threat model explains the review-time baseline and the legacy exception. `decide` still checks the saved postings against its own ledger load before approving a create, and the path-touch gate confirms the model changed (`.oss-scanner/threat_model.md:849`, `src/autobook/pipeline/review_parser.py:944`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The review and staging regression run exercised the real Beancount reader and SQLite. A review still records its baseline inside the staging transaction, and the bundle introduces no external runtime dependency (`src/autobook/cli.py:663`, `src/autobook/pipeline/review_file.py:1546`, `brief.md:27`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate runs its substantive audit at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm prior art by path in merged and closed or rejected work for the additional `disposition.py` and `staging.py` changes. The brief records a search for the renderer, parser, and FX gate, including #338 and #350. The supplied target has only a synthetic base commit and no remote (`brief.md:30`, `src/autobook/pipeline/disposition.py:822`, `src/autobook/staging.py:592`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that the review tells users how to resolve the row when the live FX warning disappears and the only ordinary candidate requires another `propose` before it can be matched (`tests/test_review_candidates.py:2643`). |

The independent run used Python 3.13 with Beancount 3.2.3 and scikit-learn 1.10.0 from the local cache. The four additional FX, review, privacy, and import-boundary test files passed all 489 tests. Ruff format and lint, spelling, docs checks, and `git diff --check` also passed. Local collection found 5,089 tests with the missing test-only Fava module skipped. Docker access was denied locally. The frozen container log records the image build and collection, and the frozen CI log records mypy success and zero licence problems (`gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-ci.log:29`, `gate-logs/C4-ci.log:166`). The patch was restored and checked against `patch.diff`.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 370

**Outcome: I could not refute the fix.** One low-severity question for the human follows. No `[impl]` findings.

- NEEDS-HUMAN [human] — **The stored format of `proposals.fx_gate` changes without a schema version bump (low severity).** `src/autobook/staging.py:591` and `src/autobook/pipeline/disposition.py:831` now store entries marked `"not_open": true` in the list of held legs, and their `result` can be `null`. `PRAGMA user_version` stays at 7, so the guard that refuses a store of an unknown version (`src/autobook/staging.py:806-808`) does not stop an older Autobook from opening it. I ran the pre-fix `review-file` on stores written by the patched `propose`, each with a kept edit into a closed `Assets:Deposit`:
  - `open` names EUR: exit 2, "the staged row … cannot be shown; nothing was recorded". One such row blocks the whole review.
  - `open` names GBP: exit 0, but the marker is read as a held leg. The review shows `FX gate: Assets:Deposit EUR: FX leg` and offers `m`.

  This only matters after a downgrade, or when two checkouts share a store. Decide whether that is supported. If it is, the change needs a version bump or a separate column. The brief's *Scope* is the choice of gate result in `review-file`, so this format change is also an addition the human should knowingly accept.

- **Known gap, already documented and tested; not a new finding.** For a kept edit queued `account-not-open` before the upgrade, an account that closes, or changes currency while closed, before the next `propose` goes unnoticed. An unchanged `a` then exits 0 instead of 5 (`src/autobook/pipeline/review_file.py:1405-1406`, pinned at `tests/test_review_candidates.py:2553-2555`). Cases 3 and 4 of the brief are therefore not met for such rows. Nothing is approved, and the next `propose` ends the state. The old store does not hold the information needed to tell these rows apart, and the round 3 rationale asked for the unchanged review to be kept.

## What I tried

- **Red to green: reproduced** in a fresh environment built in my scratch directory. With the fix, 724 tests pass (the three bundle files plus `test_fx_gate.py` and `test_review_file.py`). With the pre-fix `src`, 38 fail, the same number as `gate-logs/C4-verify.log`. The tests call the real `cli.main` for `propose`, `review-file` and `decide`, not a copy.
- **Case 6 (no change, same review): no difference found.** I ran about 3,700 random set-ups: rules, splits, kept edits and kept splits; accounts open, closed, not yet open or missing; EUR, GBP or no currency; one or two configured currencies; the source configured or not; 0 to 2 entries. Wherever a review lists the row, the pre-fix and patched `review-file` gave the same text (apart from the review ID line), baselines and gate results on the same store. That held both with the new markers and with them removed, as on a store from before the upgrade.
- **Changed chart or configuration, then an unchanged `a`.** I looked for a row left pending (exit 0) although one of its accounts had changed. The 23 hits were all kept edits with an account not open both before and after. I compared the accounts' states in all of them and traced three in full; in those the gate's result for each account was the same before and after, which is the documented exception (`src/autobook/pipeline/review_file.py:1361`).
- **Case 8 variants:** the destination also closed, two rows waiting for one entry, the entry deleted, an FX leg instead of an unknown currency, and the source's `open` losing its currency. Every comment matched what `decide` did. Where I ran `propose` again, it matched the entry as the comment promises; with two rows, one of them took it.
- **Weak tests: none found.** I made 14 single-condition mutations in `_held_now`, `_with_entries`, `_may_be`, `_edited` and the revision rule. The tests caught all 14, including the conditions that round 2 reported as untested.

Not re-run: `nox -s gate` (format, lint, types, docs). I relied on `gate-logs/C4-ci.log` for it.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: **the review file as handed back** (threat model, input 5), indirectly. The patch changes the recorded baseline (`offer`, `gate_results`) that `decide` judges that file against. It also depends on the chart of accounts and the configuration, which are trusted but can change between commands. No memo, document, paperless field or model output reaches a changed line.

**No finding.**

What was checked:

- **Approval of a leg Autobook cannot book (would be Critical).** The baseline now comes from `_held_now` (`src/autobook/pipeline/review_file.py:1361`), no longer from staging. It cannot open an approval. `_gate` recomputes the legs under `decide`'s own load. It leaves an untyped row unapproved where they differ from the baseline, and otherwise refuses every excluded leg (`src/autobook/pipeline/review_parser.py:944-957`). `_checked_create` still refuses an account that is not open.
- **Sweep of that path.** I marked an unchanged `a` in 399 combinations of account state at `propose` and at `review-file`: open, closed or gone; EUR, GBP, no currency or two currencies; single account and split; staged by this version and by an earlier one. 42 were approved, 305 refused with exit 5, and 52 left pending with exit 0. None was approved into a closed, missing, GBP-only or two-currency account. Where an account of unknown currency was approved, the review had recorded a gate leg.
- **Hidden legs of a kept edit.** The exception at `review_file.py:1406-1407`, and its limit on rows staged before #370, can leave a leg out of the review. In the sweep those rows were never approved. The threat model and ch.5 document the limit.
- **Revision no longer raised for `not_open` records** (`src/autobook/staging.py:1573`). An older review stays valid after such a change, but those records hold nothing and `decide` judges the accounts itself. A change of the held legs, or a stored value that cannot be read, still raises the revision.
- **Double-booking beside an existing entry (would be High).** `match_held` still refuses every create, before the gate runs, so an emptied gate result does not free `a` in case 8. The tests cover this with the source configured and not configured.
- **`m` offered more widely.** Where the gate now holds a row, the offer becomes `full`. `m` still needs the user's mark, and the entry checks (identity, fingerprint, one copy, claims) are unchanged.
- **Pre-marking.** `gates.fx_leg` follows the result in force and stays unset where staging holds NULL, so `may_premark` does not treat such a row as passed.
- **Forged rows, privacy and money.** The comment gains no new kind of text: account, currency and a fixed result, as before. Nothing new is logged or sent. Amounts stay integer cents; the placeholder amount `1` for a row without a proposal only makes the gate look at the account and is never stored or shown.
- **Hostile-path tests.** The patch's tests cover the refusals as well as the friendly path: excluded since, closed since, split parts, kept edits and rows from before an upgrade.

Evidence: `tests/test_review_candidates.py`, `test_staging.py`, `test_fx_gate.py` and `test_review_file.py` gave 691 passed in a fresh environment built for this review. The full suite was not re-run; `gate-logs/C4-ci.log` records it as passing. All data was synthetic.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C3 Change — Decide whether issue #370 may change the staging format within schema version 7. After patched `propose` saved a kept edit into a closed EUR account, pre-fix `review-file` refused the row with exit 2. With a closed GBP account it instead showed the new metadata as a held FX leg (`src/autobook/staging.py:123`, `src/autobook/staging.py:592`, `src/autobook/pipeline/disposition.py:822`).
- [x] C5 Causal adequacy — Decide whether to preserve unchanged reviews for legacy kept edits at the cost of missing some live FX changes. On a split staged by the base binary, I closed the previously open part and switched it to GBP. The fresh review saved an empty gate and `no_chosen_match`. Unchanged `a` exited 0 and left the row pending, where case 4 calls for exit 5 (`brief.md:12`, `src/autobook/pipeline/review_file.py:1401`, `src/autobook/pipeline/review_parser.py:954`).
- [x] T5 Judgment — Confirm prior art by path in merged and closed or rejected work for the additional `disposition.py` and `staging.py` changes. The brief records a search for the renderer, parser, and FX gate, including #338 and #350. The supplied target has only a synthetic base commit and no remote (`brief.md:30`, `src/autobook/pipeline/disposition.py:822`, `src/autobook/staging.py:592`).
- [x] Validation — fitness-to-purpose — Confirm that the review tells users how to resolve the row when the live FX warning disappears and the only ordinary candidate requires another `propose` before it can be matched (`tests/test_review_candidates.py:2643`).
- [x] **The stored format of `proposals.fx_gate` changes without a schema version bump (low severity).** `src/autobook/staging.py:591` and `src/autobook/pipeline/disposition.py:831` now store entries marked `"not_open": true` in the list of held legs, and their `result` can be `null`. `PRAGMA user_version` stays at 7, so the guard that refuses a store of an unknown version (`src/autobook/staging.py:806-808`) does not stop an older Autobook from opening it. I ran the pre-fix `review-file` on stores written by the patched `propose`, each with a kept edit into a closed `Assets:Deposit`:
- [x] **The computation the brief points Do to breaks criterion 6 on rows whose destination was discarded.** The brief says `_confirming` "already computes the current result". It computes it from `row.splits` / `row.destination` only (`review_file.py:1340-1344`).
- [x] **Direction 1 with ONE ordinary candidate is not covered, and there the fix leaves neither `a` nor `m`.** Every criterion uses two candidates. With one, `propose` stores `match_held = 1` (probe: "destination currency unknown", `match_held` 1), and `decide` refuses any create on such a row whatever the gate says (`review_parser.py:997-998`).
- [x] **The first defect bullet names a symptom that the scope then keeps.** The defect is that the review "still says 'destination currency unknown'". Scope puts "the queue reason in the review, which stays staging's" out of scope.
- [x] **Criterion 5 cannot be met by the route the criterion prescribes.** The header requires all cases "Through `autobook propose`, a change of the chart or the configuration, `review-file` and `decide`".
- [x] `src/autobook/pipeline/review_file.py:1371`: where the destination's currencies change **and** the account is no longer open on the row's date, the review still shows no gate result, and `a` is left out with exit 0. That is the symptom of the second direction, and criterion 3 asks for exit 5.
- [x] T5 Judgment — Decide whether to retain proposal-time availability per split part or relax byte-for-byte compatibility for already-closed kept parts. Both histories produced the same staged split, reason, FX result and revision, so the review lacks the historical fact needed to satisfy both outcomes. `src/autobook/pipeline/disposition.py:755`, `src/autobook/pipeline/disposition.py:800`, `src/autobook/pipeline/review_file.py:1370`
- [x] **The round-1 defect (exit 0 where case 3 wants exit 5) remains for a row with a kept edit that `propose` queued as `account-not-open`.** `src/autobook/pipeline/review_file.py:1370-1377` leaves out every account that is closed now and has no stored leg. Staging records only the code `account-not-open`, not which account it was about. Two cases reproduced, each with two ordinary candidates:
- [x] **Is the `passed_over` exception wanted?** The brief's invariant is that the comment, the offer and the record are the result in force. `src/autobook/pipeline/review_file.py:1383` leaves out a leg that the gate does hold now, if the last `propose` passed over it. For a kept edit into a closed GBP account the review shows no `FX gate:` comment and offers `no_chosen_match`. An unchanged `a` then exits 0 with "the FX-leg gate's result is not the one the review showed; review it again after `autobook propose`", and following that advice changes nothing while the account stays closed. `tests/test_review_candidates.py:2473` pins this. It is today's behaviour, and case 6 ("byte for byte") asks for it. But it costs a new marker in the stored format and a change to what `propose` writes, while the brief's scope is which result `review-file` uses. The alternative is to judge every proposed account, which gives the comment and exit 5, and to accept that one difference from case 6. That would also remove the cause of the first finding.

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass; passed: C4-ci (./engine/nox.sh gate), C4-verify (./engine/scripts/run-verify.sh), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-31

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 4 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- A kept edit into a closed account of another currency: `a` is skipped with advice to run `propose` again, which doesn't help while the account stays closed. Consider always showing the current gate result and dropping the `not_open` marker (relaxes criterion 6 of #370).
