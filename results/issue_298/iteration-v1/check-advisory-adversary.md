# Adversarial review: correlator-booked-transfer-screen (#298)

**Verdict:** the red→green evidence was not refuted, and no input was found where the screen lets through a create that the brief says it must queue. Two findings need action: a stale threat model, and a rule conflict with the `apply-in` draft over the bookmark.

## Findings

- NEEDS-HUMAN [impl] — `.oss-scanner/threat_model.md:399-402` is false after this patch. It still lists "the amount-independent screen of a line against booked entries (§7, #298)" as **Designed only**, and says that until then "a transfer whose first side was booked with another amount is not caught". `:366` ("Built: the search and the transfer pairing") and `:88` (what of `correlator` is built) omit the screen too. The file's own header says "each change that lands code updates this file to describe the code". The T2 gate flagged the missing update as `unverifiable`, and this is the concrete text that is wrong. Fix: move the screen to "Built", with its limits (nothing calls it yet; the hold is found only on entries inside the window; an ID staging does not hold counts as another account's). Leave the apply-time part (#38) as designed only.

- NEEDS-HUMAN [human] — `src/autobook/pipeline/correlator.py:614-619` ignores the searched account's bookmark, which the `apply-in` draft says bounds this screen. `docs/design/specs/apply-in/v1.md`, R6 *Searches and screens*, row "Transfer screen (W35, W42)": an entry on or before the searched account's bookmark "is left out as matched already, unless it is in transit or the reconciled period has changed". Line `:740` adds that the review "MUST build what it shows by the same rules; otherwise apply would queue a row over a set that the next review shows unchanged".
  - **Failing case (run against the patched source):** an A→B entry of +105 EUR is dated 7 March. B has a valid `autobook-reconciled` directive through 9 March with nothing in transit. A B create of +98 EUR on 10 March is queued "transfer amounts disagree", with the entry as a finding. By R6 the set is empty.
  - **Consequence:** this fails closed, so nothing is double-booked. But if #38 follows R6, a create approved over that finding meets an empty set at apply and is queued again, and the next review shows the same finding.
  - **Why a human:** the brief's list of exemptions has no bookmark, and its #217 deferral covers only the lost origin of an entry. The spec is an unstable draft (#301). Decide whether the screen applies the bookmark here (`existing.bookmarks` already carries it), or the difference is deferred to a named issue, or R6 changes.

- `docs/design/architecture/05-building-block-view.md:931-934` says the screen looks for "entries Autobook created from another account's line". The code also counts an entry whose `autobook-id` names no row in staging (`src/autobook/pipeline/correlator.py:612-615`, brief case 6). Once a statement completes and its rows are gone, that includes the account's **own** older entries: a probe with B's own −40 grocery entry, its row removed, queued a later B −12 create. The brief accepts this until #217, but the chapter does not tell the reader. One clause would fix it, in the same edit as the first finding.

- Test gap, not a defect: no test covers an `unverified` row whose entry was created from a line of the **searched** account. The code lets the origin win, so there is no hold, which agrees with brief case 3 and with `apply-in` R5/R6. Swapping the order at `src/autobook/pipeline/correlator.py:614-616`, so that the hold wins, leaves all 48 tests green.

## Attempted and not refuted

- **Red→green.** Re-run here on Python 3.14 with Beancount 3.2: 48 of 48 fail with `src/` reverted, 48 of 48 pass with the patch. Every red is an `AttributeError` in the test body (47 on `screen_windows`, 1 on `validated_claims`), as the brief predicts. That shows only that the names are missing, so the assertions were tested by mutation instead.
- **Tests that pass for the wrong reason.** The tests use the real reader, staging store and pairing pass; only `applied_hash` and the statuses are set by SQL, as the brief allows. Of 12 mutations to the production code, 8 were caught: unknown origin skipped, copy count ignored, hold dropped from the condition, hold by hash, hold by ID, order of source and leg windows, zero movement, and claims of any status. The 4 survivors are the hold/origin order above and three with little bearing on the brief: own-origin entries with a count of 2, a source account outside `own_accounts`, and a claim currency hard-coded to EUR.
- **Hold by hash.** Claims by content hash are compared with `review_fingerprint`. The two cannot differ, because `src/autobook/contracts.py:491` enforces it.
- **Fail-open paths.** A missing window raises. An origin the caller leaves out queues the row. A NULL `applied_hash`, an edited entry and a copied ID all stay visible.
- **Unverified claim beside a validated one.** The hold wins, and a test covers it.
- **Pairing side effects.** The screen takes no store, so it cannot change reservations.

The brief's own open question, a second transfer to an unimported account always being queued, stays with sign-off and is not repeated as a finding.

<!-- pdca:leaf-complete -->
