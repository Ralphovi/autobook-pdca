# Build notes — issue 191 / mining-creditor-id-and-seed-edges (iteration 2)

Built on the cycle worktree's HEAD `c68b1f8` (origin/main `272265e` plus the folded
176, 177 and 183 integrations). `path:line` below is the **base** line → what changed.

## What this iteration changes

The production code, the docs and the threat model are the same as in iteration 1. The
carry-forward found two rules that no test pinned; both are now pinned, in
`tests/test_mining.py` only:

| Finding | Test added | Proof (mutation, suite now red) |
|---|---|---|
| The seed's six-row minimum was not pinned from below | 5 × `ZETA` + 1 × `ZETA MARKT` mines nothing, in `test_tier4_needs_six_rows_of_the_token_that_seeds_the_pattern` (`:621`) | `< 5` and `< 2` |
| Nothing pinned that the 18-character rule is for `DE` only | `test_only_a_german_creditor_id_has_its_length_checked` (`:807`): a 17-character `AT`, a 19-character `NL`, and the documented limit `AT… RECHNUNG 4711`; extractor and `is_creditor_id` | the `startswith("DE")` condition removed |

I also pinned the second documented limit, which had no test either: a 17-character `DE`
ID completed by one character of untagged text (`:815`).

## Changes

| Where (base line) | Change | Item |
|---|---|---|
| `src/autobook/pipeline/mining.py:185-189` | The value's span in the upper-cased memo is checked for characters that came from non-ASCII ones; the shape test is now `is_creditor_id` | 3, 4 |
| `mining.py:152` (+1) | `_GERMAN_ID_LENGTH = 18` | 4 |
| `mining.py:203-205` | `is_creditor_id` refuses a `DE` value that is not 18 characters, so extractor and rules file share one predicate | 4 |
| `mining.py:518-528` | A seed needs `MIN_ROWS` rows of its own token; the `len(group) < MIN_ROWS` test is removed (the group holds the own rows, so it could no longer fire) | 5 |
| `mining.py:16-22, 94, 151, 167-173, 197, 213-214` | Docstrings and comments say what the rule checks | 2 |
| `src/autobook/pipeline/rules.py:442` | Message adds "a German ID has 18 characters" | 4 |
| `docs/design/architecture/05-building-block-view.md:1121` | `match` row: a German ID has 18 characters | 4 |
| `05-…md:1613-1619` | Trust rule reworded; known limits of (4) | 2, 3, 4 |
| `05-…md:1622-1624` | The seed's own minimum | 5 |
| `05-…md:1961` (+2) | What `malformed` now includes | 3, 4 |
| `.oss-scanner/threat_model.md:391-395` | Trust rule reworded; the rule engine reads IDs with this extractor | 2 |
| `tests/test_mining.py` after `:596` and after `:670` | New tests (additions only) | 1-5 |
| `tests/test_rules.py` after `:923` | 17-character `DE` ID refused at load, value not quoted | 4 |

## Why this shape for item 3

Tags are still found in `raw_memo.upper()`, unchanged. That matters: `ſVWZ+` counts as a
purpose tag today. Alternatives ruled out:

- **Search the raw memo with `re.IGNORECASE | re.ASCII`** (no index mapping): `ſVWZ+`
  would stop being a purpose tag, so a `CRED+` after it would become trusted. That
  loosens the trust rule, which the brief puts out of scope.
- **Upper-case only the ASCII letters**: the same loosening, same reason.
- **`raw_memo[span].isascii()` with positions from the upper-cased memo**: wrong once an
  earlier `ß` or ligature shifts the positions (the brief's trap). Tried as a mutation in
  iteration 1; the `ﬆﬆ CRED+…ſVWZ+ CAFÉ` case caught it.

The flag list relies on `str.upper()` being context-free (the upper-cased memo equals the
join of each character's `upper()`). Re-checked over every code point, alone and between
other characters, on Python 3.14.4: no exception.

A case beyond the brief's examples: the next tag can begin **inside** an expansion
(`…0000ßVWZ+` upper-cases to `…0000SSVWZ+`, so the value takes one `S` of the `ß`). It is
refused and has its own test case.

## Red → green (C4-verify, `engine/scripts/run-verify.sh`, this patch)

```
green leg: 229 passed                (ran 229, failed 0)
red leg:   11 failed, 218 passed     (ran 229, failed 11, collection errors 0)
PDCA-EVIDENCE: C4 PASS — red without the fix (11 of 229 failed), green with it
```

The 11: item 5 (1), non-ASCII (5), German length (4), the rules file (1).

`nox -s gate` on this patch: all 8 sessions succeed, 3167 passed, 15 deselected.
`gitleaks` (the target's commit hook) finds nothing in the diff or in any touched file.

## Mutations

Each was applied to the patched `mining.py`, run with
`engine/nox.sh test-3.14 -- -q tests/test_mining.py tests/test_rules.py`, then restored.
(1a) and (1b) are green on both C4 legs by design, so "drop `result.accepted`" and "drop
check (ii)" are their proof.

```
=== drop the kNN gate result.accepted                                       (1a)
E  Left contains one more item: Candidate(tier=4, sign='out', agreement=1.0, rows=10, ...)
FAILED ...::test_tier4_mines_nothing_when_a_seed_fails_the_knn_gates
1 failed, 228 passed

=== drop check (ii), the token's own rows agree                             (1b)
E  Left contains one more item: Candidate(tier=4, sign='out', agreement=0.9869186561366486, rows=13, ...)
FAILED ...::test_tier4_takes_no_seed_whose_own_rows_disagree
1 failed, 228 passed

=== seed minimum `< 5`                                  (survived in iteration 1)
E  Left contains one more item: Candidate(tier=4, sign='out', agreement=1.0, rows=6, ...)
FAILED ...::test_tier4_needs_six_rows_of_the_token_that_seeds_the_pattern
1 failed, 228 passed

=== seed minimum `< 2`                                  (survived in iteration 1)
the same failure; 1 failed, 228 passed

=== 18 characters for every country                     (survived in iteration 1)
FAILED ...::test_only_a_german_creditor_id_has_its_length_checked[...]   (all 3 cases)
3 failed, 226 passed

=== drop the non-ASCII check
FAILED ...::test_a_creditor_id_with_a_non_ascii_character_is_malformed[...]   (all 5)
5 failed, 224 passed
```

(2) pins current behaviour and has no mutation: any change that stops trusting those two
memos turns it red.

## Refuting my own tests

- **(a) Genuine red?** Yes for (3), (4), (5): C4's red leg reverted `mining.py` and
  `rules.py` and 11 tests failed. The tests for (1a), (1b), (2), the non-`DE` lengths and
  the two known limits are not red on that leg, because they pin behaviour that was
  already right or is unchanged. The mutations prove (1a), (1b) and the non-`DE` lengths.
- **(b) Production path?** Yes. The tests call `mine`, `mining_rows`, `read_creditor_id`,
  `creditor_id_refusal`, `is_creditor_id`, `trial.backtest` and `rules.load` from the
  worktree's `src/`. No mocks or copies.
- **(c) Fixture includes the fault?** Yes. Each has the failing element: the near-identical
  second merchant that fails the gates, the old disagreeing row, seeds with 1 and with 5
  rows of their own whose group has 6, real `ß` / `ſ` / `ı` characters placed so
  upper-casing gives a valid ID, and the glued text. (1a), (1b) and (5) also have a
  control that *does* mine, so an empty result is not from a fixture that never could.

## For sign-off

- **A rules file holding a `DE` ID of another length now fails to load as a whole.** That
  includes one mined earlier from glued text. Intended (brief, item 4), but it is what a
  user will notice first.
- **Item 5 changes which rules are mined.** The R1 backtest numbers were measured without
  it; a re-run on real history is yours.
- **Item 2 only rewords.** A payer's `EREF+` or untagged text can still supply an ID where
  the bank wrote none. I added "among those whose `source` and `sign` fit the line" to the
  threat-model sentence so it does not overstate which rules can be picked.
- **The 6 deferred findings** in `deferred-findings.json` were left alone and not read, as
  the carry-forward says they are not build work.
- **Seen once in iteration 1, not in this one:**
  `tests/test_review_file_privacy.py::test_an_acl_of_the_three_base_entries_says_only_what_the_mode_says`
  failed in one gate run because a `socketserver` thread's traceback landed in its captured
  stderr. The patch does not touch that area. It looks flaky; I did not investigate.
- **How the gates were run.** `nox` needed `pypi.org` and `files.pythonhosted.org`.
  C4-verify got `PDCA_DEPS_STAMP` pointing at a copy of the instance's dependency stamp,
  because the instance `.venv` is read-only to Do. `C4-testenv-collect` (Docker) was not
  run; the patch adds no import to any test module.
