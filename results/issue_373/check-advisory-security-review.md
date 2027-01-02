# Security review (advisory): issue 373

**Attacker-reachable inputs this diff touches:** statement lines (post date, amount, currency), and the user's ledger as loaded on this run (the source account's `open`/`close` and the entries that fit). They reach the choice of which rows may match and claim an entry (`src/autobook/pipeline/disposition.py:482`, `:975`). No memo, IBAN, document, model, credential or path handling changes.

## Findings

- NEEDS-HUMAN [human] — **High on the threat model's scale ("a row is booked twice"), latent until the writer exists (#38).** `src/autobook/pipeline/disposition.py:482`, documented at `.oss-scanner/threat_model.md:754`. **The patch opens a new way to approve a second booking.**
  - **Input and who controls it:** the user's own ledger edit; no attacker is needed. The user closes the source account by mistake, or drops its currency, runs `propose`, and then corrects the ledger without running `propose` again.
  - **What goes wrong:** the row is now staged as `queue` with a proposed account, no `matched_entry` and no `match_held`. Once the ledger is corrected, `a` passes `decide` and approves a *create* beside the entry that already books the line. With the fix's `src/` changes reverted, the same steps approve the *match*.
  - **Concrete input (run on a copy of the target):** in the `World` of `tests/test_propose_classify.py`:
    1. Stage `GROCER -10.00` dated 2026-01-03 and run `propose`.
    2. Write a ledger with a hand-booked -10.00 to Expenses:Food on 2026-01-01 and `2026-01-02 close Assets:Checking`, and run `propose`.
    3. Remove the `close`, then mark the row `a`.
    4. Result: exit 0, status `approved`, `approved_account = Expenses:Food`, no matched entry. It is the same whether the review was written before or after the ledger was corrected.
  - **What limits it:** nothing writes to a ledger yet. Both reviews list the entry under the row and say "creating the row books it again: run `autobook propose`". The patch records the limit and relies on apply searching again (#38). The new tests cover `a` only while the account is still closed, and a `propose` after the correction; none covers this sequence.
  - **Decision needed:** accept this as a recorded limit that #38 must close, or have `decide` refuse `a` on such a row. Setting `match_held` where one entry fits would do that. The brief puts `decide` on an older review out of scope, so this is not a rebuild item as it stands.

## Checked, no finding

- **Claims:** a held row is left out before the matching loop, so it claims nothing and frees the entry for later lines (`src/autobook/pipeline/disposition.py:975`). `claims_before` uses the same `_run_search` (`:384`), so it computes claims by the same rule.
- **Same rule in both places:** the search and the stored result both call `_hold` (`:482`, `:637`), so a row cannot be held in one and matched in the other. The opening and closing days both count as open (`:1805`).
- **Sources with several currencies:** these rows now skip the matching loop too. In a probe run all stayed queued with the same reason and no match, before and after the patch. They also stay out of the transfer pairing, by the `one_currency` test in `_transfer_row`.
- **Hidden warnings:** a held row with several fitting entries no longer says "ambiguous match". The brief decided this, and its stated reason is that the review still lists the fitting entries. A row with a typed account is still told of the entry after the hold's reason.
- **Queue reasons:** still fixed text, with nothing from a statement or the ledger. No float is introduced; amounts stay integer cents.
- **Approved rows and matches the user chose:** not touched by this change.
- **Threat model:** it now names both holds, which answers the previous round's finding.
- **Tests:** on the copy, `tests/test_propose_classify.py` gave 159 passed, and the full suite gave 5080 passed and 16 skipped (the skips shown were the live paperless tests; an earlier run also skipped the Fava test, as Fava is not installed). The frozen C4-verify log shows 5 tests red without the fix and green with it.

<!-- pdca:leaf-complete -->
