Attacker-reachable inputs this diff touches: **the review file as handed back** (threat model, *Where untrusted input enters*, item 5), and **the ledger as other writers leave it** (item 4: an entry or an `open` directive changed between review and `decide`). Staged account names reach the renderer too. Memo and payee text, model output, paperless data and network paths are not touched.

## Findings

**No finding.** Nothing here needs `[impl]` or `[human]` action from the security lens.

## What was checked

- **Untouched part of an edited split** (`src/autobook/pipeline/review_parser.py:582`, `:620`). Could a saved column book to an account the user did not mean (would be Critical)?
  - The staged account is used only for the same posting number and the exact shown text.
  - Parts shown alike with different staged accounts are left out, so they are read as typed text. Deleting a part and renumbering therefore does not carry an account to the wrong part.
  - The result still passes the chart, Equity-root and source-account checks, and the exact zero-sum check in integer cents. No float is involved.
  - Tests: C324 (also with an account in the chart named exactly as the column shows), C340, C358, C359 and C373. They include the hostile cases, not only the friendly one.
- **Placeholder names** (`src/autobook/pipeline/review_file.py:611`, `src/autobook/pipeline/review_parser.py:474`, `:523`). Could `(split)` or `(none)` change the row's structure or get approved?
  - The older-review form is accepted only as "left as written". `a` on it still ends in the chart check and aborts.
  - With posting lines under the row, `(split)` is still read as a split the user wrote. Tests: C360, C361, C372, C374.
- **Row comments** (`src/autobook/pipeline/review_file.py:706`). The new wording is built from fixed text, the row ID and part numbers. No account name or memo enters it, so it cannot forge a row.
- **Posting-line limit** (`src/autobook/pipeline/review_file.py:967`). The count is checked before any posting line is built. The error names only a proposal ID that matches the pattern, and `src/autobook/cli.py:619-624` passes on no other exception text. Tests at 10,000 and 10,001, for a split and for a candidate.
- **G5, create beside an offered entry** (`src/autobook/pipeline/decide.py:340`, `:371`, `:546`). Could an `a` still record a create beside an unchanged entry that is now a regular match (would lead to a double booking, High)?
  - The entries come from the recorded review baseline, not from the text of the saved file, so editing the file cannot hide one.
  - The check comes before the only two outcomes left for a create on an unapplied row, `queued` and `create`. It does not depend on the row's current match or on a typed-over account.
  - Moving the "still only offered" test out of G3 (`src/autobook/pipeline/decide.py:359`) opens no gap for an entry that is as shown: G5 judges the same entry by identity and fingerprint.
  - If the ledger cannot be searched, an `a` that would create is refused and nothing is recorded (C375).
  - `record()` (`src/autobook/pipeline/decide.py:1032`) passes no ledger, so G5 does not run there. It has no caller under `src/`; the CLI calls `decide()` (`src/autobook/cli.py:738`).
  - The refusal texts are fixed strings and quote nothing of the row, the entry or the file.
- **Accepted limits, not raised.** An entry changed since the review still allows a create (C234), and a ledger change after `decide` is not seen until `apply` searches again (#38). Both are stated in the brief or the threat model, and this patch does not make them worse.

Basis: source reading, plus the frozen gate logs. I ran no tests myself. `gate-logs/C4-verify.log` shows 257 tests passing with the fix and 37 of them failing without it; `gate-logs/C4-ci.log` shows the full gate passing.

<!-- pdca:leaf-complete -->
