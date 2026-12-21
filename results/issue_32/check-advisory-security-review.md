# Advisory security review — issue 32 / review-file-render

**Untrusted inputs this diff touches:** counterparty text from the OFX file (the staged `name`) and the statement `currency`, read from staging and echoed into the review file (threat model, *Where untrusted input enters*, items 1 and 5). The diff does not touch the ledger, the model adapter, paperless or the review-file parser: the parser is still designed only.

## Findings

No finding on the threat model's severity scale.

## What I checked

- **Can the echoed name forge or shift a row?** Checked `src/autobook/pipeline/review_file.py:438-445` and `:541`. `_shown` replaces every character in Unicode categories Cc, Cf, Cs, Zl and Zp with U+FFFD. `_column` also replaces white space. I checked every code point from 0 to 0x10FFFF against the target build:
  - No character that `str.splitlines` treats as a line break gets through. That covers LF, CR, VT, FF, the separators \x1c–\x1e, NEL, U+2028 and U+2029.
  - No bidi embedding, override or isolate control gets through, and no ESC either, so a name cannot inject ANSI escape sequences.

  The raw memo is never shown: `ReviewRow` has no memo field. The name appears only in the last column, after the account column, which always contains a strong left-to-right character. So right-to-left text in the name cannot visually reorder the ID, status, date or amount columns. Each row starts with an ID generated from the proposal's own ULID (`:672-680`), so text that looks like a row (`AB0000  a  …`) lands mid-line, never at the start of a line.
- **Does the patch test the hostile case, not just the friendly one?** Yes. `tests/test_review_file.py:913-943` covers every echoed field of a typed row (name, rule ID, queue reason, FX legs, destination, candidate narration). `:1135-1146` runs a hostile staged `name`/`raw_memo` end to end through the CLI and checks the line count and the absence of forbidden characters.
- **Can anything be pre-marked `a` by mistake?** No. `may_premark` (`review_file.py:265-316`) requires every gate in `Gates` to be `True`. `_from_staging` (`:719-746`) sets only `unqueued`, so with the staging that exists today every row is `?`. An account or currency that escaping would change is never `a` (`:299-304`, `:319-324`). Nor is an LLM row, a split from below the rules tier, a flagged trade line, or an unconfirmed match. I found no way for text from a statement to get a row pre-marked.
- **Money.** Row amounts must be exact `int` (`:223`). Split postings must balance exactly in integer cents (`:234-241`). `_money` (`:452-458`) formats with integer arithmetic, and `-50` correctly prints as `-0,50`. The only float is the kNN score (`staging.confidence`), and it never touches money.
- **What reaches stderr.** `cli.py:393-406` turns any `TypeError` or `ValueError` into `UnshowableRowError`. That error names the proposal ID only, and only when it matches `^AB-…$` (`review_file.py:749-757`). The tests at `tests/test_review_file.py:1185-1227` cover a bad amount, a bad date, a non-text name, a forged proposal ID and a name that is not UTF-8. The stdout-failure message quotes only the `OSError`.
- **What staging records** (`staging.py:645-665`). Each review row records its row ID, revision, FX-gate results and baselines as JSON, all inside one `BEGIN IMMEDIATE` transaction. No memo or name is recorded. The NULL `version_tuple` carries a `# deferred: #46` marker, so under AGENTS.md it is settled. The missing writer lock is the scoped exception AGENTS.md now records (#38).
- **Committing before writing stdout.** `review-file` records the review and only then writes the file. If stdout is closed, the review is recorded but the command exits 2 (`cli.py:410-412`). That leaves an orphan review no file can reference. It is not a refusal under the threat model, and it cannot cause a booking.
- **Performance.** `_row_ids` (`review_file.py:672-680`) ends at the full ID length because proposal IDs are unique. Layout and escaping take time in proportion to the input, so a large staged input cannot cause disproportionate work.
- **Boundaries.** The diff adds no `beancount`/`ofxstatement`/`gnucash` import, starts no program and opens no network connection. `review-file` opens no ledger.
- **Gates.** C4-ci, C4-verify and C4-testenv-collect pass, and T2 shows the threat model was updated (its *Review file* bullet now describes this build).

<!-- pdca:leaf-complete -->
