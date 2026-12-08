# Adversarial review: issue 31 / staging-dedup-and-overlap

**Verdict:** I could not refute the fix on substance. One fitness-to-purpose point needs a human decision, and there is one low-severity wording nit.

## Re-running the evidence

- **Red→green reproduced.** I set up a scratch venv in the leaf cwd and ran `tests/test_admission.py`, `tests/test_balance_chain.py` and `tests/test_staging.py` against `$PDCA_TARGET` with the patch applied: 430 passed. This matches `gate-logs/C4-verify.log`, where the red leg (production hunks reverted) has 77 of 430 failing.
- **Production path, not a copy.** The tests go through `autobook.cli.main(["propose", …])` and read the store with `sqlite3`. Each red failure is an ordinary assertion, with 0 collection errors.
- **Tests that are green in both legs are guards, not tautologies:**
  - `test_the_original_checksum_is_looked_at_before_the_memo_format`: #160 already gives that reason first, at `src/autobook/pipeline/admission.py:723-729`.
  - `test_an_unknown_version_is_refused`.
- **Rewritten #30 tests were not weakened:**
  - `tests/test_balance_chain.py:242-247` now also asserts membership `(0, 1)` and `passed(JAN, 98500)`.
  - `tests/test_balance_chain.py:363` drops a line so that the overlap rule rejects. The balance-conflict hold assertions it exists for are unchanged.

## Refutation attempts that did not land

- **Dedup reaches past the shared days** (`admission.py:968-988`). `held` collects tuple keys from every admitted part, not only those on the shared days. But the tuple includes the date. A staged line's date lies inside its statement's coverage, because `_lines_inside` rejects lines after the cutoff. So a matching tuple is always on a shared day, and `_matched` checks the counts there. I found no case where dedup reuses a key that the overlap check did not verify.
- **Periodless bank-ID reuse** (`admission.py:1221`). Here `_dedup(…, ())` would quietly reuse a staged ID whose facts agree. That cannot happen: `PERIODLESS_EARLY_LINE` (`:1219`) forces every new line after the previous closing date, so a staged ID always differs in date and therefore conflicts. `test_a_periodless_chain_refuses_a_known_bank_id_on_a_new_day` covers this.
- **`withdraw` leaving dangling membership** (`src/autobook/staging.py:604-610`). It deletes `proposals` by `statement_checksum`, which would strand a reusing statement's `statement_lines`. It is only reached from `_all_or_none` (`admission.py:318`) for a periodless source's first call, and those statements cannot share a line (see the previous point).
- **Balance once-counting** (`admission.py:579-590`). `_View` keys on `line.key` across the carrying parts. A USD line observed in an EUR statement and reused by a USD carrier is counted once, through the carrier.
- **Schema v1→v2** (`staging.py:340-350`). The upgrade is additive DDL in one `BEGIN IMMEDIATE`, and SQLite rolls DDL back. The only caller of `open_store` is `propose` (`src/autobook/cli.py:301`), so no read-only command upgrades the store outside `propose`'s transaction.

## Findings

- NEEDS-HUMAN [human] — **One foreign-currency line blocks every overlapping successor and re-export, even when a carrier holds that line.** The cause is the rule at `src/autobook/pipeline/admission.py:673-677`: where neither statement carries a currency, any line of it anywhere in either statement rejects, judged pair by pair against each admitted statement. Two probes, run in this sandbox through `propose` with the suite's own fixtures:
  1. USD statement `carrying(HELD, …)`, then EUR statement `observing(EURO, SEEN)`. Both are admitted, and the USD statement's proposal *is* the observed line. Then `exported_again(` that EUR statement `)` is rejected: "overlap with an admitted statement is incomplete".
  2. The same EUR March, but with its USD line on 5 March, which is outside the shared days. A USD carrier holds that line. Then an EUR statement for 25 March–30 April with **no USD line at all** is rejected with the same reason.

  The sign-off carry-forward (brief:90) does prescribe "ANY line in that currency within the overlapping statements". But 0005's stated reason (`docs/design/proposals/draft/0005-beancount-ledger.md:788-791`, "since neither can show whether two such lines are one") does not hold here: the third statement *does* show it. Also, 0005's wording "two overlapping statements only observe" does not literally cover case 2, where the successor observes nothing.

  In practice, any account whose monthly export overlaps the previous one (the brief's motivating case, brief:12) and has one card payment in another currency can never admit an overlapping export again. Please confirm this is intended, or narrow the rule, for example by letting a covering carrier settle it.
- **Memo-format reason with mixed versions** (`admission.py:645-647`, low, not gating). `MEMO_FORMAT_CHANGED.format(before[0], version)` names only the first failing statement's version. The probe:
  1. MARCH with producer `p 1`;
  2. its re-export with `p 3`;
  3. REWORDED with `p 2`.

  This gives "memo format changed from 3 to 2". One of the admitted statements was at version 1, and the direction "3 to 2" reads as a downgrade. No test covers more than one failing statement. A possible fix is to give the memo-format reason only when every `before` value is equal, and otherwise fall back to `OVERLAP_INCOMPLETE`. That is cheap, but I would not open a review round for it alone.

## Sandbox disclosure

My pytest runs left gitignored `__pycache__/` directories under `$PDCA_TARGET`, in `src/autobook/**` and `tests/**`. Nothing tracked changed: `git status` shows only the patch's files. The harness disposes of the roots.

<!-- pdca:leaf-complete -->
