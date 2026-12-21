# Ralphovi/autobook#32 — 6a — Review file: render (OPEN)

> Fetched from the tracker 2026-12-10 for the #126 plan revision (issue body and human comments; bot triage comments omitted).

**Goal.** Show proposals as a text file, pre-marked only where the gates passed.

## Scope
- Rows that passed the gates are `a`; everything else `?`; LLM rows always `?` until measured.
- `autobook review-file` writes the file to standard output and starts no editor. Where the file lives and how it is opened is the driver's decision.
- Shows method, top kNN candidates and a reserved document-hint line; never document content. Accounts in colon form, as in the ledger.

## Done when (red→green)
A synthetic staged batch renders the expected file; a row that failed a gate is never `a`.

Synthetic data only: no real statement, memo, IBAN, document or correspondent name in any fixture.

**Depends on:** #31

**Design:** [proposal 0005](https://github.com/Ralphovi/autobook/blob/main/docs/design/proposals/draft/0005-beancount-ledger.md) (§12), [architecture ch.5](https://github.com/Ralphovi/autobook/blob/main/docs/design/architecture/05-building-block-view.md) (5.2, 5.5)

**Added after review of PR #101:** every row shows its currency next to the amount.


**Added after the local review rounds on PR #101:** a split row shows every posting, the source posting first, on lines carrying the row's ID and a posting number (`c27b10.0`, `.1`…), with ledger signs.

**Added after #120 and #123 (§7, §18.1):** a row the FX-leg gate holds back
shows its gate result. On a multi-currency source, and wherever a rule-excluded
row has a candidate, the row is shown for `m`. A row with evidence that defers
a closing-balance assertion is shown for an evidence-only "unrelated"
decision. Neither ever offers a create. A recognised trade line shows its
clearing destination as fixed. The exact representation is the review-file
specification's (#126).

