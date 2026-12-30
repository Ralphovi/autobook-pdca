# Brief — propose-classifies-pending-rows

> Child 2 of the issue-232 split. The design is proposal 0005 §6 and §7 and proposal 0004
> §4, already merged; no new classifier. Do reads only this file. Line numbers are `origin/main` at `57a9443`; the
> quoted text is the anchor.

- **Slug:** propose-classifies-pending-rows
- **Defect / goal:** `autobook propose` only admits statements, so every row of the review is `(none)` and the user classifies each line by hand. After admission, in the same transaction and on the same ledger load, `propose` classifies every pending row through the rules file and then kNN and records the result in staging. Every run repeats this.
- **Success criterion:** A new test module runs `autobook propose` (through `cli.main`) on synthetic OFX statements, against a synthetic ledger, rules file and configuration under `tmp_path`, and reads staging back with plain SQL:
  1. A line one rule decides has `method = rule`, that `rule_id`, `proposed_account` = the rule's target and `disposition = create`. A line a split rule decides has `disposition = create_split`, and `proposed_splits` holds the destination postings in the form `staging.load_splits` reads, summing to minus the line's amount.
  2. With thresholds configured, a residual line close to the ledger's history has `method = knn`, the voted account and a `confidence`. One far from it is queued with nothing proposed. With no thresholds, both are queued, and `propose` still exits 0.
  3. With thresholds configured, several lines of one token are booked in the review to an expense account the ledger's history never used for it, and are approved. A new line of that token gets that account with `method = knn`.
  4. `classifier_version` and `normaliser_version` are set on every classified row. `classifier_version` differs after a rule is added and after a threshold changes.
  5. A second `propose` with nothing changed (the same files handed over again) changes no column of any proposal except, where Do has a reason to write it, `ts`. After the deciding rule's target changes, the row has the new account and a higher `revision`.
  6. A review written before a run that changed a listed row cannot approve it: `decide` on that file exits 3 and records nothing. This covers a row staged with no proposal by an older `propose` (revision 0, disposition NULL) that now gets its first one.
  7. Rows that are not `pending` are unchanged in every column. So are a pending row's decision columns (`approved_account`, `approved_splits`, `human_correction`), and all columns of a pending row whose `match_source` is `chosen` or `rebound`.
  8. With a `kind: trade` rule for the source, a line it matches is `queue` with `queue_reason` "no-clearing-account: " and the trade rule's ID.
  9. M is a source with two currencies. The first point is tested both ways: configured with two, and configured with one while staging holds an admitted statement of another.
     - Every line **of** M is `queue`, a purchase that a rule decides and a line a trade rule matches included, with "the source account has more than one currency". `proposed_account` stays, so the review shows it.
     - A line of another source that a rule books **into** M is `queue` with "account has more than one currency".
     - A EUR line that a rule books into a source whose only currency is GBP, with an `open` that names no currency, is `queue` with "account has another currency".
  10. The pending rows of a source that left the configuration are `queue` with "the source account is not configured" and keep the proposal. Once it is configured again, the next `propose` decides them like any other.
  11. An invalid rules file, an invalid normaliser profile, and an invalid `[knn]` table (each of: one key alone, a wrong type, a value out of range) exit 2 before the ledger loads and leave every staging table as it was. For `[knn]` the message names `max_distance` or `min_margin`. No message quotes a memo, a name, an account or an amount of a row.
  12. `autobook review-file` lists every pending row afterwards, with its proposed account, all marked `?`.
  13. `autobook propose` started as a subprocess with `2>&-` still writes its complete report to standard output, and nothing else.
- **Falsifiability:** Red on the host under C4-verify (plain pytest, no Docker). On the base nothing writes these columns: `_admit` stops after admission (`src/autobook/cli.py:469`), so cases 1, 4, 6, 8, 9, 10 and 12 fail inside the test bodies. Case 5 is red by its second half. **The shared configuration carries no `[knn]` table**, because the base refuses it (`src/autobook/config.py:55`, `:132`) and every case would then fail on the exit code. Only 2, 3, the threshold half of 4 and the `[knn]` part of 11 add it. The base exits 2 on the unknown key `knn` too, so 11 checks the message. Cases 7 and 13 are guards. The module may import only what the base has.
- **Invariant to restore:** What an approval binds to is what the review showed: any change of a row's disposition, reason or proposal raises its `revision`.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Ordering note:** Independent of the sibling that corrects the transfer screen and builds in the same wave; that one owns `correlator.py`, `contracts.py`, `reader.py`, the screen paragraph of ch.5 and the correlator's part of the threat model, so do not edit those. A later child adds the ledger search, pairing and screen to the step built here.
- **Surfaces:** cli, data
- **Reproduction:** Run `propose` with a rule that matches a line, then `review-file`: the row shows `(none)`.
- **Scope (one logical fix) / out of scope:** The classification step after admission, the `[knn]` table, the staging write, and the documents below. / Out of scope: the ledger search, pairing, screen and `matched_entry` (the next child); the LLM tail (#45); the FX-leg gate and `out_of_scope` (#128); payment providers (#233); clearing accounts (#127); the batch and version gates and any pre-marking (#46); rows that are not pending (#279); changes to the engine or the index; any threshold value.
- **External dependencies:** none
- **Test file:** tests/test_propose_classify.py
- **Tests also changed:** tests/test_skeleton.py (`IMPLEMENTED`)
- **Difficulty:** high
- **Citations expected:** Do must cite path:line on the target branch for every change. Peer callsites to mirror:
  - A kNN query for a row: `_knn_outcome` (`src/autobook/pipeline/trial.py:334`); `as_of` is the row's own post date. The engine: `rules.classify` (`src/autobook/pipeline/rules.py:630`).
  - The lazy import of modules that load numpy and scikit-learn: `src/autobook/cli.py:634`, and the comment in `main` above `:933`.
  - A synthetic world for `propose`: `World` and `descriptor_1_restored` (`tests/test_admission.py:176`, `:276`).
- **Prior-art check (triage cycles):** `rules.classify` has no caller in `src/`, and `disposition.py` is the skeleton stub. No open PR (2026-12-26).
- **Disposition hint:** new-feature

## Design

**Where it sits.** In `cli._admit`'s one transaction, after `admit_statements`. The step is pipeline code in `src/autobook/pipeline/disposition.py`, which replaces the stub and never imports `beancount`. It gets the ledger as `coa` and `corpus`. Keep it callable for a chosen set of rows (#279), and keep the write separate: the next child puts a search before the classification and the pairing after it.

**Read before the ledger loads:**
- The rules file at `rules.default_path()`. No file means no rules (a cold start). A file that is there and is not accepted is exit 2 with `RulesError`'s own text, which is safe to show.
- `normaliser.load()`. `NormaliserError` can quote paths and patterns, so its text is not passed on.

**Imports.** `rules` imports `classifier`, which loads numpy and scikit-learn. With standard error closed, that import leaves a library open at descriptor 2, which `_stdout_kept` would take for standard error. So import these modules inside the function, after `_stdout_kept` has been entered, never at the top of `cli.py` or of a module it imports (case 13).

**Classify** each pending row, those of case 7 excepted, with `rules.classify`, its kNN result, and `not_auto` from `rule_staleness.stale_from` over the same store.
- The index holds `index_rows(corpus)` and `decide.corrected_rows(store)`, under one normaliser version. Without thresholds no index is built.
- An account gives `create`. Postings give `create_split`, with the source posting left out of `proposed_splits`. A queued result gives `queue` with the engine's code as the reason: `<code>: <id>, <id>` in the order of `QueueReason.rule_ids`, or the code alone where it names no rule.
- `confidence` is the kNN's vote share, what `trial` calls confidence. It is NULL for a rule.

**Holds.** They replace the disposition and the reason and keep the proposal, in this order:
1. The source is not configured, but staging holds admitted statements for it.
2. The source has more than one currency. An account's currencies are the **union** of its configured list and every currency staging holds for it from admitted statements: declared, balance and line currencies (0005 §7). A list narrowed later cannot hide one. This comes before the trade rule. The text is the one `match_existing` gives (`_MULTI_CURRENCY_SOURCE` in `correlator.py`).
3. A trade line: the engine's own `no-clearing-account`, since none can be configured before #127.
4. For a row the engine did not queue: a proposed posting goes to another source account, configured or known from staging, whose currencies are not exactly the line's. Several: "account has more than one currency". One other: "account has another currency".

These are not the FX-leg gate, which makes such rows `out_of_scope` (#128).

**Writing.** A new `Store` method beside `decide_row`, which owns the decision columns. Compare the new result with the stored one on `disposition`, `queue_reason`, `proposed_account`, `proposed_splits`, `method` and `rule_id`. If any differs, NULL included, write them and add 1 to `revision`. A change of `confidence` or of a version alone is written without a new revision, since what an approval binds to is unchanged.

**Versions.** `normaliser_version` is `Normaliser.version`. `classifier_version` has the same form, `<integer>-<12 hex digits>`: the integer is a constant raised when the code changes what is decided, and the digits come from a SHA-256 over the rules file's bytes and the kNN settings, the half-life included.

**Thresholds** (names and place settled by the human, 2026-12-24). A new optional table:

```toml
[knn]
max_distance = 0.0   # placeholder, not a recommendation: 0 <= max_distance < 1
min_margin = 1.0     # placeholder, not a recommendation: 0 < min_margin <= 1
```

Both keys or neither. A fault is a `ConfigError` that names the key and not the value. Code, documents and `--help` recommend no number (AGENTS.md: they come from backtest evidence).

**Documents, in the same PR.**
- ch.5: "`autobook propose` does not call the engine yet" (`:1201`); *Disposition* (`:1427`); "Nothing writes a classification, a match or a gate result" (`:1536`: a match is still not written); "Nothing writes `proposed_splits` yet" and "Nothing feeds an index with them yet" (`:1649-1653`); the stale set's use (`:1703`, `:1808`); *Staging store, As built* (`:2277`); `autobook propose` (`:2562`).
- ch.8 §8.8 for `[knn]`; ch.9's status of order 6; what `propose` writes in `.oss-scanner/threat_model.md`; the docstrings of `config.py`, `staging.py`, `rule_staleness.py` and `cli.py`.
- **Do not write that a corrected mined rule now loses its `auto`.** `not_auto` only changes `pre_markable`, which no column holds. It takes effect once pre-marking is built.

## Impact & compatibility

No schema change. An open review becomes stale for the rows that get a proposal, on purpose.

**NEEDS-HUMAN at sign-off.** Until the next child lands, a line already in the ledger and both sides of a transfer can get `create`. All rows are still `?` and nothing writes to a ledger before #38, but a row approved meanwhile stays approved. State this in the PR body.

## STOP discipline

Draft only until Check sign-off. The PR MUST NOT be marked ready before sign-off accepts.

## Iteration 1 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 1): rebuilding for the implementation-level findings — C5 Causal adequacy — Make bad rules and normaliser inputs leave legacy staging intact. Both returned exit 2 after committing a schema upgrade from v1 to v5, violating the refusal contract (`src/autobook/cli.py:454`, `src/autobook/cli.py:487`, `src/autobook/staging.py:655`).; `src/autobook/staging.py:1263`: the brief's invariant ("any change of a row's disposition, reason or proposal raises its `revision`") is tested for a changed account, but not for a changed split. With the `proposed_splits` comparison disabled in `classify_row`, all 33 tests pass. With the `method` and `rule_id` comparisons disabled, they also pass. Concrete case: `bundle`'s fixed part goes from 1250 to 1300 cents between two runs. Without that comparison, a review showing the old split could still approve the new one. The shipped code is right (I probed it: the revision rises by 1). `tests/test_propose_classify.py:421` only checks that an unchanged split keeps its revision. Add a changed-split case, ideally through `decide` with exit 3, and a case where only the deciding rule's ID changes.; `src/autobook/staging.py:859`: the brief requires the currencies of an account to include the **declared and balance** currencies of admitted statements, not only line currencies. With both `statements` arms of the `held_currencies` union deleted, all 33 tests pass, because `tests/test_propose_classify.py:537` stages a USD statement that has a USD line. Concrete case: an admitted USD statement with no lines, then the list narrowed to EUR. The shipped code holds both the source's own rows and a row booked into it (probed). Add that case.; `src/autobook/pipeline/disposition.py:202`: three parts of the holds are untested, and each can be broken with all 33 tests passing: (a) hold 1 before hold 2, for a removed source that also has two currencies; (b) hold 1 for a row that has no proposal yet, such as one staged by an older `propose` whose source has since left the configuration; (c) hold 4 at `disposition.py:255`, for a target source known only from staging. The shipped code is right in all three (probed).; `src/autobook/pipeline/disposition.py:236`: `confidence` must be the vote share, but replacing `knn.share` with `knn.margin` passes all 33 tests. The only assertion on its value, `tests/test_propose_classify.py:353`, uses a history with one destination per memo, where both are 1.0. Likewise, a fixed `as_of` at `disposition.py:196` in place of the row's own post date passes. A history with two destinations for one token, one of them dated after the line, would cover both.; **Low (inaccurate security documentation; no wrong booking).** `.oss-scanner/threat_model.md:597` says a change of "anything a review shows of the proposal" raises `revision`, and the docstring at `src/autobook/staging.py:1251` says the compared columns "are what a review shows". Both are untrue for `confidence`, which the review prints (`src/autobook/pipeline/review_file.py:766`). Confirmed: with `min_margin = 0.1`, a review showed `# knn: Expenses:Food 1.00`. One more ledger entry for the same memo, booked to `Expenses:Fun`, moved the score to `.74` on the next `propose`. `revision` stayed 1, and `decide` accepted the old review with exit 0. The behaviour is what the brief asks for; only the claim is wrong. State the exception in both places, as ch.5 *Revisions* already does.. Deferred, not addressed here: 2 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v1/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 2 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 2): rebuilding for the implementation-level findings — `src/autobook/pipeline/disposition.py:181`: no test classifies an incoming line. Every classified line in `tests/test_propose_classify.py` has a negative amount. With `sign` fixed to `"out"`, all 3153 tests pass. With that change, a +30.00 `BUNDLE COVER` line gets splits that sum to +3000 instead of -3000, which breaks success criterion 1 ("summing to minus the line's amount"). A rule with `sign = "out"` also books a +5.00 refund, and kNN books a +4.00 line from the history of outgoing payments. The shipped code is right in all three cases (probed). Add an incoming line decided by a split rule, and one that a `sign = "out"` rule must not decide.; `src/autobook/staging.py:860`: no test checks that only **admitted** statements add a currency, as the brief's hold 2 requires. With `status = 'admitted'` removed from the `statement_currency` query, all 3153 tests pass. Concrete case: a USD statement for the EUR account `Assets:Checking` is rejected ("currency not declared by the ledger account") and recorded with `statement_currency = USD`. With the filter removed, the EUR line `GROCER ONE` is then queued as "the source account has more than one currency". One wrong file would hold every pending row of that account. The shipped code gives `create` (probed). Add that case. The `balance_currency` query at `src/autobook/staging.py:862` has the same filter; I did not test it separately.; `src/autobook/config.py:195`: the `[knn]` limits and the version digest are only partly tested. Each of these changes alone passes all 3153 tests: (a) accepting a negative `max_distance`; (b) refusing `min_margin = 1` at `src/autobook/config.py:197`, although it is allowed and is the documented placeholder; (c) leaving `min_margin` out of the `classifier_version` digest at `src/autobook/pipeline/disposition.py:129`, although criterion 4 says the version differs after a threshold changes. `tests/test_propose_classify.py:462` changes `max_distance` only. The shipped code is right by reading. Add a negative distance to the faulty inputs, one accepted run with `0.0` and `1.0`, and a changed `min_margin`.. Deferred, not addressed here: 1 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v2/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 3 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 3): rebuilding for the implementation-level findings — **Low (regression, edge case).** `src/autobook/cli.py:466`: `propose` with standard output closed (`>&-`) now fails if a ledger plugin writes to descriptor 1 itself.; **Low (weak tests; the shipped code is right in all three).** Three clauses of the brief can each be broken with the whole suite still passing (3598 passed, 16 skipped, for each change alone):. Deferred, not addressed here: 1 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v3/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
