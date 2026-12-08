# Adversarial review: issue_160, round 9 (cross-kind nesting past the depth limit)

**Scope of this attack.** I targeted the round-9 carry-forward: holds must survive the nesting limit, whatever kind of element does the wrapping. I attacked the parser directly (`read_statements` → `Refused.scanned`) against `$PDCA_TARGET`. I did not rely on build-notes.

**What I ran.**
- **Wrappers around each element (≈9,000 cases).** I wrapped the marked record, the closing balance, the statement, the account, the transaction list, `OFX` and the message set in random mixes of 1–5 kinds out of 23. I tried depths 39, 40, 41, 45, 60, 77, 120 and 200, with closing tags that were proper, missing, or mismatched (`</XWRAP>`). I compared each against the same nesting at 30.
- **Junk nesting inserted elsewhere (3,000 cases).** I inserted junk nestings at every tag boundary of the file.
- **Crash fuzz (40,000 tag-soup files).** I looked for uncaught exceptions.
- **Cost (2 MB hostile files).** I measured time and memory.

**Results.**
- With wrappers around the element, no marker and no closing balance was ever lost. With statements among the wrappers, only the identity the marker is attributed to moves.
- The tag-soup fuzz found no uncaught exception.
- On 2 MB hostile files, peak memory stayed at 1.0–2.1× the file size and the time at about 1 s.
- The gate logs agree: C4-ci 1332 passed, 1 skipped (gnucash, unrelated); C4-verify red 586/591, green 591.

One real hole remains:

- NEEDS-HUMAN [impl] — **A correction record dropped at the depth limit is ended early by any later stray closing tag, so its correction marker is lost.** This breaks the module's own claim (`src/autobook/pipeline/statement_source.py:54-62`, "wrappers of any depth and of any kind … hide no record").
  - **Mechanism.** `_let_go` drops the record first, because a record is an "idle" level (`statement_source.py:886`, `:914-916`). It marks the record's parent `opaque`, since `STMTTRN` is in `_AGGREGATES` (`:924`). `close` then ends that hidden level at the next closing tag of **any** name (`:946-951`; this is the designed rule at `:76-78`). Any `CORRECTACTION`/`CORRECTFITID`/`REVERSALFITID` after that point is read in `BANKTRANLIST` with `record = None`, and `_mark` drops it (`:754-761`).
  - **Concrete failing case.** Take the second record of the test's own `HELD`/`jan(...)` file. Insert this immediately before `<CORRECTACTION>DELETE`:
    - `"<BANKACCTFROM>"*34 + "</BANKACCTFROM>"*34 + "</FOO>"`
    - `LEDGERBAL` or `STMTRS` instead of `BANKACCTFROM` behaves the same, and `</NAME>` works as the stray tag too.
  - **Results by depth.**
    - Depth 30 and 33: a Scanned with `markers=True`.
    - **Depth 34: `markers=False` on every Scanned.**
    - Depth 35 and 45: `True` again. More levels are hidden there, so one stray tag no longer ends the record.
  - The same happens with no explicit stray tag: insert the nesting right after `<FITID>` of the marked record, with wrappers `CCSTMTRS/INVSTMTRS/STMTRS/BANKACCTFROM` ×45. The leftover `A-9</FITID>` ends the dropped record.
  - The file is refused `NOT_OFX`, so `admission.py:212-213` passes the scan to `_scan`. That records `cash_correction` only `if item.markers` (`admission.py:293-294`), so **no hold is recorded**. The record is intact by the module's own definition: its own tags are read and nothing of the profile is left open in it. The 30-deep file does raise the hold.
  - **Why the tests miss it.** Both depth matrices use a single `DEEP = 45` and never put a stray closing tag after the nesting inside the record (`tests/test_ofx.py:562`, `:631-718`; `tests/test_admission.py:1284-1373`). At 45, extra hidden levels hide the bug.
  - **Possible fixes** (for the builder to choose):
    - a dropped `STMTTRN` ends only at `</STMTTRN>` (or at the end of the statement);
    - or, fail-closed, a correction marker read outside any record in a file already `broken` counts as `loose`/for `found`.
  - **Regression tests to add:** depths 34 and 45, each with `</FOO>` and with the `<FITID>` placement, asserting the `cash_correction` hold through `propose`.
  - I proved this at parser level only. Beancount is missing from my sandbox, so `propose` end to end could not run. The admission path from `Refused.scanned` to `_scan` is deterministic, so the missing tool does not make the result uncertain.

- Not a refutation, no action proposed: in a file that nests **statements inside statements** among the wrappers, crossing the limit can change *which* identity a `cash_correction` hold is attributed to, without losing it.
  - Example: `BANKTRANLIST` wrapped in `CCSTMTRS/BAL/LEDGERBAL/BANKACCTFROM` ×60 moves the marker from `identity=None` to a card identity with no `ACCTID`.
  - `statement_source.py:85-89` documents this ("only where all the elements open below … 38 of them … are such elements"). No hold is cleared or consumed in this child (0005 §11 `correction_holds`: "no clearing path in v1"), and the file is a multi-statement refusal either way.
  - I mention it only so the human knows the test's own "same as shallower" invariant (`tests/test_admission.py:1373`) does not hold in general.

- I tried and failed to break these, so I raise no finding on them:
  - a conflicting closing balance or an account lost behind wrappers of any kind or mix;
  - an uncaught exception on random markup;
  - memory or time growing worse than linear;
  - the earlier fixes for unclosed NAME/MEMO text, the declared encoding and the scan's staging-read count. I did not re-break these, though the fuzz did not target them.
  - Three of the five "losses" the insertion fuzz reported were artifacts of the wrapper cycle: they reproduce at depths 29 and 31 too, below the limit. The fourth was a pure attribution shift (no marker lost), so I discarded those four. The fifth is the finding above.

<!-- pdca:leaf-complete -->
