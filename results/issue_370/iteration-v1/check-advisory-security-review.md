**Attacker-reachable inputs this diff touches:** none directly. The gate reads the chart of accounts from the loaded ledger (trusted after the load guards, but it can be saved at any time: threat model, entry point 4), the configuration, and the currencies staging holds from admitted OFX statements (entry point 1). No memo, payee, paperless or model text reaches a changed line.

## Findings

**No security finding.** Nothing needs a human decision from this lens.

## What was checked

I ran the patched code in a scratch copy with Beancount 3.2.3 and synthetic data: six probes of my own, plus the review-candidate, gate and review-file tests. 599 passed and 1 failed. The failure is `test_every_case_of_the_specification_is_tested_or_on_record_why_not`, whose inner collection of all tests hit 24 errors in my partial copy. It is not evidence against the patch: the full run in `gate-logs/C4-ci.log` has 5036 passed.

- **Booking without approval, or a stale gate result trusted:** not reachable. `review-file` only chooses what to show and record. `decide` gates the saved postings again on its own ledger load (`src/autobook/pipeline/review_parser.py:944`).
  - Changing `open` from EUR to GBP, or to no currency, after the review leaves an unchanged `a` pending.
  - So does the reverse change, from no currency to EUR.
- **Double-booking when the gate lets a row go:** with `match_held` set, `a` is still refused with exit 5, also with an expense account typed over it (`review_parser.py:997`). That holds if the entry was deleted, or a second one added, before the review. The new comment (`src/autobook/pipeline/review_file.py:782`) offers no create.
- **`m` or `a` newly accepted when the gate now holds the row:** `m` still needs the user's mark on a shown entry. An unchanged `a` on "destination currency unknown" is accepted only with the `FX gate:` comment above the row, as the brief decided. An excluded leg is refused with exit 5.
- **Shown against recorded:** the comment and `gate_results` are both written from the one replaced `fx_legs` (`review_file.py:1444`), and account names still go through the existing escaping.
- **Pre-marking:** `gates.fx_leg` is still computed from the stored result (`review_file.py:1188`), but this fails safe. A newly held row is barred by `bool(row.fx_legs)` (`review_file.py:435`), and a released row stays unmarked until the next `propose`.
- **Money, privacy, resources:** amounts stay integer cents. The literal `1` for a row without a proposal (`review_file.py:1375`) only makes the leg non-zero and is never shown or stored. There is no new log, network or model path, and the added work is one pass over each row's postings.
- **Tests:** they cover the harmful cases, not only the friendly path: refused `m`, refused `a` on both excluded results, splits, a matched row, one waiting candidate, and a source that is not configured.

## Notes, no action asked

- `review_file.py:1371`: if an account with no stored leg has since been closed before the row's date **and** its `open` no longer names a currency, the review records no gate result while `decide` finds one. An unchanged `a` is then left pending with exit 0, not refused as "not open". Nothing is approved, so this is a question of message accuracy, not security.
- T2 (threat model not updated): I found no sentence in `.oss-scanner/threat_model.md` that this patch makes false, and no trust boundary or must-hold property moves. Its *Review file* entry could say that `review-file` now runs the gate too, but that is optional.

<!-- pdca:leaf-complete -->
