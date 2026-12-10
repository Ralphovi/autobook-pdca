## Summary
**User impact:** Anyone reading the design documents is told that the project's central assumption has not been tested on real data and that the decision to continue is still open. Both are out of date: the test has been run and the decision is to proceed.

This documentation-only change records the result and the decision in proposal 0004 and in the roadmap.

Reported in [#181](https://github.com/Ralphovi/autobook/issues/181).

## Motivation
The roadmap makes this a decision point: proposal 0004 is accepted or reworked depending on how well mined rules, and then a nearest-neighbour match (kNN), categorise past transactions they have not seen. Later work and the acceptance of the proposal (#92) need that evidence and the decision written down where readers will look for them.

## What to look at
- The new **R1 result** section in proposal 0004, and the status cell of order 3 in the roadmap, which summarises it and links to it.
- The headline: mined rules decide 28.0 % of 21,310 held-out rows at 99.4 % precision. Rules followed by kNN decide 42.0 % at 98.7 %, so 58 % of rows still go on to later stages and the human.
- The numbers are the author's own report from `autobook trial backtest` on a private ledger. Only aggregate counts and settings are published, so they cannot be reproduced from this repository.
- The corpus came from a Beancount ledger built outside the GnuCash conversion. The verified conversion (roadmap order 2) has not run.
- Two sentences in the new section are worth tightening before #92 freezes it:
  - "Token-Bayes cannot abstain": it does abstain on groups it was never trained on. The more precise statement is that it has no confidence-based abstention.
  - "the 1,214 extra rows are 90.7 % correct": rules are mined again for each gate setting, so read this as a ratio of the differences in the totals, not as a measurement of one fixed set of rows.

Merge this before the pull request for #92, which builds on the new section. Refs #92.

## Root cause
Rule mining and the backtest command landed in 7acaca014ae4789153129d6943812443e5e56c5e, which left the decision open until a report on real history existed. That report now exists but neither document carried it, although proposal 0004's first graduation criterion requires the decision to be recorded in the proposal.

## Fix
- `docs/design/proposals/draft/0004-rules-first-mined-from-history.md`: adds `## R1 result` before `## Graduation criteria`, with the run's settings, a results table, findings, limits, corpus origin and **Decision: proceed** (kNN gates `max_distance` 0.4, `min_margin` 0.9).
- `docs/design/architecture/09-build-order-and-roadmap.md`: replaces the "decision is open" clause in the order-3 row with a summary, a link to that section, and a pointer to #92 for acceptance.

No code, thresholds or defaults change. Proposal 0004 remains `status: draft`.

## Verification
- **Claim:** proposal 0004 records the result and the decision.
  **Checked:** `docs/design/proposals/draft/0004-rules-first-mined-from-history.md:236-283`. The heading appears once, directly before *Graduation criteria*, and the precision and coverage figures in the table agree with its own counts after rounding.
- **Claim:** the roadmap agrees with the proposal and no longer says the decision is open.
  **Checked:** `docs/design/architecture/09-build-order-and-roadmap.md:46`. The old clause is gone, the summary figures match the table, and the `#r1-result` link was checked by hand against the heading (the link checker ignores fragments).
- **Claim:** only aggregate data is published.
  **Checked:** all added lines in both files name no account, payee, merchant, creditor ID or institution, and give no per-row or per-month values.
- **Test:** none, as this changes documentation only. `nox -s gate` passes. Before the change, searching for `## R1 result` in proposal 0004 finds nothing and the roadmap contains "no report on real history is recorded yet"; after it, the heading is found once and that phrase is gone.

Fixes #181
