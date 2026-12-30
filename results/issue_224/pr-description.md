## Summary
**User impact:** anyone reading the roadmap to find out what Autobook can do today is told that reading bank statements and reviewing the result are only "planned". Much of both is built, and the roadmap does not say which parts are still missing.

This PR fills in the status of those two roadmap steps (orders 5 and 6): what is built, what is not, and which issues track the rest. Documentation only.

Reported in [#224](https://github.com/Ralphovi/autobook/issues/224).

## Motivation
Architecture chapter 9 is the living record of build status. People plan the next work from it, so a stale "planned" invites building something twice or assuming a safeguard exists when it does not.

## What to look at
Two table cells in `docs/design/architecture/09-build-order-and-roadmap.md`, the Status column of orders 5 and 6. The question for review is whether each claim is true and whether the gaps are clear enough to plan around:

- **Order 5 is "built", with gaps.** In particular, an account's first statement is not yet compared with the ledger's balance, so a disagreement does not reject it.
- **Order 6 is "partly built".** Statements can be admitted, reviewed and the decisions recorded, but the rules are not yet applied to new rows, so every row is shown as `?` without an account.

One known inconsistency remains: the status of order 3 still says `autobook trial mine` and the candidate file are not yet built, although they are. #224 limits this change to orders 5 and 6, so that cell needs a separate change.

## Root cause
The two Status cells still said `planned` after the work they describe had landed.

## Fix
Replaces the Status cells of orders 5 and 6, following the style of the other rows: a verdict, then what is built, then what is not. No other row, cell or surrounding text changes.

## Verification
Paths are relative to the repository root, and line numbers refer to `main` with this change applied.

| Claim | Checked |
|---|---|
| Statement admission runs as `autobook propose` | `src/autobook/cli.py:180-182` |
| A first statement is not checked against the ledger | `src/autobook/pipeline/admission.py:189-191` takes no ledger balance; `docs/design/architecture/05-building-block-view.md:567-569` |
| That check is specified | `docs/design/proposals/draft/0005-beancount-ledger.md:854-872` |
| Completion and the bookmark are not built | `docs/design/architecture/05-building-block-view.md:2159-2162` |
| Every row in the review file is shown as `?` | `docs/design/architecture/05-building-block-view.md:1401-1403` |
| `decide` counts corrections to rows a rule proposed | `src/autobook/pipeline/decide.py:567` |
| A corrected mined rule does not lose its `auto` yet (#232) | `src/autobook/pipeline/rule_staleness.py:18-20` |
| The review-file specification is still a draft | `docs/design/specs/review-file/v1.md:4-5` |

- **Before and after:** this command printed `planned` for both orders before the change, and prints the two new statuses after it:
  `awk -F'|' '$2==" 5 "||$2==" 6 "{print $2 ":" $(NF-1)}' docs/design/architecture/09-build-order-and-roadmap.md`
- **No regression test:** the change is documentation only.
- **Gate:** `nox -s gate`, including the docs and spelling checks, passed with this change on `3e75efa`. It was not re-run on later commits of `main`.
- **Issue states:** which issues are open or closed was read from the tracker on 2026-12-23.

Fixes #224
