# Security review (advisory): issue 36, `match_existing` search and claims

**Attacker-reachable inputs this diff touches:** a staged line's date, amount and currency (OFX file contents, threat model input 1). Ledger entries, their `autobook-id`s and the bookmark's `autobook-in-transit` list come from the ledger's other writers (input 4). No memo, name, IBAN or model output reaches the new code. Nothing calls `match_existing` yet, so no finding can reach the ledger today. `Store.claims()` is live through `decide`.

## Findings

- NEEDS-HUMAN [impl] — **Low** (the scale has no entry for a crash; it breaks *Each failure stops at its own level*, but books nothing). `src/autobook/pipeline/correlator.py:203`: **one line with an extreme date aborts the search for every line.**
  - **Input, and who controls it:** a line's `DTPOSTED`, from the OFX file (a converter bug or a bad file).
  - **What goes wrong:** `line.post_date - _WINDOW, line.post_date + _WINDOW` raises an uncaught `OverflowError` for a date in the last five days of year 9999 or the first five of year 1. No results are returned for any line of the call. The docstring names only `ValueError`. The line stays staged, so once #232 calls the search, each `propose` that includes it would fail again.
  - **Shown by:** I ran a synthetic statement for `Assets:Savings` with `DTSTART` 99991201, `DTEND` 99991231 and one line `DTPOSTED` 99991228, `-42.90`. `autobook propose` admitted it (exit 0) and staged `post_date = 9999-12-28`. Passing that line to `match_existing` with an ordinary line of 2026-03-10 raised `OverflowError: date value out of range`. Direct calls with 9999-12-28 and 0001-01-03 did the same.
  - **Fix:** clamp the window to `datetime.date.min` and `datetime.date.max`, and add that case to `tests/test_match_existing.py`, which has no extreme date. #232 must clamp the same way when it builds the `ExistingSearch`.

- **Low, for information; no action needed in this PR.** `src/autobook/pipeline/correlator.py:127`: **the cost is lines × claims.** Every line copies and scans all the claims, and `_in_window` scans all the searches. The input is the number of staged lines and stored claims. Measured with synthetic data: 4,000 lines took 0.35 s with no claims and 16 s with 40,000 claims; 8,000 lines with no claims took 1.4 s. Claims now include created rows, and they accumulate until statement completion (#274) is built. Ordinary monthly statements are unaffected. Indexing the claims by account and currency would remove it, at the latest when #232 runs this inside the store's transaction.

## Checked, no finding

- **Double-booking through a claim:** two lines of one account and currency do not get the same entry in one call, and a transfer's second side matches once. Copied IDs, identical entries and `unverified` claims queue the line instead of returning "no match".
- **Bookmark:** the list of another account or currency has no effect. A hash that leaves open which identical entry it names is queued as ambiguous.
- **Editing a matched entry:** I confirmed that changing the narration of a hand-written entry claimed by a `pending`, `approved` or `applied` row lets a second line match it. This is what proposal 0005 §8.2 (*A matched entry that changes*) specifies, and the diff documents it at `.oss-scanner/threat_model.md:379`, so it is not a finding. The older threat-model text saying that an orphaned claim pauses matching for the whole account disagrees with both; it predates this patch.
- **`Store.claims()`:** the SQL is parameterised, each row gives at most one tuple, and matched rows keep the tuple they had. In `decide`, the added claims can only cause more refusals.
- **Money:** integer cents and `Decimal` only, no float.
- **Privacy:** queue reasons and the `ValueError` are fixed text. The fixtures are synthetic.
- **Boundary:** the correlator imports no `beancount`, writes nothing and opens no file or connection.
- **Test coverage:** the copied-ID, identical-entry, wrong-currency, `unverified`, multi-currency and missing-search cases are tested, not only the friendly path. The extreme date above is the gap I found.

The brief's settled decisions and known limits (#274, #302, #38, #229, #308) were not raised again. I ran the probes on the target source with Python and Beancount installed in the scratch directory; I did not re-run the full gate, whose frozen log shows a pass.

<!-- pdca:leaf-complete -->
