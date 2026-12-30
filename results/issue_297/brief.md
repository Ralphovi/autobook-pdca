# Brief — correlator-pair-staged-transfers

> Child 1 of the issue-7 split: the pairing pass and its reservations. The design is proposal
> 0005 §7 and AGENTS.md *A transfer is booked once*, already merged. Do reads only this file.

- **Slug:** correlator-pair-staged-transfers
- **Defect / goal:** Goal: a transfer between two of the user's own accounts, with neither side booked yet, yields exactly one proposed booking, whether its two sides arrive in one batch or in two. Today nothing pairs them: `correlate_transfers` is a stub (`src/autobook/pipeline/correlator.py:16`) and nothing writes `transfers_pending`. The pass takes the staged rows with their proposed postings, keeps one side, queues the other with a fixed reason, and holds the reservation for the side it keeps.
- **Success criterion:** A new test module proves the following through `autobook.pipeline.correlator.correlate_transfers`, given its real signature here. Rows are built directly (no classifier), with a staging store under `tmp_path`:
  1. Two pending lines, A −100 EUR and B +100 EUR, within ±5 days, each proposed to the other's account → exactly one is create-eligible: the source listed first. The other is queued "pending transfer", and the kept side holds a reservation for B.
  2. A −105 proposed as +100 to B plus 5 to fees, with B +100 proposed to A → the fee-bearing A side is kept even when B is listed first. With A −100 and B +100, each proposed to the other, both sides represent both: B is kept when B is listed first, A when A is.
  3. A −105 proposed as +105 to B, and B +98 proposed as −98 to A: neither represents both → both queued "transfer amounts disagree".
  4. One line with two possible counterparts → the whole group is queued "ambiguous transfer", also when one of the counterparts is ineligible. The group is the connected component. Tested with two debits A1, A2 and two credits B1, B2 whose dates let A1 pair only with B1, but A2 with both: all four are queued, and none holds a reservation.
  5. Two debits, A→B and B→A, are not a pair. Lines in two currencies are never paired.
  6. Across batches: A's row is pending from an earlier batch and holds a reservation for B. A later B line of that amount and currency in the window, whose own proposal does **not** post into A (so the pairing cannot catch it), is queued "pending transfer". The same number in another currency is not, and neither is a line already resolved as `match_existing`. The result is the same where both rows come in one call, and where the B line has no proposed postings at all.
  7. A row given as ineligible (the FX-gate input) is never kept and holds no reservation, and its same-currency counterpart is queued "counterpart not bookable". So is the counterpart of a line from an account that staging holds admitted statements for but the configuration no longer maps. In both, a counterpart is the other side of a pair, or a line the row would have reserved. The B line is tested once with a proposal into A and once without.
  8. Projection: over a three-account synthetic import of transfers (equal amounts, a fee, a second side already matched) and ordinary lines, the create-eligible rows' postings plus the matched entries move each source account by exactly the sum of its staged lines. Nothing is counted twice.
  9. Reservations are recomputed, not patched. Run the equal-amount pair of case 2 on one store with A listed first: exactly one reservation, held by A's proposal ID for B. Run it again on the same store with B listed first: exactly one, held by B's proposal ID for A, and none for A's. Running the pass twice with nothing changed leaves the reservation set identical.
  10. **Approved rows.** An `approved` row whose postings go to B holds a reservation for B, and B's matching line is queued "pending transfer". The status plays no part in the side choice: with A `approved`, B `pending`, both sides representing both movements and B listed first, B is kept with the reservation, and A's result is "pending transfer".
  11. **Reservations do not depend on the input order.** A −100 → B, B +100 → C, C −100 → an expense, no two of them reciprocal: in every input order A and C are create-eligible, B is queued "pending transfer", and the only reservation is A's. In a ring of four such rows, each matched by the reservation of the one before, all four are queued "pending transfer" and none is stored.
  12. **Rows the pass does not decide.** An ineligible row, a row of an unmapped account, a `match_existing` row, and a row with no postings that nothing reserves each come back as "not decided here", with no reason. Where both sides of a pair are ineligible, both do.
- **Falsifiability:** Red on the host under C4-verify (pytest, no Docker). **Base:** the wave's folded integration branch (`$PDCA_VERIFY_BASE`), which must carry #36's accepted patch. #36's criterion 9 pins `correlate_transfers` there as the unchanged zero-argument stub, so with this patch's production hunks reverted each case is red inside its test body (`TypeError` or `NotImplementedError`). The kind of failure is not part of the criterion. The test may import only modules the base has (`autobook.pipeline.correlator`, `autobook.staging`) and reaches new names inside test bodies. `tests/test_correlator.py` is new: #36's test module is `tests/test_match_existing.py`.
- **Invariant to restore:** Of the staged, unbooked sides of one transfer, at most one is create-eligible, and it is one whose proposed entry represents both movements. Sources: proposal 0005 §7; AGENTS.md *A transfer is booked once*.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Depends on:** 36
- **Ordering note:** Needs #36 (same module; it moves the correlator into `IMPLEMENTED` in `tests/test_skeleton.py`). A split proposal cannot name an outside id in `Depends on`, so it was added there by hand. #36 is built and waits for sign-off (2026-12-24), and the driver holds this bundle back until it is accepted. **Precondition:** Do first checks that `match_existing` is in its `correlator.py` and that `autobook.pipeline.correlator` is in `IMPLEMENTED`. If not, it stops and reports it. The sibling child (the amount-independent screen) builds on this one. #232 calls this pass from `propose`; #233, #127 and #128 come later.
- **Surfaces:** data
- **Reproduction:** n/a (new behaviour in a stub). Calling `correlate_transfers()` raises `NotImplementedError`.
- **Scope (one logical fix) / out of scope:** The pairing pass in `src/autobook/pipeline/correlator.py`, replacing the stub, and the read and rewrite of `transfers_pending` in `src/autobook/staging.py` (the table exists since schema version 2, `staging.py:202-209`). Docs currency, in the same PR (under `docs/design/architecture/`):
  - Two statements that nothing writes `transfers_pending` stop being true: `05-building-block-view.md:2191-2192` and the `staging.py:21-23` docstring.
  - Ch.5 *Correlator* (`:826-835`, "from one canonical side (the account listed first in the configuration)") says the kept side is always the account listed first. Correct it: the side whose entry represents both movements is kept, and the configuration order only breaks a tie (§7).
  - The queue reasons in ch.5 (`:1343-1347`) name only "a pending transfer". Add the three others this pass gives: "transfer amounts disagree", "counterpart not bookable" and "ambiguous transfer".
  - Ch.9, order 7 (`09-build-order-and-roadmap.md:49`) says "planned". Make it "partly built" and name what is built (#36's search, this pass) and what is not (the screen, S1, the call from `propose`).

  Ch.5 `:1436-1437` ("correlation is not built") is about what the review shows and stays until #232. No column, flag or exit code is added.

  Out of scope, each with its own home:
  - The amount-independent screen against booked entries: the sibling child.
  - Calling this from `autobook propose`, choosing an approved row's saved postings, and writing dispositions and queue reasons: #232.
  - Payment-provider `mode`: #233.
  - The FX-leg gate and multi-currency accounts (#128). Eligibility is only an input here.
  - Apply-time work: the writer (#38).
  - S1 trade screens (#127), the source-account search and `Store.claims()` (#36), `tests/test_skeleton.py` (#36), and any write to the ledger.
- **External dependencies:** none
- **Test file:** tests/test_correlator.py
- **Difficulty:** high
- **Citations expected:** Do must cite path:line on the target branch for every change. Peer callsites to mirror:
  - `rules.Classification` and `rules.Posting` (`src/autobook/pipeline/rules.py:605`, `:589`): the shape of proposed postings the input must accept, one destination account or a split.
  - Sums of integer cents in Python, not in SQLite (`Store.staged_lines`, `staging.py:750`).
  - A write inside the caller's transaction (`Store.transaction`, `staging.py:651`; `decide_row`, `:1096`).
- **Prior-art check (triage cycles):** Searched by path (`correlator.py`, `staging.py`) on 2026-12-24: the correlator is still the skeleton stub, and `transfers_pending` is created empty. #36 (built, waiting for sign-off) edits both files. No open PR.
- **Disposition hint:** new-feature

## Design

**Where it sits.** #36's search runs first and resolves lines whose first side is booked. Classification proposes postings. The FX-leg gate decides eligibility (#128; until then an input that defaults to eligible). Then this pass pairs. Rows already `match_existing` are resolved: never paired, never queued by a reservation.

**Input.**
- Every not-yet-applied staged row (`pending` or `approved`), from this batch or an earlier one: proposal ID, source account, date, amount in cents, currency, status, postings, eligibility, and whether it is resolved as `match_existing`. The postings are the destination postings, the source posting left out: for an `approved` row the ones the user saved (`approved_account` or `approved_splits`), else the proposed ones (0005 `:1941-1942`). The caller fills them (#232), so this pass never sees a proposal the user has replaced.
- The source accounts in configuration order, plus the accounts staging holds admitted statements for but the configuration no longer maps.
- The staging store, for `transfers_pending`.

**Names**, fixed because #298 and #232 use them: `correlate_transfers(rows, sources, unmapped, store)` returns one `PairResult` per proposal ID. A row is a `TransferRow` with `proposal_id`, `source_account` (colon form, as in #36's `Line`), `post_date`, `amount_cents`, `currency`, `status`, `postings` (pairs of account and cents), `eligible` (default true) and `matched` (default false). `PairResult` has `outcome` (`"create"`, `"queue"` or None) and `queue_reason`. None means "not decided here".

**Pairing (§7).** Two rows of two source accounts are a pair when all of these hold: each proposes a posting into the other's source account; same currency; within ±5 days; opposite-signed statement amounts. The amounts may differ (a fee).
- More than one possible counterpart → queue the whole group, "ambiguous transfer" (0005 §10.3 step 3, `:1907-1912`, which fixes the text and says that "only one-to-one pairs go on"). So the group is the connected component of possible counterparts: any row that is not half of an isolated pair is in one.
- A side **represents both movements** when its proposed entry's net movement in the other account (all its postings there, summed) equals the other line's amount. The other side's exact search would then find it once it is written.
- One side represents both → it is kept, and the other is queued "pending transfer". Both → the source listed first is kept. Neither → both queued "transfer amounts disagree".
- The status of a row plays no part. 0005 lets only the postings and the configuration order decide, and apply makes the same choice again (`:1934-1947`). An `approved` row that loses is reported as queued; the caller changes no column of it (#232), and apply queues it (#38). So exactly one of the two is ever booked.
- An ineligible row, or a row of an unmapped account, is never kept, and its counterpart is queued "counterpart not bookable" (case 7), unless that one is not decided here itself. The row itself comes back as "not decided here": 0005 makes some of these rows `out_of_scope` and not queued (`:1210-1220`). The caller has already given it a disposition that is not a create; #232 does so for both kinds.

**Reservations.** A create the pass keeps, paired or not, that posts into another source account holds one `transfers_pending` entry per such account: the counterpart account; the amount as the counterpart's statement will show it, and the currency; the ±5-day window; its proposal ID. `pending` and `approved` rows hold reservations (settled at Plan, 2026-12-15).
- A line of that account that matches the amount, currency and window, and has no match of its own, is queued "pending transfer".
- A queued row holds none, and a line is queued only by a reservation that stands at the end. So the pass settles them in rounds: a row no undecided or kept row reserves is kept; a row a kept row reserves is queued; repeat until nothing changes. What is left then (a ring) is queued as a whole. The input order plays no part.
- A kept side of a pair that a third row's reservation queues does not release its other side, which stays "pending transfer".
- A row with no postings reserves nothing, but it can be reserved. #233 relies on that for a line nothing classifies.
- Recompute the whole set from the rows on each run, inside the caller's transaction. Do not patch it, so a re-pairing moves it and leaves nothing stale. AGENTS.md's "under the writer lock" is met by that transaction until #38 brings the lock.

**Output.** Per row: kept as create-eligible, queued with one fixed reason, or not decided here (case 12). Where several reasons apply, the pairing's comes first, then "counterpart not bookable", then "pending transfer". No reason quotes a memo, a name or an amount. A queued second side keeps its proposed postings, because it is still classified (§7). Also the reservation set.

**Boundary.** The correlator never imports `beancount` (`tests/test_import_boundary.py`). All fixtures are synthetic.

## Alternatives considered

- **Pair before classification, on amounts alone.** Rejected by §7: neither "posts into the other's account" nor "represents both movements" can be decided without proposed postings.
- **Store reservations incrementally.** Rejected: a stale reservation could stay on the wrong side.

## Impact & compatibility

New behaviour in a stub module that no command calls yet. Per INTEGRATION §4 this is NEEDS-HUMAN at sign-off: "a transfer is booked once" is a hard rule. The PR closes its own sub-issue and says `Refs #7`, never `Fixes`, `Closes` or `Resolves` for #7.

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts.

Plan-review response: nine findings, eight accepted and one answered. (1) The reason is "ambiguous transfer" and case 4 asserts it. (2) An approved row brings its saved postings; the caller fills them, so #232 tests the change of destination in both directions. (3) The status plays no part in the side choice (case 10). (4) Reservations are settled in rounds, whatever the input order; the chain and the ring are case 11. (5) "Not decided here" is a third result (case 12). (6) The group is the connected component. (7) #36's test module has another name, and Do checks for #36 first. (8) Both ch.5 citations are corrected. (9) Answered: checked against the tracker at this pass. #297 has no comment, and #7's text (*Narrowed at planning*, 2026-12-15) says that `pending` and `approved` rows hold reservations.

## Iteration 1 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 1): rebuilding for the implementation-level findings — C5 Causal adequacy — Make the reservation window safe over the date range accepted by OFX — a direct run with either `0001-01-01` or `9999-12-31` raised `OverflowError` before an unrelated staged row could be decided (src/autobook/pipeline/statement_source.py:1425, src/autobook/pipeline/correlator.py:344).; **The "counterpart not bookable" branch of the pairing is untested, and removing it books a line that must be queued.** The branch is `src/autobook/pipeline/correlator.py:420-421`. I replaced its body with `pass` in a scratch copy, and all 45 cases in `tests/test_correlator.py` still passed. Every row in the case-7 test (`tests/test_correlator.py:267-284`) has equal amounts, so the reservation loop at `correlator.py:356-360` gives the same reason and hides the branch. The branch matters when the amounts differ by a fee. Concrete case: `x` = A −105.00 → (B, +105.00), `eligible=False`; `b` = B +100.00 → (A, −100.00). The patch queues `b` as "counterpart not bookable". The mutant returns `create` for `b` and stores a reservation for it. The result is the same with `x` in an unmapped account. This is the harm proposal 0005 §7 names ("rather than booked alone, since it may not represent both movements"). Brief case 7 defines a counterpart as "the other side of a pair, **or** a line the row would have reserved", and only the second half is proven. Fix: add the unequal-amount pair for both the ineligible and the unmapped kind.; **The matched part of the projection test (brief case 8) is true by construction.** At `tests/test_correlator.py:348` and `:368`, the test adds a hand-written `(A, 5000)` for `t3a`, which is `t3a`'s own line amount (`:342`), so that term cancels whatever the pass does. The comment above the row says the booked entry is "C -50.00, A +50.00", but the C leg is left out. Counting the whole entry, as case 8 asks ("the matched entries move each source account by exactly the sum of its staged lines"), would leave C off by −50.00, because no C line for the first side is in the sums. Fix: count both legs of the entry, and include the already-applied C line in C's expected sum. The equal-amount and fee parts of the test are sound.. Deferred, not addressed here: 11 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v1/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 2 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 2): rebuilding for the implementation-level findings — C5 Causal adequacy — Handle out-of-range reservation amounts so a valid debit cannot abort its batch. An OFX-accepted −2⁶³-cent debit produces a +2⁶³-cent reservation that raises `OverflowError` during SQLite insertion, leaving an unrelated row undecided (`src/autobook/pipeline/statement_source.py:1456`, `src/autobook/pipeline/correlator.py:359`, `src/autobook/staging.py:1159`).. Deferred, not addressed here: 12 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v2/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 3 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 3): rebuilding for the implementation-level findings — **No test covers a row that posts into two of the user's other accounts, and breaking that case books a line twice.** The brief says a kept create holds "one `transfers_pending` entry per such account". Every row in `tests/test_correlator.py` posts into at most one other account of the user's. The closest cases are two legs to the *same* account (`tests/test_correlator.py:121`) and a leg to the row's own account (`:229`). I made three single changes in a scratch copy, and all 56 cases still passed each time:. Deferred, not addressed here: 12 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v3/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
