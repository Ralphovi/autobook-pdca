# Result — issue 317 / propose-again-with-typed-account

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: When the user types another account over a proposed one and `decide` cannot approve that yet, the next `autobook propose` proposes the row with the typed account, after the same checks as any proposal. The next review shows that account together with everything known that could make it a second booking, and `a` approves it unchanged. Today every review shows the old proposal again.
- Success criterion: The test module runs `autobook propose`, `review-file` and `decide` (through `cli.main`) on synthetic statements, a synthetic ledger, rules file and configuration under `tmp_path`, and reads staging with plain SQL. A and B are EUR sources. M is an account that a case configures as it needs: as a source, or not at all, where its currency is unknown. Rule R books line X of A to `Expenses:Food`. A **kept edit** is a `pending` row whose `human_correction` holds a `saved` destination. *Falsifiability* says how a test makes one.
  1. **Proposed again.** B is typed over on X and the edit is kept. After the next `propose`, X is `pending` and `create` with `proposed_account` = B and a higher `revision`; `method`, `rule_id` and `human_correction` are unchanged. `review-file` shows B with `?` and no `rule` comment. `a` on it, unedited, gives `approved` with `approved_account` = B.
  2. **An older review.** The review written before that `propose` exits 3 in `decide`, and nothing is recorded.
  3. **The correction is kept, and counted once.** From the first `decide` through the approval in 1, `rule_corrections` holds 1 for R. After the approval `human_correction` still holds `proposed` = `Expenses:Food` and `saved` = B, `Store.rule_corrected(R)` still returns the row, and `decide.corrected_rows` returns it with destination B.
  4. **Stable.** Another `propose` with nothing changed changes no column of any proposal (`ts` aside), no reservation and no count. The same holds for X after R gets another target, and after R is removed.
  5. **Transfers.**
     - B's matching line Y, which a rule books to an expense account, is staged: X is `create` with a reservation in `transfers_pending`, and Y is `queue` with "pending transfer".
     - The ledger holds an entry whose `autobook-id` is the proposal ID of an `applied` row of B, which moves A and B at another amount than X's: X is `queue` with "transfer amounts disagree", and B is still its `proposed_account`.
     - M is typed over instead of B while it is a source with EUR only, and the edit is kept. M then becomes a source with EUR and GBP, and `propose` runs: X is `queue` with "possible FX leg", never `out_of_scope`, and holds no reservation. M is still proposed. (With both currencies from the start, `decide` refuses the file with exit 5 and keeps no edit: `src/autobook/pipeline/review_parser.py:918`.)
  6. **An entry that fits X in A** (*Open questions*, 3).
     - It also moves B: X is `match_existing` with that entry, and `human_correction` stays. After the entry is deleted from the ledger, the next `propose` proposes B again. `method` and `rule_id` are NULL from the match on, and the count stays 1: a guard that pins the known limit.
     - It moves an expense account and not B: X is `queue` with "the ledger already holds an entry of this amount that does not move the typed account", with B proposed and `matched_entry`, `match_source` and `match_held` NULL. This also holds where X was matched to that entry before B was typed over. Another line of A that fits the entry is matched to it in the same run, whichever line comes first.
     - From there, the expense account of that entry is typed over B. Where that edit is **kept**, the next `propose` matches X to the entry. Where `a` approves it at once (the review holds no `shown`), X is an approved create: a guard that pins the known limit.
     - Two entries fit: "ambiguous match", with B proposed.
  7. **How the edit ends or changes,** each starting from X proposed with B:
     - `Expenses:Food` typed back, in a review that holds `shown` for X: X is `pending`, `human_correction` holds no `saved`, and the next `propose` classifies X like any row (after R got another target: the new target) and sets the column to NULL. In a review without `shown`, X is `approved` with `Expenses:Food`, `human_correction` holds no `saved`, and neither `corrected_rows` nor the numbers of a stale R count the row. Neither counts a correction.
     - **An edit typed back is over.** After either of the two above, X is marked `s`, and in another test `x`, with nothing typed over, before any `propose`: `human_correction` holds no `saved`, `rule_staleness.corrected` for R does not list the row, and the count is unchanged. The row stays `skipped` or `rejected`: a `?` after it is a no-op, as the specification has it, and changes nothing in the record.
     - After the approval of `Expenses:Food`, **the same review is saved again** with nothing between (one test each):
       - with `?`: X is `pending` with the edit to B kept, and the next `propose` changes nothing (`?` takes back the approval, and with it the typing back);
       - with `a` and B unedited: `approved` with B, `proposed` = `Expenses:Food`, `saved` = B, and `corrected_rows` returns it. The count stays 1;
       - with C typed over and `a`: `proposed` = `Expenses:Food`, not B, and `saved` = C. The count is 2.
     - Another account C typed over: `human_correction` holds `proposed` = `Expenses:Food` and `saved` = C. Where that edit is kept too, the next `propose` proposes C. The count for R is then 2.
     - `a`, and then the same review with `?`: X is `pending` again with the edit to B still kept, the count is unchanged, and the next `propose` changes nothing. With C typed over and approved first, `?` brings back the edit to B, and the count stays 2.
     - `s`, and in another test `x`, on a row whose edit has **not** been typed back: the edit and the count are unchanged, also where the row has not been proposed again yet and still shows `Expenses:Food`.
     - A `kind: trade` rule is added that matches X: X is a trade line as on the base, and `human_correction` is NULL. After that rule is removed again, the next `propose` gives R's target, not B, and the count stays 1: a guard that pins the known limit.
  8. **An account that can no longer be booked.** B is closed before X's date: X is `queue` with the engine's `account-not-open`, and B is still shown. After B is open again, X is `create`.
  9. **A split the user wrote,** one part to B: the next `propose` stores those parts in `proposed_splits` with `create_split`. `review-file` shows `(split)` with the posting lines, and `a` on it, unedited, approves the same parts. **Compared by net movement:** for a split of +4.00 and −4.00 to B and 10.00 to `Expenses:Fun`, the entry that moves A and `Expenses:Fun` is the match (`match_existing`). An entry that moves A and `Expenses:Fees` is not.
  10. **Nothing was proposed before** (`(none)`), and B is typed over: as in 1, with `proposed` = `null` in `human_correction`, and no rule is counted.
  11. **An edit on a matched row.** X is matched as in 6, first point, with the edit to B on record. Each of these leaves B on record, and once the entry is deleted, the next `propose` proposes B:
     - C is typed over the shown `(none)` and approved, and then the same review is saved with `?`.
     - The match is confirmed, and then the review is saved with `?`. No review shows a match before #299, so the test records the confirm through `decide.record`, as `_record` in `tests/test_decide.py:313` does.
     - `s` leaves `saved` = B. (The row stays `skipped`; the test ends there.)
  12. **The disclosure rule, as a matrix.** X has a kept edit, and one parametrised test crosses every *transfer fact* with every *cover*. The expected texts are literals in the test, never read from a run:

      | Transfer fact | Its text, under every cover |
      |---|---|
      | none | no text |
      | an approved row of B leads to A and reserves X's line | "pending transfer" |
      | a line of B is approved to an expense account, and X would book it again | "pending transfer" |
      | a pending row of B leads to A, and B comes first in the configuration | "pending transfer" |
      | two pending rows of B lead to A | "ambiguous transfer" |
      | the other side is booked at another amount (case 5) | "transfer amounts disagree" |

      | Cover | Its text, under every transfer fact |
      |---|---|
      | nothing | no text |
      | one entry that fits and does not move B | "the ledger already holds an entry of this amount that does not move the typed account" |
      | two entries that fit, neither of which moves B | "ambiguous match" |
      | A no longer configured | "the source account is not configured" |
      | A no longer configured, with that one entry, or with those two | the text for A, then the text for the entry or entries |
      | A no longer configured, with the one entry that moves B | the text for A, then "the ledger already holds an entry of this amount that moves the typed account" |
      | the gate holds the typed destination: 6.00 to B and 4.00 to M, which is no source here | "destination currency unknown" |
      | the same, with one entry that does not move B | the text of the gate, then the text for the entry |

      - **In each cell** `queue_reason` is exactly the cover's text and then the transfer fact's, joined by `"; "`. It is NULL, and X a create, only under "nothing" with "none". `review-file` shows the reason. A second `propose` changes nothing. Then `a` on the unedited row exits 0 **and leaves X `approved`**, with `approved_account` = B, or with the typed parts in `approved_splits`. Exit 0 alone proves nothing: `decide` also exits 0 where it leaves a row `pending`.
      - The entries that fit move A and an expense account. With the split, the line of B approved to an expense account is of 6.00, B's part. All other lines of B are as with one account.
      - Left out of the matrix: a **pending** row of B, or two, together with the entry that moves the typed account. That entry is matched to a row of B, so the transfer fact itself changes. For the one pending row the reason names the entry and no transfer.
      - The two that sign-off reproduced are also tests of their own: an unrelated entry no longer hides "pending transfer"; and A no longer configured, with the one entry that is exactly the booking typed, says "the ledger already holds an entry of this amount that moves the typed account".
  13. **The entry an earlier line has taken** (*Open questions*, 5). Another line of A, dated before X and of the same amount, is matched to the one entry that moves A and B. X is `queue` with "an entry of this amount that moves the typed account is matched to another line", and B is proposed. X still reserves its other side: B's own line Y stays `queue` with "pending transfer". `a` on X approves it. Once that match is confirmed (recorded as in 11), the next `propose` gives `create` and no reason.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: That `propose` proposes a row that has a kept edit with that edit, and says in its queue reason what is known against it; that `decide` keeps the record of what the classifier had proposed; what `review-file` shows of such a row; and the documents below. / out of scope: **what a row without a kept edit is told**, also where the base hides a reason there (`test_a_reservation_does_not_change_why_the_search_queued_a_line` in `tests/test_propose_correlate.py` pins it); refusing `a` anywhere it is accepted today; showing candidate lines and recording `shown` (#299); the trade screens (#127); any change to the gate's own verdicts (#128); returning `skipped` rows to review (#279); `x` (#303); the writer, and what `undo` leaves on a row (#38); any schema change; any change to `correlator.py`, the reader or the rules engine; any edit to 0005 or to the review-file specification.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: new-feature
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (235 of 235 failed), green with it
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

Issue #317 carries a saved account or split into the next Autobook review and discloses known duplicate-booking risks before approval.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The retry is observable through the next review, stale-file refusal, a single counted correction, and an approval that saves the typed destination (`docs/design/proposals/draft/0005-beancount-ledger.md:1244`, `tests/test_propose_typed_over.py:306`). |
| C2 Reproduction (red pre-fix) | PASS | All 235 cases failed on the supplied base with the new test file retained. The first CLI case got `Expenses:Food` back where the user had saved `Assets:Savings` (`tests/test_propose_typed_over.py:317`). |
| C3 Change | PASS | The saved destination goes through the proposal and review path with its original rule attribution, and changes to the proposed destination or warning invalidate older reviews (`src/autobook/pipeline/disposition.py:678`, `src/autobook/staging.py:1427`, `tests/test_propose_typed_over.py:326`). |
| C4 Verification (red→green) | PASS | The focused CLI suite went from 235 failed to 235 passed independently. The frozen gate also ran the full nox suite and collected 4,408 tests in the test-environment image (`tests/test_propose_typed_over.py:1602`, `gate-logs/C4-verify.log:7841`, `gate-logs/C4-ci.log:140`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN | Decide whether confirming another line’s match settles the entry immediately or only after apply. Both cases reproduced: confirmation clears the manual entry’s warning, while an equal-amount entry with an `autobook-id` still yields “transfer amounts disagree,” despite the brief treating confirmed entries as settled (`tests/test_propose_typed_over.py:2197`, `tests/test_propose_typed_over.py:2114`). |
| T1 Structure | PASS | Proposal calculation still takes ledger facts through the existing contract and staging owns the revision and reservation writes, preserving the ledger-package boundary (`src/autobook/pipeline/disposition.py:1506`, `src/autobook/staging.py:1425`, `src/autobook/staging.py:1454`). |
| T2 Shape | PASS | The threat model covers the new approval risk and staging boundary. The edited path keeps integer posting amounts and emits fixed warning text without memo or account data (`.oss-scanner/threat_model.md:612`, `.oss-scanner/threat_model.md:630`, `src/autobook/pipeline/disposition.py:727`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | FAIL | Each held edit rewrites the real reservation table while calculating a warning. A 500-row SQLite exercise grew from 2 replacements and 1,000 inserts with no holds to 202 replacements and 81,000 inserts with 100 held edits, all within the proposal transaction (`src/autobook/pipeline/disposition.py:1270`, `src/autobook/pipeline/disposition.py:1413`, `src/autobook/staging.py:1458`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The substantive gate runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Sign off on letting a typed destination override an otherwise unique source-account match. That changes a hard matching rule and leaves a duplicate-booking risk if the user approves before the candidate review and apply safeguards land (`docs/design/proposals/draft/0005-beancount-ledger.md:1455`, `tests/test_propose_typed_over.py:479`, `.oss-scanner/threat_model.md:633`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the rendered warnings give a reviewer enough context to approve the correct transaction before candidate details are available. The CLI matrix verified the full warning, repeat stability, and the saved approval (`tests/test_propose_typed_over.py:1620`, `tests/test_propose_typed_over.py:1636`). |

**Evidence.** The red leg used an export of the disposable target’s base and the supplied test file. The green leg ran against the patched target. The local broader suite recorded 4,275 passes, one Fava skip, and 118 Paperless socket permission failures, including fixture setup. Local nox docs and spelling passed. The pinned Ruff install was unavailable offline and Docker socket access was denied. The frozen runs show the pinned checks, the 4,396-test pass with 15 deselected, and image collection (`gate-logs/C4-ci.log:12`, `gate-logs/C4-ci.log:140`, `gate-logs/C4-testenv-collect.log:10`). The earlier round-4 patch is outside this review bundle. The #299 confirmation cases exercised `decide.record` because that review UI is pending (`tests/test_propose_typed_over.py:143`).

**Prior art.** The brief records the merged and closed/rejected review by affected path. I cross-checked the actual changed-file lists for the review renderer, decision capture, rule staleness and the stack. The closed-unmerged search surfaced no candidate. Confirm the closed/rejected path history at T5 sign-off, since the supplied snapshot has only one commit and the search did not expose a closed-file history. [#213](https://github.com/Ralphovi/autobook/pull/213), [#225](https://github.com/Ralphovi/autobook/pull/225), [#251](https://github.com/Ralphovi/autobook/pull/251), [#324](https://github.com/Ralphovi/autobook/pull/324), [#325](https://github.com/Ralphovi/autobook/pull/325), [#327](https://github.com/Ralphovi/autobook/pull/327), [#329](https://github.com/Ralphovi/autobook/pull/329).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 317, propose-again-with-typed-account

**Result: attempted to refute the evidence, the fix and the verdict; could not.** No
finding needs a human or another build round. Everything below ran on scratch copies of
`$PDCA_TARGET` with Python 3.14, beancount 3.2.3 and scikit-learn 1.10.0. The target was
only read.

## The evidence

- **Red to green reproduces.** On the pre-fix source all 235 tests of
  `tests/test_propose_typed_over.py` fail. With the patch all 235 pass. This agrees with
  `gate-logs/C4-verify.log`. The tests call `cli.main` and read staging with SQL, so they
  use the production path. Decisions that no review can show before #299 go through
  `decide.record` (`tests/test_propose_typed_over.py:173`), as the brief allows.
- **The red leg alone proves less than "235 of 235" suggests, but the gap is closed.** Many
  tests already fail at their first `propose`, so a full revert does not show that
  `decide.py` is tested. I reverted only that file: 40 tests fail. I also applied 31
  one-line mutations to `disposition.py`, `decide.py`, `staging.py` and `review_file.py`.
  The tests caught 30. The other one, in `_search`
  (`src/autobook/pipeline/disposition.py:825`), changes no behaviour: it only adds a
  condition that is always true there, because a matched line never has an amount of zero.
- **One small inaccuracy in the brief, no defect.** It says the cases fail "on assertions".
  In 18 of the 235 the red is a `TypeError` in the test body, for example
  `"saved" not in None` at `tests/test_propose_typed_over.py:846`. The cause is still the
  missing behaviour: the base leaves no record there.
- **Not checked:** the claim that the new cases are also red on round 4's code. That patch
  is not among my inputs. The mutations show that the new branches are tested, not what
  round 4 did.

## The fix

- **"No fact hides another" (`src/autobook/pipeline/disposition.py:1251`, `:1353`,
  `:1395`).** 6,600 random worlds: three sources in random order, approved, applied and
  pending counterparts, single accounts and splits. Adding an unrelated entry, or taking A
  out of the configuration, never removed a transfer fact. A second `propose` never changed
  anything. Switching the telling off changed no other row and no reservation.
- **A missing "pending transfer".** 5,924 more worlds against a separate check: an approved
  row that books X's line, or whose line X would book, must be named. It always was, also
  beside one or two entries, an unconfigured source and a closed account. (76 further cases
  were invalid: my own setup made a ledger that does not load.)
- **The entries told of (`src/autobook/pipeline/disposition.py:890`).** 2,000 worlds with up
  to four lines of one amount, several of them edited, and up to three entries. The reason
  was exactly what the brief's table gives, and no entry was matched twice or to an edit it
  does not move.
- **The record in `decide` (`src/autobook/pipeline/decide.py:423`, `:439`, `:705`).** 2,000
  random sequences of `a`, `s`, `x` and `?` on one review, with and without `shown`, with
  accounts typed over and typed back. `proposed`, `saved`, the count and `corrected_rows`
  were right after each step, and so was the next proposal. A proposed split that is edited
  in place and typed back also ends the edit.
- **Run time.** Each row that is told runs the pairing again
  (`src/autobook/pipeline/disposition.py:1270`). With 1,000 rows and 200 kept edits,
  `propose` takes about 1.0 s instead of 0.1 s, and the time grows linearly with the number
  of edits. No defect.

## The verdict

- **No unwarranted claim found in `check-gates.json`.** `T4-contribution` is deferred, not
  passed: `pr-description.md` does not exist yet. The known limits, and the gap to 0005
  §8.2 that #323 closes, still have to be put in the PR body.
- **Looked at and not raised, because the base does the same:** X stays a plain `create`
  where B's own line is already matched to an entry written by hand against another account.
  The pairing leaves out matched rows (`src/autobook/pipeline/correlator.py`, unchanged by
  this patch), and the brief limits the transfer facts to what the pairing and the screen
  say.
- The brief itself asks for the human's decision at sign-off on when `match_existing` is
  taken (*Impact & compatibility*). I found nothing that adds to that question.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches:** the saved review file (a typed account or split, stored in `human_correction` and now read back by `propose`); OFX lines (their amount, date and memo decide which entry or transfer a row is compared with); and entries saved by the ledger's other writers.

**Result: no security finding, and nothing for a human to adjudicate.** The main harm here needs no attacker: a payment booked twice because a reason was hidden (High on the threat model's scale). I tried to produce that and could not, beyond the limits the brief already accepts.

## What was checked

Citations are to `$PDCA_TARGET`. The probes ran on a copy of the target with synthetic data, in an environment built in this sandbox. The bundle's own 235 tests pass there too.

- **Booking without approval, or something other than what was approved: no finding.** `src/autobook/pipeline/decide.py:439` (`_carried`) replaces only `human_correction`. It never touches `status`, `approved_account` or `approved_splits`. A kept edit is re-proposed as `pending`, and `src/autobook/pipeline/review_file.py:791` drops `method` for it, so `may_premark` (`:297`) cannot write it `a`. A changed proposal raises `revision` (`src/autobook/staging.py:1399`), so an older review cannot approve it.
- **Second booking through a hidden reason: no finding.** The paths are `src/autobook/pipeline/disposition.py:890` (`_entries_told`) and `_transfer_reasons`. I ran 300 random worlds with X typed over to B. They varied the configuration order, 0 to 2 entries moving B or an expense account, 0 to 3 lines of B (some approved), and competing lines of A.
  - X was never a create without a reason while a fitting entry lay within five days.
  - Where no other transfer line of A competed, an approved or pending row of B leading to A was always named.
  - A second `propose` never changed anything.
  - With both sides typed over to each other, one is a create with a reservation and the other is "pending transfer".
  - Limit: the random worlds had one currency and no splits, held legs or unconfigured source. For those I rely on the bundle's matrix (`tests/test_propose_typed_over.py:1602`).
- **Memo text or accounts reaching a reason, a log or a model: no finding.** The new reasons are fixed texts or engine codes. With a marked memo and a closed typed account, `propose` printed neither. `ProposalColumns.human_correction` is kept out of `repr` (`src/autobook/staging.py:430`). Nothing new crosses the model adapter.
- **Malformed `human_correction`: no finding.** Six malformed or unusual records (such as `saved` as null, a number, an empty list, or a split part without an amount) all left `propose` at exit 0. None without a usable `saved` account was treated as an edit (`src/autobook/staging.py:593`, `load_saved`).
- **Money: no finding.** Typed amounts stay integer cents, and entry amounts are compared as `Decimal`. No float was added.
- **Resource use: no finding.** `src/autobook/pipeline/disposition.py:1395` (`_if_let_in`) runs the pairing again for each queued edit. With 5,000 pending rows, 20 such edits took 0.77 s against 0.45 s with none. The worst case tried, 400 edits on an unconfigured source with all lines on one day, took 13 s. Only the user can create edits, one row at a time, so a statement file cannot trigger this.
- **Tests of the harmful case: adequate.** The bundle covers the double-booking cases, not only the friendly path, and asserts that `a` leaves the row `approved`, not just exit 0. C4-verify shows 235 of 235 red without the fix.

## Not raised

These are accepted in the brief and stated in the patch's threat-model text: the queue reason is the only warning before `a` until #299 and #38; a typed account refuses a single fitting entry that does not move it; and a row without a kept edit is told less.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C5 Causal adequacy — Decide whether confirming another line’s match settles the entry immediately or only after apply. Both cases reproduced: confirmation clears the manual entry’s warning, while an equal-amount entry with an `autobook-id` still yields “transfer amounts disagree,” despite the brief treating confirmed entries as settled (`tests/test_propose_typed_over.py:2197`, `tests/test_propose_typed_over.py:2114`).
- [x] T5 Judgment — Sign off on letting a typed destination override an otherwise unique source-account match. That changes a hard matching rule and leaves a duplicate-booking risk if the user approves before the candidate review and apply safeguards land (`docs/design/proposals/draft/0005-beancount-ledger.md:1455`, `tests/test_propose_typed_over.py:479`, `.oss-scanner/threat_model.md:633`).
- [x] Validation — fitness-to-purpose — Decide whether the rendered warnings give a reviewer enough context to approve the correct transaction before candidate details are available. The CLI matrix verified the full warning, repeat stability, and the saved approval (`tests/test_propose_typed_over.py:1620`, `tests/test_propose_typed_over.py:1636`).
- [x] **The case 12 matrix takes its expected value from the code under test.** The transfer part each cell must show is defined as "the reason that the same books give under the cover 'nothing'". If the code gives a wrong or empty reason there, every cell of that row passes with it. This is the matrix that is meant to end four rounds of missed combinations. *Revise:* pin the literal text for each of the six transfer facts (for example "pending transfer", "ambiguous transfer", "transfer amounts disagree", and no part for "none"), and assert it in the "nothing" column too.
- [x] **"`a` on the unedited row exits 0" does not show that the row was approved.** `decide` also exits 0 when it leaves the row `pending`: the outcomes `queued`, `typed_over` and `left_out` refuse no file (`src/autobook/pipeline/decide.py:299`, `:442`, `:444`, `:610`). A row that can never be approved, which is the defect of this issue, would pass every cell. *Revise:* require `status = approved` with the typed destination in each cell of case 12.
- [x] **Case 5, third point, cannot be set up as written.** It types M, "a source with EUR and GBP", over an EUR row. The gate gives that leg `TWO_CURRENCIES`, so `fx_gate.excludes` is true and the parser refuses the whole file (`src/autobook/pipeline/review_parser.py:918-919`). Proposal 0005 §7 says the same (`:1269`, such an account "aborts the parse"). No edit is kept, and neither recipe under *Falsifiability* gets round this, since both go through `decide`. *Revise:* state the real sequence, for example M is configured with EUR only when the edit is typed and gains GBP before the next `propose`. Otherwise Do may write the state with SQL and test something no user can reach.
- [x] **The cover "two entries that fit" does not say whether either entry moves the typed account.** If one does, it can also match B's own line Y, which changes the transfer fact. The brief excludes exactly that effect, but only for "the entry that moves the typed account". Do has to guess, and a wrong guess looks like a product failure. *Revise:* say that neither entry moves B, or extend the exclusion to this cover.
- [x] **The design breaks its own invariant (1) for a matched edit.** The invariant says that "the rule that did" propose stays on record. A match writes `method` and `rule_id` as NULL (`_results` in `disposition.py`, then `Store.classify_row`). Step 3 of the design then does not write those columns when the entry goes away and B is proposed again, so the rule is lost for good. `Store.rule_corrected` selects on `method = 'rule' AND rule_id = ?` (`src/autobook/staging.py:1155`), so the rule is re-accepted on numbers that miss this correction. `src/autobook/pipeline/rule_staleness.py:30` promises the opposite: "A correction is never taken in without being measured". The brief lists this only as a known limit, and case 6 (first point) does not test `rule_id` after the entry is deleted. *Decide:* keep the rule beside the edit (for example inside `human_correction`), or narrow the invariant and correct that docstring.
- [x] **A trade rule erases the user's edit permanently, and the limits do not say so.** Invariant (1) says a typed account is "never replaced by the classifier's without the user". Case 7's last point sets `human_correction` to NULL as soon as a `kind: trade` rule matches. If the rule was too broad and is removed, the typed account and the record of what was proposed are both gone. Open question 2 settles that a trade rule ends the edit, not that its record is destroyed. *Revise:* add the exception to the invariant and the loss to *Known limits*, or keep the record while the row is a trade line, and test the rule's removal.
- [x] **This is more than one logical fix.** The issue asks for the row to be proposed with the typed account, through "the same searches as any proposal". The brief adds two separable changes:
- [x] **#323 is a prerequisite in substance but is not declared.** Proposal 0005 §8.2 (`:1455`) says "**Unambiguous** → nothing is created", with no exception. The brief contradicts that, puts any edit to 0005 out of scope, and says "#323 adds it". #323 is in neither `Depends on` nor the *Ordering note*. If this lands first, `main` holds code that breaks its merged design on a double-booking rule. *Revise:* declare the order, or state in the brief that the gap is accepted.
- [x] C1 Spec — Confirm the affected-path search in merged and closed/rejected work before sign-off. The brief records searches for all four production paths, while the supplied single-commit target has no remote or history of closed work and the brief does not name the changed test and documentation paths (`brief.md:65`, `docs/design/specs/review-file/v1.md:661`).
- [x] T5 Judgment — Sign off on the hard-rule exception for an otherwise unique match. I confirmed that a queued edit with a conflicting ledger entry can still be approved with `a`. The user relies on the queue warning until #299, and #323 tracks the specification amendment (`brief.md:116`, `brief.md:130`, `.oss-scanner/threat_model.md:633`).
- [x] **Low at most (the scale has no entry for it): a kept edit whose account has an unknown currency cannot be approved or changed once one entry fits the line.** `src/autobook/pipeline/disposition.py:739`, with `:343` and `:607`; the refusal is at `src/autobook/pipeline/review_parser.py:959`.
- [x] **The design loses the user's edit, and the classifier's proposal, when the same review is decided twice.** Case 7 (first bullet) sets `human_correction` to NULL when `Expenses:Food` is typed back over a row proposed with B. The row's `proposed_account` is still B, and nothing then records that B was the user's or that the classifier proposed Food. A decision does not raise `revision` (only `reject_unverified` does, `src/autobook/pipeline/decide.py:452`), so the same review can be saved again. The brief does not say what happens next:
- [x] **Two rules for `human_correction` contradict each other where a match is involved.** *In `decide`* says a withdrawal keeps the edit of a row proposed with one, and also "A match the user confirms or chooses still clears the column, as today". Confirm followed by `?` therefore loses the edit, although case 6 keeps it "in case the entry goes away again". There is a second path: *Known limits* says a matched row has its proposal columns cleared. If C is typed over that matched row and then withdrawn, `human_correction` holds only Food and C, and B is stored nowhere. Both end with the classifier replacing a typed account, which the *Invariant* forbids. No criterion covers either path.
- [x] **The stated way out of case 6, second point, can cause the double booking it is meant to avoid.** The brief says "The way to the match is to type the account that the entry uses." That works only if the new edit is kept for another `propose`. `decide` keeps an edit only where the review holds `shown` and the searches change (`src/autobook/pipeline/review_parser.py:886-892`). The brief itself says `review-file` records no `shown` before #299. Until then, typing the entry's account with `a` is approved at once as a `create`, beside the entry already in the ledger. After #299, an edit between two accounts that are not the user's own still "changes no search, and `a` is recorded as usual" (`docs/design/specs/review-file/v1.md`, R3). Open question 3 warns only about `a` on the typed account, not about this. The brief should correct the claim, test the sequence, and put this risk to the human in question 3.
- [x] **The criterion depends on a base that does not exist yet.** `dependency-state.json` gives #320 as `PLANNED`. At `57a9443`, `disposition_rows` only raises `NotImplementedError` (`src/autobook/pipeline/disposition.py`). Cases 4 to 6 and 8, the "match again without those rows" loop, and the red reasons given for 1, 2, 5, 6, 8, 9 and 10 describe that unbuilt step, so Plan cannot have seen them fail there. Its two reported runs were on `57a9443`. One quoted text is already unmatched: case 5 expects "account has more than one currency", while the correlator has only "the source account has more than one currency" (`src/autobook/pipeline/correlator.py:52`), which describes the line's own source, not the typed destination M. The "Do first checks" stop is a good guard, but the brief should be checked again against #320's accepted patch before Do starts.
- [x] **A second behaviour change sits inside the scope: when a unique match is refused.** The issue asks for the typed destination to go "through the same searches as any proposal". Case 6, second point, instead overrides the source-account search and reruns `match_existing` until no match is dropped, which also changes which entry other lines get. Proposal 0005 §8.2 says "**Unambiguous** → nothing is created", with no exception for a typed account. The brief flags this as a hard-rule change and as open question 3, but still makes it a required criterion while also ruling out any edit to 0005. The human should settle it before Do. If the answer is no, case 6 and the rerun loop come out. If yes, 0005 §8.2 needs a follow-up, because the code would then contradict it.
- [x] C3 Change — Confirm the merge order for #329 before landing #317 — the verified stack already contains the FX-leg gate the patch calls, and main is 13 commits behind that stack (`src/autobook/pipeline/disposition.py:645`).
- [x] T5 Judgment — Confirm that the exception to the unambiguous-match rule also covers an otherwise held FX candidate — the test approves a create beside that entry, so the warning carries the duplicate-booking risk until #299 and #38 (`docs/design/proposals/draft/0005-beancount-ledger.md:1455`, `tests/test_propose_typed_over.py:480`).
- [x] **A kept edit can be booked twice with no warning, when an earlier line takes the entry that moves the typed account.** `src/autobook/pipeline/disposition.py:802` (`continue`) skips such a row without a word.
- [x] C1 Spec — Confirm the merged and closed prior-art search for the affected production paths — brief.md:65 records the path search and names #225 and #251, but the supplied target has one snapshot commit and no remote with which to corroborate it. The retention and approval requirements are testable (docs/design/specs/review-file/v1.md:679).
- [x] T5 Judgment — Sign off on the planned exception to the single-match rule — a same-amount entry that misses the typed destination leaves an approvable queue, so the warning may be all that stands between the user and a second booking until #299 and #38 (tests/test_propose_typed_over.py:408, .oss-scanner/threat_model.md:636).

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
- By / date: Eduard Ralph / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 8 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
