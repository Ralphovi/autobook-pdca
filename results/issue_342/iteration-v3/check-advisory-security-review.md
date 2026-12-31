**Attacker-reachable inputs this diff touches:** the review file as handed back (threat model, *Where untrusted input enters*, item 5: account columns, posting numbers, statuses, and older reviews saved late), and the ledger's other writers (item 4: `open` directives and entries that changed since the review). No memo, OFX, model, pack or paperless input reaches a changed decision.

## Findings

- NEEDS-HUMAN [human] — **Low** (reachable only with two look-alike accounts the user opened) — `src/autobook/pipeline/review_parser.py:582` (`_untouched_parts`), used in `_written_split` — **two parts shown alike do not always abort: one can move to the other's account.**
  - *Input and who controls it:* the user's own amount edit on a proposed split, plus an account name in the ledger that holds a literal U+FFFD. A counterparty cannot cause this.
  - *What goes wrong:* a part shown like another part with a different staged account is read as text. If the ledger has an account spelled as shown, that text is a valid account, so the part changes account without the user touching its column.
  - *Reproduced* through `review-file` and `decide` on a synthetic ledger that opens both accounts. The split is `.1` = `Expenses:Zero<U+200B>Width` at 10,00 and `.2` = `Expenses:Zero<U+FFFD>Width` at 20,00. Saved with `a` only, `.1` is approved to the U+200B account. Saved with `a` and amounts 11,00 and 19,00, the exit code is 0 and **both** parts are approved to the U+FFFD account.
  - *Why a human:* `v1` (R11, C359) and the threat model both allow this, and the file does show the account that is booked, so the code follows its rule. But the brief asks sign-off to confirm that "two parts shown alike abort", which is not true in this case. Either accept the exception, or rule that such a part always aborts. No test covers the case: `test_c359_parts_shown_alike_are_read_as_text` uses a chart without the U+FFFD account.

No other finding.

## What I checked

- **G5 (create beside an entry that is now a regular match), `src/autobook/pipeline/decide.py:362`.** It uses the review record, the loaded ledger and the configuration, never the file's text. It runs after the "edit kept" and `confirm` outcomes and before both `create` and `queued`, so I found no path where `a` on a pending, approved or skipped row records a create without passing it. `_Ledger` now also loads rows that hold no match, so a match that was given up or never held is still judged. Dropping G3's third condition opens no gap, because G5 covers the same entries and more.
- **Placeholder names, `review_parser.py:474` and `:523`.** A staged `(split)`, `(none)` or `(orphaned match)` never becomes bookable. I probed a split with `(none)` and `(split)` parts and edited amounts: exit 5 at `a`, `?` and `s`. A row whose staged account is `(split)`, saved with `a`: exit 5. The same row with a split the user wrote under it books exactly the typed parts.
- **Untouched parts.** The staged account is used only when both the posting number and the shown column match. It still passes the chart, Equity and source-account checks at every status.
- **Posting-line limit, `review_file.py:1075`.** The check runs before the row is rendered and nothing is recorded. An oversized entry or split now stops the whole review with exit 2; before, the file was written and `decide` then refused it. The brief rules this.
- **Privacy.** The new refusals are fixed texts by row status, and the limit error names only the proposal ID. No memo, name, account or amount is quoted. The test data is synthetic.
- **Money.** The changed lines add no float and leave the integer-cent sum check as it was.
- **Tests.** The security-relevant cases are covered (C364 to C370 for G5, C360, C361 and C372 for placeholders). I ran `test_review_refusals.py`, `test_review_candidates.py` and `test_decide.py` against the target: 333 passed.

Limit of G5, documented and not a finding: it judges the moment `decide` runs. An `open` directive changed after an accepted `a` is caught only by `apply`'s second search, which is not built yet (#38).

<!-- pdca:leaf-complete -->
