**Attacker-reachable inputs this diff touches:** none in code (docs only). It words the rule for one untrusted input, the review file as handed back (threat model, *Where untrusted input enters*, item 5): on which candidate lines an `m` is accepted.

**No finding.** No NEEDS-HUMAN item from this lens.

What I checked, with 0005 = `docs/design/proposals/draft/0005-beancount-ledger.md`:

- **Direction of the change: stricter, not looser.** On a row whose only ground is a candidate's own, `m` is accepted on that candidate's line alone (0005:1557-1560). A new `m` on a sibling line aborts with exit 5 (0005:1560-1564). The per-row reading, where an ambiguous single-currency sibling became choosable by standing beside a multi-currency one, is closed. That reading ran against "never guesses between candidates" (threat model, `match_existing`).
- **The "same choice seen again" exception opens no bypass.** It covers only a choice already recorded (0005:1561-1564). At `decide`, the identity, unclaimed and review-fingerprint conditions still apply (0005:1575-1580), with only the existing held-match exception.
- **The wide grant stays bounded.** `m` on any candidate line is kept for trade-screen rows, rows the gate holds back and multi-currency source accounts (0005:1564-1566). "Holds the row back" is tied to the row's proposed postings (0005:1567-1568). So a sibling cannot inherit the wide grant from a candidate's gate verdict. This fits §7, which runs the gate on both sets of postings (0005:1313-1325).
- **§12 does not reopen it.** The *Status* paragraph limits an FX confirmation to the lines §8.2 names (0005:3074-3077).
- **The built parser already agrees.** Under `fx_confirmation`, `_check_m` accepts `m` only where the record holds `fx_offered`, or on the held chosen line seen again (`src/autobook/pipeline/review_parser.py:776-783`). No code has to follow this text.
- **Counterparty text gains nothing.** The grounds come from posting currencies and the gate's verdict, not from a memo, payee or narration. The patch changes no write path, privacy boundary, money handling or claim rule, and adds no example data.

Abuse case for this rule: a row with a two-currency candidate and a single-currency sibling, with `m` on the sibling, must exit 5. The review-file specification already lists it as C104 (`docs/design/specs/review-file/v1.md:2278`), and C113 covers the single-currency entry the gate would hold back (`v1.md:2287`). The patch ships no test, which is right for a docs-only change, so C4-verify's "unverifiable" result is not a security concern. I reviewed by reading; I ran no reproducer.

<!-- pdca:leaf-complete -->
