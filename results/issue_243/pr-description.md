## Summary
**User impact:** Once you accept a mined rule, it keeps pre-marking matching
rows as approved however often you correct its proposals in review. A rule
that has gone bad keeps getting the same rows wrong until you find it and edit
the rules file by hand.

This PR makes a mined rule that review has corrected lose its pre-marking
without anyone editing the file. It is offered again by `trial mine`, measured
on evidence that includes the corrections, and regains pre-marking only if that
evidence still meets both of the bars you set.

Reported in [#243](https://github.com/Ralphovi/autobook/issues/243).

**Merge order:** this PR is stacked on #249, which is stacked on #248. It can
merge only after #248 and then #249 have landed on `main`. Until then it stays
a draft, and its diff is best reviewed against #249's head.

## What to look at
- A correction you record in review against a rule's proposal is now counted
  per rule. One correction after the latest acceptance marks the rule stale.
- `rule_staleness.stale_rules()` returns the stale set. Passed to
  `rules.classify(..., not_auto=...)` it stops the rule pre-marking, and the
  rules file stays byte-identical. No production caller passes it yet: wiring
  it into `propose` is #232, so the effect is visible at the `classify` level
  here.
- `trial mine` writes a stale rule's line flagged `stale:N:C` (N times
  accepted, C corrections counted), and each row review corrected away from the
  rule is listed under it as a `# disagrees` comment and counts as a miss.
- `rules accept` on a flagged line records a new acceptance. It lifts the
  suspension only when the line's numbers meet both bars.
- To try it: `tests/test_rule_staleness.py` builds synthetic rules files,
  corpora and staging stores in `tmp_path` and drives `review-file`,
  `decide --from`, `trial mine` and `rules accept` through the real CLI.

## Root cause
Nothing counted corrections against a `rule_id`. `human_correction` was
written by `decide` and never read back per rule, so an accepted rule's `auto`
had no way to change short of editing the file, and re-mining over an unchanged
corpus could not reflect the corrections.

## Fix
- **Count.** `decide` counts each correction against a rule in the transaction
  that writes it (`src/autobook/pipeline/decide.py` `_counted`, called from
  `record` and `decide`; `Store.count_corrections` in
  `src/autobook/staging.py`). Only a changed `saved` account on a row proposed
  by a rule counts. A rebind, a reject that only replaces a match, and a
  correction saved again unchanged do not. A withdrawal never lowers the count.
- **Schema v4** (additive, on v3): a `rule_corrections` table, plus
  `corrections_baseline` and `suspended` on `rule_acceptances`.
  `propose` and `review-file` upgrade an older store as they open it, and
  `rules accept` upgrades it in the transaction of its records. `decide` and
  `trial mine` read an older store as it is. On a store older than v4, `decide`
  refuses with exit 2 (also under `--check`) a decision that would record a
  correction against a rule, since it could not count it.
- **Stale set.** `src/autobook/pipeline/rule_staleness.py`: a mined rule is
  stale if its count is above its latest acceptance's baseline, if that
  acceptance left it suspended, or if it has no acceptance record.
- **Re-measure.** `trial mine` flags a stale rule `stale:N:C` and adds each
  row review corrected away from the rule as one covered, not-correct row
  (`src/autobook/pipeline/trial.py`, `rule_candidates.py`). The check value
  covers the flag, so an edited or removed flag is refused as an edited line.
- **Re-accept.** `rules accept` (`src/autobook/pipeline/rule_accept.py`)
  records the acceptance with C as the new baseline and appends nothing where
  the rules file already holds the rule. It lifts the suspension only if the
  numbers meet both bars, and never raises a written `auto = false`. The file
  is refused (exit 5, with a line number and a fixed reason that names no
  account, token or creditor ID) if the offer is older than the current
  acceptance count, the rule was deleted, a correction was made after the offer
  was saved, the target or any non-measured field was edited, or a bar is lower
  than the one the rule's latest acceptance was held to.
- **Corrected before any acceptance measured it.** An unflagged `a` on such a
  rule is refused. Its flagged `stale:0:C` line records an acceptance but never
  lifts the suspension, and a rule appended from it is `auto = false`.
- **Stale rules that are not offered** (mining no longer finds them, or the
  user rejected their line at the same numbers) stay suspended. Standard error
  names each by its mined rule ID, which is a hash. Any other ID is counted and
  never named.
- **Docs.** Chapter 5, chapter 14 and `.oss-scanner/threat_model.md`.

Known and accepted: a corrected row the user later books into the ledger by
hand and re-exports can count twice, once from staging and once from the
corpus. That only keeps a rule suspended longer. Chapter 5 states it.

## Verification
Checked on the branch this PR targets (`pdca-integration/main-rd25cefd884af`
at `40cbe9c`, which folds #248 and #249), then on the patched tree.

- **Claim:** a mined rule that review corrects drops out of pre-marking with no
  edit to the rules file.
  - **Checked:** `src/autobook/pipeline/rules.py:630-637` and `:709-710`
    (`classify`, `_auto`): `not_auto` only lowers `auto`. The stale set is
    `rule_staleness.stale_from`.
  - **Test:** `tests/test_rule_staleness.py` — fails pre-fix, passes post-fix.
- **Claim:** only a changed saved account on a rule-proposed row counts, and
  only once.
  - **Checked:** `src/autobook/pipeline/decide.py:347-353` (`_correction`) and
    `:526` (the row as `load_facts` read it, in the same transaction).
    `_counted` compares the new `saved` with the held one.
  - **Test:** the rebind, reject-without-account, typed-over `skip`, repeated
    reject and split-correction cases in `tests/test_rule_staleness.py`. The
    split goes through `decide --from` and asserts what `decide._counted`
    returned.
- **Claim:** a suspension lifts only on evidence that includes each correction.
  - **Checked:** `src/autobook/pipeline/rule_candidates.py:186-231` (`standalone`)
    plus `Store.rule_corrected` in `src/autobook/staging.py`, mirrored on
    `decide.corrected_rows` (`decide.py:605-628`).
  - **Test:** one correction + 3 correct rows → line 4/3, stays suspended; one
    correction + 9 correct rows → 9/10, lifts; withdrawn correction + 3 correct
    rows → 3/3, lifts; a further correction after a lift → suspended again,
    next flag `stale:2:2`.
- **Claim:** bars lowered after a miss cannot lift a suspension, and a rule
  corrected before any acceptance never lifts.
  - **Checked:** `rule_accept.py` `_check_offer` and `_lifts` on the patched
    tree.
  - **Test:** re-mining at `--min-precision 0 --min-held-out 1` after a
    correction does not lift, for a rule still in the file, one the user took
    out, and one never accepted, and a second mine-and-accept does not lift
    either.
- **Claim:** refusals leave both files byte-identical and exit 5.
  - **Checked:** `rule_accept.py:282-284` and `:296-305` on the base, the old
    "already accepted" and record-only paths.
  - **Test:** older offer, deleted rule (replay after a second correction),
    correction after the offer, edited target, changed rule, and an unflagged
    line of a corrected rule, removed from the file or not.
- **Claim:** schema v4 is additive and `decide` stays safe on older stores.
  - **Checked:** `src/autobook/staging.py:75` (`SCHEMA_VERSION`) and
    `_upgrade` at `:531-545`.
  - **Test:** `rules accept` v2 → v4 and v3 → v4, a refusal that leaves v3 as
    v3, `decide` refusing on v3, and `trial mine` on v2 and v3 leaving the store
    byte-identical.
- **Claim:** memo text reaching the candidate file cannot add a line or column.
  - **Test:** a hostile staging memo under a stale rule's `# disagrees`
    comments.

The full gate (format, lint, strict types, tests, licences, docs) passes on the
final tree. On the unpatched base the new test file is red: 55 of its 56 tests
fail, and the one that passes pins the existing "already accepted" refusal.

Fixes #243
