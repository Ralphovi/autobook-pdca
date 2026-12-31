# Design proposal — issue 232 / propose-classifies-and-correlates

> Plan artifact (design-proposal form). The design is proposal 0005 §6, §7 and §8 with
> AGENTS.md's hard rules, already merged. This slice wires built parts into
> `autobook propose`; it designs no new classifier or matcher. Do reads only this file.
> Line numbers are on `origin/main` at `eaa33ba`. The wave base also holds #238, #36 and #7,
> so lines in `correlator.py`, `contracts.py`, `reader.py` and `staging.py` will have moved.

- **Slug:** propose-classifies-and-correlates
- **Kind:** enhancement (design proposal)
- **Goal:** `autobook propose` gives every pending row a proposal. After admission, in the same transaction and on the same ledger load, it searches the ledger for each row, classifies it through the rules file and then kNN, pairs transfers, and records the result in staging. Every run repeats this for the pending rows, and a changed result gives the row a new revision.
- **Success criterion:** A new test module runs `autobook propose` (through `cli.main`) on synthetic OFX statements of two accounts, against a synthetic ledger, rules file and configuration under `tmp_path`, and reads staging back with plain SQL:
  1. A line the user booked by hand is recorded with `disposition = match_existing`, `matched_entry` = that entry's content hash and `match_source = search`. `applied_entry` is NULL.
  2. A line with two candidates is recorded with `disposition = queue` and `queue_reason` "ambiguous match", and no `matched_entry`.
  3. After the entry of case 1 is edited so that it no longer fits (its amount), the next `propose` leaves `matched_entry` and `match_source` NULL, the row has the classifier's proposal or is queued, and its `revision` is higher. If only the narration is edited, `matched_entry` is the new hash and the `revision` is higher too.
  4. A line one rule decides has `method = rule`, that `rule_id`, `proposed_account` = the rule's target, and `disposition = create`. A line a split rule decides has `disposition = create_split` and `proposed_splits` holding the destination postings in the form `staging.load_splits` reads, summing to minus the line's amount.
  5. With thresholds configured, a residual line close to the ledger's history has `method = knn`, the voted account and a `confidence`. A residual line far from it is queued with nothing proposed. With no thresholds configured, both are queued, and `propose` still exits 0.
  6. A transfer between the two accounts, both sides in one call: one side is `create`, the other `queue` with "pending transfer", and `transfers_pending` holds one reservation, with the kept side's proposal ID.
  7. A second `propose` with nothing changed (the same files handed over again) changes no column of any proposal except, where Do has a reason to write it, `ts`. Every `revision` stays as it is.
  8. A review written before a run that changed a listed row cannot approve it: `decide` on that file exits 3 and records nothing. This covers a row staged with no proposal by an older `propose` (revision 0, disposition NULL) that now gets its first one.
  9. Rows that are not `pending` are unchanged in every column. So are a pending row's decision columns (`approved_account`, `approved_splits`, `human_correction`), and all columns of a pending row whose `match_source` is `chosen` or `rebound`.
  10. `classifier_version` and `normaliser_version` are set on every classified row. `classifier_version` differs after a rule is added and after a threshold changes.
  11. A call that fails after admission (an invalid rules file, normaliser profile or threshold, or an error raised inside the new step) exits 2 and leaves every staging table as it was. No message quotes a memo, a name, an account or an amount of a row.
  12. `autobook review-file` lists every pending row afterwards, all marked `?`. A matched row has a comment saying that the line is already in the ledger.
  13. **A trade line takes no match.** With a `kind: trade` rule for the source, a line it matches is queued with the engine's code ("no-clearing-account"), has no `matched_entry`, and holds no claim, although an entry of the same amount is in the ledger and in the window. A second, ordinary line of that amount can match that entry. A line that was matched before the trade rule was added loses its match and its claim, and its `revision` is higher.
  14. **A multi-currency source is never paired.** A transfer into or out of a source configured with two currencies is `queue`, not `create`, holds no reservation, and its same-currency counterpart is queued "counterpart not bookable".
- **Falsifiability:** Red on the host under C4-verify (plain pytest, no Docker). On the base nothing writes these columns: `_admit` discards the corpus and stops after admission (`src/autobook/cli.py:426-444`), so with the production hunks reverted cases 1 to 6, 8, 10 and 12 to 14 fail on NULL columns inside the test bodies. Cases 7 and 9 are guards and pass trivially on the red leg. The base must hold the accepted patches of #238, #36 and #7 (the wave's integration branch, `$PDCA_VERIFY_BASE`); on bare `main` this bundle cannot be built. The module may import only what that base has, and reaches new names inside test bodies.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Depends on:** 36, 298
- **Ordering note:** #36 provides `correlator.match_existing` and the wider `Store.claims()`, #7 the pairing pass and the `transfers_pending` writes. #36 itself needs #238 (bookmarks). On 2026-12-22 all three were planned and none was built. #35, which the issue names, was split into #239, #240 and #238; the first two are merged. #234 and #236 also edit `cli.py` and ch.5. No `Conflicts with` is declared for them, because the driver would then build this bundle, the lower id, first. The chain 238, 36, 7 puts it in a later wave than both anyway.
- **Surfaces:** cli, data
- **Scope:** One orchestration step after admission inside `propose`'s transaction, and what it needs: the ledger reading handed on by the CLI, the kNN thresholds in the configuration, the staging writes, the comment on a matched row in the review file, and the documents that stop being true. / out of scope: the LLM tail (#45); the FX-leg gate and multi-currency accounts (#128); payment-provider modes (#233); trade screens and clearing-account configuration (#127); the batch and version gates (#46); bill linking (#41); the writer (#38); changing the search, the engine, the index or the pairing itself; storing gate results or pre-marking anything `a`; candidate lines in the review file, which `decide` still refuses; searching or proposing again for `skipped`, `rejected` and `out_of_scope` rows (#279); proposing again with a user's typed-over destination (§7, *A user's edit survives*); and any threshold value.
- **Difficulty:** high
- **External dependencies:** none
- **Test file:** tests/test_propose_classify.py
- **Citations expected:** Do must cite path:line on the target branch for every change. Peer callsites to mirror:
  - The order rules, then kNN, and how a kNN query is made for a row: `src/autobook/pipeline/trial.py:330-360` (`as_of` is the row's own post date) and `rules.classify` (`src/autobook/pipeline/rules.py:630`).
  - The lazy import of the modules that load numpy and scikit-learn: `src/autobook/cli.py:590-591` (`rules accept`) and `:874-879` (`main`).
  - Turning a failure during a ledger read into a safe refusal: `_read_ledger` (`src/autobook/cli.py:256-286`).
  - Staging lines in tests: `tests/test_admission.py:176-287` (`World`, `descriptor_1_restored`).
- **Prior-art check (triage cycles):** Searched by path (`cli.py`, `config.py`, `staging.py`, `pipeline/rules.py`, `pipeline/classifier.py`, `pipeline/disposition.py`): `rules.classify` has no caller in `src/`, `KnnIndex` is used by `trial` and `mining` only, and `rule_staleness` says "No production caller passes it yet (#232)". `disposition.py` is the skeleton stub. The repository has no open and no closed-unmerged PR.
- **Disposition hint:** new-feature

## Motivation

`propose` only admits statements today. Every row in the review is `(none)` and `?`, so the user classifies each line by hand, and the correlator has no proposed postings to pair. All the parts exist or are planned. This slice connects them once, in order.

## Design

**Where it sits.** `cli._admit` runs, in its one transaction: bind the owned file, load the ledger, admit, and now propose. The step itself is pipeline code and never imports `beancount`. `src/autobook/pipeline/disposition.py` is the block the architecture names for this (ch.5, *Disposition*). Replacing its stub moves it into `IMPLEMENTED` in `tests/test_skeleton.py:21-38`. It gets the ledger as contracts: `coa`, `corpus`, and a callable that answers an `ExistingRequest`, which the CLI binds to `Reading.existing`. The ledger is loaded once; `Reading.existing` can be called more than once on that load without reading a file again (`src/autobook/book/reader.py:242-296`). `_read_ledger` returns only `coa` and `corpus` today, so the CLI has to keep the reading. An error `existing` raises (`decimal.Inexact`, `decimal.Rounded`, `TypeError`) is a refusal, exit 2, like any other unreadable ledger.

**Inputs read before the ledger loads**, so that a mistake costs nothing:
- The rules file at `rules.default_path()`. Where there is **no** file, there are no rules (a cold start). A file that is there and is not accepted is exit 2 with `RulesError`'s own text, which is safe to show.
- `normaliser.load()`. `NormaliserError` can quote paths and patterns, so its text is not passed on.
- The configuration (below).

**Order**, for the pending rows (0005 §18.1, ch.6 §6.3: trade recognition is decided before correlation):
0. **Recognise trade lines.** A line for which `rules.classify` returns `trade_line` is left out of the search and is ineligible in the pairing pass. Any earlier `search` match of it is cleared, and its claim with it, before the search. No clearing account can be configured yet, so every such line is queued as `no-clearing-account`, never created and never classified as an ordinary line. An ordinary search would give it an entry that is not evidence of its trade (§18.1, *A trade line matches only a trade*). #127 replaces this hold with the trade predicate.
1. **Search.** Take the other pending rows with no match or with `match_source = search`. Ask `existing` for each row's source account, currency and amount in its ±5-day window, and call `match_existing` once over all of them.
   - The request's `known_currencies` are the currencies of every configured source and every currency staging holds from admitted statements (§18.1). `clearing_accounts`, `settlement_accounts` and `settlement_windows` are empty until #127. An entry the reader flags as trade evidence is held by #36.
   - Claims are `Store.claims()`, with one correction: a searched row's own earlier claim whose entry is no longer among that row's candidates is dropped before the search. Otherwise an entry edited to fit another line stays blocked for one run.
   - One candidate: `match_existing`, `matched_entry`, `match_source = search`, and no proposal columns.
   - Several, or a hold of #36: `queue` with #36's reason. The row is still classified, so that the review shows a proposal, but it keeps this disposition and reason, and it goes to the pairing pass as ineligible.
2. **Classify** every searched row that is not matched, with `rules.classify`. Pass the row's kNN result, and `not_auto` from `rule_staleness.stale_from` over the same store.
   - The index holds `index_rows(corpus)` and `decide.corrected_rows(store)`, under one normaliser version.
   - An account gives `create`. Postings give `create_split`, with the source posting left out of `proposed_splits`. A queued result gives `queue`, with the engine's code as the reason, followed by the rule IDs where it names any.
   - `confidence` is the kNN's vote share (what `trial` calls confidence); it is NULL for a rule.
3. **Pair** with #7's pass over every row that is not applied yet, `approved` rows included, with the screen windows it needs from a second `existing` request. Its queue reasons replace `create`, and the proposed account or postings stay. It decides nothing for an `approved` row's columns. It rewrites `transfers_pending`.
   - Eligibility: the FX-leg gate decides it first (§7), and it is not built (#128). Until then a row is ineligible, and queued with a fixed reason, where its source or any of its proposed own-account destinations is configured with more than one currency. This is a fail-closed hold like #36's, not the gate.

**Writing.** Compare the new result with the stored one on `disposition`, `queue_reason`, `matched_entry`, `match_source`, `proposed_account`, `proposed_splits`, `method` and `rule_id`. If any differs, NULL included, write them and add 1 to `revision`. A change of `confidence` or of a version alone is written and does not change the revision: every new booking moves the vote share a little, and what an approval binds to is unchanged. The new `Store` method writes these columns only, next to `decide_row`, which owns the decision columns.

**Versions.** `normaliser_version` is `Normaliser.version`. `classifier_version` follows the same form, `<integer>-<12 hex digits>`: the integer is a constant raised when the code changes what is decided, and the digits come from a SHA-256 over the rules file's bytes and the kNN settings, the half-life included. It shows nothing of a rule.

**Thresholds.** A new optional table in the configuration:

```toml
[knn]
max_distance = 0.0   # placeholder, not a recommendation: 0 <= max_distance < 1
min_margin = 1.0     # placeholder, not a recommendation: 0 < min_margin <= 1
```

Both keys or neither: one alone, a wrong type or a value out of range is a `ConfigError` that names the key and not the value. Without the table no index is built and every residual line is queued. The code, the documents and `--help` recommend no number (AGENTS.md: thresholds come from backtest evidence).

**Imports.** `rules` imports `classifier`, which loads numpy and scikit-learn. With standard error closed, that import leaves a library open at descriptor 2, which `_stdout_kept` would then take for standard error. So these modules are imported inside the function, after `_stdout_kept` has been entered, and never at the top of `cli.py` or of a module `cli.py` imports. A subprocess test of `propose` started with `2>&-` pins that the report on standard output stays intact. If the rules file is to be read before the load, do that inside the same block.

**Review file.** `review_file._from_staging` (`src/autobook/pipeline/review_file.py:756`) knows nothing of a match, so a matched row would look exactly like an unclassified one: `(none)`, `?`, no comment. The user would then type an account over it, and `decide` records that as a create. Add one comment line with fixed text to such a row, naming no entry, and add it to the list of comment lines in ch.5 (*Review file*, *Comment lines*), which fixes their order. Comments are free text to the parser. It is interim, until the specification's candidate line can be shown.

**Documents, in the same PR** (AGENTS.md, *Docs currency*): ch.5 `05-building-block-view.md:1069-1070` ("`autobook propose` does not call …"), `:1399-1402` ("Nothing writes a classification … every row the command shows is `?`, with `(none)`"), *Disposition*, *Staging store, As built* (`:2175-2190`), the `proposed_splits` sentence near `:1533`, and the `propose` row of the command table; ch.8 §8.8 for `[knn]`; the module docstrings of `config.py`, `staging.py`, `rule_staleness.py` and `cli.py`; and `.oss-scanner/threat_model.md` where it says what `propose` writes.

## Alternatives considered

- **Split into "classify" and "search and correlate".** Classification alone does not need #36 and #7 and could land earlier. Rejected for now, because the maintainer moved the search here on 2026-12-14 so that `propose` is wired once, in order. It is the natural cut if this bundle does not converge at Check.
- **Queue a row with no kNN thresholds under a reason of its own.** Rejected. The engine's `no-match` already says that no rule and no kNN decided it.
- **Raise the revision on every run.** Rejected. It would invalidate every open review each time `propose` runs.

## Impact & compatibility

Every `propose` call now needs a readable rules file, if there is one, and loads scikit-learn. No schema change: all columns exist since version 2. A review written before the first run with this change becomes stale for the rows that get a proposal, on purpose. Per INTEGRATION §4 this is NEEDS-HUMAN at sign-off: `match_existing` with per-account claims and "a transfer is booked once" are hard rules.

## Open questions

1. **NEEDS-HUMAN: nothing lets the user confirm a proposed match yet.** `decide` refuses a file with a candidate line, so a matched row stays `pending` and is listed with its comment on every run. No open issue names this work. It needs one before the writer (#38) is useful for matches.
2. **NEEDS-HUMAN: `none → no match`.** #36's open question 1 (a line with no candidate goes on to classification, not to `queue`) is what makes step 2 reachable. If sign-off of #36 rejects it, this brief goes back to Plan.
3. **NEEDS-HUMAN: `[knn]` as the place and names of the thresholds.** The issue leaves this open. The names are those of `KnnIndex.build` and of `trial backtest`'s options.
4. **Settled at Plan (human, 2026-12-22): rows that are not pending.** Skipped, rejected and out-of-scope rows are searched again by a slice of their own, #279, before #274. Keep the step callable for a chosen set of rows, so that #279 can add them.
5. **A matched row is not classified.** This follows the issue. §7 and ch.6 §6.3 classify it too, because the FX-leg gate judges a match by the postings a rule would propose. Without the gate nothing reads them, and no row is pre-marked. #128 has to add it.
6. `pre_markable` and the set of stale rules have no column, so nothing keeps them and every row stays `?`. Pre-marking needs the gates first (#46, #128).

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts.
