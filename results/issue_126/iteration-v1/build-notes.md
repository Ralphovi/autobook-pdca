# Build notes — issue 126 / review-file spec, review part

Docs only. Base `67232fc`. No test file, as the brief says.

## What changed

| Patched file:line | Change |
|---|---|
| `docs/design/specs/review-file/v1.md:1-16` | New. Front matter and DRAFT banner from `67232fc:docs/design/templates/spec.md:1-19` |
| `…/v1.md:28-60` | Scope: the six topics, and a table of what v1 does not define, with links |
| `…/v1.md:62-82` | Conventions: shared terms (candidate, mark, held row, abort) |
| `…/v1.md:86-176` | R1 candidate lines |
| `…/v1.md:177-208` | R2 indistinguishable and destination-only |
| `…/v1.md:209-304` | R3 approved set in `reviews.baselines` |
| `…/v1.md:305-345` | R4 replacement and withdrawal |
| `…/v1.md:346-392` | R5 "unrelated" |
| `…/v1.md:393-429` | R6 `unverified`, FX-held, multi-currency |
| `…/v1.md:430-440` | Versioning |
| `…/v1.md:441-558` | Conformance: E1–E4, cases C1–C27 |
| `…/v1.md:559-` | Open questions: 12 choices, 4 left open, link definitions |
| `docs/design/specs/README.md:1-17` | New specs index (`67232fc:docs/design/adr/0004-proposal-and-spec-process.md:50-52`; stays editable, `67232fc:.github/workflows/docs-immutability.yml:128-131`) |
| `docs/design/README.md:23-30` | Replaces `67232fc:docs/design/README.md:23-28` ("no specification yet") |

## Sources per requirement

`P` = `docs/design/proposals/draft/0005-beancount-ledger.md`.

- **R1.** Rows and `m`: `67232fc:P:2510-2518`; `67232fc:P:1339-1353`; `sources/issue-32.md:26-32`.
  ID form: `67232fc:P:1310-1321`. Content hash is the review fingerprint:
  `67232fc:P:1255-1262`, `67232fc:src/autobook/book/identity.py:7-9`.
  Every movement shown: `67232fc:P:1105-1106`.
  Two `m` abort: `sources/issue-33.md:29-30`; `67232fc:P:3148-3153`.
  Automatic trade match, `a` confirms, create is "the separate decision":
  `67232fc:P:3155-3161`.
- **R2.** The list item: `67232fc:P:3274-3275`. Prefix must name exactly one:
  `67232fc:P:1328`. Identical second entry is ambiguous: `67232fc:P:3143-3144`.
  Per-searched-account sets: `67232fc:P:3189-3194`.
- **R3.** `reviews` table: `67232fc:P:2443-2454`; `67232fc:src/autobook/staging.py:163-170`.
  Baseline = (identity, fingerprint) multisets per account: `67232fc:P:3162-3167`.
  Empty set included: `67232fc:P:3195-3196`.
  Account as component list: `67232fc:docs/design/architecture/05-building-block-view.md:96-99`.
  Integer cents: `67232fc:AGENTS.md:251-256`.
- **R4.** `67232fc:P:1544-1554`; `sources/issue-33.md:32-33`; chosen match restores
  no orphan: `67232fc:P:3139-3141`.
- **R5.** `67232fc:P:3245-3266`; occurrence counts: `67232fc:P:1805-1810`,
  `67232fc:P:1831-1835`; memo change invalidates: `67232fc:P:2969-2972`.
- **R6.** `67232fc:P:1529-1540`; `sources/issue-33.md:30-32`; `67232fc:P:2978-2979`
  (`m` on an unverified create waits); `67232fc:P:2112-2114` (`--reject`);
  held rows `67232fc:P:1090-1095`; multi-currency `67232fc:P:1133-1151`.

## Why these choices (the ones to look at)

1. **Candidate ID = §8.2's form extended**, not a per-review index. The proposal
   already fixes it for orphan rows, so an index would have meant two ID schemes.
2. **`.e` kind for evidence lines.** Settlement evidence and destination-only
   entries must be shown but can never be the match. The kind letter makes that
   visible in the file.
3. **Create-over-an-automatic-match = `a` + `u`.** §18.1 requires the saved file to
   say whether `a` confirmed the match or created over it, and gives no syntax.
   Reusing `u` avoids a seventh status character. This is probably the choice most
   worth a second look: it is the one place `u` goes together with a create.
4. **Approval points at the record's `shown`** instead of copying it, so the two
   cannot diverge.
5. **`unrelated` lives in `reviews.baselines`**, one non-null record per row. No
   schema change. The alternative, a new `proposals` column, is a migration in
   `staging.py` plus an amendment of 0005 §11, which is outside this docs-only
   scope. The cost of my choice: a review record holding a live judgement (or
   approval) must not be pruned, and finding it means looking across records.
   #194/#195 may prefer the column.
6. **Amounts** are `amount_cents` integers, with a `units` string only for a
   hand-written posting that is not whole cents. A first draft used decimal
   strings; I changed it to match the repo's cents rule.

## Conflict found between sources (in the spec's Open questions)

`sources/issue-32.md:27-31` says a row shown for `m` on a multi-currency source,
or for "unrelated", "Neither ever offers a create". `67232fc:P:1138-1140` lets the
user `a` a multi-currency line. The spec follows the proposal, as the brief
directs. The #32 body may want a correction.

## Things I could not settle, worth a human eye

- §8.2 allows only `m`/`x` on an orphaned row (`67232fc:P:1323-1325`), so an
  orphan can never carry `u`. Recorded as open.
- An ordinary (non-trade, single-currency) transfer queued at apply because the
  destination search hit (`67232fc:P:1650-1655`) has no source saying its review
  shows candidate lines. Recorded as open; it may be a real gap in 0005.
- The spec does not say how a row line looks for an approved row in a
  regenerated review (that is pre-marking, 0005 §12's). Choice 12 in the spec
  (`review-file` never writes `m`) means a re-reviewed chosen match is withdrawn
  unless the user marks it again. That matches "a stored approval is never a
  substitute for the file being applied" (`67232fc:P:1556-1557`) but is a
  usability trap.

## Checks run

- `nox -s gate` in the worktree: all sessions success (fmt, lint, types, test-3.14:
  1830 passed / 1 skipped, licences, typos, docs). `docs_links`: 175 relative
  links, 0 broken. New files were `git add -N`'d first, because `docs_links.py`
  only sees tracked files.
- Throwaway script over the spec: the JSON example parses with no float; all
  identity/fingerprint values are 64 hex; all candidate IDs are kind letter + 12
  hex; every local link reference resolves **including its `#anchor`** (the gate
  does not check anchors); each R has a MUST, an *Observable* line and ≥1 case
  (R1:7, R2:4, R3:2, R4:4, R5:4, R6:6); no line-number citations in the spec.
- `gitleaks stdin` (the commit hook's staged-blob command) on all three files:
  no leaks. `git diff --check` clean.
- `patch.diff` applies cleanly to `67232fc`.
- The apply check left an untracked scratch index, `.git-tmp-index-126`, at the
  worktree root. It is not part of the patch.

## Refuting the evidence

There is no behavioural test; C4-verify will report UNVERIFIABLE. The answers are
about the greps of criteria (1)–(3):

- **(a) Genuine red?** Yes for the greps. At `HEAD` (`67232fc`):
  `docs/design/specs/review-file/v1.md` absent, `docs/design/specs/README.md`
  absent, `docs/design/README.md:23` matches "no specification yet". Patched: both
  files exist, front matter and the seven sections plus R1–R6 match, and the
  phrase count is 0.
- **(b) Production path?** The checks read the shipped documents themselves. No
  code exists or changes; nothing proves the six topics are *implementable* until
  #32/#194 build against them.
- **(c) Fixture includes the fault?** Not applicable to a docs patch. The
  conformance vectors are prose; no implementation has run them. They are hand
  checked only.

So: structure and links are verified mechanically. Whether R1–R6 are right and
complete is **not** verified and is the sign-off judgement.
