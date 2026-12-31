<!-- pdca:split-proposal v1 -->
# Split proposal — issue 232

<!-- Each child is a COMPLETE brief, not a sketch. A filled Slug alone makes `state.state`
     classify the materialised file as PLANNED, so `pdca flow` skips Plan and sends it
     straight to Do — a child missing `Repo + branch target` then builds successfully and
     has nowhere to publish. Fill every field. -->

<!-- Delimiters are HTML comments, not headings, DELIBERATELY: each child body is a full
     draft brief and may contain arbitrary headings and fenced code blocks, so anything
     that could also appear inside a child cannot be its boundary. `pdca split --accept`
     parses these markers; keep them exactly as written. -->

## Why this slice is oversized

The brief holds three outcomes. Each has its own defect, its own evidence and its own PR.

1. **The correlator is wrong in two places, whoever calls it** (parent cases 15b and 21,
   step 4). The transfer screen ignores the bookmark, and the exact search raises near the
   ends of the calendar. The fix is in `correlator.py`, `contracts.py` and `reader.py`, and
   is tested by calling the functions. It needs nothing from `propose`.
2. **`propose` classifies nothing** (cases 4, 5, 7, 8, 10, 12, 19, 20, the configuration half
   of 11, and the holds of 13, 14 and 14b). This is the rules file, the kNN, the `[knn]`
   table, the staging write with its revision, and the versions. It needs no entry of the
   ledger beyond the `coa` and `corpus` that `propose` already loads.
3. **`propose` compares nothing with the ledger or between accounts** (cases 1 to 3, 6, 9, 15
   to 18b, and the rest of 11 to 14b). This is the search, the pairing and the screen, with
   claims and reservations. It holds the two hard rules that need a human at sign-off.

The parent names both cuts itself: classify against correlate (*Alternatives considered*) and
the bookmark rule with its reader part (*Open questions*, 0).

**Seams considered and rejected.**

- *Search apart from pairing and screen.* All three read one row set and one claim set, and
  the pairing needs to know which rows matched. Two PRs would write the same step twice.
- *#316 as its own child.* It is a few lines and a test in the module child-1 already edits.
- *The `[knn]` table or the comment on a matched row as children.* Neither is an outcome
  without the step that uses it.

**Size: `--accept` will print "NOT CONVERGED" for this proposal.** The sizer bands child-1
`ok`, and child-2 and child-3 still `oversized`: both are `Difficulty: high`, and their briefs
are 12.0 and 12.1 KB against a cutoff of 12 KB. The parent's is 37.6 KB. The report is
advisory. I trimmed repetition, but did not cut requirements or lower the difficulty to get
under the line, and I found no further seam that leaves two PRs worth shipping alone. Child-3 is the one to watch at Check.

## Wave sketch

- **First wave, in parallel: child-1 (correlator) and child-2 (classification).** Neither
  needs the other's result. Child-1 edits `correlator.py`, `contracts.py` and `reader.py`;
  child-2 edits `cli.py`, `config.py` and `disposition.py`. Three files are edited by both,
  in places far apart: `staging.py` (a read beside `validated_claims`, a write beside
  `decide_row`), ch.5 and the threat model. Each brief names its own passages, so the fold
  should merge cleanly and no `Conflicts with` is declared. If you prefer no risk there, add
  `Conflicts with: child-2` to child-1. It costs the parallel wave and nothing else.
- **Second wave: child-3 (search and correlation)**, with `Depends on: child-1, child-2`.
  - It needs child-2 because the pairing works on proposed postings, and because it extends
    child-2's step and staging write.
  - It needs child-1 because it is the first caller. Without the fixes, `propose` would queue
    lines whose transfer is long reconciled, and one odd date could end the whole call.

**To confirm when accepting.**

1. *This overrides the choice of 2026-12-14 to wire `propose` once.* The order inside
   `propose` stays as designed; only the PRs are separate.
2. *Between child-2 and child-3, `propose` gives `create` to a line that is already in the
   ledger, and to both sides of a transfer.* Every row is still shown as `?`, and nothing
   writes to a ledger before #38. Today the user can already type an account over any such
   line. But a row approved in that time stays approved, so merge the two PRs back to back.
3. *The holds on accounts with several currencies are in child-2*, not with the correlation,
   so that no version of `propose` gives such a line `create`.

**To do by hand after `--accept`.** Ordering fields may name only siblings.

1. **Re-point what depends on 232.** #127, #128, #233 and #279 declare it in their briefs. All
   four change the finished step, so each should name child-3's issue instead. The issue texts
   of #233, #279, #299 and #317 say "Depends on: #232" and need the same change.
2. **Outside prerequisites:** #36, #238, #297 and #298 are merged (`origin/main` at
   `57a9443`). Add them to child-1 and child-3 only if you want the base checked for them.
3. **Closing:** child-1 carries `Fixes #316`. Child-1 and child-2 say `Refs #232`; child-3
   delivers the last of the scope and may say `Fixes #232`.
4. **The parent's open question 7 is now #317** (milestone 06): an account typed over in the
   review is never searched or proposed again. It must land with or before #299.

Line numbers in the children are `origin/main` at `57a9443`; many of the parent's were older.

<!-- pdca:child child-1 -->
# Brief — correlator-screen-follows-bookmark

> Child 1 of the issue-232 split. The rule is that of `docs/design/specs/apply-in/v1.md`,
> *Searches and screens*, already merged. Do reads only this file. Line numbers are
> `origin/main` at `57a9443`; the quoted text is the anchor.

- **Slug:** correlator-screen-follows-bookmark
- **Defect / goal:** Two defects in the correlator, to be fixed before `propose` becomes its first caller. (a) `screen_creates` ignores the bookmark, so an entry the user has long reconciled still queues a new line as "transfer amounts disagree". The `apply-in` specification leaves such an entry out, so `propose` and apply (#38) would disagree. (b) `match_existing` raises `OverflowError` for a line within five days of either end of the calendar (#316), and one such line ends the whole pass.
- **Success criterion:** Tests call the functions on contracts the reader builds from a synthetic ledger, with a real staging store, both under `tmp_path`. The setting for 1 to 4: the ledger holds an entry whose `autobook-id` is the proposal ID of an `applied` row of account A, moving B by +105.00, and a create-eligible line of B of +98.00 lies within five days of it.
  1. The entry is dated on or before B's bookmark, the line after it, and the reconciled period is unchanged (*Design*). `screen_creates` gives no finding.
  2. The entry is a finding, with "transfer amounts disagree", in each of these variants of 1:
     - there is no valid bookmark, or the entry is dated after it;
     - the bookmark names the entry as in transit (its balances are valid for that);
     - the ledger's balance at the end of the bookmark's date is not the one the bookmark records, because a hand-written entry was added before it;
     - an identity the bookmark names as in transit is on no entry, or on two;
     - the balance less the entries in transit is not the bank balance the bookmark records;
     - staging holds a line of B, in that currency, dated on or before the bookmark, whose status is not `applied`;
     - the bookmark is of another account or another currency.
  3. The same holds for a destination leg. A create from A that posts into B is judged by **B's** bookmark there, and a bookmark of A changes nothing in B.
  4. An entry an `unverified` row claims stays a finding with the hard hold, whatever its date.
  5. The reader's new facts are right: the date of each occurrence, and per bookmark the ledger's balance at the end of `through_date` and, per identity in transit, how many entries carry it and what they move in the account and currency. An entry the loader makes for a `pad` counts in the balance.
  6. `match_existing` gives a result for a nonzero line dated `0001-01-03` and for one dated `9999-12-29`, where `existing` holds a search over the window cut to the calendar. It finds a matching entry in that window.
- **Falsifiability:** Red on the host under C4-verify (plain pytest, no Docker). On the base, case 1 is red because the screen reads no bookmark, case 5 because the contract has no such fields, and case 6 on `OverflowError` in `_in_window` (`src/autobook/pipeline/correlator.py:229`). The variants of 2, the second half of 3, and 4 are guards against skipping too much. Reach new names and new arguments inside test bodies, so that the module still imports on the base.
- **Invariant to restore:** The screen leaves an entry out for its date only where the bookmark proves that a line of the searched account has already accounted for it. Sources: `apply-in/v1.md`, *Searches and screens*; AGENTS.md, *A transfer is booked once*.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Ordering note:** Builds on #36, #238, #297 and #298, all merged. A sibling child wires classification into `propose` in the same wave. It edits other parts of `staging.py`, ch.5 and the threat model, so keep to the passages named under *Scope*. A later child calls the changed functions from `propose`.
- **Surfaces:** data
- **Reproduction:** (a) Build case 1 with `World` of `tests/test_transfer_screen.py` and a bookmark directive: `screen_creates` returns a finding. (b) Call `match_existing` with a nonzero line dated `9999-12-29`: `OverflowError: date value out of range`.
- **Scope (one logical fix) / out of scope:** The bookmark rule of the transfer screen in `src/autobook/pipeline/correlator.py`; the facts it needs, from `src/autobook/contracts.py`, `src/autobook/book/reader.py` and one read in `src/autobook/staging.py`, placed beside `validated_claims`; and the calendar fix of #316. Documents in the same PR:
  - ch.5 (`docs/design/architecture/05-building-block-view.md`): the `existing` contract, `screen` and `bookmarks` (`:167-195`), and "The amount-independent screen" (`:929`), which says that "Only a validated claim … hides an entry";
  - `.oss-scanner/threat_model.md:425`: "It does not read the account's bookmark".

  Out of scope: calling anything from `propose` (the sibling children); the bookmark rule of `match_existing`, which exists; the pairing; the exact search in a destination account, which apply runs (#38); writing bookmarks (#274); any other change to the screen; the specification.
- **External dependencies:** none
- **Test file:** tests/test_transfer_screen.py
- **Tests also changed:** tests/test_match_existing.py (case 6); the reader's and the contracts' own tests, as far as the new fields need it
- **Also closes:** #316. The commit message and the PR body carry `Fixes #316`.
- **Difficulty:** medium
- **Citations expected:** Do must cite path:line on the target branch for every change. Peer callsites to mirror:
  - `_window` (`correlator.py`), which already cuts to the calendar for the pairing and the screen; `_in_window` does not use it.
  - `_evidenced` and `_bookmark` (`correlator.py`): how the search applies the bookmark, an identity listed by content hash included.
  - `_exact_sum` (`src/autobook/book/reader.py:977`): sums that do not depend on the caller's decimal context.
- **Prior-art check (triage cycles):** `Occurrence` (`src/autobook/contracts.py:525`) has no date. `Bookmark` (`:591`) has what the directive says, not what the ledger holds. Nothing in `src/` calls the screen or the search yet. No open PR (2026-12-26).
- **Disposition hint:** likely-fix

## Design

**The rule** (decided by the human on 2026-12-26). An entry dated on or before the bookmark of the **searched** account and currency is no finding: a line of that account has accounted for it already, so it does not wait for this one. There are two exceptions, where the entry counts as it does today:

- the bookmark's `in_transit` names the entry, by its `autobook-id` or its content hash;
- the **reconciled period has changed**. It is unchanged only if all of these hold:
  - the ledger's balance of the account and currency at the end of `through_date` is `ledger_balance_cents`;
  - each identity in `in_transit` is on exactly one entry, and that balance less what those entries move in the account and currency is `bank_balance_cents`;
  - each line staging holds of the account and currency dated on or before `through_date` is `applied`.

**It fails closed.** Without a valid bookmark, or where any of these facts is missing or cannot be computed exactly, the entry counts. An entry skipped wrongly books a transfer twice; one counted wrongly only queues a line. So a caller must not be able to leave the staging fact out without noticing: make it a required argument.

**The hard hold.** An entry an `unverified` row claims stays a finding (0005 §8.2). The specification's table does not name this case, so say it in `build-notes.md`.

**Who does what.** The reader reports facts only. The pipeline applies the rule, with the lines from staging. A balance the reader cannot give exactly is reported as missing, so that the rule fails closed; it does not end the whole request. The names and shape of the new fields are Do's choice, documented in ch.5 with the `existing` contract, under that contract's own rule for changes.

## STOP discipline

Draft only until Check sign-off. The PR MUST NOT be marked ready before sign-off accepts.
"A transfer is booked once" is a hard rule, so this is NEEDS-HUMAN at sign-off.
<!-- pdca:end child-1 -->

<!-- pdca:child child-2 -->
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
<!-- pdca:end child-2 -->

<!-- pdca:child child-3 -->
# Brief — propose-searches-and-correlates

> Child 3 of the issue-232 split. The design is proposal 0005 §7 and §8 with AGENTS.md's
> hard rules, already merged. Do reads only this file. Line numbers are `origin/main` at
> `57a9443`; the siblings move some, so the quoted text is the anchor. Where a name, type or reason text differs, the code counts:
> follow it and say so in `build-notes.md`.

- **Slug:** propose-searches-and-correlates
- **Defect / goal:** `autobook propose` classifies each pending row alone, so it proposes a new booking for a line the ledger already holds, and for both sides of one transfer. In the same transaction and ledger load, it now searches the ledger before it classifies, then pairs transfers and screens the remaining creates against booked ones.
- **Success criterion:** A new test module runs `autobook propose` (through `cli.main`) on synthetic OFX statements of two accounts, A and B, against a synthetic ledger, rules file and configuration under `tmp_path`, and reads staging back with plain SQL:
  1. A line the user booked by hand has `disposition = match_existing`, `matched_entry` = that entry's content hash, `match_source = search`, no proposal and `applied_entry` NULL. `autobook review-file` lists it as `?` with a comment that the line is already in the ledger.
  2. A line with two candidates is `queue` with "ambiguous match" and no `matched_entry`. Its proposal is still shown.
  3. After the entry of case 1 is edited so that its amount no longer fits, the next `propose` leaves `matched_entry` and `match_source` NULL, the row has the classifier's result, and its `revision` is higher. If only the narration is edited, `matched_entry` is the new hash and the `revision` is higher too.
  4. A transfer between A and B, both sides in one call: one side is `create`, the other `queue` with "pending transfer", and `transfers_pending` holds one reservation, with the kept side's proposal ID.
  5. A second run with nothing changed changes no proposal (`ts` aside) and no reservation. `approved` rows, and pending rows whose `match_source` is `chosen` or `rebound`, are unchanged in every column in every case here.
  6. **Trade lines take no match.** A line a `kind: trade` rule matches stays queued as "no-clearing-account: …" with no `matched_entry` and no claim, although an entry of its amount is in the window. An ordinary line of that amount can match that entry. A line matched before the trade rule was added loses its match and its claim, and its `revision` is higher.
  7. **Held accounts.** No line of a source with several currencies is ever `match_existing`. A line queued because its destination has several currencies, or another one, holds no reservation. The same-currency counterpart of such a transfer is "counterpart not bookable". So is the counterpart of a line whose source left the configuration, and that line holds no match, claim or reservation.
  8. **A second side booked at another amount.** The ledger holds an entry whose `autobook-id` is the proposal ID of an `applied` row of A, moving B by +105.00. A B line of +98.00 in the window that a rule would book is `queue` with "transfer amounts disagree" and keeps its `proposed_account`. If the entry is on or before B's bookmark, the line after it and the reconciled period unchanged, the line is `create`; if staging also holds a B line from that period that is not `applied`, it is `queue` again.
  9. **Bookmark in the search.** With a valid `custom "autobook-reconciled"` directive for the source, an entry that fits a line but is dated on or before it is not the match, and one dated after it is.
  10. **An approved first side.** A line of A that a rule books to B is approved through `review-file` and `decide`. Then B's statement is handed over, and a rule books its line elsewhere: it is "pending transfer".
  11. **An account typed over in the review.** A rule books a line of A to an expense account, and the user types B over it and marks `a`. B's matching line is then "pending transfer". Where the rule named B and the user typed an expense account, B's line is not held. Typed over to a source with several currencies, the row holds no reservation.
  12. **A dropped claim frees the entry in the same run.** An entry created from A matches line X of B. Its amount is edited so that it fits line Y of B. The next `propose` matches Y to it, and X has no match.
  13. **The result does not depend on the run before.** X matched E1. The user books an identical amount as E2, and a line Y of that amount is staged, both entries in both windows. The next `propose` queues X and Y "ambiguous match", and another run changes nothing. The same ledger and lines on an empty store give the same dispositions.
  14. `Reading.existing` raises `decimal.Inexact`, `decimal.Rounded` or `TypeError` (the test makes it raise): exit 2, every staging table as it was, and no message quotes a memo, a name, an account or an amount. Any other exception stays a traceback, with the transaction rolled back.
- **Falsifiability:** Red on the host under C4-verify (plain pytest, no Docker). **Base:** the wave's folded integration branch, which must hold both siblings; `Depends on` declares them. There `propose` classifies but never searches, so 1 to 4 and 6 to 13 are red on a NULL match, a `create` or a missing reservation, and 14 because `existing` is never called and the exit code is 0. Case 5 is a guard. The module may import only what that base has.
- **Invariant to restore:** Of one real movement, `propose` proposes at most one booking, whether the other evidence is in the ledger or in staging. Sources: 0005 §7, §8.2; AGENTS.md, *A transfer is booked once* and the `match_existing` rule.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Depends on:** child-1, child-2
- **Ordering note:** One sibling makes `screen_creates` follow the bookmark and cuts `match_existing`'s window to the calendar. The other builds the classification step in `disposition.py`, the holds and the staging write that this slice extends. If one is missing in the base, stop and report it.
- **Surfaces:** cli, data
- **Reproduction:** Book a line by hand, then run `propose` with its statement: the row is not `match_existing`.
- **Scope (one logical fix) / out of scope:** The search, pairing and screen inside `propose`'s step; the ledger reading handed on by the CLI; the two match columns in the staging write; the comment on a matched row; the documents below. / Out of scope: any change to `correlator.py` beyond its docstring, to the reader or to the engine; the FX-leg gate and `out_of_scope` (#128); trade screens (#127); payment providers (#233); candidate lines in the review file, and `m` (#299); rows that are not pending (#279); the writer (#38); searching for an account typed over in the review (#317); storing the screen's findings.
- **External dependencies:** none
- **Test file:** tests/test_propose_correlate.py
- **Difficulty:** high
- **Citations expected:** Do must cite path:line on the target branch for every change. Peer callsites to mirror:
  - Turning a failure during a ledger read into a safe refusal: `_read_ledger` (`src/autobook/cli.py:299`).
  - The correlator's arguments, from a store and a contract: `World` in `tests/test_transfer_screen.py`.
- **Prior-art check (triage cycles):** the correlator's functions have no caller in `src/`. No open PR (2026-12-26).
- **Disposition hint:** new-feature

## Design

**The ledger.** The step gets, beside `coa` and `corpus`, a callable that answers an `ExistingRequest`, which the CLI binds to `Reading.existing`. `_read_ledger` returns only the two contracts today, so the CLI has to keep the reading. `existing` can be called more than once on one load.

**Order.**

1. **Search.** Take the pending rows with no match or with `match_source = search`, without the rows of a source that left the configuration and without trade lines (`Classification.trade_line`); any earlier `search` match of those is cleared first. Ask `existing` for each row's account, currency and amount within ±5 days, **cut to the calendar**, none for an amount of zero, and call `match_existing` once over all of them.
   - A source with several currencies, by the base's union, goes into `multi_currency_sources`. All its lines come back queued, trade lines included.
   - `known_currencies` are those of every configured source and every currency staging holds from admitted statements. `clearing_accounts`, `settlement_accounts` and `settlement_windows` are empty until #127.
   - Claims are `Store.claims()` **without those of the rows searched in this call**; their matches are found again from nothing, in `match_existing`'s fixed order. So the result does not depend on the run before (cases 5, 12, 13). The price: a new line with an earlier date can take an unconfirmed match.
   - `match_existing` applies the bookmark itself.
   - One candidate: `match_existing`, `matched_entry`, `match_source = search`, and no proposal columns. A queue reason: the row is still classified, to show a proposal, but keeps this disposition and reason.
2. **Classify** every row that is not matched, holds included, as the base does.
3. **Pair** with `correlate_transfers` over every `pending` and `approved` row. A pending row contributes its proposed postings, an approved one those the user approved (`approved_account` or `approved_splits`; 0005 §10.3 step 3). `sources` are in configuration order; accounts that left the configuration are `unmapped`.
   - Not eligible: a row that steps 1 and 2 queued with a proposal, and a row whose source, or any source account its postings go to, has other currencies than exactly the line's. For an approved row this is judged on the approved postings.
   - `queue` replaces the disposition and reason of a pending row handed over as eligible, one with no proposal ("no-match") included; the proposal stays. "Not decided here" leaves the row as it was. No column of an approved row is written.
4. **Screen** with `screen_creates` the rows the pairing left create-eligible. Ask `existing` for the windows `screen_windows` names. A finding replaces `create` with `queue` and the screen's reason; the proposal, the other decisions and the reservations stay. For an approved row it changes nothing: apply screens again (#38).

**Writing.** The base's staging write also compares and writes `matched_entry` and `match_source`; a change of either raises the revision.

**Review file.** A matched row would look like an unclassified one: `(none)`, `?`, no comment. Add one comment line with fixed text in `review_file._comments`, directly after the `queued:` line, naming no entry. The review-file specification does not list this comment: it is interim until #299 shows the candidate line. Say so in ch.5, where it lists what the code does differently, and do not edit the specification.

**Documents, in the same PR.** ch.5: "Nothing calls any of them yet" (`:843`), *Disposition* (`:1427`), what the review shows of a match (`:1536`), *Staging store, As built* (`:2277`, "no command calls it yet") and `autobook propose` (`:2562`); ch.9's status of order 7; `.oss-scanner/threat_model.md:367` ("none of which anything calls yet (#232)") and the limits after it that "count once something acts on a result"; the docstrings of `correlator.py`, `staging.py` and `cli.py`.

## Impact & compatibility

NEEDS-HUMAN at sign-off: `match_existing` with claims per account, and "a transfer is booked once", are hard rules.

- **Settled by the human (2026-12-24):** a line with no candidate goes on to classification, not to `queue`. And a create typed over a matched row is accepted until #299: `decide` approves it, the comment is the only warning, and apply has to search again (#38).
- **Open until #128:** a transfer into an account with several currencies, or another one, is `queue` where 0005 §7 wants `out_of_scope`, and `a` on such a row still approves it. An asset or liability account that is no source and whose `open` names no currency gives an ordinary `create`.
- **Open until #299:** nothing lets the user confirm a proposed match, so a matched row stays `pending` and is listed on every run.
- A matched row is not classified; #128 has to add that, for the FX-leg gate (§7).

## STOP discipline

Draft only until Check sign-off. The PR MUST NOT be marked ready before sign-off accepts.
<!-- pdca:end child-3 -->
