## Review rubric & protocol

Authors self-review against this before requesting review; reviewers judge
against it. The repo's written conventions are the arbiter, not reviewer taste.
When a defect class recurs, it graduates to a gate and drops out of review scope.

### Recurring defect classes (MUST check when the diff touches the surface)

- *Money*: any float in a monetary path; a float reaching `Decimal`; a
  rules-file amount written as `value: 12.50` instead of integer `cents:`;
  rounding that does not preserve the exact-sum property; a posting written
  without an explicit amount; the sum left to Beancount's tolerant check; a
  currency assumed rather than read from the statement and checked against the
  accounts' `open` directives.
- *Ledger writes*: a row written that was not marked `a` in the saved review
  file; a write to any file but the owned file; any directive but a
  transaction; a write to an entry Autobook did not create; the owned file
  regenerated instead of appended to; a replace without the compare, or one
  that is a plain rename instead of a checked exchange; a row reported applied without a
  read-back and the assertions; a failed read-back or assertion that leaves
  the batch in the ledger; a refusal that changes a ledger file.
- *Admission*: a statement partly admitted; a line staged from a rejected
  statement; a rejection without a recorded reason; a statement "repaired"
  instead of rejected; the same file admitted twice; a rejected file refused on its checksum
  without being checked again.
- *Ledger leads*: a statement completed with a line not `applied`, with an
  unevidenced posting in its period, or with its closing balance deferred; a completed statement's rows read after
  completion or kept as a log; an entry on or before an account's bookmark
  offered as a new match candidate; a bookmark repaired instead of reported;
  a cash account bookmarked or reconciled.
- *Idempotency*: a path that can create an entry twice after a crash between
  "file replaced" and "marked applied"; an interrupted batch marked applied
  because its IDs are in the ledger, without the journal's read-back and
  assertions, or validated against the restarted load instead of the journal's
  baseline; a rename not ordered after a durable journal; an `autobook-id` written to a matched
  entry; a value that does not match the proposal-ID pattern treated as
  Autobook's; a missing entry silently re-created; an `apply` or `undo` that
  runs without the writer lock; an undo that removes
  without checking both the staged `create` row and the owned file.
- *Double-booking*: a transfer booked from both statements, or a second side
  classified instead of matched or queued as "pending transfer"; a bank line
  paid through a payment provider in `account` mode classified as an expense
  rather than matched to the provider's statement; a `match_existing` search on the target account, or one
  that picks between several candidates; a match on the amount without the
  currency, or one not re-checked against the date window at apply; a claim that is not per source account
  (the second side of a transfer unable to match, or one posting matched
  twice); a matched entry identified by file
  and line.
- *Boundary*: `beancount` imported outside the ledger package; `ofxstatement`
  or `gnucash` imported anywhere; ledger text
  parsed outside the ledger package; Autobook starting an editor, the
  converter or any other program (the one `secret-tool lookup` that reads its
  own credential excepted, *The ledger-package boundary*).
- *Documents*: a statement line or amount taken from anything but the OFX
  file; a document link that changes an amount, date or account or creates a
  posting; a link written to a matched entry; a decision read from the
  paperless stamp; document content or a correspondent name in staging, a log
  or a model request; a downloaded file outside `$XDG_RUNTIME_DIR`, readable by
  others, or left behind after a failure; a document-keyed rule acting without
  a confirmed correspondent association.
- *Out-of-scope rows*: silently queued instead of dispositioned `out_of_scope`,
  or counted in coverage and drift metrics — either one degrades the drift
  detector until it stops catching real drift.
- *Abstention erosion*: a change that makes a novel merchant look familiar; a
  threshold widened without backtest evidence; a synthetic row reaching the
  index; an LLM row pre-marked before shadow mode has measured `method=llm`; an
  ambiguity-flagged row pre-marked by a tier below the flag; a rule `priority`
  that reorders tiers.
- *Failure granularity*: a per-row problem that halts the batch; a
  statement-level problem that stages some lines; a batch-level problem
  (coverage drop, LLM-fallback spike) that still writes.
- *Privacy*: a raw memo crossing the adapter boundary; a remote backend
  receiving a token outside the rule packs and allowlist, or an account name; a
  counterparty IBAN in shareable data; a credential in config; a transaction in
  a test fixture drawn from a real statement or a real ledger.
- *Licence*: a new dependency under Apache-2.0, GPL-3.0 or another licence not
  compatible with GPLv2.

### Reviewer protocol

- **DCO**: the `dco` status check is the sole authority. Do not report
  `Signed-off-by` findings from your own commit inspection — the SHAs a review
  context exposes are often GitHub's synthesized merge-preview commits, and this
  finding class is reliably a false positive.
- **Deferrals are settled**: a finding answered with "Deferred — tracked in #N"
  (or an in-code `# deferred: #N` marker) is resolved for review purposes. Raise
  the tracking issue instead if the deferral itself seems wrong.
- **Out of scope**: a real finding outside the PR's stated scope gets a
  decline-with-issue-reference, not an in-PR fix.
- **Definition of done**: the gate green plus **one** deep, multi-pass review
  whose findings are each fixed or rejected with a recorded reason. Do not
  iterate review rounds chasing silence.
