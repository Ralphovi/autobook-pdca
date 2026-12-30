Attacker-reachable inputs this diff touches: no code. It changes docs only, but the new R7–R13 are the normative contract for how counterparty memo/name text, the handed-back review file and (from D3) paperless correspondent and tag text are handled.

- NEEDS-HUMAN [impl] — **Low** (reachable only if the user's own ledger holds an odd account name), `docs/design/specs/review-file/v1.md:2791-2792` (open question 38; the same reasoning is at `:1552-1553`). The text says that reading an escaped account as text in a user-written split "never books to another account". That holds only if no ledger account is literally spelled like the escaped form. U+FFFD is category So, so R7 does not bar it, and `_written_split` reads the shown text as the account (`src/autobook/pipeline/review_parser.py:564-565`). Reproduced with `_destinations` and a synthetic chart holding both `Ausgaben:Zeta<U+200B>Markt` (the staged part) and `Ausgaben:Zeta<U+FFFD>Markt`: after changing only the two part amounts and leaving the accounts as written, the split books to the U+FFFD account and not the staged one. The booked account is the one the file showed, so this is not a memo-driven attack. Whether a real Beancount load accepts such a name is unconfirmed, because `beancount` is not installed for this interpreter. The behaviour is the code's and predates this patch; only the unconditional sentence is new. Fix: qualify open question 38 and R11, so that they say the file aborts only where the ledger has no account spelled as shown; otherwise the part books to that shown account, not the staged one.

Checked, no further finding:
- **Forged rows from memo text** (R7, R11; cases C319–C321): the escaped categories, the white-space rule for account and currency columns, and the framing limits match `review_file.py` (`_shown` and `_column` in `review_file.py`, `_decode` in `review_parser.py`). A line break in a memo stays on one description line.
- **`a` only on what is shown** (R11): this matches `may_premark`.
- **Error messages quoting the file** (R13): the parser reasons and decide notes I looked at carry line numbers or row IDs, not file text.
- **Privacy of the hint line** (R12): "model backend" is now in the MUST NOT list (`v1.md:1645`). R12 also bars document content.
- **Availability:** the unbounded length of the hint line is now recorded as open question 43 (`v1.md:2801`). It is reachable only once D3 (#41) builds that line.
- **Example and case data:** E7 and C300–C333 use visibly synthetic names, amounts and IDs.

The missing red→green (`C4-verify` exit 77, docs only) is not a security finding. I did not run the criterion 7 validators or the test suite.

<!-- pdca:leaf-complete -->
