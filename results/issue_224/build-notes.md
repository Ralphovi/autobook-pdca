# Build notes: issue 224 (iteration 2)

Base: `3e75efa`. One file changed, two lines: the Status cells of orders 5 and 6 at
`docs/design/architecture/09-build-order-and-roadmap.md:47` and `:48`.

## The carry-forward finding

The rejected attempt said of order 6 that "no correction is counted yet". That is wrong:
`decide` counts a correction on any row that carries a `rule_id`
(`src/autobook/pipeline/decide.py:567-590`, written by `store.count_corrections` in `_write`).
The new cell does not make that claim. It separates the two halves:

- **Built (#179):** the count `decide` keeps of the corrections to rows a rule proposed, and
  `trial mine` offering a corrected mined rule again from it.
- **Not yet built (#232):** `propose` runs no rules and writes no classification, and the loss
  of `auto` does not take effect.

The other findings of round 1 were deferred to the human, so I did nothing about them. I did
not open `iteration-v1/`; the brief's carry-forward text was enough.

## Each claim, and where I checked it

Order 5 (`:47`)
- Parser and admission: chapter 5 `05-building-block-view.md:268`, `:469`; staging store `:2179`.
- Run as `autobook propose`: `src/autobook/cli.py:180`.
- No check of the first statement against the ledger: `admit_statements(store, config, coa,
  files)` takes no balance (`src/autobook/pipeline/admission.py:189-191`); chapter 5 says
  "There is no ledger seeding" (`:567-569`). The rule is in proposal 0005 §5
  (`0005-beancount-ledger.md:854-872`). No issue covers it, so the cell names the section.
- Completion and the bookmark not built: chapter 5 `:2196-2199`.
- Tests on synthetic statements: `tests/test_ofx.py`, `test_admission.py`,
  `test_balance_chain.py`, `test_staging.py`.

Order 6 (`:48`)
- `review-file`, and every row shown as `?` with no account: chapter 5 `:1390-1403`.
- `decide` and the privacy check: chapter 5 `:1468`, `src/autobook/pipeline/handback.py:1-16`.
- Rules file, engine, precedence: `src/autobook/pipeline/rules.py:1-15`.
- `rules.classify` has no caller in `src/` (searched), and "No production caller passes it yet
  (#232)": `src/autobook/pipeline/rule_staleness.py:18-20`.
- Specification still a draft: `docs/design/specs/review-file/v1.md:4-7`; #197 at `:2082`.

I found no place where the brief's *Facts* and the source differ.

**Not checked by me:** the open or closed state of the issues. `gh` has no login here, so those
states are the brief's, read from the tracker on 2026-12-23.

## Changes from the brief's proposed wording

- Order 5: "admitted unchecked against it" became "a first statement that disagrees with the
  ledger is not rejected for it". It can still be rejected for another reason.
- Order 5: #173 is described ("a changed memo format can be refused with the wrong reason").
- Order 6: "the count of corrections against each rule" now says who counts and what, because
  that was the finding.
- Order 6: says `propose` does not run the rules, which is why the `auto` loss has no effect.

Ruled out: listing the specification's other open issues, or #237 (the brief says they may
merge in the same batch), and touching order 3's cell (out of scope).

## Results

- Criterion 1: red on the base (both cells ` planned `), green with the patch.
- Criterion 5: `git diff --numstat` gives `2  2` for this one file; the word diff shows only
  the two Status cells changed. No cell contains `|`.
- Criterion 6: `engine/nox.sh gate` exit 0: fmt, lint, types, test-3.14 (3192 passed, 15
  deselected), licences, typos, docs. The run needed network access to PyPI; a first run
  without it failed in types, test and licences while installing `hatchling`, not on the patch.
- The target's commit hooks (`.pre-commit-config.yaml`) are a forbidden-file check and
  gitleaks. I did not run them. The patch adds no file and no credential.

## Refute your own test

There is no test file: the brief says none, because the change is docs only. C4-verify will
report UNVERIFIABLE (exit 77), as the brief expects. For the command of criterion 1:

- **(a) Genuine red?** Yes. Run on `git show HEAD:<file>` it prints ` planned ` twice.
- **(b) Production path?** Yes. It reads the shipped document itself. It only proves that the
  cells changed, not that they are true; that rests on the source checks above and on the
  reviewer (criterion 4).
- **(c) Fixture includes the fault?** Yes. The base file holds the two stale cells.

## Follow-up to file, for the sign-off to decide

- **Order 3's cell** (`09-build-order-and-roadmap.md:45`) still says `autobook trial mine` and
  the candidate file (R2, #179) are not yet built. Order 6's cell now says they are, so the
  table contradicts itself until that cell is corrected. It is out of scope here.
- **The opening check** (proposal 0005 §5) has no open issue, according to the brief. One could
  be filed so that the cell can point to it.
