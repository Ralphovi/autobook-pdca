**Attacker-reachable inputs this diff touches:** OFX line amount, date, currency and source account (threat model input 1), directly in `_other_sides`. The memo is touched only indirectly: it picks the rule or guess, so it decides which rows the FX-leg gate holds. Model output (input 7) can do the same through a guess.

**Result: no finding.**

What I checked, all in `src/autobook/pipeline/disposition.py` unless noted:

- **Booking without approval, or a hold lifted: none found.** The new step only turns a row that has no reason into `queue` (`:1532-1535`). It never creates a proposal, removes a reason, or changes an approved or matched row. A crafted memo that lands on a rule into G can therefore only send more of G's lines to review. That is a nuisance, and it fails safe.
- **Transfer booked from both statements (High class): closed for the reported case.** The iteration 1 regression does not return. The hold comes after the pairing has settled, so the same-currency line that a newly queued row would have reserved stays "pending transfer", although the reservation itself is dropped (`:1532-1542`). `tests/test_fx_gate.py:3373` covers the one-way shape, with an income rule and with no rule.
- **Direction of the leg (iteration 2 defect): fixed.** The sign now comes from the net amount posted into the leg's account, with the opposite of the line's sign as fallback where a kept leg has no postings (`:1418-1420`). Tests are at `tests/test_fx_gate.py:3231` and `:3252`.
- **User skips the held line.** `_other_sides` reads only pending and approved rows, so a skipped held row could have released its other side. It does not: by the documented design, `propose` returns skipped rows to `pending` before it decides anything.
- **Old review files.** `CLASSIFIER_VERSION` is raised (`:172`), and a changed row gets a new revision, asserted at `tests/test_fx_gate.py:3283`.
- **Money and currency.** The comparison uses integer cents and only their sign. There is no float, no rate and no cross-currency amount comparison.
- **Privacy.** No memo, IBAN or account name reaches a new log, error, model call or stored field. The reason is an existing fixed text. The test data is invented.
- **Crash or exhaustion from a statement.** The window test subtracts two dates, so it cannot overflow near the calendar limits. Cost grows as held rows times lines of the target account: 4,000 by 4,000 took about 1.4 s in my probe, which is not disproportionate.
- **Attacker-reachable test coverage.** The tests cover the hostile or accidental shapes as well as the friendly path: lines in either order, same sign, outside the window, mixed-sign splits, and an already approved other side.

Remaining limits are documented in the patch's threat-model text and are not findings: a row approved before the held line arrived stays approved, and apply does not run the gate yet (#38).

**Basis.** I did not re-run the test suite, because `beancount` is not installed here. Test results are from the frozen logs: `C4-verify` is red without the fix (17 of 302 failed) and green with it, and `C4-ci` shows 5019 passed. I ran `_other_sides` alone on synthetic rows, with the missing third-party imports stubbed. It returned the expected lines for a whole payment, a negative split part, a leg without postings, a line 6 days away and a leg of unknown currency.

<!-- pdca:leaf-complete -->
