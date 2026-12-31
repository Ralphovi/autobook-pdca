**Attacker-reachable inputs this diff touches:** none in code. The patch changes design prose only (proposal 0005 §8.2 and §12 *Status*). The rule it words governs one untrusted input, the review file as handed back (threat model, *Where untrusted input enters*, item 5), and which ledger entry an `m` can bind to. I reviewed the wording for that.

## Findings

No finding.

## What was checked

I checked by reading; nothing was executed. "0005" is `docs/design/proposals/draft/0005-beancount-ledger.md`.

- **The change narrows what is accepted.** `0005:1557-1564` limits `m` to the line of a candidate that has its own ground, and aborts (exit 5) on a new `m` on a sibling line. Read per row, the old text let a user bind a line to one of several ambiguous single-currency entries only because a multi-currency one stood beside them. Whoever causes such a coincidence (a counterparty's amount and date, or a plain accident), the new text closes that path.
- **The added ground opens no new path.** "The FX-leg gate would hold back the candidate's own postings" comes from §7, which already makes such a match a chosen match needing `m`. It is never matched automatically, and `m` opens that one line only.
- **"The same choice seen again" is not a bypass** (`0005:1564-1566`). It points to the paragraph's existing rules. The recorded identity must still resolve to exactly one unclaimed entry with the review fingerprint shown, at `decide`, at apply, in the read-back and in recovery. The one exception is the held match at `decide`, which this patch does not change. An entry edited or swapped after the review is still refused.
- **The rows that take `m` on every line are not widened.** These are trade-screen rows, multi-currency sources and rows the gate holds back, as before. `0005:1568-1570` ties "holds the row back" to the postings proposed for the row, so a candidate's own verdict cannot open its siblings. If an implementer read "proposed" too narrowly and left out a destination that currency validation discarded (§7 counts it), `m` would be refused, which is the safe direction.
- **§12 does not reopen the per-row reading.** `0005:3074-3076` defers to §8.2 for the FX confirmation.
- **The existing code already behaves this way.** `_check_m` in `src/autobook/pipeline/review_parser.py:778` accepts `m` under `fx_confirmation` only where the line's `fx_offered` is true, or for the same choice seen again. `_offer` in `src/autobook/pipeline/review_file.py:347` tests the row's own grounds before a candidate's. The patch leaves no built check looser or stricter than the design.
- **Test coverage.** A docs-only patch has no test to judge. The hostile case is already specified as C104 in `docs/design/specs/review-file/v1.md:2278`: `m` on a single-currency sibling gives exit 5.
- **Privacy, money and crash safety.** The patch adds no memo, IBAN, credential, fixture, amount handling or write path.

The gate evidence agrees: `C4-ci` passed, and `C4-verify` is unverifiable because the patch ships no test, which the brief expects. The specification's open question 23 still says 0005 can be read two ways. The brief tracks that at #197, so it is not raised here.

<!-- pdca:leaf-complete -->
