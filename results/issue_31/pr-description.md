## Summary
**User impact:** Bank exports overlap — a new statement usually repeats the last few days of the previous one, and downloading the same statement again gives a new file with the same lines. Autobook refused both, so a user handing over their monthly statements had them rejected ("overlaps an admitted statement" or "bank ID already staged") and could not get past the first month without hand-trimming files.

This PR makes Autobook accept such statements and stage every bank line exactly once, however many statements carry it — while still rejecting, whole, any statement that contradicts what is already staged on the days both cover.

Reported in [#31](https://github.com/Ralphovi/autobook/issues/31).

## Motivation
Overlapping and repeated exports are the normal case, not an edge case: most banks export by rolling window, and users re-download when unsure. Refusing them was a deliberate fail-closed stop-gap in #160/#161 until the real dedup and overlap rules existed. This PR replaces that stop-gap with the rules proposal 0005 §5 already specifies, and brings the staging store to the full schema of §11 so later steps (review, apply) have their tables.

## What to look at
- **The core change** is how a new statement is compared with the ones already admitted: on the days both cover, its lines must match the staged lines both ways — same count of each line, per currency. If they do, the shared lines are reused rather than staged again; if not, the statement is rejected whole and nothing is staged.
- **Lines with a bank-supplied ID** reuse their earlier entry when date, amount and currency agree; a reworded memo is kept but is not a conflict.
- **Try it:** hand over a March statement, then the same March statement exported again (or a 25 March – 30 April statement repeating the last week). Both are now admitted, and the staging store holds each payment once. Change one amount in the repeated week and the second statement is rejected "overlap with an admitted statement is incomplete".
- **Driver-contract requirement:** the separate statement driver must put the memo-format version **last** in the producer string, as a space-separated non-negative integer (recorded in proposal 0005 §4.1). Without it, a statement whose memos were reworded by a new format gets the generic overlap reason rather than "memo format changed from N to M". It is still rejected either way.

## Root cause
Admission had no dedup or overlap rule: #160 shipped two blanket refusals in their place (any shared covered day, any already-staged bank ID). The staging store had only the four tables those refusals needed, at schema version 1.

## Fix
- `src/autobook/pipeline/admission.py` replaces both refusals with 0005 §5:
  - count-aware, both-ways matching on `(post_date, amount, currency, name, raw_memo)` for generated keys (`_dedup`, `_matched`);
  - bank-ID reuse with a conflict reason on a differing fact;
  - per-currency judgement: a carried currency is matched both ways. A line in a currency neither statement carries must be held by an admitted statement that carries it (`_held`, `_told_apart`); otherwise the statement fails closed. A line staged under a generated `checksum:ordinal` key before the source switched to bank IDs is never re-staged under its bank ID;
  - the memo-format reason, checked after the "same original statement" reason (#160);
  - membership: a reused line is recorded in `statement_lines` for every statement that carries it, and the balance check counts it once.
- `src/autobook/staging.py` moves the store to schema version 2 (every §11 table and column, `proposals` keyed on `(source_account, line_key)`). A version-1 store is upgraded in place, additive only. An unknown version is refused. New `pending_queue` / `status_counts` exclude `out_of_scope` rows. The new tables (`reviews`, `operations`, `preimages`, `clearing_accounts`, `transfers_pending`) are created empty; their behaviour belongs to later steps.
- Docs in the same PR: ch.5 *Admission and dedup* / *Staging store*, ch.6 runtime step 4 (one sentence that stated the old rule), proposal 0005 §4.1 (producer syntax) and §5 *Overlap is judged per currency*, and the threat model's admission bullet.

**Out of scope:** the PostgreSQL store URI, store UUID / writer lock (#38), behaviour on the new tables, normalisation and classification, correction records, investment-record comparison.

## Verification
Line numbers are on this branch (`main` with #160 and #161).

- **Claim:** a re-export of an admitted statement is admitted and stages nothing new; one changed line in the overlap rejects with the exact reason and exit 7.
  - **Checked:** `src/autobook/pipeline/admission.py:959-1003` (`_dedup`), `:1073-1103` (`_matched`), reason strings `:111-112`.
  - **Test:** `tests/test_staging.py:175`, `:189`, `:207`.
- **Claim:** matching is count-aware, both ways and per currency. Observed-only currencies need a carrier in both arrival orders. A carrier holding the line settles it.
  - **Checked:** `admission.py:1061-1071` (`_held`), `:1105-1122` (`_told_apart`).
  - **Test:** `tests/test_staging.py:217`, `:232`, `:243`, `:253`, `:310`, `:347`, `:358`, `:373`.
- **Claim:** a known bank ID reuses its proposal, and a differing fact rejects. A generated-key line is not re-staged after a switch to bank IDs.
  - **Checked:** `admission.py:132` (`_SYNTHESISED`), `:1119`.
  - **Test:** `tests/test_staging.py:410`, `:447`, `:466`, `:510`.
- **Claim:** the memo-format reason applies only with two differing versions, after the original-checksum reason.
  - **Checked:** `admission.py:1139-1149` (`_memo_format`).
  - **Test:** `tests/test_staging.py:550`, `:582`, `:604`, `:611`.
- **Claim:** the balance check counts each overlapped line once, and a dropped line is caught by the overlap rule, not the sum.
  - **Checked:** `admission.py:568` (`_View`).
  - **Test:** `tests/test_staging.py:622`, `:636`, `:644`.
- **Claim:** the store is at version 2 with every §11 table, the primary key holds, a v1 store is upgraded with every row kept, an unknown version is refused, and `out_of_scope` rows are excluded.
  - **Checked:** `src/autobook/staging.py:57-190` (schemas), `:320-343` (open/upgrade), `:665-690` (`pending_queue`, `status_counts`).
  - **Test:** `tests/test_staging.py:753`, `:759`, `:833`, `:856`, `:870`, `:881`.
- **Red → green:** with the production hunks reverted, 80 of 433 tests in the run fail as assertions (no collection errors). With the patch, all pass. `nox -s fmt lint types typos docs test-3.14` passes (1524 passed, 1 skipped).

**Existing tests rewritten** — they asserted the two removed blanket refusals:
- `tests/test_admission.py`:
  - the parametrised `overlap` → `overlap-incomplete` and `bank-id-staged` → `bank-id-conflicting` cases;
  - `test_a_closing_balance_without_an_amount_does_not_move_its_file_ahead`;
  - the unknown-version cases;
  - `test_a_new_store_has_schema_version_2`.
- `tests/test_balance_chain.py`:
  - `test_a_missing_statement_rejection_is_tried_again_after_the_others` (the earlier file is now admitted on the retry);
  - `test_a_rejected_file_is_compared_over_admitted_coverage` (the rejected file now lacks the line of the 5th).

**Behaviour worth a reviewer's eye:**
- A re-export may now leave out a line in a currency it only observes, if a statement carrying that currency already holds it. That line is staged once and owned by the carrier.
- A bank ID shaped exactly like a generated key (`<64 hex>:<n>`) is treated as one and needs a carrier. This fails closed.

**Known limitations (follow-ups):**
- A memo-only change on a line in an observed currency held by a carrier is reported as "overlap … incomplete" rather than "memo format changed". It is still a rejection, only a less specific reason.
- `tests/test_balance_chain.py::test_every_admitted_statement_whose_recheck_fails_is_named` (from #161, untouched here) is hash-seed dependent and occasionally flaky, with or without this patch.

Not run: Python 3.11–3.13, the Docker collection gate, the applier and live tests.

Fixes #31
