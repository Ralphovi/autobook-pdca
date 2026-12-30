# Build notes: issue 224, build status of orders 5 and 6

## The change

One file, two lines, Status cells only. Base is `origin/main` at `3e75efa`.

- `docs/design/architecture/09-build-order-and-roadmap.md:47` (order 5): `planned` becomes
  "built, with tests on synthetic statements: …".
- `docs/design/architecture/09-build-order-and-roadmap.md:48` (order 6): `planned` becomes
  "partly built. …".

No test file, as the brief says (docs only).

## Where the cells differ from the brief's proposed wording

1. **Order 6: added "no correction is counted yet".** This is the one substantive change.
   The brief lists the correction count under *built*. The code is built and tested, but a
   correction is counted only on a row with `method = 'rule'`
   (`src/autobook/pipeline/decide.py`, module docstring, *Corrections against a rule*), and
   no command writes such a row: `tests/test_rule_staleness.py:7` says so (#232), and
   `propose`'s insert in `src/autobook/staging.py` (about `:1029`) sets no `method`. So the
   proposed cell read as if counting worked today. The source wins (criterion 4). *Facts*
   do not contradict this; they only leave it out.
2. **Order 5: reworded the last "not built" clause.** "the last two come with the writer"
   was hard to follow after a three-item list. It is now its own sentence: "Also not yet
   built, and coming with the writer (#274): …".
3. **Order 5: named the proposal's subsection**, *Opening against the ledger*
   (`docs/design/proposals/draft/0005-beancount-ledger.md:854-872`), so a reader can find
   the missing check. No issue covers it.

## Checked against source

- Opening check absent: `src/autobook/pipeline/admission.py:189-191` takes no ledger
  balance, and `docs/design/architecture/05-building-block-view.md:567-569` says there is no
  ledger seeding.
- `rules.classify` (`src/autobook/pipeline/rules.py:630`) has no production caller;
  `src/autobook/pipeline/rule_staleness.py:18-20` says the same of `not_auto`.
- Every row shows `?`: `05-building-block-view.md:1401-1403`.
- `propose`, `review-file`, `decide`, `rules accept`, `trial mine` are all wired in
  `src/autobook/cli.py`.

## Tracker

Read from GitHub's public API, without credentials, on 2026-12-23:

- Closed: #30, #31, #32, #33, #42, #179.
- Open: #126, #173, #197, #232, #274.
- #274's body covers completion, the bookmark write, row removal and admission against the
  bookmark. It does not cover the opening check.
- #173's body matches "one refusal gives the wrong reason".

I did not re-read the other numbers (#160, #161, #171, #172, #177, #194, #195, #242, #243);
for those I rely on the brief.

## Simplification left in place

"`trial mine` offers a corrected mined rule again" is the short form. It offers the rule
only if mining still finds it and no rejection hides its line; otherwise it says so on
standard error (`src/autobook/pipeline/rule_staleness.py:24-26`). I left that detail to
chapter 5, because a status cell is a summary.

## For the sign-off: follow-ups to decide

1. **File an issue: order 3's Status cell is stale**
   (`09-build-order-and-roadmap.md:45`). It still says `autobook trial mine` and the
   candidate file (R2, #179) are not yet built. After this patch the table contradicts
   itself on #179, since order 6 says they are built. Left alone on purpose: the issue says
   no other row changes.
2. **Consider an issue for the opening check.** Per the brief's search of all 82 issues, none
   covers it, so today a first statement that disagrees with the ledger is admitted.

## Refuting the check (there is no test file)

- **(a) Genuine red?** Yes. On the unpatched worktree, criterion 1's command printed
  ` 5 : planned` and ` 6 : planned`. On the patched one it prints the two new cells.
- **(b) Production path?** Yes. The checks read the real chapter 9 file in the worktree, not
  a copy.
- **(c) Fixture includes the fault?** Yes. No fixture is involved; the two faulty rows are
  what the command reads.

These checks only show that the cells changed. Whether the wording is true (criterion 4) is
for the reviewer and the sign-off.

## Results

- Criterion 1: neither cell is `planned`.
- Criterion 5: `git diff --numstat` gives `2 2` for the one file. The row lines, with the
  Status column removed, are identical to the base, and neither cell adds a `|`.
- Criterion 6: `engine/nox.sh gate` exits 0: fmt, lint, types, test-3.14 (3192 passed, 15
  deselected), licences, typos, docs. Only Python 3.14 ran locally.
- Commit hooks: they are secret guards only. `gitleaks` on the changed file found nothing.
- C4-verify is expected to report UNVERIFIABLE (exit 77) for a docs-only patch. I did not
  run it.
