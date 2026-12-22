# Build notes — issue 172 (rejected-file scan order and attribution)

Base: worktree HEAD `c6f8971` (origin/main 12f1bee + the #171 fold). Every location was
re-resolved by symbol on that base; line numbers below are in the patched tree.

## What changed

1. **Order-independent holds** — `src/autobook/pipeline/admission.py`
   - New `_scan_rejected` (`:329`), called in `admit_statements` after `_retry` and
     `_all_or_none` (`:219`). For every file the call finally rejects it runs `_scan` and
     `_scan_covered` against the store as it then stands (the final admitted set).
   - Judge-time scans stay (`_judge`, `_scan` result decides `CONFLICTING`). No double hold:
     `Store.hold` is `INSERT OR IGNORE` on `hold_id` (`staging.py` `hold`).
   - `_all_or_none` no longer calls `_scan_covered` on the files it withdraws: the end pass
     scans them (they are rejected by then), against the final set, so that call was
     redundant. Withdrawn-file holds against it are still deleted by `Store.withdraw`, and
     the end scan can't re-raise them because the withdrawn file is not admitted.
     `test_the_first_call_drops_the_holds_raised_only_against_what_it_discards` is unchanged
     and green.
   - Admission decisions (`_order`, `_retry`, `_all_or_none` selection) are untouched.
2. **Malformed multi-statement file attributed to no source**
   - `statement_source.py` `Refused` gets keyword field `malformed` (beside `investment`);
     `read_statements` sets it from `parse.misshapen` on the `MULTIPLE` refusal. Reason text
     stays `MULTIPLE`. `Refused.scanned` / `Scanned` unchanged (#171's).
   - `_attributed` returns None when `malformed` (`admission.py:357-361`), docstring updated.
3. **Spec** — `docs/design/proposals/draft/0005-beancount-ledger.md` (~`:613`): the pair scan is
   stated as the nearest admitted balance on either side, earlier first, one statement named,
   with why nearest suffices (admitted balances covered between agree among themselves), and
   that a rejected statement is compared with what its call finally admits. Checked against
   `_View.contradicting`: if x agrees with the nearest covered balance on one side it agrees
   with all further on that side; if it contradicts a further one it contradicts the nearest.
4. **Tests** (`tests/test_balance_chain.py`)
   - (a) `test_the_holds_of_a_rejected_file_do_not_depend_on_where_it_sorts_in_the_call`
     (two-calls / one-call). Contradicted statement determined by running the two-call order
     on the base: `FIRST_TEN`. Whole-list assertion `holds(world) == [conflict(R, R, FIRST_TEN)]`.
   - (b) new `several-statements-one-malformed` case in
     `test_a_file_attributed_to_no_single_source_starts_no_periodless_chain`.
   - (c) `test_a_currency_a_statement_only_observes_covers_no_day_and_adds_no_line`.

## Deviation to flag on (c)

The brief asked for "that line is not in the USD sum". It is not observable as an exclusion
alone: the overlap rule (`_matched`, `others <= ours`) makes any USD statement covering the
observed line's day carry that line itself, so the sum can only differ on a day nothing covers.
The test therefore pins what is observable: (i) the gap stays uncovered (later USD statement
`UNCOVERED`), (ii) a USD February that leaves the line out is rejected as incomplete overlap,
(iii) one that holds the line admits, the line counted once (USD check `500.00 → 493.00`, March
`passed(u2, 49300)`). A pair-scan hold `conflict(leaving_out, leaving_out, u3)` is legitimate in
that test (March is covered in USD) and is asserted explicitly.

## Alternatives rejected

- Moving the scan out of `_judge` into the end pass only: `_judge`'s `conflict` result decides
  `CONFLICTING`; pinned by the brief.
- Making `contradicting` name every contradicted balance: out of scope (decided at Plan).
- Adding a separate `Refused` reason for the malformed multi-file: breaks
  `tests/test_admission.py` pins on the `MULTIPLE` text (brief).

## Refutation answers

- **(a) Genuine red?** Yes. Reverted the `src/` hunks (`git apply -R`) and ran
  `tests/test_balance_chain.py`: 2 failed — `…do_not_depend_on_where_it_sorts_in_the_call[one-call]`
  (no hold recorded) and `…starts_no_periodless_chain[several-statements-one-malformed]` (P1
  admitted); 58 passed. With the fix: 60 passed.
- **(b) Production path?** Yes: the tests go through `autobook propose` via `World.propose`
  (the CLI → `admit_statements`, real SQLite store, real OFX built by the synthetic builder);
  nothing is mocked.
- **(c) Fixture includes the fault?** Yes: R is a real rejected file in the same call as
  `NEXT_TEN` with `FIRST_TEN` admitted; (b)'s file is the real duplicate-`CURDEF` two-statement
  file the issue describes (P1 reproduced as `None` pre-fix).

(c)/(d) are green in both legs, as the brief said.

## Gates run

`nox -s fmt lint types` green (ruff 0.14.2, mypy strict); full `pytest tests` with
`PYTHONPATH=src` on the harness venv: 2924 passed, 16 skipped (live paperless). pre-commit's
gitleaks/forbid-machine-local hooks not run (no secrets; no `.claude/settings.local.json` in
the patch). The patch is `git diff -- docs src tests` (the worktree's untracked `.claude/*`
and `.mcp.json` are harness placeholders, not part of it).

NEEDS-HUMAN: this changes statement admission (holds, attribution), a §6 item by design per
the brief's sign-off notes.
