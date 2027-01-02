**Attacker-reachable inputs this diff touches:** OFX contents (item 1: line dates and amounts, `CURDEF`, `LEDGERBAL`/`DTASOF`, period) and the FITID as line key (item 3), both supplied by driver and converter; and ledger entries as other writers and plugins leave them at load (item 4). No memo, payee, review-file, paperless, model or pack input is read by the changed code.

## Findings

- NEEDS-HUMAN [human] — **High by the letter of the scale ("a statement is admitted whose opening balance disagrees with the ledger"), low likelihood; the usual effect is a false refusal, not a bad admission.** `src/autobook/pipeline/admission.py:1428` (`view.lines(start, through)`).
  - **Input:** how the driver splits the statements, and the order in which it hands them over. No attacker is needed.
  - **What goes wrong:** only lines dated up to the closing balance's day are searched for an entry the user dated before the period. The ledger's balance the day before still includes such an entry when the line it belongs to is dated just after that day, in the next statement. The ±5-day match window makes this reachable when the balance falls within about four days of the first day, as with daily or very short exports.
  - **Shown** with a synthetic probe through `propose`. Ledger entry: -15.00 on 2025-12-30. Statement A: 1–2 January, one line of -4.00, balance 996.00, so it opens at 1000.00. Statement B: 3–31 January, one line of -15.00 on the 3rd, no closing balance.
    1. *Right ledger refused.* The ledger opens with 1000.00 on 1 December, so it is right once the early payment is allowed for. With B already admitted, A is rejected: "the ledger has 985.00 EUR, the statement opens with 1000.00 EUR, difference 15.00 EUR". Handing A and B over in one call also rejects A. The message sends the user to correct a ledger that is right.
    2. *Wrong ledger admitted.* The ledger opens with 1015.00, 15.00 too much, and B is already admitted. A is admitted, because the error equals the early entry.
  - **Why a human:** proposal 0005 §5 limits the adjustment to "a line of the statement", which the code follows, and B's line cannot be known when A is judged first. Options are to accept and document the limit, to defer the check when the balance lies within the match window of `coverage_start`, or to also search lines already staged after the balance's day (this fixes only the case where B came first). `tests/test_opening_balance.py` has no case where the early entry belongs to a line after the balance's day.

## Checked, no finding

- **Whole or not at all:** `_opening` runs before anything is staged (`admission.py:881`, `:891`), and `_scan_rejected` only re-judges. A rejection stages nothing and raises no hold of its own. A periodless first call is withdrawn whole, and the tests cover it.
- **Bypasses:** a statement without a closing balance, or with one dated after its period, does not switch the check off, because neither counts as an anchor. An invalid bookmark, or one in another currency, does not exempt. All are tested.
- **Money:** integer cents and `Decimal` under the exact-sum context. A sub-cent, non-finite or oversized ledger sum gives `None` and is rejected. `_money` uses integer arithmetic only. No float.
- **Privacy:** account, day and amounts go only into `Outcome.detail`, shown on standard error. This is the exception the brief records as human-confirmed, and the threat model now states it. The stored reason and `--json` keep the fixed text, and tests assert this. No memo, name, institution ID or path is added.
- **Output forging:** the only file-supplied text in the new message is the currency, and `_ledger` (`admission.py:985-999`) has already required it to be declared by the account's `open` and by the configuration.
- **Claims:** the search is `match_existing`'s own, a row's own claim does not hide its entry, each entry is taken out once, and nothing is claimed or written.
- **Boundary:** `beancount` stays inside the ledger package. The balance crosses as a typed, validated contract.
- **Resource use:** the check adds a ledger pass for each judged statement, and a second for each rejected one. A synthetic first statement of 1,500 lines was judged and rejected in about 0.2 s.
- **Test coverage:** apart from the case above, the bundle's tests cover the refusing paths and not only the friendly one. C4-verify is red without the fix and green with it. I ran only my four probes, not the full suite.

<!-- pdca:leaf-complete -->
