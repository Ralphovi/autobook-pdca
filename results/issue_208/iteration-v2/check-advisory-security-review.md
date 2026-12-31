# Security review (advisory): issue 208, held-match exception at `decide`

**Attacker-reachable inputs this diff touches:** no code path, since the patch changes documentation only. It does change the *designed* rule for two inputs the threat model lists: the review file as handed back (item 5) and concurrent ledger edits by other writers (item 4). I reviewed the rule as a specification of those paths.

**Result: no finding on the threat model's scale, and no NEEDS-HUMAN item.** Nothing was executed, because there is no runnable behaviour to reproduce. The conclusions come from reading the patched text against `docs/design/specs/review-file/v1.md`.

## What I checked

- **A stale review file brings back a match the user withdrew or rejected** (would be High or Critical). Input: a review holds match Q, the user rejects the row with `x` or chooses R, then hands back the older file, or that file without the row. `docs/design/proposals/draft/0005-beancount-ledger.md:1570-1579` requires the row to be still `approved` with that match, otherwise exit 5 with nothing recorded. This agrees with `docs/design/specs/review-file/v1.md:933-944` and C205.
- **Leaving a row out counts as approval.** `docs/design/proposals/draft/0005-beancount-ledger.md:1776-1785` puts an omitted held row in the batch. That is limited to a match the user already chose, that the named review recorded as held, and that the row still holds. "A stored approval is never a substitute for the file being applied" is unchanged (`:1787-1788`).
- **Another entry takes the match's place at `decide`.** Input: after the review, someone adds a further copy, edits a copy but keeps its `autobook-id`, or deletes every entry of that identity. Each refuses the file (`:1573-1579`). The count is per identity, "whatever else shares the line", so an entry of another identity with the same fingerprint cannot raise the limit. This agrees with `v1.md:952-960` and C209.
- **The exception reaches the later checks** (High: a matched row applied while its identity resolves to more than one entry). It does not. `:1580-1581` keeps "exactly one entry" at apply, in the read-back, in recovery and in `autobook resolve`. `:1851-1853` (§10.3 step 3) is untouched, and `:3653-3654` queues the row at apply while the copy exists.
- **The exception drops the predicate or claim check.** The text relaxes only the number of entries. The predicate and "unclaimed by another row" conditions at `:1562-1564` still apply, and `:3657-3658` runs "the same check" with only that exception.
- **An `m` on a shared line picks an entry silently.** `:1540-1542` aborts the parse, including where the entries have different identities. This agrees with `v1.md:422-431` (R2).
- **A retry after apply.** `:1570-1571` exempts an `applied` row, so handing the same file back is a no-op and books nothing again. The case raised in round 1 is closed.
- **Privacy, money, documents, model output.** The patch touches no rule about them. It adds no memo, IBAN or fixture data.
- **Test coverage.** The patch ships no test, as the brief expects for a documentation change. The hostile cases above are already specified as C32, C200, C205 and C209 for the implementation to test.

## Note (not a finding, no action required)

- `.oss-scanner/threat_model.md:873-876` states the count and fingerprint limits, but not that the row must still be `approved` with that match. It refers to proposal 0005 §8.2, which does state it, and the brief asked for a short clause, so the two do not contradict each other. If the clause is edited again, adding "while the row is still `approved` with it" would let a reader judge the stale-file case from the threat model alone.

<!-- pdca:leaf-complete -->
