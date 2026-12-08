# Advisory security review — issue 31 / staging-dedup-and-overlap

**Untrusted inputs this diff touches:** OFX file contents (lines' date, amount, currency, NAME, MEMO, and the FITID, both bank-supplied and synthesised; threat model *Where untrusted input enters* items 1 and 3) and the driver's producer string (item 2). They reach dedup, the overlap rule, the balance-chain sum, the memo-format reason and the staging store. The staging-schema upgrade and `pending_queue`/`status_counts` are not on an attacker path: the store is trusted local state, and code already running as the user is out of scope.

## Findings

No finding. I found nothing at any severity on the threat model's scale. Below is what I checked, and why each path holds.

- **A forged or changed line in an overlap cannot be admitted or merged.**
  - `src/autobook/pipeline/admission.py:1059-1083` (`_matched`): currencies both statements carry must match exactly (`==`), counting repeats.
  - Carried against observed is a containment check, in the right direction for each arrival order.
  - A currency neither statement carries fails closed whenever the IDs are synthesised.
  - Every path in `_overlap` that does not return raises `_Reject` (`admission.py:1021-1053`). The memo-format branch only changes the reason. It can never admit.
  - Tests: `tests/test_staging.py:207,232,310,347,439,444,550` cover one changed line, a wrong count, a missing observed line, the neither-carries case in both orders, and bank IDs matched both ways.
- **A new line cannot silently attach to a staged proposal outside the compared days, so a line cannot be lost.**
  - In the synthesised path, `_dedup` (`admission.py:955-999`) reuses a proposal only when the whole tuple matches, date included.
  - `_lines_inside` (`admission.py:927-934`) keeps every admitted line inside its statement's coverage. So a reused proposal's date is always a day both statements cover, and `_matched` compares it there.
  - `taken` stops one proposal from serving two lines. Any leftover key that collides with a staged one still rejects (`LINE_KEY_STAGED`, `admission.py:998`).
- **A bank ID with changed facts cannot be reused.**
  - `admission.py:972-978` rejects the whole statement when a staged ID's date, amount or currency differs (`CONFLICTING_LINE`).
  - A differing name or memo goes only into `statement_lines` (`staging.py:584-592`), through bound parameters.
  - The overlap still matches IDs both ways on shared days, so an extra or missing ID rejects.
  - Tests: `test_staging.py:420,428,444`.
  - In a periodless chain, `PERIODLESS_EARLY_LINE` runs before `_dedup` (`admission.py:1219-1221`), so a staged ID can never be reused there. This keeps `withdraw` (`staging.py:604-611`), which deletes by `statement_checksum`, from removing a proposal another statement belongs to. Test: `test_staging.py:474`.
- **No line is staged twice, and the balance sum counts each line once.**
  - `(source_account, line_key)` is the primary key (`staging.py:97`). `admit` inserts a proposal only when none is held (`staging.py:561-587`).
  - `_View` keys lines by proposal (`admission.py:584-590`), so a line two exports hold is summed once. Dropping an overlapped line is caught by the overlap rule first.
  - Tests: `test_staging.py:568,582,590,705`.
- **The producer string reaches only the reason text, and only after a rejection is already decided.**
  - `_memo_format` (`admission.py:1100-1111`) accepts digits only, so no text can enter the recorded reason or standard error.
  - It never converts the digits with `int()`, so a very long token cannot raise. Test: `test_staging.py:535`.
  - An over-long token makes the stored reason about as long as the producer string, which is already stored as it is. Resource use is proportional to the input: not a finding.
- **The schema upgrade is safe.**
  - It runs in one `BEGIN IMMEDIATE` transaction and only adds tables and columns (`staging.py:315-340`).
  - Any other version is refused.
  - The only SQL built with an f-string is the `SCHEMA_VERSION` constant. Every other query binds its parameters.
  - Tests: `test_staging.py:779,802,816`.
- **The two new queries match the threat model's out-of-scope exclusion.** `pending_queue` and `status_counts` (`staging.py:665-688`) are read-only and use `IS NOT 'out_of_scope'`, so rows not yet dispositioned (NULL) still appear. Test: `test_staging.py:827`.
- **No privacy or boundary change.**
  - No new import of `beancount`, `gnucash` or `ofxstatement`.
  - No new dependency.
  - No float on a money path: amounts stay integer cents, and sums are Python `int`.
  - Memo text goes only into staging, which already holds it, and never into a reason, log or model request.
  - The fixtures are built by the synthetic OFX builder.
- **Gate evidence.**
  - `gate-logs/C4-verify.log`: red without the fix (77 of 430 failed), green with it.
  - The threat model's admission bullet and severity bullet are updated to the as-built rule (`T2-threat-model`).
<!-- pdca:leaf-complete -->
