# Adversarial review: issue 224, build status of orders 5 and 6

**Result: attempted to refute the patch; could not.** No finding needs a rebuild or a human decision.

## Evidence

- **Criterion 1 goes red to green.** On the base commit the brief's `awk` command prints `planned` for both orders. On the patched tree it prints two full cells (`docs/design/architecture/09-build-order-and-roadmap.md:47`, `:48`).
- **Criterion 5 holds.** `git diff --numstat` gives `2 2` for one file, and the word diff removes only the two `planned` cells. Both rows still have the table's 7 `|`-separated fields, so no stray `|` breaks them.
- **C4-verify "unverifiable" is correct, not a hidden failure.** The patch ships no test, as the brief predicted. `gate-logs/C4-ci.log` shows the full gate green (3192 passed, `docs` and `typos` included). A green gate says nothing about whether the cells are true, so that was checked against the source below.
- **Not re-run here:** the Python tests that load the ledger, because `beancount` is not installed in this sandbox. The frozen gate log covers them, and nothing in this diff depends on them. `docs/tools/lint_docs.py` was re-run and passes.

## Attempts to refute the cells

- **Order 5, "a first statement that disagrees with the ledger is not rejected for it"** (`09-build-order-and-roadmap.md:47`): holds. `_admit` passes only the chart of accounts to `admit_statements` and discards the reader's other result (`src/autobook/cli.py:441-508`). The module states "no ledger seeding" (`src/autobook/pipeline/admission.py:57`). The rule the cell cites is in proposal 0005 §5, *Opening against the ledger*.
- **Order 5, "full balance chain"**: not an overclaim. Chaining, the pair rule, the rechecks and periodless chains are all described as built in chapter 5, and the cell names the ledger comparison as missing.
- **Order 6, the finding from round 1**: fixed. The cell no longer says that no correction is counted. It credits `decide` with the count, which `_counted` in `src/autobook/pipeline/decide.py` does for rows that carry a `rule_id`.
- **Order 6, "`propose` does not run the rules"**: holds. `rules.classify` has no caller in `src/`; the only other `classify(` call is the token-Bayes control (`src/autobook/pipeline/trial.py:370`).
- **Order 6, "every row is shown as `?` without an account"**: tried to break it with a row approved in an earlier `decide`. It does not reappear, because `pending_queue` selects only `status = 'pending'` (`src/autobook/staging.py:1215-1225`). No gate result is recorded, so the row cannot be pre-marked (`src/autobook/pipeline/review_file.py:550`).
- **Order 6, "loss of its `auto` does not take effect yet (#232)"**: holds. No production code passes `not_auto` (`src/autobook/pipeline/rule_staleness.py:18-20`).
- **Order 6, R2 listed as built**: tried to refute it with `rules cluster` and `rules test`, which are not built. They belong to the rule builder, not to R2's "Done when" list in proposal 0004, so leaving them out is not an error.

## Observations, no action asked

- `decide` still refuses any file with a candidate line, so no `m` or `u` can be recorded (`src/autobook/pipeline/decide.py:15`). Order 6's cell does not say so. The cell is not false: no review file can show such a line until correlation exists (order 7), and the brief does not list it among the facts to name.
- Order 3's cell (`09-build-order-and-roadmap.md:45`) still calls `autobook trial mine` and the candidate file not built, which now contradicts order 6. The brief puts that cell out of scope by the maintainer's decision and asks for a follow-up issue, so it is not raised here.
- Whether the named issues are open or closed was not checked against the tracker. The cells agree with the brief's *Facts* on every one, and they name neither #196 nor #237.

<!-- pdca:leaf-complete -->
