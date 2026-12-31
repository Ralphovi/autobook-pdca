# Adversarial review: issue 224, Status cells of orders 5 and 6

No false statement found in either cell, and nothing for the builder to iterate on. Three points are for the human.

## For the human

- NEEDS-HUMAN [human] — `docs/design/architecture/09-build-order-and-roadmap.md:47`: the leading verdict "built" is generous, and the gap behind it has no tracking issue. The row's milestone is "a bad statement is rejected whole", and proposal 0005 §5 says a first statement that disagrees with the ledger "is never admitted" (`docs/design/proposals/draft/0005-beancount-ledger.md:854-872`). Concrete case: an account's first statement whose derived opening balance differs from the ledger's is admitted today, because `admit_statements` receives only the store, the configuration, `coa` and the files (`src/autobook/pipeline/admission.py:189-191`). The cell says so openly, but order 3 (`:45`) is called "partly built" with only one item missing. The brief's criterion 2 prescribes "built", so the builder followed it. Decide whether "partly built" is the more consistent word, and whether to file an issue for the opening check: the brief says no open issue covers it, and the cell gives neither an issue nor an order for it.
- NEEDS-HUMAN [human] — `docs/design/architecture/09-build-order-and-roadmap.md:45` against `:48`: after this patch the table contradicts itself. Order 3 still says "Not yet built: `autobook trial mine` and the candidate file (R2, #179)", and order 6 now lists both as built under #179. The source agrees with order 6 (`src/autobook/cli.py:275`). The brief puts order 3's cell out of scope, so this is not a builder defect, but the follow-up issue has to be filed. `docs/design/architecture/05-building-block-view.md:1069` ("Nothing writes the file yet", of the rules file) is out of date in the same way, since `autobook rules accept` appends to it, and could go into that issue.
- NEEDS-HUMAN [human] — `docs/design/architecture/09-build-order-and-roadmap.md:47-48`: the issue states are provisional from this review. `gh` has no login in this sandbox, so I could not confirm that #173, #232, #274, #126 and #197 are open, or what #173 covers ("one refusal gives the wrong reason"). They rest on the brief's *Facts* of 2026-12-23. This is a missing tool, not a sign of an error.

## Noted, no action asked

- `docs/design/architecture/09-build-order-and-roadmap.md:48`: "the precedence order (#42)" is listed as built without a qualifier, but the engine has no tier 2 (document-keyed rules) and no tier 6 (LLM), by its own comments in `rules.classify` (`src/autobook/pipeline/rules.py:632`ff). Both belong to other orders (12 and 13), and proposal 0004 limits R2 to tiers 1, 3 and 4, so this is an imprecision and not a false claim.

## Attempted to refute, could not

- **Red to green.** I re-ran the command of criterion 1. The base prints `planned` for both rows; the patched tree prints two other cells. This shows only that the text changed, not that it is true. C4-verify is UNVERIFIABLE because the patch ships no test, as the brief expects, and the pass of `nox -s gate` (`gate-logs/C4-ci.log`) says nothing about the truth of the cells.
- **Diff scope.** `git diff --numstat` gives 2 added and 2 deleted in one file. The diff changes only the last cell of each row, and both rows still have the same number of columns as the others.
- **"no correction is counted yet"** (`:48`, wording that is not in the brief's proposal). It holds: a correction is counted only for a row with a rule ID (`src/autobook/pipeline/decide.py`, `_counted`), and the only insert into `proposals` sets neither `method` nor `rule_id` (`src/autobook/staging.py:1029`).
- **"correcting a mined rule does not yet cost it its `auto`"** (`:48`). It holds: no production caller passes `not_auto` (`src/autobook/pipeline/rule_staleness.py:18-20`), and `rules.classify` has no caller outside its module.
- **"every row is shown as `?` without an account"** (`:48`). It agrees with `docs/design/architecture/05-building-block-view.md:1401-1403`.
- **"refuses a file that is not private"** (`:48`). It agrees with the hand-back check described at `docs/design/architecture/05-building-block-view.md:1468`ff.
- **Completion and the bookmark not built** (`:47`). It holds: nothing under `src/autobook` implements either, and `docs/design/architecture/05-building-block-view.md:2196-2199` lists them as not built.
- **Other ledger checks of admission missing from the cell** (`:47`). None found: the open-account and declared-currency checks are built (`src/autobook/pipeline/admission.py:926`ff).
- **The specification is still a draft** (`:48`). It holds: `docs/design/specs/review-file/v1.md:4` says `status: draft`, tracking issue 126.

<!-- pdca:leaf-complete -->
