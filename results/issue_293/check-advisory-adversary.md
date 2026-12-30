# Adversarial review: issue 293, iteration 8

Verdict: G3's exception and the outcomes of C230 to C239 were not refuted. One low-severity finding on the comment of an offered match.

## Finding

- NEEDS-HUMAN [impl] — **Low. In C231's own setup, the comment tells the user that typing one of their own accounts only queues the row, but the most likely account makes the whole file exit 5** (`docs/design/specs/review-file/v1.md:1428-1433`, C231 at `:2823`, example wording at `:2040`).
  - *Failing case:* C231, the variant with no account proposed. The row shows `(none)`, and the comment says that with one of the user's own accounts `a` "then at most queues the row". The user types `Aktiva:Bank:Tagesgeld`, the account shown on H's candidate line. The configuration now lists EUR and GBP for it, so the FX-leg gate holds the leg as "two currencies" and excludes it. An account typed over that the gate excludes refuses the file (`docs/design/proposals/draft/0005-beancount-ledger.md`, §7, "An account the user typed over that the gate would put out of scope aborts the parse (exit 5)"; `src/autobook/pipeline/review_parser.py:918-919`). Every other decision in the file is lost with it.
  - *Checked:* I ran `fx_gate.held_legs` and `excludes` on this row. `Tagesgeld` with EUR and GBP is excluded. `Sparbuch` with EUR alone, the only own account C231 types over `(none)`, is not, so the case misses this.
  - *Why it matters:* the section's own rule is that the comment must not recommend an edit `decide` refuses (`v1.md:1394-1395`). The text names only one such refusal, a row whose own source account is multi-currency (`:1431-1433`). It omits a typed account that is itself a multi-currency source, and one whose `open` names only other currencies. "At most queues" is a hedge, but a user cannot read "the file is refused" from it.
  - *Fix:* in the rule, name the accounts the FX-leg gate excludes as refused too, and have the comment say that such an account cannot be typed. Adjust the example wording, and add `Tagesgeld` typed over `(none)`, exit 5, to C231. No rule or outcome changes.

## Evidence

- The red→green proof is textual only, as the brief says. On the base, `v1.md` has 0 lines with "C230" and one *Left open* bullet on this conflict; patched, it has 29 and none. The target's diff is identical to `patch.diff`.
- C4-verify is unverifiable (exit 77, `gate-logs/C4-verify.log`), which the brief and the sign-offs expect. C4-ci passed, but its tests exercise none of the new rules: it shows that the documents lint and link, not that the rule is right. I did not re-run `nox`; I read its log. All reference-style links in `v1.md` resolve.

## Attempted and not refuted

- **G3's three conditions** (`v1.md:1054-1083`): tried no line with the recorded identity (C235), a second candidate that is not offered (C237), a copy on a line of kind `e` or on no line (C233), one of two copies no longer offered (C233), an entry deleted after the review (C234, G4), and the offer `full` (C239). Each has one outcome, and the text and the cases agree.
- **The older review** (`v1.md:1110-1144`, question 57): the refusal is now limited to a `pending` or `approved` row with a `search` match and the account unchanged, and three gaps are named in a list marked as incomplete. The remaining double bookings are settled at sign-off, so I do not raise them again.
- **The other comment rules** (`v1.md:1405-1449`): the `u` that has to be cleared, the fixed trade line, the posting line of a split part and the copy outside the window agree with `_check_u`, `_check_m`, `_destinations` and `_Chart.searches` in `review_parser.py`.
- **Claims about today's code** (question 58): `propose` stores no account on a matched row (`src/autobook/pipeline/disposition.py:399-407`), `decide` refuses any file with a candidate line, the parser accepts an account typed over `(none)` on a trade line (`review_parser.py:516-519`), and no clearing account can be configured before #127 (`disposition.py:454`). All four hold.

<!-- pdca:leaf-complete -->
